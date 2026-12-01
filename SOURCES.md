# Sources

All sources were fetched on 2026-12-01 unless a line says otherwise. Downloaded PDFs and page copies stay out of the public release; this file lists where each one came from.

## Chosen paper and its artifact

| Source | URL | Version or commit | License | Used for |
|---|---|---|---|---|
| Interactive Clarification for Cloud Infrastructure-as-Code Synthesis (Yang, Gruizenga, Miao, Kon, Guan, Barto, Chen) | https://arxiv.org/abs/2604.02382 | arXiv v2, 2026-08-29, 23 pages, PDF sha256 2c4ca7f8d66ed6b24a6ce328b9094de6e4fb18749b4dd72c39e886820beed33e | arXiv non-exclusive distribution license 1.0 (not redistributable here) | Read in full: method, evaluation, limitations, every reported number |
| Same paper, first version (title "Ambig-IaC: Multi-level Disambiguation for Interactive Cloud Infrastructure-as-Code Synthesis") | https://arxiv.org/abs/2604.02382v1 | arXiv v1, 2026-04-01, 12 pages, PDF sha256 e42a92acafff0de12ccdecaccadc83fe0409041cf3c744b9580fa6e5c10cbc0e | arXiv license as listed on its page (not checked separately) | Method and metric text only, to date the released code; not read in full |
| Ambig-IaC code and benchmark | https://github.com/agent4ops/ambig-iac | commit 25a5e29326a48fc76dad5d613477d65bf9e52084 (2026-09-01); Python files last changed in 7da490d (2026-04-05) | MIT (LICENSE file read: "MIT License, Copyright (c) 2026 agent4ops") | 3,040 lines of code read (see READ_COVERAGE.json); 300 task folders counted |
| Ambig-IaC dataset mirror | https://huggingface.co/datasets/znyang/ambig-iac | revision 96429693e7164b024333e6d02f8c6b2d017e4ecb | MIT (dataset card) | License check only |
| Ambig-IaC project page | https://zyang37.github.io/ambig-iac.github.io/ | fetched 2026-12-01 | footer: website under CC BY-SA 4.0; page metadata (JSON-LD) says CC BY 4.0 | Links to code and data |
| IaC-Eval dataset (source of the 300 tasks, per the paper) | https://huggingface.co/datasets/autoiac-project/iac-eval | revision 4a4e68a48d1d2bf3cb553a0afbcd173e1b519ff8 | CC BY 4.0 (dataset card) | License of the upstream data; attribution owed if tasks are reused |

## Candidate screening (used for SELECTION.md)

| Source | URL | Version or commit | License | Used for |
|---|---|---|---|---|
| arXiv API, author query "Ang Chen" | https://export.arxiv.org/api/query?search_query=au:%22Ang%20Chen%22 | 50 newest entries | metadata | Finding 2025 and 2026 preprints |
| Crossref API | https://api.crossref.org/works/10.1145/3765515.3774937, /10.1145/3759441.3759443, /10.1145/3694715.3695974 | fetched 2026-12-01 | metadata | Authors, affiliations, venues, dates |
| OpenAlex author search | https://api.openalex.org/authors?search=Ang%20Chen | fetched 2026-12-01 | CC0 metadata | Consulted; split author records, not relied on |
| GitHub REST API | https://api.github.com/ | fetched 2026-12-01 | metadata | Repository licenses, trees, head commits, repository search |
| IaC-Eval paper | https://www.cs-pk.com/neurips24-iac-eval.pdf | 19 pages | not stated on the PDF | Page 1 authors and affiliations, code link |
| IaC-Eval code | https://github.com/autoiac-project/iac-eval | b75a90b32a9733b17b12cf82535121793cb228e5 | MIT (LICENSE.txt read) | README and evaluation README: requirements |
| SpotProxy paper | https://www.cs-pk.com/sec24-spotproxy-final.pdf | 18 pages | not stated on the PDF | Page 1 authors and affiliations |
| SpotProxy code | https://github.com/spotproxy-project/spotproxy | 1cb62b9329a6da39703085153fe434a7e4d64ff1 | MIT (LICENSE read) | README, simulation and cost-analysis docs |
| Zodiac code | https://github.com/824728350/Zodiac | a204ace4c8b34f7041808248a0161ca7850f9446 | Apache 2.0 (LICENSE read) | README: hardware, cloud and runtime requirements |
| ZodiacAE | https://github.com/824728350/ZodiacAE | not cloned | none reported by GitHub | Noted as unlicensed |
| Curie code | https://github.com/Just-Curieous/Curie | db1b1f56159b591515f77e03c55bf473d5c1c201 | Apache 2.0 (LICENSE read) | License and layout only |
| SQUiD code | https://github.com/Mushtari-Sadia/SQUiD | 46d64529e4dec4dedb1a15c80785a246677fdf3a | none (LICENSE, LICENSE.md, LICENSE.txt, COPYING return HTTP 404) | Noted as unlicensed |
| arXiv PDFs, page 1 and code statements | https://arxiv.org/abs/2608.23842 (v1), /2506.12270 (v1), /2505.19025 (v2), /2502.16069 (v2), /2510.20211 (v1) | versions as listed | arXiv licenses (not checked one by one) | Authors, affiliations, code availability |
| arXiv PDFs screened and not listed as candidates | https://arxiv.org/abs/2608.07289 (v1), /2609.14745 (v1) | versions as listed | not checked | Code availability: none released ("We will release SolVRT in open source"; no code link in 2609.14745) |
