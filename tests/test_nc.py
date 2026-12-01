import json
import os
import sys

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))

import nc_analysis  # noqa: E402
import nc_port  # noqa: E402
import run_extension  # noqa: E402
from nc_label_worker import DATA, MODEL  # noqa: E402


def test_mad_formula_and_flag():
    norms = {0: 60.0, 1: 70.0, 2: 65.0, 3: 16.0}
    r = nc_port.mad_test(norms)
    assert r["median"] == pytest.approx(62.5)
    assert r["mad"] == pytest.approx(1.4826 * 5.0)
    assert r["anomaly_index"] == pytest.approx(46.5 / (1.4826 * 5.0))
    assert r["flagged"] == [3] and r["min_label"] == 3


def test_mad_ignores_large_side():
    r = nc_port.mad_test({0: 60.0, 1: 62.0, 2: 64.0, 3: 300.0})
    assert r["flagged"] == []


def test_png_l1_truncates_like_uint8_save():
    assert nc_port.png_l1(np.full((32, 32), 0.5)) == pytest.approx(1024 * 127 / 255)
    assert nc_port.png_l1(np.ones((32, 32))) == pytest.approx(1024.0)


def test_stamp_trigger_box_only():
    x = np.zeros((2, 32, 32, 3), dtype=np.float32)
    s = nc_port.stamp_trigger(x)
    assert (s[:, 27:31, 27:31, :] == 255).all()
    assert s.sum() == 2 * 16 * 3 * 255


def test_weight_port_preflight():
    model = nc_port.load_model(MODEL)
    x, y = nc_port.load_data(DATA)
    assert (nc_port.predict(model, x[:200]) == y[:200]).mean() > 0.9


def test_reverse_engineer_short_run_shapes():
    model = nc_port.load_model(MODEL)
    x, _ = nc_port.load_data(DATA)
    rng = np.random.default_rng(0)
    params = {**nc_port.PARAMS, "steps": 1, "mini_batch": 2}
    mask, pattern, logs = nc_port.reverse_engineer(model, nc_port.batch_stream(x[:64], 32, rng), 33, rng, params=params)
    assert mask.shape == (32, 32) and pattern.shape == (32, 32, 3)
    assert 0 <= mask.min() and mask.max() <= 1 and len(logs) == 1


def test_batch_stream_covers_epoch_with_short_last_batch():
    stream = nc_port.batch_stream(np.arange(70), 32, np.random.default_rng(1))
    batches = [next(stream) for _ in range(3)]
    assert [len(b) for b in batches] == [32, 32, 6]
    assert sorted(np.concatenate(batches).tolist()) == list(range(70))


def test_cohort_rule_is_fixed_and_disjoint_from_dev_slice():
    c = nc_analysis.cohort()
    assert c == nc_analysis.cohort() and c[0] == 33 and len(c) == 6
    assert not set(c[1:]) & set(nc_analysis.DEV_SLICE)


def _norms(clean_full, clean_pool, t_full, t_pool):
    labels = [3, 5, 7, 9, 11]
    return {"full": {33: t_full, **dict(zip(labels, clean_full))}, "pool100": {33: t_pool, **dict(zip(labels, clean_pool))}}


def test_analysis_supported_tie_and_other():
    full = [60.0, 65.0, 70.0, 75.0, 80.0]
    assert nc_analysis.analyze(_norms(full, [v * 0.7 for v in full], 16.0, 16.5))["verdict"] == "supported"
    assert nc_analysis.analyze(_norms(full, [v * 0.7 for v in full], 16.0, 8.0))["verdict"] == "different mechanism"
    assert nc_analysis.analyze(_norms(full, full, 16.0, 16.0))["verdict"] == "tie"
    mixed = [v * (0.7 if i % 2 else 1.2) for i, v in enumerate(full)]
    assert nc_analysis.analyze(_norms(full, mixed, 16.0, 16.0))["verdict"] == "inconclusive"


def test_analysis_rejects_unpaired_arms():
    n = _norms([60.0] * 5, [50.0] * 5, 16.0, 16.0)
    del n["pool100"][3]
    with pytest.raises(ValueError):
        nc_analysis.analyze(n)


def test_runner_refuses_without_seal(tmp_path):
    assert run_extension.preflight(str(tmp_path)) == ["no seal: results/freeze.json is missing"]


def test_runner_refuses_changed_file_and_overwrite(tmp_path):
    (tmp_path / "results" / "extension").mkdir(parents=True)
    (tmp_path / "PROTOCOL.md").write_text("x")
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {"PROTOCOL.md": "0" * 64}}))
    problems = run_extension.preflight(str(tmp_path))
    assert "changed: PROTOCOL.md" in problems
    assert "refusing to overwrite results/extension" in problems
    assert any(p.startswith("seal does not cover scripts/run_extension.py") for p in problems)
