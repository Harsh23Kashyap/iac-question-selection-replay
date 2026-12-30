# Unslop review

## Follow-up, 2026-12-30

The existing visual direction still fits this study. The paired-difference comb and survivor staircase explain the 100-task comparison and one saved question trace. The local review kept those custom figures, the restrained graphite and blue palette, and the existing policy bench. It did not add generic animation or decorative chart cards.

The project build now packages the checked-in projection without trying to regenerate missing private run inputs. A favicon and page-sharing metadata identify the study when its public link is pasted into a message. The root and site READMEs list the live site and repository. No research results or method statements were changed.

Fresh screenshots and interaction evidence are in `qa/refresh-2026-12-30-review/`. Seventeen interaction and layout checks passed, with nine axe states reporting zero violations. Lighthouse results are in the same folder. VoiceOver and human usability testing were not run.

Checklist: Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), `SKILL.md` and `references/signs.md`. Screens judged as images from `qa/screenshots/` (desktop, dark, tablet at 200% text, phone at 250% text), cropped into `qa/review-crops/` for reading. Direction: `UI-SPEC.md` (procedural, exact, a little dry; a `terraform plan` review; signature: the survivor staircase).

## Audit of the first render (QA run at 14:24 IST, every check passing except three text-scaling checks)

1. Layout: the first screen centred the text column against a taller saved-task figure, so an empty band sat above the question and finding (sign: big empty gap above a section).
2. Layout: in the case bench the evidence card stretched to the height of the comparison column and ended in an empty white slab.
3. Components: the seven disclosure rows used `display: flex` on `summary`, which removes the disclosure marker, so they read as bold labels with no sign that they open.
4. Charts: in the comb of 100 differences the zero rule and the mean line were both dark and nearly on top of each other, reading as one thick double rule, and the grey interval band crossed every tick.
5. Accent: the accent marked five things (hero figure underline, primary button, returned-member ring, selected comb tick, entropy-rule card border); the card border was one use too many.
6. Copy: the saved-task note carried a double parenthesis ("(the anchor) (0.429)"), and the paper half quoted an example request that was a paraphrase, not the benchmark's text.
7. Copy and type: the two method lists used bold lead-in words (a bold-term numbered list).
8. Type: automatic hyphenation split words at desktop width ("inconclu-sive", "in-frastructure").
9. Text scaling: at 250% the claim tags (`white-space: nowrap`) pushed the phone page to 526 px wide; label and value lists and the question rows squeezed to a few characters per line at 200% and 250%.

No gradients, glows, emoji, uppercase tracked labels, italic emphasis, pill badges, looping motion or exclamation marks were found. Weights in use: 400, 500, 600.

## Fixes

1. First screen aligned to the top; the saved task's question list moved to the case bench, and the figure keeps the request, the staircase and one sentence.
2. Bench columns align to the top.
3. Each `summary` has a chevron that turns when the disclosure opens.
4. The band and mean line were replaced by a bracket at the right end of the comb (the 95% interval with the mean as a dot); the zero rule is a thin muted line.
5. The entropy-rule card border is the neutral control border; the accent is left on the hero figure, the primary buttons, the returned-member ring and the selected tick.
6. Note rewritten without the double parenthesis; the example request is now quoted verbatim from benchmark task 0 and labelled as such.
7. Method lists use plain "Generate: ..." lead-ins.
8. Hyphenation is manual from 64rem up.
9. Claim tags wrap; label and value facts became sentences or stacked rows; question rows are single-column blocks; phone paddings are in px so enlarged text keeps its width; chart labels are sized in rem so they grow with the text.

## Recheck

Final QA on the last build (14:45 to 14:49 IST): 42 of 42 checks pass, including Lighthouse mobile (performance 98, accessibility 100, CLS 0) and desktop (performance 100, accessibility 100, CLS 0), both localhost lab runs; the earlier reports are in `qa/history/`, the first of them with the 3 text-scaling failures listed above. Screens rechecked as images after the last build: the desktop first screen has no empty band, the disclosure chevrons show, the comb reads as ticks on one rule with the bracket at its right end, dark mode keeps the same hierarchy, and at 200% (tablet) and 250% (phone) text the prose and the staircase labels wrap inside the page with nothing cut off. Two small things remain at 250%: the native compare select shows "Random selecti" because the option name is wider than the phone, and the comb of 100 ticks is about 80 px tall at phone width, readable as a shape but not tick by tick (the case bench gives the same values per task).

Template check: with another paper's name swapped in, the staircase, the comb of paired differences and the Terraform resource addresses would not fit, so the screen belongs to this study.

## Limits of this review

- The phone screenshot at 250% text is a full-page capture of a page about 23,000 px tall. Chrome caps a capture near 16,384 px, so below that height the image repeats the top of the page instead of showing the rest; the tablet capture at 200% (about 12,000 px) is complete. The repeated part is a capture artifact, not page content, and the page itself was measured at both sizes with `qa/dev/measure.mjs`.
- No spoken screen-reader session and no test with people were run.
