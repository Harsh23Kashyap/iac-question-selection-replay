# Paper selection: Ang Chen (University of Michigan)

Checked 2026-12-01. Sources: his publications page (https://web.eecs.umich.edu/~chenang/pubs.html), the arXiv API (author query "Ang Chen", 50 newest entries, filtered to papers with his usual co-authors), Crossref, page 1 of each paper, the GitHub API and the LICENSE file of every released repository, and the Hugging Face API for datasets. Local copies of every page and PDF are kept outside the public release.

No paper that the professor named or offered is on record for this package.

Rules for this package: CPU-only Apple laptop (Apple silicon; free local model runtimes may use its GPU through Metal), free tools, no Docker, no paid APIs, no cloud accounts, a working-disk budget of a few GB. Feasibility gate fields: authorship, access, artifact, data, compute fit, scale. Substance scores: scientific value /30, centrality /25, headroom /20, scale invariance /15, application and fit /10.

## 1. Interactive Clarification for Cloud Infrastructure-as-Code Synthesis (chosen)

- Venue, year: arXiv preprint 2604.02382, v1 2026-04-01, v2 2026-08-29 (the PDF header says "Preprint."). The v2 PDF has 23 pages.
- Authors: Zhenning Yang, Kaden Gruizenga, Tongyuan Miao, Patrick Tser Jern Kon (University of Michigan), Hui Guan, Andrew Barto (University of Massachusetts Amherst), Ang Chen (University of Michigan). He is author 7 of 7 in the arXiv metadata and in the README's BibTeX entry; page 1 groups authors by institution. Zhenning Yang and Patrick Kon are current PhD students on his homepage.
- Open access: https://arxiv.org/pdf/2604.02382v2; project page https://zyang37.github.io/ambig-iac.github.io/
- Code: https://github.com/agent4ops/ambig-iac, commit 25a5e29 (2026-09-01). LICENSE read: "MIT License, Copyright (c) 2026 agent4ops". Python 3.13 or newer, `uv.lock`, pip packages only (networkx, numpy, openai, pydot, rich, scikit-learn, sentence-transformers, matplotlib). 5,299 lines of Python outside the dataset.
- Data: the Ambig-IaC benchmark ships in the repository, 300 task folders, each with prompt.txt, prompt_original.txt, intent.txt, main.tf, plan.json and checks.rego (counted locally from the Git tree: 2,101 dataset files). Hugging Face mirror `znyang/ambig-iac` (revision 9642969), card license MIT. The ground truth is computed from the stored plan.json, so evaluation needs no Terraform run and no cloud account.
- Ethics and data governance: no human participants in the data I would use; the benchmark holds Terraform programs and natural-language requests.
- Gate: authorship pass; access pass; artifact pass; data pass; compute fit conditional. The released LLM wrapper calls Azure OpenAI only (`openai.AzureOpenAI` in `src/utils/llm.py`), and the paper's backbones (GPT-4o-mini and four others) are paid hosted models. A local run needs a free local model behind an OpenAI-compatible endpoint (MLX through pip, or Ollama) and a small change to the wrapper. The evaluation part (networkx graph edit distance, the all-MiniLM-L6-v2 sentence embedding model of about 90 MB) runs on a CPU. Local runtime: unmeasured (unrun). Scale: scores are per task and the question budget K is a parameter, so a task subset and a smaller K keep the paper's comparison (direct generation against clarification methods) task by task. Whether the gain still shows with a 1.5B to 2B parameter local backbone is unknown; that is the main risk.
- Found while reading the code (stage 3): the released code is older than the v2 paper. Its Python files were last changed on 2026-04-05, four days after v1. The released `dimension_aware_refinement` method picks questions at random within a dimension schedule weighted 3:2:1, uses template questions, and regenerates the final spec from the clarified intent; it has no entropy ranking, no entropy floor, no five-item shortlist and no best-surviving-candidate output, all of which v2 describes (Algorithm 1, Appendix A). The released `evaluate.py` scores attributes by embedding similarity (the v1 metric), not by the exact-match Res+Attr F1 behind the v2 tables. No per-task outputs are released. A test of the v2 method therefore needs a separate implementation from the appendix text, labelled as such.
- Scores: scientific value 23, centrality 24, headroom 17, scale invariance 9, application and fit 10. Total 83/100. The code finding lowers fidelity to the published numbers but adds headroom (the paper's metric and selection rule can be checked independently of model quality), so the total stays as scored.

## 2. IaC-Eval: A Code Generation Benchmark for Cloud Infrastructure-as-Code Programs

- Venue, year: NeurIPS 2024 (listed on his publications page; the homepage links the NeurIPS 2024 poster page). PDF at https://www.cs-pk.com/neurips24-iac-eval.pdf (19 pages), linked from the repository README.
- Authors: 14; Ang Chen is author 11 of 14. Page 1: University of Michigan for all but Myungjin Lee (Cisco Research). First author Patrick Tser Jern Kon is his PhD student.
- Code: https://github.com/autoiac-project/iac-eval, commit b75a90b (2024-12-12). LICENSE.txt read: "MIT License, Copyright (c) 2024 autoiac-project".
- Data: Hugging Face `autoiac-project/iac-eval` (revision 4a4e68a), card license CC BY 4.0, 458 questions per the README.
- Gate: authorship pass; access pass; artifact pass; data pass; compute fit partial. The README asks for the Terraform and OPA binaries (not pip or npm), "install AWS CLI and setup credentials", and API keys for OpenAI, Google and Replicate (MagiCoder ran on a SageMaker endpoint). That needs an AWS account with credentials, which this package does not use; a plan run with dummy credentials may fail on data sources (untested). Scale: pass@1 is per task, so a subset works.
- Scores: scientific value 25, centrality 20, headroom 14, scale invariance 9, application and fit 9. Total 77/100.

## 3. Unearthing Semantic Checks for Cloud Infrastructure-as-Code Programs (Zodiac)

- Venue, year: SOSP 2024, pages 574 to 589, DOI https://doi.org/10.1145/3694715.3695974
- Authors: Yiming Qiu, Patrick Tser Jern Kon, Ryan Beckett, Ang Chen. He is author 4 of 4; Crossref gives University of Michigan for him and Microsoft for Ryan Beckett.
- Code: https://github.com/824728350/Zodiac, commit a204ace. LICENSE read: Apache License 2.0. The minimal example data repository https://github.com/824728350/ZodiacAE reports no license.
- Gate: authorship pass; access not checked (ACM page, no PDF fetched); artifact pass for code; compute fit fail. The README recommends "more than 32G memory and 20 CPUs", Ubuntu 20.04 and a sudo install of Terraform, the Azure provider, OPA and Z3; crawling "may take 10+ hours"; validation "actually perform[s] deployment based testing by interacting with cloud providers" with an Azure subscription.
- Scores: scientific value 26, centrality 22, headroom 10, scale invariance 6, application and fit 8. Total 72/100. Gate failed.

## 4. Automated Synthesis of Cloud Emulators (CloudEmu)

- Venue, year: arXiv 2608.23842 v1, 2026-08-24, "Under review" (14 pages).
- Authors: Archit Bhatnagar, Zhenning Yang (University of Michigan), Sarah McClure (UC Berkeley), Yiming Qiu (The University of Hong Kong), Sylvia Ratnasamy (UC Berkeley), Ang Chen (University of Michigan). He is author 6 of 6.
- Code and data: none linked. The only GitHub link in the text is a third-party emulator (floci-io/floci). The method uses the real AWS and GCP clouds as the test oracle.
- Gate: authorship pass; access pass; artifact fail; compute fit fail (real cloud oracle, hosted LLMs).
- Scores: scientific value 24, centrality 23, headroom 8, scale invariance 5, application and fit 9. Total 69/100. Gate failed.

## 5. Cloud Infrastructure Management in the Age of AI Agents

- Venue, year: ACM SIGOPS Operating Systems Review, issued 2025-08-04, DOI https://doi.org/10.1145/3759441.3759443; arXiv 2506.12270 v1 (8 pages).
- Authors: 9; Ang Chen is author 9 of 9 (University of Michigan in Crossref); Martin Casado is at Andreessen Horowitz.
- Code and data: no link in the text. The paper is a vision paper with a preliminary study in which agents act on cloud tasks through SDK, CLI, IaC and web interfaces.
- Gate: authorship pass; access pass; artifact fail; compute fit fail (real cloud accounts and hosted LLMs).
- Scores: scientific value 18, centrality 23, headroom 6, scale invariance 3, application and fit 9. Total 59/100. Gate failed.

## 6. The Three Faces of Networking

- Venue, year: CoNEXT 2025 proceedings, issued 2025-11-30 (Crossref), DOI https://doi.org/10.1145/3765515.3774937
- Authors: Ang Chen alone, CSE, University of Michigan.
- Crossref lists it as a one-page proceedings item (pages 1 to 1) with no abstract. I did not fetch a PDF, and no artifact is on record.
- Gate: authorship pass; access unverified; artifact fail (no computational part on record).
- Scores: scientific value 12, centrality 20, headroom 2, scale invariance 1, application and fit 6. Total 41/100. Gate failed.

## 7. SQUiD: Synthesizing Relational Databases from Unstructured Text

- Venue, year: EMNLP 2025 (publications page); arXiv 2505.19025 v2 (24 pages).
- Authors: Mushtari Sadia, Zhenning Yang, Yunming Xiao, Ang Chen, Amrita Roy Chowdhury, all University of Michigan. He is author 4 of 5.
- Code: https://github.com/Mushtari-Sadia/SQUiD, commit 46d6452. LICENSE, LICENSE.md, LICENSE.txt and COPYING at the root return HTTP 404, and GitHub reports no license, so the code and its bundled datasets count as unlicensed and could be used only in `private/`.
- Gate: authorship pass; access pass; artifact unlicensed; compute fit conditional (hosted LLMs in the paper; a local model would be a substitution).
- Scores: scientific value 21, centrality 15, headroom 12, scale invariance 8, application and fit 5. Total 61/100.

## 8. SpotProxy: Rediscovering the Cloud for Censorship Circumvention

- Venue, year: USENIX Security 2024, pages 2653 to 2670. PDF https://www.cs-pk.com/sec24-spotproxy-final.pdf (18 pages).
- Authors: Patrick Tser Jern Kon, Sina Kamali, Jinyu Pei, Diogo Barradas, Ang Chen, Micah Sherr, Moti Yung. He is author 5 of 7 (University of Michigan on page 1). The homepage lists SpotProxy under "Older projects".
- Code: https://github.com/spotproxy-project/spotproxy, commit 1cb62b9. LICENSE read: "MIT License, Copyright (c) 2024 spotproxy-project". The README reports USENIX "Artifact Functional" and "Artifact Available" badges.
- Data: the censor simulation is synthetic. The historical cost analysis pulls AWS Spot price history through the AWS API and needs an AWS account.
- Gate: authorship pass; access pass; artifact pass; compute fit pass for the censor simulation only (Django and pinned pip requirements; the README says it "should take a few minutes only to complete"; its Dockerfile is a python:3.11 image plus pip, so a virtual environment can stand in for Docker). The cost analysis (AWS account) and the proxy migration experiments (real cloud VMs) fail the gate.
- Scores: scientific value 22, centrality 14, headroom 12, scale invariance 12, application and fit 5. Total 65/100.

## 9. Curie: Toward Rigorous and Automated Scientific Experimentation with AI Agents

- Venue, year: arXiv 2502.16069 v2, 2025 (21 pages).
- Authors: 10; Ang Chen is author 10 of 10. Page 1 gives him affiliation 1 (University of Michigan); Jayanth Srinivasa and Myungjin Lee carry affiliation 2 (Cisco Systems).
- Code: https://github.com/Just-Curieous/Curie, commit db1b1f5. LICENSE read: Apache License 2.0.
- Gate: authorship pass; access pass; artifact pass; compute fit fail (agents run experiments inside Docker containers and call hosted LLMs).
- Scores: scientific value 22, centrality 21, headroom 8, scale invariance 4, application and fit 6. Total 61/100. Gate failed.

## 10. Automated Cloud Infrastructure-as-Code Reconciliation with AI Agents (NSync)

- Venue, year: arXiv 2510.20211 v1, 2025-10-23 (38 pages).
- Authors: Zhenning Yang (University of Michigan), Hui Guan, Victor Nicolet, Brandon Paulsen, Joey Dodds, Daniel Kroening (Amazon Web Services), Ang Chen (University of Michigan). He is author 7 of 7.
- Code and data: the paper says "We have built NSync in an agentic framework and will release it in open source." No repository is linked.
- Gate: authorship pass; access pass; artifact fail; compute fit fail (drift is injected into real cloud deployments; hosted LLMs).
- Scores: scientific value 23, centrality 22, headroom 6, scale invariance 4, application and fit 8. Total 63/100. Gate failed.

## Why the winner won

Candidate 1 is selected. It has the highest substance score (83) among papers that pass or conditionally pass the gate, and it sits at the center of the "Cloud AIOps" project on his homepage: two of his current PhD students are on it, he is the senior author, and it is from 2026. It is also the closest match to the applicant's stated interest (LLMs for infrastructure-as-code). Its code is MIT-licensed pip code with a lockfile, and its 300-task benchmark ships in the repository with precomputed plan.json files, so evaluation needs neither Terraform nor a cloud account.

IaC-Eval (77) is the runner-up. It needs prebuilt Terraform and OPA binaries, AWS credentials and hosted model keys, which makes it heavier to run here than candidate 1. SpotProxy has the most CPU-friendly experiment (a pip-based simulation that runs in minutes), but its value for this professor is lower (65): it is an older project of his, and only its simulation passes the gate.

What the choice does not settle: the paper's numbers come from paid hosted models, and the released code implements an earlier variant of the method and attribute metric than the one behind the v2 tables. A run here can test the direction of the paper's comparisons with a free local backbone and check the metric and selection rule on their own; it cannot match the reported values. The local runtime is unmeasured (unrun) and is the first thing the feasibility stage has to measure.
