(function(){const t=document.createElement("link").relList;if(t&&t.supports&&t.supports("modulepreload"))return;for(const n of document.querySelectorAll('link[rel="modulepreload"]'))a(n);new MutationObserver(n=>{for(const l of n)if(l.type==="childList")for(const m of l.addedNodes)m.tagName==="LINK"&&m.rel==="modulepreload"&&a(m)}).observe(document,{childList:!0,subtree:!0});function c(n){const l={};return n.integrity&&(l.integrity=n.integrity),n.referrerPolicy&&(l.referrerPolicy=n.referrerPolicy),n.crossOrigin==="use-credentials"?l.credentials="include":n.crossOrigin==="anonymous"?l.credentials="omit":l.credentials="same-origin",l}function a(n){if(n.ep)return;n.ep=!0;const l=c(n);fetch(n.href,l)}})();async function Y(){const e=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!e.ok)throw new Error(`HTTP ${e.status}`);const t=await e.json();if(t.schema!==1||!Array.isArray(t.claims)||!Array.isArray(t.cases)||!t.cases.length||!t.primary)throw new Error("unexpected data shape");return t}const Q={resource:"R",topology:"T",attribute:"A"},C=e=>e.toFixed(3),X=e=>Math.abs(e)<5e-4?"0.000":(e>0?"+":"")+e.toFixed(3);function U(e,t){const d=Math.max(e.pool_size,1),L=Math.max(t.a.trace.length,t.b?.trace.length??0,1),$=o=>48+o/L*440,f=o=>20+(d>1?(1-(o-1)/(d-1))*176:176),q=(o,u,T=0)=>{let S=`M${$(0)},${f(d)+T}`,I=d;return o.trace.slice(0,u).forEach((B,K)=>{S+=` H${$(K+1)} V${f(B.alive)+T}`,I=B.alive}),{d:S,end:{x:$(Math.min(u,o.trace.length)),y:f(I)+T}}},g=t.step??t.a.trace.length,_=q(t.a,t.a.trace.length),y=q(t.a,g),k=g>=t.a.trace.length,i=[];if(i.push(`<line class="grid" x1="48" x2="496" y1="${f(d)}" y2="${f(d)}"/>`),d>1&&i.push(`<line class="grid" x1="48" x2="496" y1="${f(1)}" y2="${f(1)}"/>`),i.push(`<text class="tick" x="40" y="${f(d)+4}" text-anchor="end">${d}</text>`),d>1&&i.push(`<text class="tick" x="40" y="${f(1)+4}" text-anchor="end">1</text>`),t.a.trace.forEach((o,u)=>{i.push(`<text class="tick${u<g?" on":""}" x="${($(u)+$(u+1))/2}" y="226" text-anchor="middle">${Q[o.axis]}</text>`)}),t.b){const o=q(t.b,t.b.trace.length,4);i.push(`<path class="stair-b" d="${o.d}"/>`),i.push(`<rect class="foot-b" x="${o.end.x-4}" y="${o.end.y-4}" width="8" height="8"/>`);const u=Math.abs(o.end.y-_.end.y)<16?o.end.y+16:o.end.y+4;i.push(`<text class="value-b" x="${o.end.x+12}" y="${u}">${C(t.b.struct)}</text>`)}i.push(`<path class="stair-rest" d="${_.d}"/>`),i.push(`<path class="stair" d="${y.d}"/>`),k?(i.push(`<circle class="foot-ring" cx="${y.end.x}" cy="${y.end.y}" r="9"/><circle class="foot" cx="${y.end.x}" cy="${y.end.y}" r="4"/>`),i.push(`<text class="value" x="${y.end.x+16}" y="${y.end.y-2}">${C(t.a.struct)}</text>`)):i.push(`<circle class="foot" cx="${y.end.x}" cy="${y.end.y}" r="5"/>`);const b=t.a.trace.slice(0,g),s=b.at(-1)?.alive??d,r=b.map(({axis:o,alive:u})=>`<li>${o[0].toUpperCase()+o.slice(1)}: <strong>${u}</strong> left</li>`).join(""),h=t.b?`<p>Global entropy structure: <strong>${C(t.b.struct)}</strong></p>`:"";return`<svg class="staircase" viewBox="0 0 600 240" role="img" aria-label="${t.label}">${i.join("")}</svg>
    <div class="phone-survivors">
      <p>Started with <strong class="survivor-pool">${d}</strong> candidates. <strong class="survivor-current">${s}</strong> remain.</p>
      ${b.length?`<ol aria-label="Candidates remaining after each question">${r}</ol>`:""}
      ${k?`<p>Entropy rule structure: <strong>${C(t.a.struct)}</strong></p>`:""}
      ${h}
    </div>`}function G(e,t,c,a){const d=e.map(i=>({task:i.task,d:i.entropy_rr.struct-i.random.struct})).sort((i,b)=>i.d-b.d||i.task-b.task),L=Math.max(...d.map(i=>Math.abs(i.d)),.001),$=904,f=12+196/2,q=196/2,g=i=>f-i/L*q,_=$/d.length,y=[];d.forEach((i,b)=>{const s=24+b*_+_/2,r=i.task===t;y.push(`<line class="${r?"comb-on":"comb-tick"}" data-task="${i.task}" x1="${s}" x2="${s}" y1="${f}" y2="${Math.abs(i.d)<5e-4?f-1.5:g(i.d)}"/>`)}),y.push(`<line class="zero" x1="24" x2="936" y1="${f}" y2="${f}"/>`);const k=968;return y.push(`<line class="ci" x1="${k}" x2="${k}" y1="${g(a[1])}" y2="${g(a[0])}"/>`),y.push(`<line class="ci" x1="${k-8}" x2="${k+8}" y1="${g(a[1])}" y2="${g(a[1])}"/><line class="ci" x1="${k-8}" x2="${k+8}" y1="${g(a[0])}" y2="${g(a[0])}"/>`),y.push(`<circle class="mean-dot" cx="${k}" cy="${g(c)}" r="5"/>`),`<svg class="comb" viewBox="0 0 1000 220" role="img" aria-label="Sorted paired differences for the 100 tasks; the selected task is task ${t}">${y.join("")}</svg>`}function V(e,t,c,a){const n={schema:1,package_version:c.package_version,data_sha256:c.data_sha256,claim_ids:a,exported_at:new Date().toISOString(),...t},l=new Blob([JSON.stringify(n,null,1)],{type:"application/json"}),m=document.createElement("a");m.href=URL.createObjectURL(l),m.download=e,document.body.append(m),m.click(),m.remove(),window.setTimeout(()=>URL.revokeObjectURL(m.href),1e3)}const A=window.matchMedia("(prefers-reduced-motion: reduce)");class Z{constructor(t,c,a,n){this.steps=t,this.intervalMs=c,this.onStep=a,this.onState=n,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;get current(){return this.step}setSteps(t){this.stop("paused"),this.steps=Math.max(1,t),this.jump(0)}play(){if(A.matches){this.jump(this.steps-1),this.onState("done");return}this.timer===void 0&&(this.step>=this.steps-1&&this.jump(0),this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1),this.step>=this.steps-1&&this.stop("done")},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(t){this.step=Math.max(0,Math.min(t,this.steps-1)),this.onStep(this.step)}stop(t){window.clearInterval(this.timer),this.timer=void 0,this.onState(t)}}function ee(e,t){try{const c=localStorage.getItem(e);if(!c)return t;const a=JSON.parse(c);return typeof a=="object"&&a!==null?{...t,...a}:t}catch{return t}}function D(e,t){try{localStorage.setItem(e,JSON.stringify(t))}catch{}}const E=document.querySelector("#status"),W=document.querySelector("#error"),w=document.querySelector("#app"),O="study-009-prefs",P={entropy_rr:"Entropy rule",random:"Random selection",entropy_global:"Global entropy",anchor:"No questions (anchor)",pool_mean:"Average pool member",pool_best:"Best pool member"},te={entropy_rr:"v2 rule: entropy floor, ranked within an axis, axes taken in turn",random:"the control: uniform over all disagreements, mean of 20 seeded runs",entropy_global:"entropy ranked over all axes at once, no turn-taking",anchor:"the temperature-0 candidate, returned with no questions",pool_mean:"expected score of a pool member picked blindly",pool_best:"the ceiling: the pool member closest to the reference"},R=e=>e.replace(/[&<>"']/g,t=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"})[t]),M=e=>`<code>${R(e)}</code>`;let H=new Map;function p(e,t="claim"){const c=H.get(e);if(!c)throw new Error(`claim ${e} missing`);return`<p class="${t}" id="claim-${e}">${R(c.text)} <span class="claim-tag">${e}, ${R(c.label)}</span></p>`}function N(e,t){const c=H.get(e),a=c.text.match(t);if(!a||!c.display_values.includes(a[1]))throw new Error(`figure for ${e} not found`);return a[1]}function se(e){return e.axis==="resource"?`Does the spec include ${M(e.key[0])}?`:e.axis==="topology"?`Does ${M(e.key[0])} depend on ${M(e.key[1])}?`:`Does ${M(e.key[0])} set ${M(e.key[1])} to the value most candidates give?`}function z(e,t){return`pool member ${t}${t===0&&e.anchor_in_pool?" (the anchor)":""}`}function F(e,t,c,a=""){const n=e[t].trace;return n.length?`<ol class="questions"${a?` id="${a}"`:""}>${n.map((l,m)=>`<li${m<c?' class="asked"':""}${m===c-1?' aria-current="step"':""}>
    <span class="q-axis">${l.axis}</span><span class="q-text">${se(l)}</span>
    <span class="q-answer">Answer ${l.yes?"yes":"no"}, ${l.alive} left</span></li>`).join("")}</ol>`:'<p class="muted">No question was asked: the pool had fewer than two candidates or no disagreement.</p>'}function ae(e){const t=N("C6",/entropy rule ([0-9.]+)/),c=N("C6",/random selection ([0-9.]+)/),a=N("C6",/\(anchor\) ([0-9.]+)/);return`<section class="first" aria-labelledby="first-h">
    <div class="first-text">
      <h2 id="first-h">Result on 100 tasks: one free 1.5B model, a perfect oracle, 5 questions</h2>
      ${p("C25","claim lead")}
      <dl class="figures">
        <div><dt>Entropy rule</dt><dd>${t}</dd></div>
        <div><dt>Random selection, the control</dt><dd>${c}</dd></div>
        <div><dt>No questions (anchor)</dt><dd>${a}</dd></div>
      </dl>
      <p class="figures-note">Mean Structure over the 100 tasks (C6). Higher is closer to the reference.</p>
      <p class="actions"><a class="button primary" href="#bench" id="open-saved">Open task ${e.task} in the case bench</a></p>
    </div>
    <figure class="saved">
      <figcaption><span class="saved-title">Saved task ${e.task}, the first of the 100 cohort tasks</span>
        <span class="request">${R(e.prompt)}</span></figcaption>
      ${U(e,{a:e.entropy_rr,label:`Survivor staircase for task ${e.task} under the entropy rule`})}
      <p class="saved-note">Each step is one question. On this task the entropy rule's spec scored ${C(e.entropy_rr.struct)} and random selection averaged ${C(e.random.struct)}.</p>
    </figure>
  </section>`}function re(){return`<div class="halves">
    <section class="half" aria-labelledby="paper-h">
      <h2 id="paper-h">The paper: ask before writing the Terraform</h2>
      <p>A request such as "I need a way to track which lookups are being made against our domain" (benchmark task 0) fits many Terraform configurations. The paper builds Ambig-IaC, a benchmark of such goal-level requests with reference programs, and an agent that, before it writes the spec, asks yes or no questions about the points where its candidate specs disagree.</p>
      <h3>What the paper never tested</h3>
      ${p("C21")}
      <h3>Reproduced here: the benchmark references and the released scorer, before the seal</h3>
      ${p("C20")}
      <details><summary>Its method in plain terms, its scores and what was rebuilt</summary>
        <ol class="method">
          <li>Generate: sample a pool of candidate specs for the request and drop duplicates. A spec lists resource types, which resource depends on which, and attribute values.</li>
          <li>Find disagreements: on each of the three axes, list the features that some candidates have and others lack.</li>
          <li>Rank and ask: drop splits with low entropy, rank the rest by the entropy of the split, take the axes in turn, and have a language model phrase one yes or no question.</li>
          <li>Prune and return: keep the candidates that agree with the answer, regenerate when fewer than two remain, and return the best surviving candidate.</li>
        </ol>
        <p>The paper scores the returned spec with Structure (a normalized graph edit distance to the reference) and Res+Attr F1, using hosted models and a GPT-4o-mini user proxy. Those scores were not rerun here: they need paid hosted models.</p>
        <h3>Rebuilt for this study from the paper's appendices</h3>
        ${p("C22")}
      </details>
    </section>
    <section class="half" aria-labelledby="ours-h">
      <h2 id="ours-h">Our extension: same pool, same answers, a different question order</h2>
      <h3>Primary result: entropy rule minus random selection, Structure, 100 tasks</h3>
      ${p("C3")}
      ${p("C4")}
      <h3>Every policy on the same 100 pools</h3>
      ${p("C6")}
      <details><summary>The test, the decision rule, setup and power</summary>
        <h3>The test, fixed before any cohort task was generated</h3>
        ${p("C1")}
        <h3>Decision rule for the primary result, 100 tasks</h3>
        ${p("C5")}
        <h3>Pools and oracle for the 100 cohort tasks</h3>
        ${p("C2")}
        <h3>Questions asked per task, budget of 5</h3>
        ${p("C7")}
        <h3>Power: what 100 tasks at K = 5 could detect</h3>
        ${p("C11")}
        ${p("C12")}
      </details>
    </section>
  </div>`}function oe(e,t){return`<section class="comb-section" aria-labelledby="comb-h">
    <h2 id="comb-h">The 100 paired differences, entropy rule minus random selection, Structure</h2>
    <div class="comb-frame" id="comb">${G(e.cases,t,e.primary.mean,e.primary.ci95)}</div>
    <p class="caption">One tick per task, sorted. A tick above the rule means the entropy rule's spec scored higher on that task; below it, random selection's mean did. The bracket at the right end is the 95% interval of the mean difference, with the mean as a dot. The blue tick is the task open in the case bench; click a tick to open its task.</p>
  </section>`}function ne(e){const t=e.cases.map(a=>`<option value="${a.task}">Task ${a.task}</option>`).join(""),c=["random","entropy_global","anchor","pool_mean","pool_best"].map(a=>`<option value="${a}">${P[a]}</option>`).join("");return`<section class="bench" id="bench" aria-labelledby="bench-h" tabindex="-1">
    <h2 id="bench-h">Case bench: one cohort task at a time</h2>
    <p class="bench-intro">Pick a task, read its request and questions, compare two policies on its pool, export a case card.</p>
    <div class="controls">
      <div class="field"><label for="task">Task</label>
        <div class="task-row"><button type="button" id="prev">Previous</button><select id="task">${t}</select><button type="button" id="next">Next</button></div></div>
      <div class="field"><label for="compare">Compare the entropy rule with</label><select id="compare">${c}</select></div>
    </div>
    <div class="sheet" id="sheet"></div>
  </section>`}function ie(){return`<section class="more" aria-labelledby="more-h">
    <h2 id="more-h">Details, evidence and sources</h2>
    <details><summary>Application: how the case bench works</summary>
      <p>Every per-task value on the bench comes from <code>results/extension/outcomes.jsonl</code> of the sealed run, projected into <code>data.json</code> by <code>build/project_data.py</code>. The projection refuses to build unless the separately written validator passed and its input hashes still match, and <code>build/check_projection.py</code> compares every projected field back to the source. Scores are shown to three decimals.</p>
      <p>The staircase shows how many candidates were still alive after each answer. The run stored counts, not which candidates survived, so the drawing never names individual survivors. Random selection stored only the pool member each seeded run returned, so it is shown as a count of those picks. The walk-through steps through the entropy rule's questions; it starts only when you press Play, stops at the last question, and pauses when the tab is hidden.</p>
      <p>The case card is a JSON file with the task, the two policies, their scores and questions, the package version, the sha256 of this page's data and the claim ids it relates to. <code>python3 tools/check_export.py &lt;file&gt;</code> accepts it only if every value matches <code>website/dist/data.json</code>.</p>
    </details>
    <details><summary>Extension: the secondary contrasts</summary>
      <h3>Against the no-question anchor, 100 tasks</h3>
      ${p("C9")}
      <h3>Pool ceiling: best against average member, 100 tasks</h3>
      ${p("C8")}
      <h3>Res+Attr F1 and survivor-mean selection, 100 tasks</h3>
      ${p("C10")}
      <h3>Anchor returns under first-survivor selection, 100 tasks</h3>
      ${p("C16")}
      <h3>Development slice, 10 tasks used before the seal</h3>
      ${p("C13")}
    </details>
    <details><summary>Reproduction and validation</summary>
      <h3>Generation and scoring of the 100 pools</h3>
      ${p("C19")}
      ${p("C14")}
      ${p("C15")}
      <h3>Separate validator and clean rerun of the 100 tasks</h3>
      ${p("C17")}
      ${p("C18")}
    </details>
    <details><summary>Methods</summary>
      <ol class="method">
        <li>Pools: for each cohort task the local model wrote one anchor at temperature 0 and further samples with the paper's released prompts. Candidates were parsed, empty or unparseable ones dropped, and duplicates removed by resource types and edges. Each pool was generated once and stored.</li>
        <li>Scores: every pool member was scored once against the reference: Structure with the released graph edit distance code, and Res+Attr F1 as defined in the paper's appendix.</li>
        <li>Replay: no language model is involved after generation. Each round asks one disagreement, a perfect oracle answers from the reference, and candidates on the losing side are removed. A run stops at K = 5, below two survivors, or when no disagreement is left, and returns the first survivor in pool order.</li>
        <li>Decision: the rule, the cohort and the analysis were sealed before any cohort task was generated; the primary endpoint is the paired difference in Structure between the entropy rule and random selection.</li>
      </ol>
    </details>
    <details><summary>Limits and what was not run</summary>
      <h3>Scope of every result on this page</h3>
      ${p("C23")}
      <h3>Not run</h3>
      ${p("C24")}
    </details>
    <details><summary>Evidence labels</summary>
      <dl class="pair-list labels">
        <dt>locally frozen</dt><dd>fixed in the sealed protocol before the run</dd>
        <dt>actual local execution</dt><dd>produced by the sealed run on this laptop</dd>
        <dt>clean rerun</dt><dd>reproduced exactly by a rerun in a fresh environment</dd>
        <dt>separately implemented local validation</dt><dd>recomputed by a validator that imports none of the run's code</dd>
        <dt>authored diagnostic</dt><dd>a reading of the paper, its code or the plan, written for this study</dd>
        <dt>unrun</dt><dd>planned or possible, not executed</dd>
      </dl>
    </details>
    <details><summary>Sources and licenses</summary>
      <ul class="sources">
        <li>Paper: Yang, Gruizenga, Miao, Kon, Guan, Barto and Chen, "Interactive Clarification for Cloud Infrastructure-as-Code Synthesis", arXiv 2604.02382 v2, <a href="https://arxiv.org/abs/2604.02382">arxiv.org/abs/2604.02382</a>. Read, not redistributed.</li>
        <li>Code and benchmark: <a href="https://github.com/agent4ops/ambig-iac">github.com/agent4ops/ambig-iac</a>, MIT license. Task requests on this page are quoted from its <code>prompt.txt</code> files.</li>
        <li>The benchmark's tasks derive from IaC-Eval, <a href="https://huggingface.co/datasets/autoiac-project/iac-eval">huggingface.co/datasets/autoiac-project/iac-eval</a>, CC BY 4.0.</li>
        <li>Fonts: Fira Sans and Fira Mono, SIL Open Font License 1.1, bundled through Fontsource.</li>
        <li>Design review: Unslop by Damir Sokolovsky, CC BY 4.0, used as a checklist.</li>
      </ul>
    </details>
  </section>`}function ce(e){H=new Map(e.claims.map(s=>[s.id,s]));const t=new Map(e.cases.map(s=>[s.task,s])),c=t.get(e.saved_task)??e.cases[0],a=ee(O,{task:c.task,compare:"random"}),n={task:t.has(Number(a.task))?Number(a.task):c.task,compare:a.compare in P&&a.compare!=="entropy_rr"?a.compare:"random"};w.innerHTML=ae(c)+re()+oe(e,n.task)+ne(e)+ie();const l=w.querySelector("#task"),m=w.querySelector("#compare"),v=w.querySelector("#sheet"),j=w.querySelector("#comb");let x=0;const d=new Z(1,900,s=>{x=s,f()},s=>$(s));function L(){return t.get(n.task)}function $(s){const r=v.querySelector("#playstate"),h=L().entropy_rr.trace.length;r&&(r.textContent=s==="playing"?`Playing: question ${x} of ${h}`:s==="done"?`Done: all ${h} questions shown`:`Paused at question ${x} of ${h}`);const o=v.querySelector("#play"),u=v.querySelector("#pause");o&&(o.disabled=s==="playing"),u&&(u.disabled=s!=="playing")}function f(){const s=L(),r=n.compare==="entropy_global"?s.entropy_global:void 0,h=v.querySelector("#stair");h&&(h.innerHTML=U(s,{a:s.entropy_rr,b:r,step:x,label:`Survivor staircase for task ${s.task}: entropy rule${r?" and global entropy":""}, ${x} of ${s.entropy_rr.trace.length} questions shown`}));const o=v.querySelector("#walk-list");o&&(o.outerHTML=F(s,"entropy_rr",x,"walk-list"))}function q(s,r){const h=s[r];let o="";return r==="random"?o=`${h.asked.toFixed(2)} questions on average; the anchor was returned in ${Math.round(h.anchor_kept*20)} of 20 runs`:typeof h.selected=="number"&&(o=`${h.asked} questions; returned ${z(s,h.selected)}`),`<div class="card${r==="entropy_rr"?" card-a":""}"><h4>${P[r]}</h4><p class="card-note">${te[r]}</p>
      <p class="card-score"><span>Structure <strong>${C(h.struct)}</strong></span> <span>Res+Attr F1 <strong>${C(h.f1)}</strong></span></p>${o?`<p class="card-how">${o}</p>`:""}</div>`}function g(s){const r=new Map;return s.random.selected.forEach(o=>r.set(o,(r.get(o)??0)+1)),`<div class="picks"><ul>${[...r.entries()].sort((o,u)=>o[0]-u[0]).map(([o,u])=>`<li><span class="pick-label">${z(s,o)}</span><span class="pick-bar" style="--w:${u/20*100}%"></span><span class="pick-count">${u} of 20 runs</span></li>`).join("")}</ul></div>`}function _(){const s=L(),r=n.compare,h=s.entropy_rr.struct-s[r].struct;v.innerHTML=`<div class="sheet-grid">
      <div class="evidence" id="evidence">
        <h3 id="evidence-h">Task ${s.task}</h3>
        <p class="request">${R(s.prompt)}</p>
        <p class="facts">10 candidates generated, ${s.nonempty} non-empty, ${s.pool_size} left after duplicates were removed. ${s.anchor_in_pool?"The anchor is pool member 0.":"The anchor was empty or did not parse, so it is not in the pool."}</p>
        <h4>Questions the entropy rule asked</h4>
        ${F(s,"entropy_rr",x,"walk-list")}
      </div>
      <div class="compare">
        <div class="stair-frame" id="stair"></div>
        <p class="caption">Candidates alive after each question. R, T and A name the axis asked.${r==="entropy_global"?" Dashed: global entropy.":""}</p>
        <div class="walk" role="group" aria-label="Walk through the questions">
          <button type="button" id="play">Play</button><button type="button" id="pause" disabled>Pause</button>
          <button type="button" id="back">Back</button><button type="button" id="fwd">Next question</button>
          <p id="playstate" aria-live="polite"></p>
        </div>
        <div class="stack-grid cards">${q(s,"entropy_rr")}${q(s,r)}</div>
        <p class="difference" id="difference">Entropy rule minus ${P[r].toLowerCase()} on task ${s.task}: <strong>${X(h)}</strong> Structure</p>
        ${r==="random"?`<details class="picks-box"><summary>Random selection's 20 seeded runs on this pool</summary>${g(s)}</details>`:""}
        ${r==="entropy_global"?`<h4>Questions global entropy asked</h4>${F(s,"entropy_global",s.entropy_global.trace.length)}`:""}
        <p class="actions"><button type="button" class="primary" id="export">Export case card</button></p>
        <p class="caption">The file is checked with <code>python3 tools/check_export.py &lt;file&gt;</code>.</p>
      </div>
    </div>`,d.setSteps(s.entropy_rr.trace.length+1),d.jump(s.entropy_rr.trace.length),$("paused"),y(),v.querySelector("#play").addEventListener("click",()=>d.play()),v.querySelector("#pause").addEventListener("click",()=>d.pause()),v.querySelector("#back").addEventListener("click",()=>{d.pause(),d.jump(x-1),$("paused")}),v.querySelector("#fwd").addEventListener("click",()=>{d.pause(),d.jump(x+1),$("paused")}),v.querySelector("#export").addEventListener("click",()=>k(s,r)),j.innerHTML=G(e.cases,s.task,e.primary.mean,e.primary.ci95)}function y(){const s=v.querySelector("#play"),r=v.querySelector("#pause");s&&(s.hidden=A.matches),r&&(r.hidden=A.matches)}function k(s,r){const h=T=>{const S=s[T];return{policy:T,struct:S.struct,f1:S.f1,...S.asked!==void 0?{asked:S.asked,selected:S.selected}:{},...S.trace?{trace:S.trace}:{}}},o=s.entropy_rr.struct,u=s[r].struct;V(`study-009-task-${s.task}-entropy_rr-vs-${r}.json`,{kind:"case card",task:s.task,prompt:s.prompt,pool_size:s.pool_size,a:h("entropy_rr"),b:h(r),difference_struct:Math.round((o-u)*1e4)/1e4},e,["C3","C6"])}function i(s,r=!1){t.has(s)&&(n.task=s,l.value=String(s),D(O,n),_(),r&&w.querySelector("#bench").focus())}const b=e.cases.map(s=>s.task);l.value=String(n.task),m.value=n.compare,l.addEventListener("change",()=>i(Number(l.value))),m.addEventListener("change",()=>{n.compare=m.value,D(O,n),_()}),w.querySelector("#prev").addEventListener("click",()=>i(b[(b.indexOf(n.task)-1+b.length)%b.length])),w.querySelector("#next").addEventListener("click",()=>i(b[(b.indexOf(n.task)+1)%b.length])),w.querySelector("#open-saved").addEventListener("click",s=>{s.preventDefault(),i(c.task,!0)}),j.addEventListener("click",s=>{const r=s.target.getAttribute?.("data-task");r&&i(Number(r),!0)}),A.addEventListener?.("change",y),_()}async function J(){E.setAttribute("aria-busy","true"),E.textContent="Loading saved results",W.hidden=!0,w.hidden=!0;try{const e=await Y();ce(e),w.hidden=!1,w.setAttribute("data-ready",""),E.setAttribute("aria-busy","false"),E.textContent="Saved results loaded"}catch{E.setAttribute("aria-busy","false"),E.textContent="",W.hidden=!1}}document.querySelector("#retry").addEventListener("click",()=>{J()});J();
