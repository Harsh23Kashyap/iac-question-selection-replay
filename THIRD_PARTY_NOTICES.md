# Third-party notices

## Unslop (design review checklist)

Unslop by Damir Sokolovsky (https://x.com/heydamir, https://heydamir.design/unslop), licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Commit 620163e of the copy kept in the toolkit. Its `SKILL.md` and `references/signs.md` were used as the checklist for the site's design review in `website/UNSLOP_REVIEW.md`. No Unslop text, code or image is copied into the site.

## Fira Sans and Fira Mono (bundled fonts)

The site bundles the latin subsets of Fira Sans (weights 400, 500, 600) and Fira Mono (weight 400) through the Fontsource packages `@fontsource/fira-sans` 5.3.0 and `@fontsource/fira-mono` 5.3.0. The fonts are licensed under the SIL Open Font License 1.1 (https://openfontlicense.org); the license text ships in each package's `LICENSE` file under `website/node_modules/@fontsource/`, and its copyright header names Google Inc.

## Ambig-IaC (code and benchmark)

https://github.com/agent4ops/ambig-iac, commit 25a5e29326a48fc76dad5d613477d65bf9e52084. MIT License, Copyright (c) 2026 agent4ops. The site quotes the `prompt.txt` request of each of the 100 cohort tasks (`website/build/cohort_prompts.json`, `website/dist/data.json`); the sealed run imports released files listed in `results/freeze.json`.

## IaC-Eval (source of the Ambig-IaC tasks)

https://huggingface.co/datasets/autoiac-project/iac-eval, revision 4a4e68a48d1d2bf3cb553a0afbcd173e1b519ff8. CC BY 4.0. Ambig-IaC's tasks derive from IaC-Eval; the requests quoted on the site were rewritten by the Ambig-IaC authors.

## Build tools

Vite (MIT, Copyright (c) 2019-present, VoidZero Inc. and Vite contributors) builds the site and adds its small module-preload helper to the bundle in `website/dist/assets/`. TypeScript (Apache 2.0) only type-checks the source and ships nothing.

## Model and Python packages (used to produce the results, not shipped)

The candidate pools were generated with mlx-community/Qwen2.5-1.5B-Instruct-4bit at commit 8b403126fc14f14cfc99bb4cfa72ecbc129ea677 (Apache 2.0, model card tag) through mlx 0.32.5 and mlx-lm 0.32.2 (MIT). Scoring and analysis use networkx 3.6.1 (BSD-3-Clause), numpy 2.4.3 and scipy 1.18.1 (BSD-3-Clause); the tests use pytest 9.2.0 (MIT). None of these files is included; `environment/uv.lock` and `environment/inputs.lock.json` pin them. The full list is in `DATA_AND_LICENSES.md`.
