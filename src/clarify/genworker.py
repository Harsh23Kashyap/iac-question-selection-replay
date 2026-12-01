"""One expensive call: generate and store the candidate pool for one task. Refuses to overwrite its output.

python -m clarify.genworker --task 30 --out <path.json> [--model qwen25_15b]
"""
import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from clarify import generate, paths  # noqa: E402

PKG_INTEGRITY = os.path.abspath(os.path.join(paths.PKG, "..", "..", "toolkit"))
sys.path.insert(0, PKG_INTEGRITY)
from prt import integrity  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", type=int, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default="qwen25_15b")
    a = ap.parse_args()
    if os.path.exists(a.out):
        sys.exit(f"refusing to overwrite {a.out}")
    prompt = open(os.path.join(paths.task_dir(a.task), "prompt.txt"), encoding="utf-8").read().strip()
    t0 = time.perf_counter()
    g = generate.Generator(a.model)
    t1 = time.perf_counter()
    seed = 1000 + a.task
    texts = g.pool(prompt, seed=seed)
    t2 = time.perf_counter()
    rec = {"task": a.task, "model": a.model, "model_dir": paths.MODELS[a.model], "seed": seed, "n": generate.N,
           "t_div": generate.T_DIV, "max_tokens": generate.MAX_TOKENS, "prompt_file_sha256": g.prompt_sha,
           "load_s": round(t1 - t0, 3), "gen_s": round(t2 - t1, 3), "texts": texts}
    with integrity.open_new(a.out) as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"task": a.task, "gen_s": rec["gen_s"]}))


if __name__ == "__main__":
    main()
