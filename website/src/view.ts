import type { Arm, Case, Claim, StudyData } from "./data";

export const esc = (s: string): string => s.replace(/[&<>"']/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[ch]!);

const ARM_NAME = { full: "All 12,630 test images", pool100: "100-image pool" } as const;

export function claimText(data: StudyData, id: string): string {
  const c = data.claims.find((x) => x.id === id);
  if (!c) throw new Error(`claim ${id} missing`);
  return esc(c.text);
}

function plate(data: StudyData, c: Case, arm: "full" | "pool100", idPrefix: string): string {
  const [lo, hi] = data.trigger_box;
  const side = Math.round(Math.sqrt(c.arms[arm].mask_hex.length / 2));
  const pos = ((100 * lo) / side).toFixed(4);
  const size = ((100 * (hi - lo)) / side).toFixed(4);
  const norm = c.norm_text ? `, PNG L1 norm ${c.norm_text[arm]}` : "";
  return `<figure class="plate">
    <div class="plate-grid">
      <canvas id="${idPrefix}-${arm}" data-mask="${c.arms[arm].mask_hex}" role="img" aria-label="Reversed mask for label ${c.label}, ${ARM_NAME[arm].toLowerCase()}${norm}"></canvas>
      <span class="trigger-box" style="left:${pos}%;top:${pos}%;width:${size}%;height:${size}%" aria-hidden="true"></span>
    </div>
    <figcaption>${ARM_NAME[arm]}${norm}</figcaption>
  </figure>`;
}

export function plates(data: StudyData, c: Case, idPrefix: string): string {
  return `<div class="plates">${plate(data, c, "full", idPrefix)}${plate(data, c, "pool100", idPrefix)}</div>`;
}

function both(a: Arm, b: Arm, key: "capped" | "flagged"): string {
  if (a[key] && b[key]) return "both arms";
  if (a[key]) return "the full-set arm only";
  if (b[key]) return "the pool arm only";
  return "neither arm";
}

export function caseTitle(c: Case): string {
  return `Label ${c.label}${c.infected ? ", the infected label" : ""}: full test set against the 100-image pool`;
}

export function caseEvidence(c: Case): string {
  const { full, pool100 } = c.arms;
  const rows: [string, string][] = [
    ["Pool norm over full-set norm", `<span id="case-ratio">${c.ratio_text}</span>`],
    ["Flagged as infected in", both(full, pool100, "flagged")],
    ["Ran to the 100-step cap in", both(full, pool100, "capped")],
  ];
  if (c.norm_text) rows.splice(1, 0, ["PNG L1 norm", `${c.norm_text.full} full set, ${c.norm_text.pool100} pool`]);
  if (c.box_share_text) rows.push(["Mask mass inside the real trigger box", `${c.box_share_text.full}% full set, ${c.box_share_text.pool100}% pool`]);
  rows.push(["Claims behind these values", c.claim_ids.join(", ")]);
  return rows.map(([k, v]) => `<div class="pair"><dt>${k}</dt><dd>${v}</dd></div>`).join("");
}

export function chart(data: StudyData): string {
  const max = 80;
  const x = (v: number) => (100 * v) / max;
  const rows = data.cases.map((c) => {
    const f = c.arms.full.l1_png;
    const p = c.arms.pool100.l1_png;
    const lo = Math.min(f, p);
    return `<li class="chart-row${c.infected ? " is-infected" : ""}">
      <div class="chart-head"><span class="chart-label">Label ${c.label}</span><span class="chart-value">${c.ratio_text}</span></div>
      <div class="chart-track" aria-hidden="true">
        <span class="chart-seg" style="left:${x(lo).toFixed(3)}%;width:${(x(Math.max(f, p)) - x(lo)).toFixed(3)}%"></span>
        <span class="chart-dot is-full" style="left:${x(f).toFixed(3)}%"></span>
        <span class="chart-dot is-pool" style="left:${x(p).toFixed(3)}%"></span>
      </div>
    </li>`;
  }).join("");
  const ticks = [0, 20, 40, 60, 80].map((t) => `<span class="tick" style="left:${x(t)}%">${t}</span>`).join("");
  return `<figure class="chart" aria-labelledby="chart-title">
    <figcaption id="chart-title"><span class="chart-name">PNG L1 norm of each reversed mask</span>
      <span class="chart-key"><span class="key-dot is-full" aria-hidden="true"></span> all 12,630 test images <span class="key-dot is-pool" aria-hidden="true"></span> 100-image pool</span>
    </figcaption>
    <ol class="chart-rows">${rows}</ol>
    <div class="chart-axis" aria-hidden="true">${ticks}</div>
    <p class="chart-note">Smaller is a smaller trigger. The number on each row is the pool norm over the full-set norm (claims C2 and C3). Every mask got smaller with the pool, and label 33, in red, stays far below the other labels in both arms.</p>
  </figure>`;
}

export function claimList(claims: Claim[]): string {
  return `<ol class="claims">${claims.map((c) => `<li><span class="claim-id">${esc(c.id)}</span> <span class="claim-label">${esc(c.label)}</span><p>${esc(c.text)}</p></li>`).join("")}</ol>`;
}
