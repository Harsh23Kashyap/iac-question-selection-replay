# Ideas: Interactive Clarification for Cloud Infrastructure-as-Code Synthesis

Each candidate lists what it would test, what it needs here, and its cost. "Pool replay" means: candidate pools are generated once by a free local model and stored; the question-selection rules then run without any LLM, against an oracle that answers from the reference spec.

## Candidates

1. Entropy ranking against random selection on fixed pools (pool replay). Same pool, same oracle, same budget K; compare the v2 rule (entropy floor 0.5, rank within axis, axes in turn) with uniform random choice among all disagreements. Tests Weakness 1 directly. Needs one local generation pass per task (18.8 s mean over the 10 development tasks; 27.2 s in the first preflight) and no LLM after that. Chosen.
2. Asking against not asking (Weakness 4): the anchor candidate (K = 0) against the v2 rule at K = 5 on the same pools. Cheap once idea 1's pools exist; kept as a secondary measure.
3. Cross-axis balancing on fixed pools (the Table 7 ablation without LLM noise): v2 rule against entropy ranking over all axes at once. Cheap; secondary measure.
4. Timing dependence of the Structure score (Weakness 5): score every stored reference against itself and against pool candidates under 1-second and 30-second GED limits; count the pairs where the timeout binds and the score changes. LLM-free; secondary measure on the evaluation pools.
5. Full end-to-end run with a small local backbone (generator, question writer and proxy all local): does the Ours over direct-question order of Table 4 hold for a 1.5B model? Needs about 32k tokens per task for Ours at K = 5 (Table 9) and a local proxy in place of GPT-4o-mini; runtime unmeasured and the proxy change confounds the result. Not chosen; listed as unrun.
6. Proxy parse check: the released proxy takes the first answer line and checks "yes" before "no" by substring. Count how often a local proxy's answer flips under this rule. Small and indirect; not chosen.
7. Res+Attr F1 audit: implement Appendix C.4, check it on references, and compare it with the released embedding score on the same specs. Needed for idea 1's secondary F1 measure; the cross-metric comparison needs sentence-transformers (torch, about 1 GB more disk) and is not chosen.

## Novelty check

Searched 2026-12-01, about 10 minutes, with the Exa web search (queries: entropy or information-gain question selection over sampled candidates with a random-selection ablation; papers citing Ambig-IaC) and the paper's own related work.

| Work | Link | What it does | Overlap with idea 1 |
|---|---|---|---|
| Kobalczyk et al. 2025, Active Task Disambiguation with LLMs | https://arxiv.org/abs/2502.04485 | Expected information gain over a question by solution grid (the paper's ATD baseline) | Information-driven selection; the Ambig-IaC paper compares against it at K = 5 and 10 but not against random choice |
| Mu et al. 2024, ClarifyGPT (Proc. ACM Softw. Eng. 1, FSE) | https://doi.org/10.1145/3660810 | Samples n programs, runs them on generated test inputs, and asks clarifying questions when their outputs differ (checked on the ACM page) | Uses disagreement among samples; no IaC, no entropy-versus-random test |
| Vijayvargiya et al. 2025, Interactive agents to overcome ambiguity in software engineering | https://arxiv.org/abs/2502.13069 | Per the Ambig-IaC paper's own summary (not read here): interaction improves agent performance on underspecified software tasks | Interaction versus none; no question-ranking ablation on structured specs |
| Efficient Ambiguity Resolution via Information-Guided Clarification for Text-to-SQL (ACM; read through search highlights only) | https://dl.acm.org/doi/pdf/10.1145/3816891.3837728 | Candidate SQL set, clause-level expected information gain, with a random-selection ablation (exact match 35.3 against 31.6; no interaction 26.9) | Same control as idea 1 in another domain; shows the comparison is standard and the effect can be a few points |
| Clarinet (arXiv 2405.15784) | https://arxiv.org/abs/2405.15784 | Book retrieval; random question choice and information gain as baselines for a fine-tuned question asker | Random control again, different domain and no structured specs |
| NSync (PACMSE 2026), cites Ambig-IaC | https://dl.acm.org/doi/10.1145/3832121 | IaC reconciliation with agents, same group | Cites the paper; does not test question selection |

Result: comparing information-driven selection with random selection is an established control, so idea 1 is not new as a method. What I did not find is that control on Ambig-IaC or any IaC benchmark, or a test of the v2 rule with the LLM phrasing step and the LLM proxy removed. Idea 1 is a missing ablation of this paper, not a new method.

## Chosen hypothesis

Mechanism (the paper's): an even split maximizes the information from one yes/no answer, so asking about the most evenly split disagreement first should leave survivors that agree with the user's target on more of the contested features, and the returned spec should be closer to the reference.

Hypothesis H1: on the same stored pools, with the same structural oracle and K = 5, the v2 entropy rule returns specs whose Structure score is higher than the expected score under uniform random disagreement selection (20 seeds per task), by more than the equivalence margin fixed in PROTOCOL.md.

Outcomes that can be told apart:
- Supports the mechanism: mean paired difference (entropy minus random) above the margin, 95% bootstrap interval above zero.
- Tie: the whole 95% interval inside the margin. Under a perfect structural oracle, which disagreement is asked first does not matter for the returned spec.
- Against the mechanism: difference below minus the margin, interval below zero. A likely route would be that balanced splits prune the pool to one survivor after two or three answers, while random questions keep more survivors and the anchor more often.
- Inconclusive: the interval straddles a margin bound, or fewer discordant tasks than the floor in PROTOCOL.md.
