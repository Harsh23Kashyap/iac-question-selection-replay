# Environment

Apple silicon Mac (MLX uses Metal), Python 3.13 through uv. No Docker, no paid service, no account.

## Fresh machine setup

```sh
# 1. Code and data: the released Ambig-IaC repository (MIT) at the pinned commit, inside the package
git clone https://github.com/agent4ops/ambig-iac private/src-clone/ambig-iac
git -C private/src-clone/ambig-iac checkout 25a5e29326a48fc76dad5d613477d65bf9e52084

# 2. Python environment from the lockfile (wheels only)
cd environment
export UV_CACHE_DIR=<any cache directory>
uv sync --frozen --python 3.13
cd ..

# 3. Model: mlx-community/Qwen2.5-1.5B-Instruct-4bit at commit 8b403126fc14f14cfc99bb4cfa72ecbc129ea677,
#    placed in $STUDY_CACHE/models/mlx-community/Qwen2.5-1.5B-Instruct-4bit/<commit>/
#    (STUDY_CACHE defaults to ../../cache from the package root). Check every file against inputs.lock.json.

# 4. Tests
environment/.venv/bin/python -m pytest -q tests
```

- `pyproject.toml` pins the direct dependencies; `uv.lock` pins all 46 resolved packages with hashes.
- `inputs.lock.json` pins the model files, the eight released source files used, and a digest over the 300 `plan.json` and `prompt.txt` files.
- The code imports the released `evaluate.py` and `src/spec_converter.py` from the clone (`src/clarify/paths.py`), so step 1 is required.
- Every heavy command in this package was run as `cd <professor-research>/toolkit && python3 -m prt heavy -- <command>`.
