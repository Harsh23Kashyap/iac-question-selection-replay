# Substance

## What an expert learns

On 100 Ambig-IaC tasks (pools from a free 1.5B model, a perfect structural oracle, K = 5), the v2 entropy rule scored +0.017 Structure above random disagreement selection on the same pools (95% interval -0.011 to +0.046), an inconclusive difference next to the 0.184 gap between the best and the average pool member.

## Strongest objection

The setup drops four parts of the paper's method. The pools come from a 1.5B model (743 of 1,000 candidates non-empty; the no-question anchor scores 0.368), a perfect oracle replaces both the LLM that phrases each question and the GPT-4o-mini proxy that answers it, nothing is regenerated, and K stops at 5. Entropy ranking may matter only with larger, more varied pools or with answers that are sometimes wrong, and the interval still contains an effect as large as the 2.76-point question-only gain that Table 12 implies at K = 15. The first-survivor SELECT rule also favours the anchor (returned in 34 of 100 tasks under the entropy rule); the survivor-mean variant gives the same decision, but no other SELECT rule was tried. What would answer the objection, unrun: the full 290-task cohort and a second backbone (PROTOCOL.md, Unrun).

## Auditor verdict

Accept. The auditor, a separate agent that did not build the package, traced all 25 claims to their evidence files and to the page, where each claim appears word for word. The run numbers in C3, C4, C6, C7, C11, C14, C15 and C16 recompute from `results/extension/outcomes.jsonl`; the rest match `analysis.json`, the validation and rerun records, PROTOCOL.md, BASELINE_FIDELITY.md, the paper's text or the released code. The primary result is reported as inconclusive, beside its control, its denominator and its missed target, so the package is not thin: it answers a question the paper leaves open, inside the scope it states.

One caveat beyond the objection above. In the paper (Appendices A.4 and A.5), a language model picks one question from a shortlist of up to five disagreements interleaved across the three axes. Here the entropy rule asks the top-ranked disagreement on the axis whose turn it is, a fixed rotation that stands in for that pick. C22 says the rule was rebuilt for this study, and the limits name the replaced question writer, but not this rotation.
