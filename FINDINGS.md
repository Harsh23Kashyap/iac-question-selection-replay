# Findings

Independent study of arXiv 2604.02382 v2, "Interactive Clarification for Cloud Infrastructure-as-Code Synthesis" (Yang, Gruizenga, Miao, Kon, Guan, Barto, Chen). The question, fixed in the sealed PROTOCOL.md before any cohort task was generated: with the same candidate pool, the same answers and the same budget of 5 questions, does the paper's entropy rule return a spec closer to the reference than random disagreement selection? The paper never makes this comparison, and its released code picks questions at random inside a 3:2:1 axis schedule.

## Primary result

On 100 Ambig-IaC tasks, the entropy rule (`entropy_rr`) returned specs with a mean Structure score of 0.399. The control, random disagreement selection on the same pools (20 seeds averaged per task), scored 0.382. The paired difference was +0.017, 95% bootstrap interval -0.011 to +0.046. 96 of the 100 tasks gave different scores under the two policies: 57 favoured the entropy rule, 39 favoured random selection and 4 tied. Wilcoxon p = 0.078 (reported, not used for the decision).

Decision under the sealed rule: inconclusive. Support for the paper's mechanism needed the whole interval above 0, and a tie needed it inside -0.02 to +0.02; the interval met neither. The 96 discordant tasks cleared the floor of 30, so the interval is inconclusive because it is wide. The result does not support H1 and does not reject it.

Setup: pools of up to 10 candidates per task from Qwen2.5-1.5B-Instruct (MLX, 4-bit), one anchor at temperature 0 and 9 samples at 0.7, generated once and stored. A perfect structural oracle answered every question from the reference. K = 5, no regeneration, and SELECT returns the first survivor in pool order. The cohort is 100 of the 290 tasks outside the 10-task development slice, drawn with seed 2604.

## The control and the other policies

Mean scores over the same 100 tasks. Structure means come from the sealed analysis; the Res+Attr F1 means were computed after the run by `scripts/findings_derived.py` and are not part of the registered decision.

| Policy | Structure | Res+Attr F1 | Questions per task (budget 5) |
|---|---|---|---|
| Entropy rule, axes in turn (`entropy_rr`) | 0.399 | 0.098 | 3.61 |
| Random disagreement selection (control) | 0.382 | 0.092 | 4.38 |
| Entropy ranked over all axes (`entropy_global`) | 0.375 | 0.087 | 4.20 |
| No questions, anchor only (K = 0) | 0.368 | 0.091 | none |
| Average pool member | 0.337 | 0.065 | none |
| Best pool member (ceiling) | 0.521 | 0.135 | none |

Paired contrasts on the 100 tasks, as mean difference, 95% bootstrap interval and discordant tasks. These are descriptive; no multiplicity adjustment was made.

- Structure, entropy rule minus anchor: +0.031 (-0.012 to +0.074), 64 discordant.
- Structure, random selection minus anchor: +0.013 (-0.014 to +0.043), 95 discordant.
- Structure, entropy rule minus global entropy: +0.024 (-0.005 to +0.055), 55 discordant.
- Structure, best minus average pool member: +0.184 (+0.167 to +0.201), 99 discordant. This is the only interval that excludes 0.
- Res+Attr F1, entropy rule minus random selection: +0.006 (-0.007 to +0.021), 51 discordant.
- Res+Attr F1, entropy rule minus anchor: +0.008 (-0.010 to +0.027), 31 discordant.
- Structure with the survivor-mean SELECT rule, entropy rule minus random selection: +0.020 (-0.005 to +0.045), 98 discordant.

Structure does tell pool members apart: the best member beats the average member by 0.184. The entropy rule beats random selection by 0.017.

How the policies used their questions:
- Questions by axis over the 100 tasks: the entropy rule asked 182 resource, 118 topology and 61 attribute questions; global entropy asked 250 attribute, 169 resource and 1 topology question.
- Under first-survivor SELECT the anchor is returned whenever it survives. It was returned in 34 of 100 tasks with the entropy rule, 42 of 100 with global entropy, and in 0.502 of random runs on average (20 seeds per task). The anchor was in the pool for 93 of 100 tasks.

Generation and scoring:
- 743 of 1,000 generated candidates gave a non-empty spec. Mean pool size after deduplication was 7.17 candidates; 1 of 100 tasks had a pool of 1.
- 17 of 817 scorer calls took 25 seconds or more, in 11 tasks (slowest 30.0 s); on those pairs the 30-second edit-distance limit bound.
- The run generated 100 of 100 pools on the first attempt, with 0 retries, and took 43 minutes on one laptop.

## Reproduction and validation

- Clean rerun: a fresh environment built from the lockfile rescored and replayed all 100 stored pools. Every per-task field except scorer timing matched exactly (0 differences, 0 values needing the timeout tolerance), and so did every field of `analysis.json` except `wall_s` and `failed_generation`, which a replay pass does not produce. Regenerating the first 10 cohort pools gave 100 of 100 identical texts and 10 of 10 identical anchors. The 10 unit tests pass in the fresh environment.
- Separately written validator (`validate/validate_extension.py`, imports no producer code): 13 of 13 checks pass, and 9 of 9 planted corruptions were rejected by content checks alone. It recomputed the primary result from the raw outputs (d = +0.017404, interval -0.011466 to +0.046487, 96 discordant), and both interval bounds equal `analysis.json` to every stored digit.
- Before the seal, all 300 benchmark references scored 1.0 against themselves under the released scorer, and the references hold 167 AWS resource types when data sources are counted, the number the paper gives.

## What failed

- The numerical target. The paper's mechanism predicts d > 0, and the sealed rule needed the whole interval above 0. It was not.
- The power assumption. The plan took the spread of d from 10 development tasks (SD 0.105), which gave a detectable effect of 0.029 at 100 tasks. The run's SD was 0.148 (computed after the run), so the same formula gives 0.042. The observed +0.017 is below both.
- The development slice pointed the other way: on the 10 tasks used before the seal, d was -0.033. That slice is not part of the result.
- One baseline count missed its band. Counting managed `aws_*` types only, the references hold 161 types, 6 below the paper's 167 and outside the plus or minus 3 band; counting data sources as well gives 167.
- Generation from the 1.5B model: 743 of 1,000 candidates gave a non-empty spec, and the other 257 were empty or did not parse (90 texts parse under no rule).
- Validator independence. Its parse and membership checks first matched in 44 and 60 of 100 tasks. They reached 100 of 100 only after five fixes to the validator's own reading of the output format, each made after looking at the mismatches.

## Limits

- One free 1.5B model. Its pools are weak (the anchor scores 0.368 Structure), so the absolute numbers here say nothing about the paper's hosted backbones.
- A perfect structural oracle replaces both the LLM that phrases each question and the GPT-4o-mini proxy that answers it. Entropy ranking might behave differently with larger pools or with answers that are sometimes wrong; neither was tested.
- K = 5 only, with no regeneration; K = 10 and 15 were not run. The paper's Table 12 implies a question-only gain of 2.76 points at K = 15, and the interval here (-0.011 to +0.046) still contains an effect that large, so this sample cannot tell no effect from an effect of that size.
- SELECT is undefined in the paper. The first-survivor rule favours the anchor; the survivor-mean variant gives the same decision, and no other SELECT rule was tried.
- The entropy rule and the Res+Attr F1 were written for this study from the paper's Appendices A.4 and C.4, because the released code predates both.
- 100 of the 300 tasks. Pools for 90 of the 100 tasks were generated once; only 10 were regenerated and compared.
- The validator did not recompute per-member Structure or F1 values, the topology and attribute oracle answers, or the entropy ranking order.

## Unrun

Commands as registered in PROTOCOL.md, Unrun (`<professor-research>` is the folder that holds the toolkit, `<pkg>` is this package):
- The full 290-task cohort, about 92 minutes of generation. It needs an amendment that sets `SIZE = 290` in `src/clarify/cohort.py` and points the run at a new directory, because the runner refuses to start while `results/extension/` exists. Then: `cd <professor-research>/toolkit && python3 -m prt heavy -- <pkg>/environment/.venv/bin/python <pkg>/scripts/run_extension.py`.
- The released unit tests (800 lines; they need sentence-transformers and torch, about 1 GB): `cd <professor-research>/toolkit && python3 -m prt heavy -- sh -c 'cd <pkg>/private/src-clone/ambig-iac && uv sync && uv run --with pytest pytest -q'`.
- A second local backbone (Qwen3-1.7B, cached) for model sensitivity. It needs a `MODELS` entry and an amendment; no command exists yet.
- Regeneration with template questions in the history, an LLM user proxy, the ATD baseline and an end-to-end run with a local backbone: not implemented.
- Regenerating the other 90 cohort pools, an independent GED and Res+Attr F1 to recompute per-member scores, and an independent replay of the topology and attribute oracle and of the entropy ranking order: not written.

Evidence: `results/extension/analysis.json` (primary, secondary contrasts, means), `results/extension/outcomes.jsonl` (per task), `results/extension-validation.json`, `results/rerun.json`, `results/findings-derived.json` (post hoc numbers) and the sealed plan in PROTOCOL.md and `results/freeze.json`. CLAIMS.md maps every sentence meant for the site to its evidence label and file.
