"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import ast
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
PROMPTS = os.path.join(os.path.dirname(__file__), "cohort_prompts.json")
DATASET = os.path.join(PKG, "private", "src-clone", "ambig-iac", "datasets", "ambig-iac")
POOLS_KEY = "results/extension/pools (100 files, sha256 of the sorted name-hash list)"
POLICIES = ("anchor", "entropy_rr", "entropy_global", "random", "pool_mean", "pool_best")
SAVED_TASK = 1


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def pools_digest():
    pools = os.path.join(PKG, "results", "extension", "pools")
    return hashlib.sha256("".join(f"{n} {sha256(os.path.join(pools, n))}\n" for n in sorted(os.listdir(pools))).encode()).hexdigest()


def check_validations():
    validations = sorted(f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json"))
    assert validations, "no validation results"
    for name in validations:
        with open(os.path.join(PKG, "results", name)) as f:
            rec = json.load(f)
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            got = pools_digest() if rel == POOLS_KEY else sha256(os.path.join(PKG, rel))
            assert got == digest, f"{rel} changed after {name}"
    with open(os.path.join(PKG, "results", "rerun.json")) as f:
        rerun = json.load(f)
    assert rerun["matched"] is True and rerun["differences"] in (0, []), "clean rerun did not match"
    return validations


def dataset_prompts(tasks):
    """Prompts come from the digest-checked dataset when the clone is present; otherwise from the saved extract."""
    if os.path.isdir(DATASET):
        with open(os.path.join(PKG, "environment", "inputs.lock.json")) as f:
            want = json.load(f)["data"]["digest"]
        lines = [f"{t}/{n} {sha256(os.path.join(DATASET, str(t), n))}" for t in range(300) for n in ("plan.json", "prompt.txt")]
        assert want in (hashlib.sha256("\n".join(lines).encode()).hexdigest(),
                        hashlib.sha256("".join(x + "\n" for x in lines).encode()).hexdigest()), "dataset digest changed"
        prompts = {}
        for t in tasks:
            path = os.path.join(DATASET, str(t), "prompt.txt")
            with open(path, encoding="utf-8") as f:
                prompts[str(t)] = {"text": f.read().strip(), "sha256": sha256(path)}
        with open(PROMPTS, "w", encoding="utf-8") as f:
            json.dump({"source": "Ambig-IaC datasets/ambig-iac/<task>/prompt.txt at commit 25a5e29", "prompts": prompts}, f, indent=1, ensure_ascii=False)
            f.write("\n")
    with open(PROMPTS, encoding="utf-8") as f:
        prompts = json.load(f)["prompts"]
    assert all(str(t) in prompts for t in tasks), "a cohort task has no saved prompt"
    return {t: prompts[str(t)]["text"] for t in tasks}


def r4(x):
    """Scores are shown to 3 decimals; the projection keeps 4, and check_projection.py compares the rounding back."""
    return round(x, 4)


def question_key(axis, raw):
    key = ast.literal_eval(raw)
    return [key] if axis == "resource" else list(key)


def project_case(row, prompt):
    case = {"task": row["task"], "prompt": prompt, "pool_size": row["pool_size"], "nonempty": row["nonempty"],
            "anchor_in_pool": row["anchor_in_pool"]}
    for name in POLICIES:
        src = row[name]
        out = {"struct": r4(src["struct"]), "f1": r4(src["f1"])}
        if name in ("entropy_rr", "entropy_global", "random"):
            out.update({"asked": src["asked"], "selected": src["selected"], "anchor_kept": src["anchor_kept"]})
        if name in ("entropy_rr", "entropy_global"):
            out["trace"] = [{"axis": q["axis"], "key": question_key(q["axis"], q["key"]), "H": q["H"], "yes": q["yes"], "alive": q["alive"]}
                            for q in src["trace"]]
        case[name] = out
    return case


def main():
    validations = check_validations()
    with open(os.path.join(PKG, "claims.json")) as f:
        claims = json.load(f)["claims"]
    with open(os.path.join(PKG, "results", "extension", "outcomes.jsonl")) as f:
        rows = [json.loads(line) for line in f if line.strip()]
    with open(os.path.join(PKG, "results", "extension", "analysis.json")) as f:
        analysis = json.load(f)
    prompts = dataset_prompts([r["task"] for r in rows])
    data = {"schema": 1, "package_version": "1.0.0",
            "claims": [{k: c[k] for k in ("id", "text", "label", "display_values")} for c in claims],
            "provenance": {"outcomes_sha256": sha256(os.path.join(PKG, "results", "extension", "outcomes.jsonl")),
                           "analysis_sha256": sha256(os.path.join(PKG, "results", "extension", "analysis.json")),
                           "validations": validations, "rerun_matched": True},
            "primary": {k: analysis["primary"][k] for k in ("a", "b", "key", "n", "mean", "ci95", "discordant", "decision")},
            "saved_task": SAVED_TASK,
            "cases": [project_case(r, prompts[r["task"]]) for r in rows]}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, separators=(",", ":"), ensure_ascii=False)
    print("wrote", os.path.relpath(OUT, PKG), os.path.getsize(OUT), "bytes,", len(data["cases"]), "cases")


if __name__ == "__main__":
    main()
