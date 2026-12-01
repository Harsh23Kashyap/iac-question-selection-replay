import "@fontsource/fira-sans/latin-400.css";
import "@fontsource/fira-sans/latin-500.css";
import "@fontsource/fira-sans/latin-600.css";
import "@fontsource/fira-mono/latin-400.css";
import "./base.css";
import "./styles.css";
import { loadData, type Case, type Claim, type Question, type StudyData } from "./data";
import { comb, fmt, signed, staircase } from "./charts";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const PREFS_KEY = "study-009-prefs";

type PolicyB = "random" | "entropy_global" | "anchor" | "pool_mean" | "pool_best";
const NAMES: Record<string, string> = {
  entropy_rr: "Entropy rule", random: "Random selection", entropy_global: "Global entropy",
  anchor: "No questions (anchor)", pool_mean: "Average pool member", pool_best: "Best pool member",
};
const NOTES: Record<string, string> = {
  entropy_rr: "v2 rule: entropy floor, ranked within an axis, axes taken in turn",
  random: "the control: uniform over all disagreements, mean of 20 seeded runs",
  entropy_global: "entropy ranked over all axes at once, no turn-taking",
  anchor: "the temperature-0 candidate, returned with no questions",
  pool_mean: "expected score of a pool member picked blindly",
  pool_best: "the ceiling: the pool member closest to the reference",
};

const esc = (s: string): string => s.replace(/[&<>"']/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[ch]!);
const code = (s: string): string => `<code>${esc(s)}</code>`;

let claims = new Map<string, Claim>();
function claim(id: string, cls = "claim"): string {
  const c = claims.get(id);
  if (!c) throw new Error(`claim ${id} missing`);
  return `<p class="${cls}" id="claim-${id}">${esc(c.text)} <span class="claim-tag">${id}, ${esc(c.label)}</span></p>`;
}
// A figure lifted out of a claim sentence must also be one of that claim's display values.
function figure(id: string, pattern: RegExp): string {
  const c = claims.get(id)!;
  const m = c.text.match(pattern);
  if (!m || !c.display_values.includes(m[1])) throw new Error(`figure for ${id} not found`);
  return m[1];
}

function question(q: Question): string {
  if (q.axis === "resource") return `Does the spec include ${code(q.key[0])}?`;
  if (q.axis === "topology") return `Does ${code(q.key[0])} depend on ${code(q.key[1])}?`;
  return `Does ${code(q.key[0])} set ${code(q.key[1])} to the value most candidates give?`;
}
function member(c: Case, k: number): string {
  return `pool member ${k}${k === 0 && c.anchor_in_pool ? " (the anchor)" : ""}`;
}
function questionList(c: Case, p: "entropy_rr" | "entropy_global", step: number, id = ""): string {
  const t = c[p].trace;
  if (!t.length) return `<p class="muted">No question was asked: the pool had fewer than two candidates or no disagreement.</p>`;
  return `<ol class="questions"${id ? ` id="${id}"` : ""}>${t.map((q, i) => `<li${i < step ? ' class="asked"' : ""}${i === step - 1 ? ' aria-current="step"' : ""}>
    <span class="q-axis">${q.axis}</span><span class="q-text">${question(q)}</span>
    <span class="q-answer">Answer ${q.yes ? "yes" : "no"}, ${q.alive} left</span></li>`).join("")}</ol>`;
}

function firstScreen(c: Case): string {
  const rr = figure("C6", /entropy rule ([0-9.]+)/), rnd = figure("C6", /random selection ([0-9.]+)/), anc = figure("C6", /\(anchor\) ([0-9.]+)/);
  return `<section class="first" aria-labelledby="first-h">
    <div class="first-text">
      <h2 id="first-h">Result on 100 tasks: one free 1.5B model, a perfect oracle, 5 questions</h2>
      ${claim("C25", "claim lead")}
      <dl class="figures">
        <div><dt>Entropy rule</dt><dd>${rr}</dd></div>
        <div><dt>Random selection, the control</dt><dd>${rnd}</dd></div>
        <div><dt>No questions (anchor)</dt><dd>${anc}</dd></div>
      </dl>
      <p class="figures-note">Mean Structure over the 100 tasks (C6). Higher is closer to the reference.</p>
      <p class="actions"><a class="button primary" href="#bench" id="open-saved">Open task ${c.task} in the case bench</a></p>
    </div>
    <figure class="saved">
      <figcaption><span class="saved-title">Saved task ${c.task}, the first of the 100 cohort tasks</span>
        <span class="request">${esc(c.prompt)}</span></figcaption>
      ${staircase(c, { a: c.entropy_rr, label: `Survivor staircase for task ${c.task} under the entropy rule` })}
      <p class="saved-note">Each step is one question. On this task the entropy rule's spec scored ${fmt(c.entropy_rr.struct)} and random selection averaged ${fmt(c.random.struct)}.</p>
    </figure>
  </section>`;
}

function halves(): string {
  return `<div class="halves">
    <section class="half" aria-labelledby="paper-h">
      <h2 id="paper-h">The paper: ask before writing the Terraform</h2>
      <p>A request such as "I need a way to track which lookups are being made against our domain" (benchmark task 0) fits many Terraform configurations. The paper builds Ambig-IaC, a benchmark of such goal-level requests with reference programs, and an agent that, before it writes the spec, asks yes or no questions about the points where its candidate specs disagree.</p>
      <h3>What the paper never tested</h3>
      ${claim("C21")}
      <h3>Reproduced here: the benchmark references and the released scorer, before the seal</h3>
      ${claim("C20")}
      <details><summary>Its method in plain terms, its scores and what was rebuilt</summary>
        <ol class="method">
          <li>Generate: sample a pool of candidate specs for the request and drop duplicates. A spec lists resource types, which resource depends on which, and attribute values.</li>
          <li>Find disagreements: on each of the three axes, list the features that some candidates have and others lack.</li>
          <li>Rank and ask: drop splits with low entropy, rank the rest by the entropy of the split, take the axes in turn, and have a language model phrase one yes or no question.</li>
          <li>Prune and return: keep the candidates that agree with the answer, regenerate when fewer than two remain, and return the best surviving candidate.</li>
        </ol>
        <p>The paper scores the returned spec with Structure (a normalized graph edit distance to the reference) and Res+Attr F1, using hosted models and a GPT-4o-mini user proxy. Those scores were not rerun here: they need paid hosted models.</p>
        <h3>Rebuilt for this study from the paper's appendices</h3>
        ${claim("C22")}
      </details>
    </section>
    <section class="half" aria-labelledby="ours-h">
      <h2 id="ours-h">Our extension: same pool, same answers, a different question order</h2>
      <h3>Primary result: entropy rule minus random selection, Structure, 100 tasks</h3>
      ${claim("C3")}
      ${claim("C4")}
      <h3>Every policy on the same 100 pools</h3>
      ${claim("C6")}
      <details><summary>The test, the decision rule, setup and power</summary>
        <h3>The test, fixed before any cohort task was generated</h3>
        ${claim("C1")}
        <h3>Decision rule for the primary result, 100 tasks</h3>
        ${claim("C5")}
        <h3>Pools and oracle for the 100 cohort tasks</h3>
        ${claim("C2")}
        <h3>Questions asked per task, budget of 5</h3>
        ${claim("C7")}
        <h3>Power: what 100 tasks at K = 5 could detect</h3>
        ${claim("C11")}
        ${claim("C12")}
      </details>
    </section>
  </div>`;
}

function combSection(d: StudyData, selected: number): string {
  return `<section class="comb-section" aria-labelledby="comb-h">
    <h2 id="comb-h">The 100 paired differences, entropy rule minus random selection, Structure</h2>
    <div class="comb-frame" id="comb">${comb(d.cases, selected, d.primary.mean, d.primary.ci95)}</div>
    <p class="caption">One tick per task, sorted. A tick above the rule means the entropy rule's spec scored higher on that task; below it, random selection's mean did. The bracket at the right end is the 95% interval of the mean difference, with the mean as a dot. The blue tick is the task open in the case bench; click a tick to open its task.</p>
  </section>`;
}

function benchShell(d: StudyData): string {
  const options = d.cases.map((c) => `<option value="${c.task}">Task ${c.task}</option>`).join("");
  const policies = (["random", "entropy_global", "anchor", "pool_mean", "pool_best"] as PolicyB[]).map((p) => `<option value="${p}">${NAMES[p]}</option>`).join("");
  return `<section class="bench" id="bench" aria-labelledby="bench-h" tabindex="-1">
    <h2 id="bench-h">Case bench: one cohort task at a time</h2>
    <p class="bench-intro">Pick a task, read its request and questions, compare two policies on its pool, export a case card.</p>
    <div class="controls">
      <div class="field"><label for="task">Task</label>
        <div class="task-row"><button type="button" id="prev">Previous</button><select id="task">${options}</select><button type="button" id="next">Next</button></div></div>
      <div class="field"><label for="compare">Compare the entropy rule with</label><select id="compare">${policies}</select></div>
    </div>
    <div class="sheet" id="sheet"></div>
  </section>`;
}

function disclosures(): string {
  return `<section class="more" aria-labelledby="more-h">
    <h2 id="more-h">Details, evidence and sources</h2>
    <details><summary>Application: how the case bench works</summary>
      <p>Every per-task value on the bench comes from <code>results/extension/outcomes.jsonl</code> of the sealed run, projected into <code>data.json</code> by <code>build/project_data.py</code>. The projection refuses to build unless the separately written validator passed and its input hashes still match, and <code>build/check_projection.py</code> compares every projected field back to the source. Scores are shown to three decimals.</p>
      <p>The staircase shows how many candidates were still alive after each answer. The run stored counts, not which candidates survived, so the drawing never names individual survivors. Random selection stored only the pool member each seeded run returned, so it is shown as a count of those picks. The walk-through steps through the entropy rule's questions; it starts only when you press Play, stops at the last question, and pauses when the tab is hidden.</p>
      <p>The case card is a JSON file with the task, the two policies, their scores and questions, the package version, the sha256 of this page's data and the claim ids it relates to. <code>python3 tools/check_export.py &lt;file&gt;</code> accepts it only if every value matches <code>website/dist/data.json</code>.</p>
    </details>
    <details><summary>Extension: the secondary contrasts</summary>
      <h3>Against the no-question anchor, 100 tasks</h3>
      ${claim("C9")}
      <h3>Pool ceiling: best against average member, 100 tasks</h3>
      ${claim("C8")}
      <h3>Res+Attr F1 and survivor-mean selection, 100 tasks</h3>
      ${claim("C10")}
      <h3>Anchor returns under first-survivor selection, 100 tasks</h3>
      ${claim("C16")}
      <h3>Development slice, 10 tasks used before the seal</h3>
      ${claim("C13")}
    </details>
    <details><summary>Reproduction and validation</summary>
      <h3>Generation and scoring of the 100 pools</h3>
      ${claim("C19")}
      ${claim("C14")}
      ${claim("C15")}
      <h3>Separate validator and clean rerun of the 100 tasks</h3>
      ${claim("C17")}
      ${claim("C18")}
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
      ${claim("C23")}
      <h3>Not run</h3>
      ${claim("C24")}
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
  </section>`;
}

interface BenchState { task: number; compare: PolicyB }

function startApp(d: StudyData): void {
  claims = new Map(d.claims.map((c) => [c.id, c]));
  const byTask = new Map(d.cases.map((c) => [c.task, c]));
  const saved = byTask.get(d.saved_task) ?? d.cases[0];
  const prefs = readPrefs<BenchState>(PREFS_KEY, { task: saved.task, compare: "random" });
  const state: BenchState = {
    task: byTask.has(Number(prefs.task)) ? Number(prefs.task) : saved.task,
    compare: prefs.compare in NAMES && prefs.compare !== ("entropy_rr" as string) ? prefs.compare : "random",
  };
  app.innerHTML = firstScreen(saved) + halves() + combSection(d, state.task) + benchShell(d) + disclosures();

  const taskSel = app.querySelector<HTMLSelectElement>("#task")!;
  const cmpSel = app.querySelector<HTMLSelectElement>("#compare")!;
  const sheet = app.querySelector<HTMLElement>("#sheet")!;
  const combFrame = app.querySelector<HTMLElement>("#comb")!;
  let step = 0;
  const playback = new Playback(1, 900, (i) => { step = i; drawWalk(); }, (s) => setPlayState(s));

  function current(): Case { return byTask.get(state.task)!; }
  function setPlayState(s: "playing" | "paused" | "done"): void {
    const el = sheet.querySelector<HTMLElement>("#playstate");
    const n = current().entropy_rr.trace.length;
    if (el) el.textContent = s === "playing" ? `Playing: question ${step} of ${n}` : s === "done" ? `Done: all ${n} questions shown` : `Paused at question ${step} of ${n}`;
    const play = sheet.querySelector<HTMLButtonElement>("#play"), pause = sheet.querySelector<HTMLButtonElement>("#pause");
    if (play) play.disabled = s === "playing";
    if (pause) pause.disabled = s !== "playing";
  }
  function drawWalk(): void {
    const c = current();
    const b = state.compare === "entropy_global" ? c.entropy_global : undefined;
    const fig = sheet.querySelector<HTMLElement>("#stair");
    if (fig) fig.innerHTML = staircase(c, { a: c.entropy_rr, b, step, label: `Survivor staircase for task ${c.task}: entropy rule${b ? " and global entropy" : ""}, ${step} of ${c.entropy_rr.trace.length} questions shown` });
    const list = sheet.querySelector<HTMLElement>("#walk-list");
    if (list) list.outerHTML = questionList(c, "entropy_rr", step, "walk-list");
  }
  function card(c: Case, p: string): string {
    const s = (c as unknown as Record<string, { struct: number; f1: number; asked?: number; selected?: number | number[]; anchor_kept?: number | boolean }>)[p];
    let how = "";
    if (p === "random") how = `${(s.asked as number).toFixed(2)} questions on average; the anchor was returned in ${Math.round((s.anchor_kept as number) * 20)} of 20 runs`;
    else if (typeof s.selected === "number") how = `${s.asked} questions; returned ${member(c, s.selected)}`;
    return `<div class="card${p === "entropy_rr" ? " card-a" : ""}"><h4>${NAMES[p]}</h4><p class="card-note">${NOTES[p]}</p>
      <p class="card-score"><span>Structure <strong>${fmt(s.struct)}</strong></span> <span>Res+Attr F1 <strong>${fmt(s.f1)}</strong></span></p>${how ? `<p class="card-how">${how}</p>` : ""}</div>`;
  }
  function randomPicks(c: Case): string {
    const counts = new Map<number, number>();
    c.random.selected.forEach((k) => counts.set(k, (counts.get(k) ?? 0) + 1));
    const rows = [...counts.entries()].sort((p, q) => p[0] - q[0]);
    return `<div class="picks"><ul>${rows.map(([k, n]) =>
      `<li><span class="pick-label">${member(c, k)}</span><span class="pick-bar" style="--w:${(n / 20) * 100}%"></span><span class="pick-count">${n} of 20 runs</span></li>`).join("")}</ul></div>`;
  }
  function drawSheet(): void {
    const c = current();
    const b = state.compare;
    const diff = c.entropy_rr.struct - (c as unknown as Record<string, { struct: number }>)[b].struct;
    sheet.innerHTML = `<div class="sheet-grid">
      <div class="evidence" id="evidence">
        <h3 id="evidence-h">Task ${c.task}</h3>
        <p class="request">${esc(c.prompt)}</p>
        <p class="facts">10 candidates generated, ${c.nonempty} non-empty, ${c.pool_size} left after duplicates were removed. ${c.anchor_in_pool ? "The anchor is pool member 0." : "The anchor was empty or did not parse, so it is not in the pool."}</p>
        <h4>Questions the entropy rule asked</h4>
        ${questionList(c, "entropy_rr", step, "walk-list")}
      </div>
      <div class="compare">
        <div class="stair-frame" id="stair"></div>
        <p class="caption">Candidates alive after each question. R, T and A name the axis asked.${b === "entropy_global" ? " Dashed: global entropy." : ""}</p>
        <div class="walk" role="group" aria-label="Walk through the questions">
          <button type="button" id="play">Play</button><button type="button" id="pause" disabled>Pause</button>
          <button type="button" id="back">Back</button><button type="button" id="fwd">Next question</button>
          <p id="playstate" aria-live="polite"></p>
        </div>
        <div class="stack-grid cards">${card(c, "entropy_rr")}${card(c, b)}</div>
        <p class="difference" id="difference">Entropy rule minus ${NAMES[b].toLowerCase()} on task ${c.task}: <strong>${signed(diff)}</strong> Structure</p>
        ${b === "random" ? `<details class="picks-box"><summary>Random selection's 20 seeded runs on this pool</summary>${randomPicks(c)}</details>` : ""}
        ${b === "entropy_global" ? `<h4>Questions global entropy asked</h4>${questionList(c, "entropy_global", c.entropy_global.trace.length)}` : ""}
        <p class="actions"><button type="button" class="primary" id="export">Export case card</button></p>
        <p class="caption">The file is checked with <code>python3 tools/check_export.py &lt;file&gt;</code>.</p>
      </div>
    </div>`;
    playback.setSteps(c.entropy_rr.trace.length + 1);
    playback.jump(c.entropy_rr.trace.length);
    setPlayState("paused");
    applyMotionPref();
    sheet.querySelector("#play")!.addEventListener("click", () => playback.play());
    sheet.querySelector("#pause")!.addEventListener("click", () => playback.pause());
    sheet.querySelector("#back")!.addEventListener("click", () => { playback.pause(); playback.jump(step - 1); setPlayState("paused"); });
    sheet.querySelector("#fwd")!.addEventListener("click", () => { playback.pause(); playback.jump(step + 1); setPlayState("paused"); });
    sheet.querySelector("#export")!.addEventListener("click", () => exportCard(c, b));
    combFrame.innerHTML = comb(d.cases, c.task, d.primary.mean, d.primary.ci95);
  }
  function applyMotionPref(): void {
    const play = sheet.querySelector<HTMLElement>("#play"), pause = sheet.querySelector<HTMLElement>("#pause");
    if (play) play.hidden = reducedMotion.matches;
    if (pause) pause.hidden = reducedMotion.matches;
  }
  function exportCard(c: Case, b: PolicyB): void {
    const pick = (p: string) => {
      const s = (c as unknown as Record<string, Record<string, unknown>>)[p];
      return { policy: p, struct: s.struct, f1: s.f1, ...(s.asked !== undefined ? { asked: s.asked, selected: s.selected } : {}), ...(s.trace ? { trace: s.trace } : {}) };
    };
    const a = c.entropy_rr.struct, bs = (c as unknown as Record<string, { struct: number }>)[b].struct;
    downloadJson(`study-009-task-${c.task}-entropy_rr-vs-${b}.json`, {
      kind: "case card", task: c.task, prompt: c.prompt, pool_size: c.pool_size, a: pick("entropy_rr"), b: pick(b),
      difference_struct: Math.round((a - bs) * 10000) / 10000,
    }, d, ["C3", "C6"]);
  }
  function select(task: number, scroll = false): void {
    if (!byTask.has(task)) return;
    state.task = task;
    taskSel.value = String(task);
    writePrefs(PREFS_KEY, state);
    drawSheet();
    if (scroll) app.querySelector<HTMLElement>("#bench")!.focus();
  }
  const order = d.cases.map((c) => c.task);
  taskSel.value = String(state.task);
  cmpSel.value = state.compare;
  taskSel.addEventListener("change", () => select(Number(taskSel.value)));
  cmpSel.addEventListener("change", () => { state.compare = cmpSel.value as PolicyB; writePrefs(PREFS_KEY, state); drawSheet(); });
  app.querySelector("#prev")!.addEventListener("click", () => select(order[(order.indexOf(state.task) - 1 + order.length) % order.length]));
  app.querySelector("#next")!.addEventListener("click", () => select(order[(order.indexOf(state.task) + 1) % order.length]));
  app.querySelector("#open-saved")!.addEventListener("click", (e) => { e.preventDefault(); select(saved.task, true); });
  combFrame.addEventListener("click", (e) => {
    const t = (e.target as Element).getAttribute?.("data-task");
    if (t) select(Number(t), true);
  });
  reducedMotion.addEventListener?.("change", applyMotionPref);
  drawSheet();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  app.hidden = true;
  try {
    const data = await loadData();
    startApp(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
