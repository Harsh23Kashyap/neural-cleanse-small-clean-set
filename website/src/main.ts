import "./base.css";
import "./site.css";
import { loadData, type Case, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { paintAll, repaintOnSchemeChange } from "./mask";
import { caseEvidence, caseTitle, chart, claimList, claimText, plates } from "./view";

const PREFS_KEY = "nc-pool-bench";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
let tour: Playback | undefined;

function page(d: StudyData): string {
  const c = (id: string) => claimText(d, id);
  const c33 = d.cases.find((x) => x.infected)!;
  const pickers = d.cases.map((x) => `<button type="button" class="pick" data-label="${x.label}" aria-pressed="false">Label ${x.label}${x.infected ? ", infected" : ""}</button>`).join("");
  return `
<section class="first" aria-labelledby="question">
  <div class="first-text">
    <h1 id="question">Does Neural Cleanse still find the backdoor when the defender holds only 100 clean images?</h1>
    <h2>What the paper showed</h2>
    <p>On its traffic-sign model, Neural Cleanse flags the backdoored label because its reversed trigger is an outlier, far smaller than the median label's, and that trigger lands where the real one sits (Fig. 6). The paper assumes "a set of correctly labeled samples" and gives no size; the released example uses all 12,630 test images.</p>
    <h2>Our result with a 100-image pool</h2>
    <p class="finding">${c("C1")}</p>
    <p>Label 33, the infected label, was still the only flagged label, at an anomaly index of 3.97. Under the rule sealed before the run, the verdict is supported.</p>
    <h2>Control: the full 12,630-image test set</h2>
    <p>With the same 6 labels, seeds and 100-step cap, label 33 was the only flagged label, at an anomaly index of 2.28.</p>
    <p class="first-action"><a class="action" href="#bench">Inspect the 12 saved masks</a></p>
  </div>
  <figure class="first-plate">
    ${plates(d, c33, "hero")}
    <figcaption>Label 33's reversed masks from our run. Cells that contrast more with the background let more of the pattern through; the red square marks where the real 4 x 4 trigger sits.</figcaption>
  </figure>
</section>

<dl class="scope" aria-label="What this study replicated, extended and built">
  <div><dt>Replicated</dt><dd>Table II's clean accuracy and original-trigger success and the label 33 trigger norm, with our port of the released code.</dd></div>
  <div><dt>Extended and measured</dt><dd>The same search on 6 of the 43 labels with a 100-image pool against the full test set.</dd></div>
  <div><dt>The application</dt><dd>A bench that compares each label's two saved masks and exports a comparison the bundled checker verifies.</dd></div>
</dl>

<section class="paper" aria-labelledby="paper-title">
  <h2 id="paper-title">The paper: Neural Cleanse, IEEE S&amp;P 2019</h2>
  <p class="byline">Bolun Wang, Yuanshun Yao, Shawn Shan, Huiying Li, Bimal Viswanath, Haitao Zheng and Ben Y. Zhao.</p>
  <div class="paper-grid">
    <div>
      <h3>What it set out to do, and how</h3>
      <p>The paper asks whether a trained image classifier hides a backdoor, a small trigger that sends any input carrying it to one target label, and if so, which label and which trigger. For each label it optimizes the smallest mask and pattern that flip clean images to that label, then flags a label whose mask L1 norm sits below the median with an anomaly index above 2.</p>
    </div>
    <div>
      <h3>What we replicated on the released model, and how close we came</h3>
      <p>Our PyTorch CPU port of the released Keras code, run on the released infected GTSRB model and all 12,630 test images:</p>
      <div class="scroll-region" role="region" aria-label="Reported values against our port" tabindex="0">
        <table>
          <thead><tr><th scope="col">Measure</th><th scope="col">Paper or code README</th><th scope="col">Our port</th></tr></thead>
          <tbody>
            <tr><th scope="row">Clean accuracy</th><td>96.51% (Table II)</td><td>96.51%, 12,189 of 12,630</td></tr>
            <tr><th scope="row">Original-trigger success</th><td>97.40% (Table II)</td><td>97.40%, 12,097 of 12,420</td></tr>
            <tr><th scope="row">Label 33 reversed-trigger PNG L1 norm</th><td>14.71 (Fig. 6(b)); 16.118 (code README)</td><td>14.757</td></tr>
          </tbody>
        </table>
      </div>
      <p>We did not run the full 43-label scan, so the README's 43-label anomaly index is not reproduced.</p>
    </div>
  </div>
</section>

<section class="extension" aria-labelledby="ext-title">
  <h2 id="ext-title">Our extension: 100 clean images against the full 12,630-image test set</h2>
  <p>We ran the same search with one 100-image clean pool and with all 12,630 test images: the same released model and port, 6 of the 43 labels (33, 0, 6, 14, 25 and 31), one run per label and arm, the same seeds and a 100-step cap in both arms, and an outcome rule sealed before the run.</p>
  <h3>Result: the 100-image pool against the full test set</h3>
  <div class="ext-grid">
    ${chart(d)}
    <div>
      <p>${c("C4")}</p>
      <p>${c("C3")}</p>
      <p class="limit-note">Two limits sit on this result: 7 of 12 optimizations ran to the 100-step cap, and on the full set two seeds of label 33 gave norms 20% apart, the size of the effect tested.</p>
    </div>
  </div>
  <details id="ext-details"><summary>Extension details: prediction, detection, mechanism and trigger success</summary><div class="details-body">
    <h4>What we predicted</h4>
    <p>With fewer images to flip, the search can stop at a smaller mask fitted to those images. We predicted that the uninfected labels' norms would fall, with a median pool over full ratio of at most 0.80, while label 33's ratio would stay between 0.75 and 1.25.</p>
    <h4>Detection in the full-set control and in the 100-image pool</h4>
    <p>${c("C5")} ${c("C6")} The spread of the uninfected norms shrank along with their median, so the anomaly index rose even though separation fell.</p>
    <h4>Mechanism check on label 33: full set against the pool</h4>
    <p>${c("C7")} The pool loosened label 33's reversed trigger even though its norm barely moved.</p>
    <h4>Trigger success in each arm, scored on different image sets</h4>
    <p>${c("C8")} The two arms are scored on different image sets, so the gap between them is not a like-for-like comparison.</p>
    <h4>Checks on the extension result: validator and clean rerun</h4>
    <p>${c("C12")} ${c("C13")} That shows the pipeline is deterministic on this laptop. It says nothing about spread across seeds.</p>
  </div></details>
  <details id="ext-limits"><summary>Limits of the extension result</summary><div class="details-body">
    <ul>
      <li>${c("C9")} A capped norm may still have been falling.</li>
      <li>${c("C10")} Spread across seeds was not measured for any uninfected label.</li>
      <li>${c("C16")}</li>
      <li>${c("C11")}</li>
      <li>The license of the underlying GTSRB images was not verified.</li>
    </ul>
  </div></details>
</section>

<section class="bench" id="bench" aria-labelledby="bench-title">
  <h2 id="bench-title">Mask bench: compare one label's two saved masks</h2>
  <p>Pick a label to see its reversed mask from all 12,630 test images beside the one from the 100-image pool, both from the frozen run. Export saves the comparison with the data hash and claim ids, and the bundled checker verifies it.</p>
  <div class="picker" role="group" aria-label="Cohort label">${pickers}</div>
  <div class="tour">
    <button type="button" id="play" class="quiet">Play the tour</button>
    <p id="playstate" aria-live="polite">Tour not started</p>
    <p id="tour-off" hidden>Reduced motion is on, so the tour is off. Pick a label instead.</p>
  </div>
  <article class="case" aria-labelledby="case-title">
    <h3 id="case-title"></h3>
    <div id="case-plates"></div>
    <dl class="pairs" id="case-evidence"></dl>
    <div class="export-row">
      <button type="button" id="export">Export this comparison</button>
      <p id="export-status" role="status"></p>
    </div>
    <p class="hint">To check an export, run <code>python3 website/tools/check_export.py &lt;file&gt;</code> from the package folder.</p>
  </article>
</section>

<section class="details" aria-labelledby="details-title">
  <h2 id="details-title">Details, evidence and sources</h2>
  <details id="app-details"><summary>How the application works</summary><div class="details-body">
    <p>build/project_data.py writes data.json only from validated results and stops if a validation did not pass or one of its input files changed. Each mask is drawn from its 8-bit levels, the floor of the stored mask times 255, the same rule the run used for the PNG L1 norm. build/check_projection.py compares every projected field back to claims.json and the run outputs.</p>
    <p>An export holds the label, both arms' norms, step counts, cap and flag states, mask levels and mask hashes, plus the package version, the data sha256 and the claim ids. website/tools/check_export.py accepts it only if every field matches the bundled data.</p>
  </div></details>
  <details id="rep-details"><summary>Reproduction: code, model and port</summary><div class="details-body">
    <p>The port reimplements the released visualizer, the example parameters and the MAD script in PyTorch on CPU, from github.com/bolunwang/backdoor at commit e8577747 (MIT). It reads the released infected model and test data from a local clone. The tolerance for each reproduced value was written before the run, and all 5 items passed. The paper also proposes ways to remove a backdoor; this study did not test them.</p>
  </div></details>
  <details id="limits"><summary>Methods and limits</summary><div class="details-body">
    <ul>
      <li>The question, hypothesis, cohort, seeds, pool, step cap and outcome rule are in PROTOCOL.md, sealed before the run. AMENDMENT-1.md, sealed before the second attempt, changed only the runner: a new run folder with the arm folders created before any worker starts, a check of both seals, a refusal to overwrite and a fuller run record.</li>
      <li>The evidence labels are "actual local execution" for the run, "separately implemented local validation" for the validator and "clean rerun" for the rerun.</li>
      <li>The anomaly indices here are 6-label values and cannot be compared with the README's 43-label index.</li>
      <li>The pipeline is a PyTorch CPU port of the released Keras code, not the original TensorFlow stack; it matched the reproduced values above.</li>
      <li>${c("C17")}</li>
    </ul>
  </div></details>
  <details id="evidence"><summary>Evidence: every claim on this page</summary><div class="details-body">${claimList(d.claims)}</div></details>
  <details id="sources"><summary>Sources and licenses</summary><div class="details-body">
    <ul>
      <li>Paper: Bolun Wang, Yuanshun Yao, Shawn Shan, Huiying Li, Bimal Viswanath, Haitao Zheng and Ben Y. Zhao, "Neural Cleanse: Identifying and Mitigating Backdoor Attacks in Neural Networks", IEEE S&amp;P 2019. <a href="https://people.cs.uchicago.edu/~ravenben/publications/pdf/backdoor-sp19.pdf">PDF from the author's page</a>.</li>
      <li>Code, released model and test data: <a href="https://github.com/bolunwang/backdoor">github.com/bolunwang/backdoor</a>, commit e8577747, MIT license. The license of the underlying GTSRB images was not verified.</li>
      <li>The design review followed unslop by Damir Sokolovsky (CC BY 4.0).</li>
    </ul>
  </div></details>
</section>`;
}

function select(d: StudyData, label: number, persist: boolean): void {
  const c: Case = d.cases.find((x) => x.label === label) ?? d.cases[0];
  document.querySelector("#case-title")!.textContent = caseTitle(c);
  const platesBox = document.querySelector<HTMLElement>("#case-plates")!;
  platesBox.innerHTML = plates(d, c, "bench");
  paintAll(platesBox);
  document.querySelector("#case-evidence")!.innerHTML = caseEvidence(c);
  document.querySelectorAll<HTMLButtonElement>(".pick").forEach((b) => b.setAttribute("aria-pressed", String(Number(b.dataset.label) === c.label)));
  document.querySelector("#export-status")!.textContent = "";
  if (persist) writePrefs(PREFS_KEY, { label: c.label });
}

function current(d: StudyData): Case {
  const pressed = document.querySelector<HTMLButtonElement>(".pick[aria-pressed='true']");
  return d.cases.find((x) => x.label === Number(pressed?.dataset.label)) ?? d.cases[0];
}

function wire(d: StudyData): void {
  const saved = readPrefs<{ label: number }>(PREFS_KEY, { label: 33 });
  select(d, d.cases.some((x) => x.label === saved.label) ? saved.label : 33, false);
  document.querySelectorAll<HTMLButtonElement>(".pick").forEach((b) => b.addEventListener("click", () => {
    tour?.pause();
    select(d, Number(b.dataset.label), true);
  }));

  const playBtn = document.querySelector<HTMLButtonElement>("#play")!;
  const playState = document.querySelector<HTMLElement>("#playstate")!;
  let state: "idle" | "playing" | "paused" | "done" = "idle";
  const showing = () => `label ${current(d).label}`;
  tour = new Playback(d.cases.length, 1800, (i) => select(d, d.cases[i].label, false), (s) => {
    state = s;
    playBtn.textContent = s === "playing" ? "Pause" : s === "done" ? "Play again" : "Play the tour";
    playState.textContent = s === "playing" ? `Tour playing, showing ${showing()}` : s === "done" ? `Tour done after all ${d.cases.length} labels` : `Tour paused at ${showing()}`;
  });
  const applyMotion = () => {
    playBtn.hidden = reducedMotion.matches;
    document.querySelector<HTMLElement>("#tour-off")!.hidden = !reducedMotion.matches;
    if (reducedMotion.matches) tour?.pause();
  };
  applyMotion();
  reducedMotion.addEventListener("change", applyMotion);
  playBtn.addEventListener("click", () => {
    if (state === "playing") tour!.pause();
    else if (state === "done" || state === "idle") { tour!.reset(); tour!.play(); }
    else tour!.play();
  });

  document.querySelector("#export")!.addEventListener("click", () => {
    const c = current(d);
    const file = `neural-cleanse-label-${c.label}-comparison.json`;
    downloadJson(file, {
      kind: "mask-comparison",
      evidence_label: "actual local execution",
      run: "results/extension-amend-1",
      label: c.label,
      infected: c.infected,
      ratio_text: c.ratio_text,
      arms: c.arms,
    }, d, c.claim_ids);
    document.querySelector("#export-status")!.textContent = `Saved ${file}`;
  });
  paintAll(app);
  repaintOnSchemeChange(app);
}

async function start(): Promise<void> {
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = await loadData();
    app.innerHTML = page(data);
    wire(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Loaded";
    status.classList.add("sr-only");
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
