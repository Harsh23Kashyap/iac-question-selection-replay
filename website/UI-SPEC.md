# UI spec: entropy rule against random questions on Ambig-IaC pools

Written before any page code, 2026-12-01.

## Audience and job

A systems or programming-languages researcher who knows the paper (arXiv 2604.02382 v2) or a reader who has never seen it. In one screen they should learn the question, the primary result with its denominator, the control's result and one real saved task. Below that they should be able to read the paper half (what it set out to do, its method, what we reproduced), our half (the extension and its result), and then use the case bench: pick one of the 100 cohort tasks, read its request and question trace, compare two policies on it and export a case card that `tools/check_export.py` accepts.

## Direction

- Product: a page that lets a reader check, task by task, whether ranking clarification questions by entropy returns a better Terraform spec than asking at random.
- Character: procedural, exact, a little dry.
- World: a `terraform plan` review. Resource addresses in mono (`aws_vpc`, `aws_route53_zone`), plain sheets, a pool of candidate specs that shrinks with each answer.
- Moments: (1) the survivor staircase of the saved task on the first screen; (2) the comb of 100 paired differences in our half.
- Signature: the survivor staircase. Each question is one step; the step drops from the survivors before the answer to the survivors after it, and the returned pool member sits at the foot of the last step, ringed in console azure with its Structure score. Steps carry the axis letter of the question (R resource, T topology, A attribute).

## Type pairing

Fira Sans (OFL 1.1, bundled through `@fontsource/fira-sans`) for headings and text, weights 400, 500 and 600 only. Fira Mono (OFL 1.1, `@fontsource/fira-mono`) for resource addresses, task ids, claim ids and figures. Tabular figures everywhere a number sits in a column. Sentence case, no tracked uppercase labels, no italic for emphasis.

Scale (px at 100% text): 14 meta, 16 body, 18 lead, 20 card titles, 25 section headings, 32 page heading on phones, 40 page heading from 64rem up. Line height 1.55 for body, 1.15 for headings.

## Palette with contrast

One cool graphite ramp, close to a cloud console's chrome, and one accent, console azure `#1685f3` (the selection and link blue of a cloud console), used for the returned member's ring, the selected task's tick, the primary button fill (with dark text) and nothing else. Answers are words ("yes", "no"), never red or green.

Light: page `#ffffff`, raised surface `#f3f4f6`, ink `#16181d` (17.8 on page), secondary `#4a515b` (8.0), muted `#646b75` (5.4), control border `#7d848e` (3.8, ui), accent `#1685f3` on page (3.70) and on the raised surface (3.36), for marks and fills only, never for text; ink on the accent button `#16181d` (4.81).
Dark: page `#14171b`, raised surface `#1d2127`, ink `#e9ebee`, secondary `#bcc2ca`, muted `#99a0a9`, control border `#7b828c` (4.6), the same accent `#1685f3` on page (4.87) and on the raised surface (4.37), dark ink on the accent button (4.81).
Every pair is declared in `palette.json` and checked by `python3 -m prt contrast` inside QA.

## Spacing

4 px grid. Steps 4, 8, 12, 16, 24, 32, 48, 64. Inside a group 8 to 12, between groups 24 to 32, between sections 64. Cards pad 24, compact rows 12. Radii: controls 8, cards 12, the bench panel 16 (inner cards 12 with 4 between, so nested radii add up).

## Layout archetype

Plan-review sheet. First screen: a split with the question, the finding (C25), the control figures (C6) and two actions on the left, the saved task's staircase and question list on the right. Below: the paper half beside our half on wide screens (stacked on narrow ones), then the full-width difference comb, then the case bench (task picker, evidence sheet, compare picker, walk-through, export), then closed disclosures for application, extension, reproduction, methods and limits, evidence, sources and licenses. Every claim sits under a heading that names its own setting.

## Signature visualisation

Survivor staircase, drawn in SVG from `outcomes.jsonl` traces: x is the question round (0 to the number asked), y is the number of surviving candidates, starting at the pool size. The trace holds counts, not identities, so survivors are drawn as a count, never as particular candidates. The second policy of a comparison is drawn as a second, thinner staircase in secondary ink. The random policy has no stored trace, so it is shown as a strip of its 20 seeded picks (which pool member each run returned).

Difference comb: the 100 paired differences (entropy rule minus random, Structure) as sorted vertical ticks on one zero rule, with the mean and its 95% interval as a band. The selected task's tick is the only accent mark.

## Control states

Buttons and the select: 44 px minimum, 8 px radius, 1 px control border, hover is a one-step surface change, active is a 1 px inset, focus is a 3 px outline in ink with 2 px offset. Disabled is muted text on the raised surface with the reason in text next to it. The policy compare control is a native `select`; the task picker is a native `select` plus previous and next buttons. Loading shows `aria-busy` text; the error box explains what failed and offers Retry.

## Motion

Only the walk-through moves: user-started, finite (one step per round, 900 ms apart, ends at the last round), pausable, reset to round 0, and it pauses when the tab is hidden. Under reduced motion the play button is hidden and the whole staircase is drawn at once. Transitions are on color and opacity only, 120 ms, one ease-out curve. No entrance animation.

## Copy tone

Plain statements with denominators. Claim sentences are copied verbatim from `claims.json` and carry their id and evidence label. Labels and buttons have no trailing period. No hype words, no exclamation marks, no em or en dashes. The inconclusive result is called inconclusive wherever it appears.

## References used and the decision each informed

1. Unslop, `SKILL.md` and `references/signs.md` (Damir Sokolovsky, CC BY 4.0, commit 620163e): quiet chrome with one accent, weights 400 to 600, sentence case, no glows or gradients, one main chart and smaller views of a different kind. These set the palette rules and the audit in `UNSLOP_REVIEW.md`.
2. The `/ui` skill's spacing scale and type scale sections: the 4 px steps, the 16 px base with the major-third scale, line heights.
3. The paper's Algorithm 1 loop as summarised in `GAP.md` (generate, list disagreements, rank and ask, prune, return): the reading order of the staircase, one step per question, and the four-step method list in the paper half.
4. The benchmark's own `main.tf` and `plan.json` files (resource addresses written `type.name`): mono resource types in the question list and the evidence sheet.
5. The site starter's `base.css` (text that survives 200% and 250%): `.pair-list` for label and value facts, `.stack-grid` for the policy cards, named scroll regions for the comb.
