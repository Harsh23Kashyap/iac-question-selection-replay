"""Feasibility preflight: time one candidate pool (N=10) on one development task. Prints timing and parse counts only."""
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from clarify import generate, paths  # noqa: E402
from clarify.spec import parse_spec  # noqa: E402

task = int(sys.argv[1]) if len(sys.argv) > 1 else 0
t0 = time.perf_counter()
g = generate.Generator("qwen25_15b")
t1 = time.perf_counter()
prompt = open(os.path.join(paths.task_dir(task), "prompt.txt")).read().strip()
texts = g.pool(prompt, seed=1000 + task)
t2 = time.perf_counter()
parsed = [parse_spec(t) for t in texts]
print(json.dumps({"task": task, "load_s": round(t1 - t0, 2), "pool_s": round(t2 - t1, 2),
                  "chars": [len(t) for t in texts], "parsed_nonempty": sum(1 for s, _ in parsed if s["resources"]),
                  "fence_stripped": sum(1 for _, f in parsed if f)}))
