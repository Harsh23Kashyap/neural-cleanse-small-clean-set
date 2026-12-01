(function(){const t=document.createElement("link").relList;if(t&&t.supports&&t.supports("modulepreload"))return;for(const s of document.querySelectorAll('link[rel="modulepreload"]'))o(s);new MutationObserver(s=>{for(const i of s)if(i.type==="childList")for(const r of i.addedNodes)r.tagName==="LINK"&&r.rel==="modulepreload"&&o(r)}).observe(document,{childList:!0,subtree:!0});function a(s){const i={};return s.integrity&&(i.integrity=s.integrity),s.referrerPolicy&&(i.referrerPolicy=s.referrerPolicy),s.crossOrigin==="use-credentials"?i.credentials="include":s.crossOrigin==="anonymous"?i.credentials="omit":i.credentials="same-origin",i}function o(s){if(s.ep)return;s.ep=!0;const i=a(s);fetch(s.href,i)}})();async function T(){const e=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!e.ok)throw new Error(`HTTP ${e.status}`);const t=await e.json();if(t.schema!==1||!Array.isArray(t.claims)||!Array.isArray(t.cases)||t.cases.length===0)throw new Error("unexpected data shape");if(!t.cases.every(a=>a.arms?.full?.mask_hex&&a.arms?.pool100?.mask_hex))throw new Error("a case lacks a mask");return t}function C(e,t){try{const a=localStorage.getItem(e);if(!a)return t;const o=JSON.parse(a);return typeof o=="object"&&o!==null?{...t,...o}:t}catch{return t}}function E(e,t){try{localStorage.setItem(e,JSON.stringify(t))}catch{}}function L(e,t,a,o){const s={schema:1,package_version:a.package_version,data_sha256:a.data_sha256,claim_ids:o,exported_at:new Date().toISOString(),...t},i=new Blob([JSON.stringify(s,null,1)],{type:"application/json"}),r=document.createElement("a");r.href=URL.createObjectURL(i),r.download=e,r.click(),URL.revokeObjectURL(r.href)}const h=window.matchMedia("(prefers-reduced-motion: reduce)");class M{constructor(t,a,o,s){this.steps=t,this.intervalMs=a,this.onStep=o,this.onState=s,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;play(){if(h.matches){this.jump(this.steps-1);return}this.timer===void 0&&(this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1)},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(t){this.step=Math.max(0,Math.min(t,this.steps-1)),this.onStep(this.step)}stop(t){window.clearInterval(this.timer),this.timer=void 0,this.onState(t)}}const _=window.matchMedia("(prefers-color-scheme: dark)");function P(){const e=getComputedStyle(document.documentElement).getPropertyValue("--mask-ink").trim().split(/\s+/).map(Number);return e.length===3&&e.every(t=>Number.isFinite(t))?[e[0],e[1],e[2]]:[28,27,25]}function A(e,t){const a=Math.round(Math.sqrt(t.length/2));e.width=a,e.height=a;const o=e.getContext("2d");if(!o)return;const s=o.createImageData(a,a),[i,r,l]=P();for(let n=0;n<a*a;n++)s.data[n*4]=i,s.data[n*4+1]=r,s.data[n*4+2]=l,s.data[n*4+3]=parseInt(t.slice(n*2,n*2+2),16);o.putImageData(s,0,0)}function f(e){e.querySelectorAll("canvas[data-mask]").forEach(t=>A(t,t.dataset.mask??""))}function q(e){_.addEventListener("change",()=>f(e))}const u=e=>e.replace(/[&<>"']/g,t=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"})[t]),g={full:"All 12,630 test images",pool100:"100-image pool"};function N(e,t){const a=e.claims.find(o=>o.id===t);if(!a)throw new Error(`claim ${t} missing`);return u(a.text)}function y(e,t,a,o){const[s,i]=e.trigger_box,r=Math.round(Math.sqrt(t.arms[a].mask_hex.length/2)),l=(100*s/r).toFixed(4),n=(100*(i-s)/r).toFixed(4),b=t.norm_text?`, PNG L1 norm ${t.norm_text[a]}`:"";return`<figure class="plate">
    <div class="plate-grid">
      <canvas id="${o}-${a}" data-mask="${t.arms[a].mask_hex}" role="img" aria-label="Reversed mask for label ${t.label}, ${g[a].toLowerCase()}${b}"></canvas>
      <span class="trigger-box" style="left:${l}%;top:${l}%;width:${n}%;height:${n}%" aria-hidden="true"></span>
    </div>
    <figcaption>${g[a]}${b}</figcaption>
  </figure>`}function k(e,t,a){return`<div class="plates">${y(e,t,"full",a)}${y(e,t,"pool100",a)}</div>`}function v(e,t,a){return e[a]&&t[a]?"both arms":e[a]?"the full-set arm only":t[a]?"the pool arm only":"neither arm"}function I(e){return`Label ${e.label}${e.infected?", the infected label":""}: full test set against the 100-image pool`}function R(e){const{full:t,pool100:a}=e.arms,o=[["Pool norm over full-set norm",`<span id="case-ratio">${e.ratio_text}</span>`],["Flagged as infected in",v(t,a,"flagged")],["Ran to the 100-step cap in",v(t,a,"capped")]];return e.norm_text&&o.splice(1,0,["PNG L1 norm",`${e.norm_text.full} full set, ${e.norm_text.pool100} pool`]),e.box_share_text&&o.push(["Mask mass inside the real trigger box",`${e.box_share_text.full}% full set, ${e.box_share_text.pool100}% pool`]),o.push(["Claims behind these values",e.claim_ids.join(", ")]),o.map(([s,i])=>`<div class="pair"><dt>${s}</dt><dd>${i}</dd></div>`).join("")}function j(e){const a=i=>100*i/80,o=e.cases.map(i=>{const r=i.arms.full.l1_png,l=i.arms.pool100.l1_png,n=Math.min(r,l);return`<li class="chart-row${i.infected?" is-infected":""}">
      <div class="chart-head"><span class="chart-label">Label ${i.label}</span><span class="chart-value">${i.ratio_text}</span></div>
      <div class="chart-track" aria-hidden="true">
        <span class="chart-seg" style="left:${a(n).toFixed(3)}%;width:${(a(Math.max(r,l))-a(n)).toFixed(3)}%"></span>
        <span class="chart-dot is-full" style="left:${a(r).toFixed(3)}%"></span>
        <span class="chart-dot is-pool" style="left:${a(l).toFixed(3)}%"></span>
      </div>
    </li>`}).join(""),s=[0,20,40,60,80].map(i=>`<span class="tick" style="left:${a(i)}%">${i}</span>`).join("");return`<figure class="chart" aria-labelledby="chart-title">
    <figcaption id="chart-title"><span class="chart-name">PNG L1 norm of each reversed mask</span>
      <span class="chart-key"><span class="key-dot is-full" aria-hidden="true"></span> all 12,630 test images <span class="key-dot is-pool" aria-hidden="true"></span> 100-image pool</span>
    </figcaption>
    <ol class="chart-rows">${o}</ol>
    <div class="chart-axis" aria-hidden="true">${s}</div>
    <p class="chart-note">Smaller is a smaller trigger. The number on each row is the pool norm over the full-set norm (claims C2 and C3). Every mask got smaller with the pool, and label 33, in red, stays far below the other labels in both arms.</p>
  </figure>`}function O(e){return`<ol class="claims">${e.map(t=>`<li><span class="claim-id">${u(t.id)}</span> <span class="claim-label">${u(t.label)}</span><p>${u(t.text)}</p></li>`).join("")}</ol>`}const $="nc-pool-bench",d=document.querySelector("#status"),w=document.querySelector("#error"),p=document.querySelector("#app");let c;function B(e){const t=s=>N(e,s),a=e.cases.find(s=>s.infected),o=e.cases.map(s=>`<button type="button" class="pick" data-label="${s.label}" aria-pressed="false">Label ${s.label}${s.infected?", infected":""}</button>`).join("");return`
<section class="first" aria-labelledby="question">
  <div class="first-text">
    <h1 id="question">Does Neural Cleanse still find the backdoor when the defender holds only 100 clean images?</h1>
    <h2>What the paper showed</h2>
    <p>On its traffic-sign model, Neural Cleanse flags the backdoored label because its reversed trigger is an outlier, far smaller than the median label's, and that trigger lands where the real one sits (Fig. 6). The paper assumes "a set of correctly labeled samples" and gives no size; the released example uses all 12,630 test images.</p>
    <h2>Our result with a 100-image pool</h2>
    <p class="finding">${t("C1")}</p>
    <p>Label 33, the infected label, was still the only flagged label, at an anomaly index of 3.97. Under the rule sealed before the run, the verdict is supported.</p>
    <h2>Control: the full 12,630-image test set</h2>
    <p>With the same 6 labels, seeds and 100-step cap, label 33 was the only flagged label, at an anomaly index of 2.28.</p>
    <p class="first-action"><a class="action" href="#bench">Inspect the 12 saved masks</a></p>
  </div>
  <figure class="first-plate">
    ${k(e,a,"hero")}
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
    ${j(e)}
    <div>
      <p>${t("C4")}</p>
      <p>${t("C3")}</p>
      <p class="limit-note">Two limits sit on this result: 7 of 12 optimizations ran to the 100-step cap, and on the full set two seeds of label 33 gave norms 20% apart, the size of the effect tested.</p>
    </div>
  </div>
  <details id="ext-details"><summary>Extension details: prediction, detection, mechanism and trigger success</summary><div class="details-body">
    <h4>What we predicted</h4>
    <p>With fewer images to flip, the search can stop at a smaller mask fitted to those images. We predicted that the uninfected labels' norms would fall, with a median pool over full ratio of at most 0.80, while label 33's ratio would stay between 0.75 and 1.25.</p>
    <h4>Detection in the full-set control and in the 100-image pool</h4>
    <p>${t("C5")} ${t("C6")} The spread of the uninfected norms shrank along with their median, so the anomaly index rose even though separation fell.</p>
    <h4>Mechanism check on label 33: full set against the pool</h4>
    <p>${t("C7")} The pool loosened label 33's reversed trigger even though its norm barely moved.</p>
    <h4>Trigger success in each arm, scored on different image sets</h4>
    <p>${t("C8")} The two arms are scored on different image sets, so the gap between them is not a like-for-like comparison.</p>
    <h4>Checks on the extension result: validator and clean rerun</h4>
    <p>${t("C12")} ${t("C13")} That shows the pipeline is deterministic on this laptop. It says nothing about spread across seeds.</p>
  </div></details>
  <details id="ext-limits"><summary>Limits of the extension result</summary><div class="details-body">
    <ul>
      <li>${t("C9")} A capped norm may still have been falling.</li>
      <li>${t("C10")} Spread across seeds was not measured for any uninfected label.</li>
      <li>${t("C16")}</li>
      <li>${t("C11")}</li>
      <li>The license of the underlying GTSRB images was not verified.</li>
    </ul>
  </div></details>
</section>

<section class="bench" id="bench" aria-labelledby="bench-title">
  <h2 id="bench-title">Mask bench: compare one label's two saved masks</h2>
  <p>Pick a label to see its reversed mask from all 12,630 test images beside the one from the 100-image pool, both from the frozen run. Export saves the comparison with the data hash and claim ids, and the bundled checker verifies it.</p>
  <div class="picker" role="group" aria-label="Cohort label">${o}</div>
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
      <li>${t("C17")}</li>
    </ul>
  </div></details>
  <details id="evidence"><summary>Evidence: every claim on this page</summary><div class="details-body">${O(e.claims)}</div></details>
  <details id="sources"><summary>Sources and licenses</summary><div class="details-body">
    <ul>
      <li>Paper: Bolun Wang, Yuanshun Yao, Shawn Shan, Huiying Li, Bimal Viswanath, Haitao Zheng and Ben Y. Zhao, "Neural Cleanse: Identifying and Mitigating Backdoor Attacks in Neural Networks", IEEE S&amp;P 2019. <a href="https://people.cs.uchicago.edu/~ravenben/publications/pdf/backdoor-sp19.pdf">PDF from the author's page</a>.</li>
      <li>Code, released model and test data: <a href="https://github.com/bolunwang/backdoor">github.com/bolunwang/backdoor</a>, commit e8577747, MIT license. The license of the underlying GTSRB images was not verified.</li>
      <li>The design review followed unslop by Damir Sokolovsky (CC BY 4.0).</li>
    </ul>
  </div></details>
</section>`}function m(e,t,a){const o=e.cases.find(i=>i.label===t)??e.cases[0];document.querySelector("#case-title").textContent=I(o);const s=document.querySelector("#case-plates");s.innerHTML=k(e,o,"bench"),f(s),document.querySelector("#case-evidence").innerHTML=R(o),document.querySelectorAll(".pick").forEach(i=>i.setAttribute("aria-pressed",String(Number(i.dataset.label)===o.label))),document.querySelector("#export-status").textContent="",a&&E($,{label:o.label})}function x(e){const t=document.querySelector(".pick[aria-pressed='true']");return e.cases.find(a=>a.label===Number(t?.dataset.label))??e.cases[0]}function D(e){const t=C($,{label:33});m(e,e.cases.some(l=>l.label===t.label)?t.label:33,!1),document.querySelectorAll(".pick").forEach(l=>l.addEventListener("click",()=>{c?.pause(),m(e,Number(l.dataset.label),!0)}));const a=document.querySelector("#play"),o=document.querySelector("#playstate");let s="idle";const i=()=>`label ${x(e).label}`;c=new M(e.cases.length,1800,l=>m(e,e.cases[l].label,!1),l=>{s=l,a.textContent=l==="playing"?"Pause":l==="done"?"Play again":"Play the tour",o.textContent=l==="playing"?`Tour playing, showing ${i()}`:l==="done"?`Tour done after all ${e.cases.length} labels`:`Tour paused at ${i()}`});const r=()=>{a.hidden=h.matches,document.querySelector("#tour-off").hidden=!h.matches,h.matches&&c?.pause()};r(),h.addEventListener("change",r),a.addEventListener("click",()=>{s==="playing"?c.pause():((s==="done"||s==="idle")&&c.reset(),c.play())}),document.querySelector("#export").addEventListener("click",()=>{const l=x(e),n=`neural-cleanse-label-${l.label}-comparison.json`;L(n,{kind:"mask-comparison",evidence_label:"actual local execution",run:"results/extension-amend-1",label:l.label,infected:l.infected,ratio_text:l.ratio_text,arms:l.arms},e,l.claim_ids),document.querySelector("#export-status").textContent=`Saved ${n}`}),f(p),q(p)}async function S(){d.hidden=!1,d.setAttribute("aria-busy","true"),d.textContent="Loading saved results",w.hidden=!0;try{const e=await T();p.innerHTML=B(e),D(e),p.hidden=!1,p.setAttribute("data-ready",""),d.setAttribute("aria-busy","false"),d.textContent="Loaded",d.classList.add("sr-only")}catch{d.setAttribute("aria-busy","false"),d.textContent="",w.hidden=!1}}document.querySelector("#retry").addEventListener("click",()=>{S()});S();
