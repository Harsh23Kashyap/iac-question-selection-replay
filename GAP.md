# Gap analysis: Interactive Clarification for Cloud Infrastructure-as-Code Synthesis (arXiv 2604.02382 v2)

Written 2026-12-01 from the full read of the v2 PDF (23 of 23 pages) and the released code at commit 25a5e29. Page and table numbers refer to v2.

## Demonstrated

- Setting: a user request admits many Terraform configurations; the agent may ask K yes/no questions, then returns one spec s = (R, T, A) (resource types, typed dependency edges, attributes). Scores: Structure (normalized graph edit distance, Appendix C.3) and Res+Attr F1 (exact-match bag F1, Appendix C.4).
- Data: Ambig-IaC, 300 tasks taken from IaC-Eval, reference programs checked with `terraform plan`; the paper says 167 unique AWS resource types in 44 service families (Section 5). Prompts were rewritten by an LLM into goal-level requests; 100 rewritten prompts were rated by three experts (Table 1).
- Method (Section 4, Algorithm 1): sample N = 10 candidate specs (one anchor at temperature 0, nine at 0.7), deduplicate by resource types and edges, list disagreements per axis, drop splits with entropy at or below 0.5, rank by entropy within each axis, take axes in round-robin order, have an LLM phrase one question, prune the pool on the answer, regenerate when fewer than two candidates remain, return "the best surviving candidate".
- Result: with GPT-4o-mini on all 300 tasks, Structure 48.95 / 50.98 / 54.84 at K = 5 / 10 / 15 against 43.08 / 44.38 / 46.31 for direct question generation (Table 2); the order holds for four more backbones at K = 5 (Table 4) and over three seeds for Claude Opus 4.6 (Table 5). Removing cross-axis balancing costs 1.77 / 1.24 / 3.19 Structure points (Table 7).
- Assumptions: the user is a GPT-4o-mini proxy that answers from the reference program (Section 5, Appendix B); one reference per task; binary questions only.

## Reproducible here

- Free and local: the 300 tasks with plan.json references (in the MIT repository), the released Structure scorer (networkx, CPU), plan_to_spec, and the released generation prompts. Free local models through MLX on this Apple M4 Pro (48 GB). Measured preflight: one pool of 10 candidates from Qwen2.5-1.5B-Instruct (4-bit) takes 27.2 s; 5 of 10 parsed with the released parser plus one fence strip (FEASIBILITY.md).
- Not reproducible here: the paid backbones (GPT-4o-mini and four others) and the GPT-4o-mini proxy, so none of the reported values can be matched; ATD (not in the release); the v2 selection rule and the v2 F1 (not in the release: the released `dimension_aware_refinement` picks questions at random inside a 3:2:1 axis schedule, and `evaluate.py` scores attributes by embedding similarity, the v1 metric). A test of the v2 rule therefore needs a separate implementation from Appendix A, labelled as such.

## Weakness

1. The entropy ranking is never ablated against random selection. The text of v2 does not contain the word "random"; the ablations cover N and temperature (Table 6), cross-axis balancing (Table 7) and the output protocol (Table 12). The released code itself selects at random within an axis schedule, so whether entropy ranking matters is open on the paper's own artifact.
2. More than half of the Structure gain at K = 15 comes from the output step, not from the questions: Ours 54.84, Ours-BaselineOut 49.07, direct question generation 46.31 (Table 12). Questions add 2.76 points; returning a pool candidate adds 5.77.
3. SELECT is undefined. Algorithm 1 ends with `return SELECT(P, I, H)` and the text says "the best surviving candidate" without a criterion (Section 4, Appendix A).
4. No score is reported for Direct (K = 0), "the no-clarification reference" (Table 10 gives only its cost, 0.7k tokens and 1 s), so the gain of asking any question over asking none is not reported.
5. Measurement: the Structure score keeps the best edit path found within 30 seconds (Appendix C.3), so on large graphs it depends on machine speed; how often the timeout binds is not reported.
6. Reporting: Table 6 is stated as a 100-task sample (Appendix B), yet its default cell (64.69 / 32.31) equals the 300-task Claude Opus 4.6 row of Table 4. Figures 3 and 4 do not name the backbone or K.

## Prior work

- The paper's own ATD baseline (Kobalczyk et al. 2025, https://arxiv.org/abs/2502.04485) ranks questions by expected information gain over a question by solution grid; the paper compares against it but not against random choice.
- Random-selection controls exist in other domains: a text-to-SQL clarification paper reports exact match 35.3 for expected information gain against 31.6 for random selection and 26.9 with no interaction (https://dl.acm.org/doi/pdf/10.1145/3816891.3837728, read through search highlights only); Clarinet uses random question choice and information gain as baselines for book retrieval (https://arxiv.org/abs/2405.15784).
- Later work: the NSync paper (PACMSE 2026, https://dl.acm.org/doi/10.1145/3832121) cites Ambig-IaC; no later paper found in a 10-minute search tests entropy ranking against random selection on Ambig-IaC or on any IaC benchmark. Search details are in IDEAS.md.

## Outcomes

- Useful: on the same candidate pools and the same oracle, the v2 entropy rule returns specs with a higher Structure score than random disagreement selection by at least the pre-stated margin (support for the paper's mechanism), or a lower one by at least that margin (evidence against it).
- Tie: the paired difference lies inside the pre-stated equivalence margin with its 95% interval. That would say that, given a pool and a perfect structural oracle, the order of questions does not change the returned spec much, which points the paper's gain at the pool and the output step.
- Failure: pools too small or too uniform to tell policies apart (few tasks where the policies return different candidates), or parse failures large enough that the comparison rests on few tasks. Then the result is inconclusive and is reported as such.
