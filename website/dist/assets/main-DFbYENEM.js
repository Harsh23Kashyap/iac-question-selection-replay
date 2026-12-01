(function(){const s=document.createElement("link").relList;if(s&&s.supports&&s.supports("modulepreload"))return;for(const o of document.querySelectorAll('link[rel="modulepreload"]'))r(o);new MutationObserver(o=>{for(const d of o)if(d.type==="childList")for(const m of d.addedNodes)m.tagName==="LINK"&&m.rel==="modulepreload"&&r(m)}).observe(document,{childList:!0,subtree:!0});function i(o){const d={};return o.integrity&&(d.integrity=o.integrity),o.referrerPolicy&&(d.referrerPolicy=o.referrerPolicy),o.crossOrigin==="use-credentials"?d.credentials="include":o.crossOrigin==="anonymous"?d.credentials="omit":d.credentials="same-origin",d}function r(o){if(o.ep)return;o.ep=!0;const d=i(o);fetch(o.href,d)}})();async function G(){const t=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!t.ok)throw new Error(`HTTP ${t.status}`);const s=await t.json();if(s.schema!==1||!Array.isArray(s.claims)||!Array.isArray(s.cases)||!s.cases.length||!s.primary)throw new Error("unexpected data shape");return s}const J={resource:"R",topology:"T",attribute:"A"},T=t=>t.toFixed(3),K=t=>Math.abs(t)<5e-4?"0.000":(t>0?"+":"")+t.toFixed(3);function W(t,s){const p=Math.max(t.pool_size,1),q=Math.max(s.a.trace.length,s.b?.trace.length??0,1),$=c=>48+c/q*440,f=c=>20+(p>1?(1-(c-1)/(p-1))*176:176),_=(c,e,a=0)=>{let h=`M${$(0)},${f(p)+a}`,u=p;return c.trace.slice(0,e).forEach((g,j)=>{h+=` H${$(j+1)} V${f(g.alive)+a}`,u=g.alive}),{d:h,end:{x:$(Math.min(e,c.trace.length)),y:f(u)+a}}},v=s.step??s.a.trace.length,S=_(s.a,s.a.trace.length),y=_(s.a,v),x=v>=s.a.trace.length,n=[];if(n.push(`<line class="grid" x1="48" x2="496" y1="${f(p)}" y2="${f(p)}"/>`),p>1&&n.push(`<line class="grid" x1="48" x2="496" y1="${f(1)}" y2="${f(1)}"/>`),n.push(`<text class="tick" x="40" y="${f(p)+4}" text-anchor="end">${p}</text>`),p>1&&n.push(`<text class="tick" x="40" y="${f(1)+4}" text-anchor="end">1</text>`),s.a.trace.forEach((c,e)=>{n.push(`<text class="tick${e<v?" on":""}" x="${($(e)+$(e+1))/2}" y="226" text-anchor="middle">${J[c.axis]}</text>`)}),s.b){const c=_(s.b,s.b.trace.length,4);n.push(`<path class="stair-b" d="${c.d}"/>`),n.push(`<rect class="foot-b" x="${c.end.x-4}" y="${c.end.y-4}" width="8" height="8"/>`);const e=Math.abs(c.end.y-S.end.y)<16?c.end.y+16:c.end.y+4;n.push(`<text class="value-b" x="${c.end.x+12}" y="${e}">${T(s.b.struct)}</text>`)}return n.push(`<path class="stair-rest" d="${S.d}"/>`),n.push(`<path class="stair" d="${y.d}"/>`),x?(n.push(`<circle class="foot-ring" cx="${y.end.x}" cy="${y.end.y}" r="9"/><circle class="foot" cx="${y.end.x}" cy="${y.end.y}" r="4"/>`),n.push(`<text class="value" x="${y.end.x+16}" y="${y.end.y-2}">${T(s.a.struct)}</text>`)):n.push(`<circle class="foot" cx="${y.end.x}" cy="${y.end.y}" r="5"/>`),`<svg class="staircase" viewBox="0 0 600 240" role="img" aria-label="${s.label}">${n.join("")}</svg>`}function z(t,s,i,r){const p=t.map(n=>({task:n.task,d:n.entropy_rr.struct-n.random.struct})).sort((n,c)=>n.d-c.d||n.task-c.task),q=Math.max(...p.map(n=>Math.abs(n.d)),.001),$=904,f=12+196/2,_=196/2,v=n=>f-n/q*_,S=$/p.length,y=[];p.forEach((n,c)=>{const e=24+c*S+S/2,a=n.task===s;y.push(`<line class="${a?"comb-on":"comb-tick"}" data-task="${n.task}" x1="${e}" x2="${e}" y1="${f}" y2="${Math.abs(n.d)<5e-4?f-1.5:v(n.d)}"/>`)}),y.push(`<line class="zero" x1="24" x2="936" y1="${f}" y2="${f}"/>`);const x=968;return y.push(`<line class="ci" x1="${x}" x2="${x}" y1="${v(r[1])}" y2="${v(r[0])}"/>`),y.push(`<line class="ci" x1="${x-8}" x2="${x+8}" y1="${v(r[1])}" y2="${v(r[1])}"/><line class="ci" x1="${x-8}" x2="${x+8}" y1="${v(r[0])}" y2="${v(r[0])}"/>`),y.push(`<circle class="mean-dot" cx="${x}" cy="${v(i)}" r="5"/>`),`<svg class="comb" viewBox="0 0 1000 220" role="img" aria-label="Sorted paired differences for the 100 tasks; the selected task is task ${s}">${y.join("")}</svg>`}function Y(t,s,i,r){const o={schema:1,package_version:i.package_version,data_sha256:i.data_sha256,claim_ids:r,exported_at:new Date().toISOString(),...s},d=new Blob([JSON.stringify(o,null,1)],{type:"application/json"}),m=document.createElement("a");m.href=URL.createObjectURL(d),m.download=t,document.body.append(m),m.click(),m.remove(),window.setTimeout(()=>URL.revokeObjectURL(m.href),1e3)}const A=window.matchMedia("(prefers-reduced-motion: reduce)");class Q{constructor(s,i,r,o){this.steps=s,this.intervalMs=i,this.onStep=r,this.onState=o,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;get current(){return this.step}setSteps(s){this.stop("paused"),this.steps=Math.max(1,s),this.jump(0)}play(){if(A.matches){this.jump(this.steps-1),this.onState("done");return}this.timer===void 0&&(this.step>=this.steps-1&&this.jump(0),this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1),this.step>=this.steps-1&&this.stop("done")},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(s){this.step=Math.max(0,Math.min(s,this.steps-1)),this.onStep(this.step)}stop(s){window.clearInterval(this.timer),this.timer=void 0,this.onState(s)}}function X(t,s){try{const i=localStorage.getItem(t);if(!i)return s;const r=JSON.parse(i);return typeof r=="object"&&r!==null?{...s,...r}:s}catch{return s}}function I(t,s){try{localStorage.setItem(t,JSON.stringify(s))}catch{}}const L=document.querySelector("#status"),B=document.querySelector("#error"),k=document.querySelector("#app"),O="study-009-prefs",P={entropy_rr:"Entropy rule",random:"Random selection",entropy_global:"Global entropy",anchor:"No questions (anchor)",pool_mean:"Average pool member",pool_best:"Best pool member"},V={entropy_rr:"v2 rule: entropy floor, ranked within an axis, axes taken in turn",random:"the control: uniform over all disagreements, mean of 20 seeded runs",entropy_global:"entropy ranked over all axes at once, no turn-taking",anchor:"the temperature-0 candidate, returned with no questions",pool_mean:"expected score of a pool member picked blindly",pool_best:"the ceiling: the pool member closest to the reference"},M=t=>t.replace(/[&<>"']/g,s=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"})[s]),E=t=>`<code>${M(t)}</code>`;let H=new Map;function l(t,s="claim"){const i=H.get(t);if(!i)throw new Error(`claim ${t} missing`);return`<p class="${s}" id="claim-${t}">${M(i.text)} <span class="claim-tag">${t}, ${M(i.label)}</span></p>`}function N(t,s){const i=H.get(t),r=i.text.match(s);if(!r||!i.display_values.includes(r[1]))throw new Error(`figure for ${t} not found`);return r[1]}function Z(t){return t.axis==="resource"?`Does the spec include ${E(t.key[0])}?`:t.axis==="topology"?`Does ${E(t.key[0])} depend on ${E(t.key[1])}?`:`Does ${E(t.key[0])} set ${E(t.key[1])} to the value most candidates give?`}function D(t,s){return`pool member ${s}${s===0&&t.anchor_in_pool?" (the anchor)":""}`}function F(t,s,i,r=""){const o=t[s].trace;return o.length?`<ol class="questions"${r?` id="${r}"`:""}>${o.map((d,m)=>`<li${m<i?' class="asked"':""}${m===i-1?' aria-current="step"':""}>
    <span class="q-axis">${d.axis}</span><span class="q-text">${Z(d)}</span>
    <span class="q-answer">Answer ${d.yes?"yes":"no"}, ${d.alive} left</span></li>`).join("")}</ol>`:'<p class="muted">No question was asked: the pool had fewer than two candidates or no disagreement.</p>'}function ee(t){const s=N("C6",/entropy rule ([0-9.]+)/),i=N("C6",/random selection ([0-9.]+)/),r=N("C6",/\(anchor\) ([0-9.]+)/);return`<section class="first" aria-labelledby="first-h">
    <div class="first-text">
      <h2 id="first-h">Result on 100 tasks: one free 1.5B model, a perfect oracle, 5 questions</h2>
      ${l("C25","claim lead")}
      <dl class="figures">
        <div><dt>Entropy rule</dt><dd>${s}</dd></div>
        <div><dt>Random selection, the control</dt><dd>${i}</dd></div>
        <div><dt>No questions (anchor)</dt><dd>${r}</dd></div>
      </dl>
      <p class="figures-note">Mean Structure over the 100 tasks (C6). Higher is closer to the reference.</p>
      <p class="actions"><a class="button primary" href="#bench" id="open-saved">Open task ${t.task} in the case bench</a></p>
    </div>
    <figure class="saved">
      <figcaption><span class="saved-title">Saved task ${t.task}, the first of the 100 cohort tasks</span>
        <span class="request">${M(t.prompt)}</span></figcaption>
      ${W(t,{a:t.entropy_rr,label:`Survivor staircase for task ${t.task} under the entropy rule`})}
      <p class="saved-note">Each step is one question. On this task the entropy rule's spec scored ${T(t.entropy_rr.struct)} and random selection averaged ${T(t.random.struct)}.</p>
    </figure>
  </section>`}function te(){return`<div class="halves">
    <section class="half" aria-labelledby="paper-h">
      <h2 id="paper-h">The paper: ask before writing the Terraform</h2>
      <p>A request such as "I need a way to track which lookups are being made against our domain" (benchmark task 0) fits many Terraform configurations. The paper builds Ambig-IaC, a benchmark of such goal-level requests with reference programs, and an agent that, before it writes the spec, asks yes or no questions about the points where its candidate specs disagree.</p>
      <h3>What the paper never tested</h3>
      ${l("C21")}
      <h3>Reproduced here: the benchmark references and the released scorer, before the seal</h3>
      ${l("C20")}
      <details><summary>Its method in plain terms, its scores and what was rebuilt</summary>
        <ol class="method">
          <li>Generate: sample a pool of candidate specs for the request and drop duplicates. A spec lists resource types, which resource depends on which, and attribute values.</li>
          <li>Find disagreements: on each of the three axes, list the features that some candidates have and others lack.</li>
          <li>Rank and ask: drop splits with low entropy, rank the rest by the entropy of the split, take the axes in turn, and have a language model phrase one yes or no question.</li>
          <li>Prune and return: keep the candidates that agree with the answer, regenerate when fewer than two remain, and return the best surviving candidate.</li>
        </ol>
        <p>The paper scores the returned spec with Structure (a normalized graph edit distance to the reference) and Res+Attr F1, using hosted models and a GPT-4o-mini user proxy. Those scores were not rerun here: they need paid hosted models.</p>
        <h3>Rebuilt for this study from the paper's appendices</h3>
        ${l("C22")}
      </details>
    </section>
    <section class="half" aria-labelledby="ours-h">
      <h2 id="ours-h">Our extension: same pool, same answers, a different question order</h2>
      <h3>Primary result: entropy rule minus random selection, Structure, 100 tasks</h3>
      ${l("C3")}
      ${l("C4")}
      <h3>Every policy on the same 100 pools</h3>
      ${l("C6")}
      <details><summary>The test, the decision rule, setup and power</summary>
        <h3>The test, fixed before any cohort task was generated</h3>
        ${l("C1")}
        <h3>Decision rule for the primary result, 100 tasks</h3>
        ${l("C5")}
        <h3>Pools and oracle for the 100 cohort tasks</h3>
        ${l("C2")}
        <h3>Questions asked per task, budget of 5</h3>
        ${l("C7")}
        <h3>Power: what 100 tasks at K = 5 could detect</h3>
        ${l("C11")}
        ${l("C12")}
      </details>
    </section>
  </div>`}function se(t,s){return`<section class="comb-section" aria-labelledby="comb-h">
    <h2 id="comb-h">The 100 paired differences, entropy rule minus random selection, Structure</h2>
    <div class="comb-frame" id="comb">${z(t.cases,s,t.primary.mean,t.primary.ci95)}</div>
    <p class="caption">One tick per task, sorted. A tick above the rule means the entropy rule's spec scored higher on that task; below it, random selection's mean did. The bracket at the right end is the 95% interval of the mean difference, with the mean as a dot. The blue tick is the task open in the case bench; click a tick to open its task.</p>
  </section>`}function ae(t){const s=t.cases.map(r=>`<option value="${r.task}">Task ${r.task}</option>`).join(""),i=["random","entropy_global","anchor","pool_mean","pool_best"].map(r=>`<option value="${r}">${P[r]}</option>`).join("");return`<section class="bench" id="bench" aria-labelledby="bench-h" tabindex="-1">
    <h2 id="bench-h">Case bench: one cohort task at a time</h2>
    <p class="bench-intro">Pick a task, read its request and questions, compare two policies on its pool, export a case card.</p>
    <div class="controls">
      <div class="field"><label for="task">Task</label>
        <div class="task-row"><button type="button" id="prev">Previous</button><select id="task">${s}</select><button type="button" id="next">Next</button></div></div>
      <div class="field"><label for="compare">Compare the entropy rule with</label><select id="compare">${i}</select></div>
    </div>
    <div class="sheet" id="sheet"></div>
  </section>`}function re(){return`<section class="more" aria-labelledby="more-h">
    <h2 id="more-h">Details, evidence and sources</h2>
    <details><summary>Application: how the case bench works</summary>
      <p>Every per-task value on the bench comes from <code>results/extension/outcomes.jsonl</code> of the sealed run, projected into <code>data.json</code> by <code>build/project_data.py</code>. The projection refuses to build unless the separately written validator passed and its input hashes still match, and <code>build/check_projection.py</code> compares every projected field back to the source. Scores are shown to three decimals.</p>
      <p>The staircase shows how many candidates were still alive after each answer. The run stored counts, not which candidates survived, so the drawing never names individual survivors. Random selection stored only the pool member each seeded run returned, so it is shown as a count of those picks. The walk-through steps through the entropy rule's questions; it starts only when you press Play, stops at the last question, and pauses when the tab is hidden.</p>
      <p>The case card is a JSON file with the task, the two policies, their scores and questions, the package version, the sha256 of this page's data and the claim ids it relates to. <code>python3 tools/check_export.py &lt;file&gt;</code> accepts it only if every value matches <code>website/dist/data.json</code>.</p>
    </details>
    <details><summary>Extension: the secondary contrasts</summary>
      <h3>Against the no-question anchor, 100 tasks</h3>
      ${l("C9")}
      <h3>Pool ceiling: best against average member, 100 tasks</h3>
      ${l("C8")}
      <h3>Res+Attr F1 and survivor-mean selection, 100 tasks</h3>
      ${l("C10")}
      <h3>Anchor returns under first-survivor selection, 100 tasks</h3>
      ${l("C16")}
      <h3>Development slice, 10 tasks used before the seal</h3>
      ${l("C13")}
    </details>
    <details><summary>Reproduction and validation</summary>
      <h3>Generation and scoring of the 100 pools</h3>
      ${l("C19")}
      ${l("C14")}
      ${l("C15")}
      <h3>Separate validator and clean rerun of the 100 tasks</h3>
      ${l("C17")}
      ${l("C18")}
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
      ${l("C23")}
      <h3>Not run</h3>
      ${l("C24")}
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
  </section>`}function oe(t){H=new Map(t.claims.map(e=>[e.id,e]));const s=new Map(t.cases.map(e=>[e.task,e])),i=s.get(t.saved_task)??t.cases[0],r=X(O,{task:i.task,compare:"random"}),o={task:s.has(Number(r.task))?Number(r.task):i.task,compare:r.compare in P&&r.compare!=="entropy_rr"?r.compare:"random"};k.innerHTML=ee(i)+te()+se(t,o.task)+ae(t)+re();const d=k.querySelector("#task"),m=k.querySelector("#compare"),b=k.querySelector("#sheet"),R=k.querySelector("#comb");let w=0;const p=new Q(1,900,e=>{w=e,f()},e=>$(e));function q(){return s.get(o.task)}function $(e){const a=b.querySelector("#playstate"),h=q().entropy_rr.trace.length;a&&(a.textContent=e==="playing"?`Playing: question ${w} of ${h}`:e==="done"?`Done: all ${h} questions shown`:`Paused at question ${w} of ${h}`);const u=b.querySelector("#play"),g=b.querySelector("#pause");u&&(u.disabled=e==="playing"),g&&(g.disabled=e!=="playing")}function f(){const e=q(),a=o.compare==="entropy_global"?e.entropy_global:void 0,h=b.querySelector("#stair");h&&(h.innerHTML=W(e,{a:e.entropy_rr,b:a,step:w,label:`Survivor staircase for task ${e.task}: entropy rule${a?" and global entropy":""}, ${w} of ${e.entropy_rr.trace.length} questions shown`}));const u=b.querySelector("#walk-list");u&&(u.outerHTML=F(e,"entropy_rr",w,"walk-list"))}function _(e,a){const h=e[a];let u="";return a==="random"?u=`${h.asked.toFixed(2)} questions on average; the anchor was returned in ${Math.round(h.anchor_kept*20)} of 20 runs`:typeof h.selected=="number"&&(u=`${h.asked} questions; returned ${D(e,h.selected)}`),`<div class="card${a==="entropy_rr"?" card-a":""}"><h4>${P[a]}</h4><p class="card-note">${V[a]}</p>
      <p class="card-score"><span>Structure <strong>${T(h.struct)}</strong></span> <span>Res+Attr F1 <strong>${T(h.f1)}</strong></span></p>${u?`<p class="card-how">${u}</p>`:""}</div>`}function v(e){const a=new Map;return e.random.selected.forEach(u=>a.set(u,(a.get(u)??0)+1)),`<div class="picks"><ul>${[...a.entries()].sort((u,g)=>u[0]-g[0]).map(([u,g])=>`<li><span class="pick-label">${D(e,u)}</span><span class="pick-bar" style="--w:${g/20*100}%"></span><span class="pick-count">${g} of 20 runs</span></li>`).join("")}</ul></div>`}function S(){const e=q(),a=o.compare,h=e.entropy_rr.struct-e[a].struct;b.innerHTML=`<div class="sheet-grid">
      <div class="evidence" id="evidence">
        <h3 id="evidence-h">Task ${e.task}</h3>
        <p class="request">${M(e.prompt)}</p>
        <p class="facts">10 candidates generated, ${e.nonempty} non-empty, ${e.pool_size} left after duplicates were removed. ${e.anchor_in_pool?"The anchor is pool member 0.":"The anchor was empty or did not parse, so it is not in the pool."}</p>
        <h4>Questions the entropy rule asked</h4>
        ${F(e,"entropy_rr",w,"walk-list")}
      </div>
      <div class="compare">
        <div class="stair-frame" id="stair"></div>
        <p class="caption">Candidates alive after each question. R, T and A name the axis asked.${a==="entropy_global"?" Dashed: global entropy.":""}</p>
        <div class="walk" role="group" aria-label="Walk through the questions">
          <button type="button" id="play">Play</button><button type="button" id="pause" disabled>Pause</button>
          <button type="button" id="back">Back</button><button type="button" id="fwd">Next question</button>
          <p id="playstate" aria-live="polite"></p>
        </div>
        <div class="stack-grid cards">${_(e,"entropy_rr")}${_(e,a)}</div>
        <p class="difference" id="difference">Entropy rule minus ${P[a].toLowerCase()} on task ${e.task}: <strong>${K(h)}</strong> Structure</p>
        ${a==="random"?`<details class="picks-box"><summary>Random selection's 20 seeded runs on this pool</summary>${v(e)}</details>`:""}
        ${a==="entropy_global"?`<h4>Questions global entropy asked</h4>${F(e,"entropy_global",e.entropy_global.trace.length)}`:""}
        <p class="actions"><button type="button" class="primary" id="export">Export case card</button></p>
        <p class="caption">The file is checked with <code>python3 tools/check_export.py &lt;file&gt;</code>.</p>
      </div>
    </div>`,p.setSteps(e.entropy_rr.trace.length+1),p.jump(e.entropy_rr.trace.length),$("paused"),y(),b.querySelector("#play").addEventListener("click",()=>p.play()),b.querySelector("#pause").addEventListener("click",()=>p.pause()),b.querySelector("#back").addEventListener("click",()=>{p.pause(),p.jump(w-1),$("paused")}),b.querySelector("#fwd").addEventListener("click",()=>{p.pause(),p.jump(w+1),$("paused")}),b.querySelector("#export").addEventListener("click",()=>x(e,a)),R.innerHTML=z(t.cases,e.task,t.primary.mean,t.primary.ci95)}function y(){const e=b.querySelector("#play"),a=b.querySelector("#pause");e&&(e.hidden=A.matches),a&&(a.hidden=A.matches)}function x(e,a){const h=j=>{const C=e[j];return{policy:j,struct:C.struct,f1:C.f1,...C.asked!==void 0?{asked:C.asked,selected:C.selected}:{},...C.trace?{trace:C.trace}:{}}},u=e.entropy_rr.struct,g=e[a].struct;Y(`study-009-task-${e.task}-entropy_rr-vs-${a}.json`,{kind:"case card",task:e.task,prompt:e.prompt,pool_size:e.pool_size,a:h("entropy_rr"),b:h(a),difference_struct:Math.round((u-g)*1e4)/1e4},t,["C3","C6"])}function n(e,a=!1){s.has(e)&&(o.task=e,d.value=String(e),I(O,o),S(),a&&k.querySelector("#bench").focus())}const c=t.cases.map(e=>e.task);d.value=String(o.task),m.value=o.compare,d.addEventListener("change",()=>n(Number(d.value))),m.addEventListener("change",()=>{o.compare=m.value,I(O,o),S()}),k.querySelector("#prev").addEventListener("click",()=>n(c[(c.indexOf(o.task)-1+c.length)%c.length])),k.querySelector("#next").addEventListener("click",()=>n(c[(c.indexOf(o.task)+1)%c.length])),k.querySelector("#open-saved").addEventListener("click",e=>{e.preventDefault(),n(i.task,!0)}),R.addEventListener("click",e=>{const a=e.target.getAttribute?.("data-task");a&&n(Number(a),!0)}),A.addEventListener?.("change",y),S()}async function U(){L.setAttribute("aria-busy","true"),L.textContent="Loading saved results",B.hidden=!0,k.hidden=!0;try{const t=await G();oe(t),k.hidden=!1,k.setAttribute("data-ready",""),L.setAttribute("aria-busy","false"),L.textContent="Saved results loaded"}catch{L.setAttribute("aria-busy","false"),L.textContent="",B.hidden=!1}}document.querySelector("#retry").addEventListener("click",()=>{U()});U();
