"""Compare every field in dist/data.json back to claims.json, results/ and the saved prompts. Exit 1 on any difference."""
import ast
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")
PROMPTS = os.path.join(os.path.dirname(__file__), "cohort_prompts.json")
POLICIES = ("anchor", "entropy_rr", "entropy_global", "random", "pool_mean", "pool_best")


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def main():
    with open(DIST, encoding="utf-8") as f:
        data = json.load(f)
    problems = []
    stored = data.pop("data_sha256")
    if hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest() != stored:
        problems.append("data_sha256 does not match the body")

    with open(os.path.join(PKG, "claims.json")) as f:
        claims = {c["id"]: c for c in json.load(f)["claims"]}
    if [c["id"] for c in data["claims"]] != list(claims):
        problems.append("claim ids or their order differ from claims.json")
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src or any(src[k] != c[k] for k in ("text", "label", "display_values")):
            problems.append(f"claim {c['id']} differs from claims.json")

    outcomes = os.path.join(PKG, "results", "extension", "outcomes.jsonl")
    analysis_path = os.path.join(PKG, "results", "extension", "analysis.json")
    if data["provenance"]["outcomes_sha256"] != sha256(outcomes) or data["provenance"]["analysis_sha256"] != sha256(analysis_path):
        problems.append("provenance hashes differ from results/extension")
    with open(analysis_path) as f:
        analysis = json.load(f)
    for k, v in data["primary"].items():
        if analysis["primary"][k] != v:
            problems.append(f"primary.{k} differs from analysis.json")

    with open(outcomes) as f:
        rows = {r["task"]: r for r in (json.loads(line) for line in f if line.strip())}
    with open(PROMPTS, encoding="utf-8") as f:
        prompts = json.load(f)["prompts"]
    if sorted(c["task"] for c in data["cases"]) != sorted(rows) or len(data["cases"]) != len(rows):
        problems.append("case list differs from outcomes.jsonl")
    if data["saved_task"] not in rows:
        problems.append("saved task is not a cohort task")
    for case in data["cases"]:
        t = case["task"]
        row = rows.get(t)
        if row is None:
            continue
        if case["prompt"] != prompts[str(t)]["text"]:
            problems.append(f"task {t}: prompt differs from cohort_prompts.json")
        for k in ("pool_size", "nonempty", "anchor_in_pool"):
            if case[k] != row[k]:
                problems.append(f"task {t}: {k} differs")
        for name in POLICIES:
            src, got = row[name], case[name]
            for k in ("struct", "f1"):
                if round(src[k], 4) != got[k]:
                    problems.append(f"task {t}: {name}.{k} differs")
            if name in ("entropy_rr", "entropy_global", "random"):
                for k in ("asked", "selected", "anchor_kept"):
                    if src[k] != got[k]:
                        problems.append(f"task {t}: {name}.{k} differs")
            if name in ("entropy_rr", "entropy_global"):
                want = [{"axis": q["axis"], "key": [ast.literal_eval(q["key"])] if q["axis"] == "resource" else list(ast.literal_eval(q["key"])),
                         "H": q["H"], "yes": q["yes"], "alive": q["alive"]} for q in src["trace"]]
                if want != got["trace"]:
                    problems.append(f"task {t}: {name}.trace differs")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS", f"({len(data['claims'])} claims, {len(data['cases'])} cases)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
