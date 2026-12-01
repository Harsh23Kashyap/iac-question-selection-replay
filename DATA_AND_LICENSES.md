# Data and licenses

## Data

- Ambig-IaC tasks and reference programs: https://github.com/agent4ops/ambig-iac at commit 25a5e29326a48fc76dad5d613477d65bf9e52084, MIT License, Copyright (c) 2026 agent4ops. Cloned into `private/src-clone/ambig-iac`, which is not part of the public release; `environment/inputs.lock.json` pins a digest over the 300 `plan.json` and `prompt.txt` files and the eight released source files the code imports. The site quotes the `prompt.txt` request of each of the 100 cohort tasks (`website/build/cohort_prompts.json`).
- IaC-Eval, the source of the Ambig-IaC tasks: https://huggingface.co/datasets/autoiac-project/iac-eval, revision 4a4e68a48d1d2bf3cb553a0afbcd173e1b519ff8, CC BY 4.0. Not downloaded by this study; credited because Ambig-IaC derives from it.
- Model: mlx-community/Qwen2.5-1.5B-Instruct-4bit at commit 8b403126fc14f14cfc99bb4cfa72ecbc129ea677, Apache 2.0 (model card tag). Downloaded into a cache outside the package; every file is pinned by sha256 in `environment/inputs.lock.json`. No model weights are included.
- No personal data. The generated pools hold model text only.

## Our code and outputs

Everything written for this study (`src/`, `scripts/`, `tests/`, `validate/`, `tools/`, `website/` source, the results and the text files) is under the MIT License in `LICENSE`.

## Dependencies

Python, pinned in `environment/uv.lock` (46 packages, Python 3.13), with the licenses their installed metadata gives:
- mlx 0.32.5: MIT
- mlx-lm 0.32.2: MIT
- networkx 3.6.1: BSD-3-Clause
- numpy 2.4.3: BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0
- scipy 1.18.1: BSD-3-Clause
- pytest 9.2.0: MIT
- transformers and huggingface_hub (pulled in by mlx-lm): Apache 2.0

Site, pinned in `website/package-lock.json`: Vite (MIT), TypeScript (Apache 2.0), `@fontsource/fira-sans` and `@fontsource/fira-mono` 5.3.0 (fonts under the SIL Open Font License 1.1). Details in `THIRD_PARTY_NOTICES.md`.

## Not included

- The Ambig-IaC clone, the paper PDF and reading notes (`private/`).
- Model weights and the uv and npm caches.
- `environment/.venv`, `rerun/.venv` and `website/node_modules`.
