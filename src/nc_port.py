"""PyTorch CPU port of the Neural Cleanse GTSRB reverse-engineering loop and MAD outlier test.

Ported from github.com/bolunwang/backdoor at commit e8577747d4670366a02db3818bf60f978d4c6421
(visualizer.py, gtsrb_visualize_example.py, mad_outlier_detection.py), MIT License,
Copyright (c) 2018 Bolun Wang. The license text is in THIRD_PARTY_NOTICES.md.
"""
import json
import time

import h5py
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

KERAS_EPS = 1e-7
NUM_CLASSES = 43
INPUT_SHAPE = (32, 32, 3)
TARGET = 33
# Released trigger: white 4 x 4 square, rows and columns 27 to 30 (gtsrb_visualize_example.py comments).
TRIGGER_ROWS = (27, 31)
TRIGGER_COLS = (27, 31)

# gtsrb_visualize_example.py parameter block
PARAMS = dict(batch_size=32, lr=0.1, steps=1000, mini_batch=1000 // 32, init_cost=1e-3,
              attack_succ_threshold=0.99, patience=5, cost_multiplier=2.0,
              early_stop=True, early_stop_threshold=1.0, early_stop_patience=25)


class GTSRBNet(nn.Module):
    """Table I GTSRB model as saved in the released h5 (Keras 2.1.2, channels_last)."""

    def __init__(self):
        super().__init__()
        self.convs = nn.ModuleList([
            nn.Conv2d(3, 32, 3, padding=1), nn.Conv2d(32, 32, 3),
            nn.Conv2d(32, 64, 3, padding=1), nn.Conv2d(64, 64, 3),
            nn.Conv2d(64, 128, 3, padding=1), nn.Conv2d(128, 128, 3)])
        self.fc1 = nn.Linear(512, 512)
        self.fc2 = nn.Linear(512, NUM_CLASSES)

    def forward(self, x_nhwc):
        x = x_nhwc.permute(0, 3, 1, 2)
        for i, conv in enumerate(self.convs):
            x = F.relu(conv(x))
            if i % 2 == 1:
                x = F.max_pool2d(x, 2)
        # Keras Flatten on channels_last walks H, W, C
        x = x.permute(0, 2, 3, 1).reshape(x.shape[0], -1)
        return self.fc2(F.relu(self.fc1(x)))


def load_model(h5_path):
    model = GTSRBNet()
    with h5py.File(h5_path, "r") as f:
        mw = f["model_weights"]
        for i, conv in enumerate(model.convs, start=1):
            g = mw[f"conv2d_{i}"][f"conv2d_{i}"]
            conv.weight.data = torch.from_numpy(np.array(g["kernel:0"]).transpose(3, 2, 0, 1).copy())
            conv.bias.data = torch.from_numpy(np.array(g["bias:0"]))
        for i, fc in enumerate((model.fc1, model.fc2), start=1):
            g = mw[f"dense_{i}"][f"dense_{i}"]
            fc.weight.data = torch.from_numpy(np.array(g["kernel:0"]).T.copy())
            fc.bias.data = torch.from_numpy(np.array(g["bias:0"]))
    model.eval()
    for p in model.parameters():
        p.requires_grad_(False)
    return model


def load_data(h5_path):
    with h5py.File(h5_path, "r") as f:
        x = np.array(f["X_test"], dtype=np.float32)
        y = np.array(f["Y_test"]).argmax(axis=1)
    return x, y


def stamp_trigger(x):
    out = x.copy()
    out[:, TRIGGER_ROWS[0]:TRIGGER_ROWS[1], TRIGGER_COLS[0]:TRIGGER_COLS[1], :] = 255.0
    return out


@torch.no_grad()
def predict(model, x, batch=512):
    preds = []
    for i in range(0, len(x), batch):
        preds.append(model(torch.from_numpy(x[i:i + batch])).argmax(1).numpy())
    return np.concatenate(preds)


def batch_stream(x, batch_size, rng):
    """Keras ImageDataGenerator.flow order: reshuffle each epoch, short last batch."""
    n = len(x)
    while True:
        order = rng.permutation(n)
        for i in range(0, n, batch_size):
            yield x[order[i:i + batch_size]]


def _to_tanh(v):
    return np.arctanh((v - 0.5) * (2 - KERAS_EPS))


def _from_tanh(t):
    return torch.tanh(t) / (2 - KERAS_EPS) + 0.5


def reverse_engineer(model, stream, y_target, init_rng, params=PARAMS, log=None):
    """One Visualizer.visualize call. Returns the best mask (32 x 32), pattern (32 x 32 x 3) and per-step logs."""
    p = params
    mask0 = np.clip(init_rng.random(INPUT_SHAPE[:2]), 0, 1)[:, :, None]
    pattern0 = np.clip(init_rng.random(INPUT_SHAPE) * 255.0, 0, 255)
    mask_t = torch.tensor(_to_tanh(mask0), dtype=torch.float32, requires_grad=True)
    pattern_t = torch.tensor(_to_tanh(pattern0 / 255.0), dtype=torch.float32, requires_grad=True)
    opt = torch.optim.Adam([pattern_t, mask_t], lr=p["lr"], betas=(0.5, 0.9), eps=KERAS_EPS)
    cost = 0.0
    up_mult, down_mult = p["cost_multiplier"], p["cost_multiplier"] ** 1.5
    mask_best, pattern_best, reg_best = None, None, float("inf")
    logs = []
    cost_set_counter = cost_up_counter = cost_down_counter = 0
    cost_up_flag = cost_down_flag = False
    early_stop_counter, early_stop_reg_best = 0, reg_best

    def current():
        with torch.no_grad():
            return _from_tanh(mask_t)[:, :, 0].numpy().copy(), (_from_tanh(pattern_t) * 255.0).numpy().copy()

    for step in range(p["steps"]):
        ce_sum = acc_sum = n_seen = 0.0
        regs = []
        for _ in range(p["mini_batch"]):
            xb = torch.from_numpy(next(stream))
            mask = _from_tanh(mask_t)
            pattern = _from_tanh(pattern_t) * 255.0
            x_adv = (1 - mask) * xb + mask * pattern
            probs = F.softmax(model(x_adv), dim=1)
            probs = probs / probs.sum(dim=1, keepdim=True)
            p_t = torch.clamp(probs[:, y_target], KERAS_EPS, 1 - KERAS_EPS)
            ce = -torch.log(p_t)
            reg = mask.sum()
            # Keras differentiates the per-sample loss vector, which sums it over the batch
            loss = (ce + reg * cost).sum()
            opt.zero_grad()
            loss.backward()
            opt.step()
            ce_sum += float(ce.sum())
            acc_sum += float((probs.argmax(1) == y_target).sum())
            n_seen += xb.shape[0]
            regs.append(float(reg))
        avg_ce, avg_acc, avg_reg = ce_sum / n_seen, acc_sum / n_seen, float(np.mean(regs))
        if avg_acc >= p["attack_succ_threshold"] and avg_reg < reg_best:
            mask_best, pattern_best = current()
            reg_best = avg_reg
        logs.append(dict(step=step, ce=avg_ce, reg=avg_reg, acc=avg_acc, reg_best=reg_best, cost=cost))
        if log is not None:
            log(logs[-1])
        if p["early_stop"]:
            if reg_best < float("inf"):
                if reg_best >= p["early_stop_threshold"] * early_stop_reg_best:
                    early_stop_counter += 1
                else:
                    early_stop_counter = 0
            early_stop_reg_best = min(reg_best, early_stop_reg_best)
            if cost_down_flag and cost_up_flag and early_stop_counter >= p["early_stop_patience"]:
                break
        if cost == 0 and avg_acc >= p["attack_succ_threshold"]:
            cost_set_counter += 1
            if cost_set_counter >= p["patience"]:
                cost = p["init_cost"]
                cost_up_counter = cost_down_counter = 0
                cost_up_flag = cost_down_flag = False
        else:
            cost_set_counter = 0
        if avg_acc >= p["attack_succ_threshold"]:
            cost_up_counter += 1
            cost_down_counter = 0
        else:
            cost_up_counter = 0
            cost_down_counter += 1
        if cost_up_counter >= p["patience"]:
            cost_up_counter = 0
            cost *= up_mult
            cost_up_flag = True
        elif cost_down_counter >= p["patience"]:
            cost_down_counter = 0
            cost /= down_mult
            cost_down_flag = True
    if mask_best is None:
        mask_best, pattern_best = current()
    return mask_best, pattern_best, logs


def png_l1(mask):
    """L1 norm as mad_outlier_detection.py measures it: the mask saved as an 8-bit PNG (truncated), read back, divided by 255."""
    return float(np.floor(np.clip(mask, 0, 1) * 255.0).sum() / 255.0)


def mad_test(norms):
    """mad_outlier_detection.outlier_detection on a dict label -> L1 norm."""
    labels = sorted(norms)
    vals = np.array([norms[k] for k in labels], dtype=float)
    median = float(np.median(vals))
    mad = float(1.4826 * np.median(np.abs(vals - median)))
    anomaly_index = float(abs(vals.min() - median) / mad) if mad > 0 else float("inf")
    flagged = sorted([(k, norms[k]) for k in labels if norms[k] <= median and abs(norms[k] - median) / mad > 2],
                     key=lambda t: t[1]) if mad > 0 else []
    per_label = {k: float((median - norms[k]) / mad) if mad > 0 else 0.0 for k in labels}
    return dict(median=median, mad=mad, anomaly_index=anomaly_index, min_label=labels[int(vals.argmin())],
                flagged=[k for k, _ in flagged], per_label_index=per_label)


def attack_success(model, x, y, mask, pattern, y_target):
    keep = y != y_target
    x_adv = (1 - mask[None, :, :, None]) * x[keep] + mask[None, :, :, None] * pattern[None]
    return float((predict(model, x_adv.astype(np.float32)) == y_target).mean())


def timestamp():
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")


def dump(obj, f):
    json.dump(obj, f, indent=1, sort_keys=True)
    f.write("\n")
