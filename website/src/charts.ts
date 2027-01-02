import type { Case, Traced } from "./data";

const AXIS_LETTER = { resource: "R", topology: "T", attribute: "A" } as const;

export const fmt = (x: number): string => x.toFixed(3);
export const signed = (x: number): string => (Math.abs(x) < 0.0005 ? "0.000" : (x > 0 ? "+" : "") + x.toFixed(3));

interface StairOpts { a: Traced; b?: Traced; step?: number; label: string }

// Survivor staircase: one step per question, from the candidates alive before the answer to those alive after it.
export function staircase(c: Case, o: StairOpts): string {
  const W = 600, H = 240, L = 48, R = 112, T = 20, B = 44;
  const pw = W - L - R, ph = H - T - B;
  const pool = Math.max(c.pool_size, 1);
  const n = Math.max(o.a.trace.length, o.b?.trace.length ?? 0, 1);
  const x = (i: number) => L + (i / n) * pw;
  const y = (v: number) => T + (pool > 1 ? (1 - (v - 1) / (pool - 1)) * ph : ph);
  const path = (p: Traced, upto: number, dy = 0) => {
    let d = `M${x(0)},${y(pool) + dy}`;
    let alive = pool;
    p.trace.slice(0, upto).forEach((q, j) => { d += ` H${x(j + 1)} V${y(q.alive) + dy}`; alive = q.alive; });
    return { d, end: { x: x(Math.min(upto, p.trace.length)), y: y(alive) + dy } };
  };
  const step = o.step ?? o.a.trace.length;
  const full = path(o.a, o.a.trace.length);
  const now = path(o.a, step);
  const done = step >= o.a.trace.length;
  const parts: string[] = [];
  parts.push(`<line class="grid" x1="${L}" x2="${W - R + 8}" y1="${y(pool)}" y2="${y(pool)}"/>`);
  if (pool > 1) parts.push(`<line class="grid" x1="${L}" x2="${W - R + 8}" y1="${y(1)}" y2="${y(1)}"/>`);
  parts.push(`<text class="tick" x="${L - 8}" y="${y(pool) + 4}" text-anchor="end">${pool}</text>`);
  if (pool > 1) parts.push(`<text class="tick" x="${L - 8}" y="${y(1) + 4}" text-anchor="end">1</text>`);
  o.a.trace.forEach((q, j) => {
    parts.push(`<text class="tick${j < step ? " on" : ""}" x="${(x(j) + x(j + 1)) / 2}" y="${H - 14}" text-anchor="middle">${AXIS_LETTER[q.axis]}</text>`);
  });
  if (o.b) {
    const pb = path(o.b, o.b.trace.length, 4);
    parts.push(`<path class="stair-b" d="${pb.d}"/>`);
    parts.push(`<rect class="foot-b" x="${pb.end.x - 4}" y="${pb.end.y - 4}" width="8" height="8"/>`);
    const by = Math.abs(pb.end.y - full.end.y) < 16 ? pb.end.y + 16 : pb.end.y + 4;
    parts.push(`<text class="value-b" x="${pb.end.x + 12}" y="${by}">${fmt(o.b.struct)}</text>`);
  }
  parts.push(`<path class="stair-rest" d="${full.d}"/>`);
  parts.push(`<path class="stair" d="${now.d}"/>`);
  if (done) {
    parts.push(`<circle class="foot-ring" cx="${now.end.x}" cy="${now.end.y}" r="9"/><circle class="foot" cx="${now.end.x}" cy="${now.end.y}" r="4"/>`);
    parts.push(`<text class="value" x="${now.end.x + 16}" y="${now.end.y - 2}">${fmt(o.a.struct)}</text>`);
  } else {
    parts.push(`<circle class="foot" cx="${now.end.x}" cy="${now.end.y}" r="5"/>`);
  }
  const revealed = o.a.trace.slice(0, step);
  const latest = revealed.at(-1)?.alive ?? pool;
  const questions = revealed.map(({ axis, alive }) =>
    `<li>${axis[0].toUpperCase() + axis.slice(1)}: <strong>${alive}</strong> left</li>`
  ).join("");
  const comparison = o.b ? `<p>Global entropy structure: <strong>${fmt(o.b.struct)}</strong></p>` : "";
  return `<svg class="staircase" viewBox="0 0 ${W} ${H}" role="img" aria-label="${o.label}">${parts.join("")}</svg>
    <div class="phone-survivors">
      <p>Started with <strong class="survivor-pool">${pool}</strong> candidates. <strong class="survivor-current">${latest}</strong> remain.</p>
      ${revealed.length ? `<ol aria-label="Candidates remaining after each question">${questions}</ol>` : ""}
      ${done ? `<p>Entropy rule structure: <strong>${fmt(o.a.struct)}</strong></p>` : ""}
      ${comparison}
    </div>`;
}

// Comb of paired differences: one tick per task, entropy rule minus random selection, sorted, on one zero rule.
export function comb(cases: Case[], selected: number, mean: number, ci: [number, number]): string {
  const W = 1000, H = 220, L = 24, R = 72, T = 12, B = 12;
  const rows = cases.map((c) => ({ task: c.task, d: c.entropy_rr.struct - c.random.struct })).sort((p, q) => p.d - q.d || p.task - q.task);
  const max = Math.max(...rows.map((r) => Math.abs(r.d)), 0.001);
  const pw = W - L - R, zero = T + (H - T - B) / 2, half = (H - T - B) / 2;
  const y = (d: number) => zero - (d / max) * half;
  const step = pw / rows.length;
  const parts: string[] = [];
  rows.forEach((r, i) => {
    const cx = L + i * step + step / 2;
    const on = r.task === selected;
    parts.push(`<line class="${on ? "comb-on" : "comb-tick"}" data-task="${r.task}" x1="${cx}" x2="${cx}" y1="${zero}" y2="${Math.abs(r.d) < 0.0005 ? zero - 1.5 : y(r.d)}"/>`);
  });
  parts.push(`<line class="zero" x1="${L}" x2="${W - R + 8}" y1="${zero}" y2="${zero}"/>`);
  const bx = W - R + 40;
  parts.push(`<line class="ci" x1="${bx}" x2="${bx}" y1="${y(ci[1])}" y2="${y(ci[0])}"/>`);
  parts.push(`<line class="ci" x1="${bx - 8}" x2="${bx + 8}" y1="${y(ci[1])}" y2="${y(ci[1])}"/><line class="ci" x1="${bx - 8}" x2="${bx + 8}" y1="${y(ci[0])}" y2="${y(ci[0])}"/>`);
  parts.push(`<circle class="mean-dot" cx="${bx}" cy="${y(mean)}" r="5"/>`);
  return `<svg class="comb" viewBox="0 0 ${W} ${H}" role="img" aria-label="Sorted paired differences for the 100 tasks; the selected task is task ${selected}">${parts.join("")}</svg>`;
}
