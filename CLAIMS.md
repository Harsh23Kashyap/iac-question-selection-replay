# Claims ledger

Every sentence and number that may appear on the site or in the email, with its evidence label and the file that backs it. `claims.json` holds the same 25 claims in machine form, with `display_values` for the number scan. A sentence not listed here does not go on the site or into the email.

Label notes:
- `clean rerun`: scoring and replay from the stored pools, reproduced exactly in a fresh environment (`results/rerun.json`, 0 differences). Pool texts were regenerated for 10 of 100 tasks only; the other 90 were generated once.
- `separately implemented local validation`: recomputed from the raw outputs by `validate/validate_extension.py`, which imports no producer code.
- `actual local execution`: one run on this machine, not recomputed independently. C11 and part of C15 are post hoc numbers from `scripts/findings_derived.py` (`results/findings-derived.json`), computed after the run and outside the registered decision.
- `authored diagnostic`: this study's reading of the paper and the released code.
- `locally frozen`: fixed in the sealed PROTOCOL.md before the run.

| ID | Claim (exact text) | Label | Evidence |
|---|---|---|---|
| C1 | This study tested whether the v2 entropy rule of arXiv 2604.02382 picks better infrastructure specs than random disagreement selection when both see the same candidate pool, the same answers and the same budget of 5 questions. | locally frozen | PROTOCOL.md (Question, Control); results/freeze.json |
| C2 | Pools of up to 10 candidates came from Qwen2.5-1.5B-Instruct (MLX, 4-bit) on 100 of the 300 Ambig-IaC tasks; a perfect structural oracle answered every question, and nothing was regenerated. | actual local execution | PROTOCOL.md (Methods); results/extension-run.json; results/extension-validation.json (pool file metadata) |
| C3 | The entropy rule's Structure score was +0.017 above random selection (95% interval -0.011 to +0.046, 100 tasks), so the result is inconclusive. | clean rerun | results/extension/analysis.json (primary); results/extension-validation.json (recomputed primary); results/rerun.json (primary_mean) |
| C4 | 96 of 100 tasks gave different scores under the two policies: 57 favoured the entropy rule, 39 favoured random selection and 4 tied. | clean rerun | results/extension/analysis.json; results/extension-validation.json (recomputed primary) |
| C5 | Support needed the whole interval above 0 and a tie needed it inside -0.02 to +0.02; the interval met neither, although its 96 discordant tasks cleared the floor of 30. | clean rerun | PROTOCOL.md (Primary endpoint); results/extension/analysis.json (decision) |
| C6 | Mean Structure over the 100 tasks: entropy rule 0.399, random selection 0.382, global entropy 0.375, no questions (anchor) 0.368, average pool member 0.337, best pool member 0.521. | clean rerun | results/extension/analysis.json (mean_struct) |
| C7 | With a budget of 5, the entropy rule asked 3.61 questions per task on average, global entropy 4.20 and random selection 4.38. | clean rerun | results/extension/analysis.json (mean_asked) |
| C8 | The best pool member scored 0.184 above the average member (95% interval +0.167 to +0.201, 99 of 100 tasks discordant), the only contrast whose interval excludes 0. | clean rerun | results/extension/analysis.json (secondary 3) |
| C9 | Against the no-question anchor, the entropy rule gained +0.031 (-0.012 to +0.074) and random selection +0.013 (-0.014 to +0.043); both intervals include 0. | clean rerun | results/extension/analysis.json (secondary 0 and 1) |
| C10 | On Res+Attr F1 the entropy rule minus random selection was +0.006 (-0.007 to +0.021), and with the survivor-mean selection rule the Structure difference was +0.020 (-0.005 to +0.045); both are inconclusive. | clean rerun | results/extension/analysis.json (secondary 4 and 6) |
| C11 | The per-task spread of the difference (SD 0.148) was larger than the 0.105 estimated from 10 development tasks, so the effect this design could detect at 100 tasks was 0.042, not the registered 0.029. | actual local execution | results/findings-derived.json; PROTOCOL.md (Analysis plan) |
| C12 | The interval still contains an effect as large as the 2.76-point question-only gain that the paper's Table 12 implies at K = 15, so this sample cannot tell no effect from an effect of that size. | authored diagnostic | GAP.md (Weakness 2); results/extension/analysis.json (ci95) |
| C13 | On the 10 development tasks used before the seal, the difference had the opposite sign (-0.033); that slice is not part of the result. | actual local execution | results/baseline-dev/power-check.json; results/exposure-ledger.md |
| C14 | 743 of 1,000 generated candidates gave a non-empty spec, and the mean pool size after deduplication was 7.17. | separately implemented local validation | results/extension/outcomes.jsonl; results/extension-validation.json (pool membership, stage 9 counts) |
| C15 | 17 of 817 scorer calls took 25 seconds or more, in 11 tasks; on those pairs the 30-second edit-distance limit bound. | actual local execution | results/extension/analysis.json (scorer calls); results/findings-derived.json (tasks) |
| C16 | Under first-survivor selection the no-question anchor was returned in 34 of 100 tasks with the entropy rule and in 0.502 of random runs on average. | separately implemented local validation | results/extension/outcomes.jsonl; results/extension-validation.json (stage 9 counts) |
| C17 | A separately written validator passed 13 of 13 checks and rejected 9 of 9 planted corruptions; it did not recompute per-member scores. | separately implemented local validation | results/extension-validation.json |
| C18 | A clean rerun in a fresh environment rescored and replayed all 100 stored pools with 0 differences, and regenerating 10 pools gave 100 of 100 identical texts. | clean rerun | results/rerun.json |
| C19 | The sealed run generated 100 of 100 pools on the first attempt and took 43 minutes on one laptop. | actual local execution | results/extension-run.json |
| C20 | Before the seal, all 300 benchmark references scored 1.0 against themselves under the released scorer, and the references hold 167 AWS resource types when data sources are counted, the number the paper gives. | actual local execution | BASELINE_FIDELITY.md (Verdict); results/baseline-dev/refs.json |
| C21 | The v2 paper never compares its entropy ranking with random selection, and its released code chooses questions at random inside a 3:2:1 axis schedule. | authored diagnostic | GAP.md (Weakness 1); SOURCES.md |
| C22 | The entropy rule and the Res+Attr F1 used here were written for this study from the paper's Appendices A.4 and C.4, because the released code predates both. | authored diagnostic | GAP.md (Reproducible here); PROTOCOL.md (Methods) |
| C23 | These results hold for one free 1.5B model, a perfect oracle, K = 5, no regeneration and first-survivor selection; they do not test the paper's hosted backbones, its user proxy or its absolute numbers. | locally frozen | PROTOCOL.md (Validation scope) |
| C24 | Not run: the full 290-task cohort, a second local model, the released unit tests, regeneration, an LLM user proxy and the ATD baseline. | unrun | PROTOCOL.md (Unrun) |
| C25 | On 100 Ambig-IaC tasks, with candidate pools from a free 1.5B model and a perfect structural oracle, the v2 entropy rule scored 0.017 Structure above random disagreement selection (95% interval -0.011 to +0.046), an inconclusive result at this sample size. | clean rerun | results/extension/analysis.json (primary); results/rerun.json |

Not claimed anywhere: that the entropy rule works or fails in general, any number for the paper's hosted backbones, any effect at K = 10 or K = 15, or anything about real users.
