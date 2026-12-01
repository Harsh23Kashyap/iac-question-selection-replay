"""Check a case card exported by the study site against the site's data.json. Exit 0 only if every value matches."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
POLICIES = ("entropy_rr", "entropy_global", "random", "anchor", "pool_mean", "pool_best")


def site_data():
    for rel in ("website/dist/data.json", "website/public/data.json"):
        path = os.path.join(PKG, rel)
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                return rel, json.load(f)
    sys.exit("no website/dist/data.json or website/public/data.json; build the site first")


def main(path):
    with open(path, encoding="utf-8") as f:
        card = json.load(f)
    rel, data = site_data()
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append(f"{rel} does not match its own data_sha256")
    for key in ("schema", "package_version", "data_sha256", "claim_ids", "exported_at", "kind", "task", "a", "b", "difference_struct"):
        if key not in card:
            problems.append(f"missing field {key}")
    if problems:
        return problems, rel
    if card["schema"] != 1 or card["kind"] != "case card":
        problems.append("not a schema 1 case card")
    if card["package_version"] != data["package_version"] or card["data_sha256"] != data["data_sha256"]:
        problems.append("package version or data sha256 differs from the site data")
    known = {c["id"] for c in data["claims"]}
    if not card["claim_ids"] or not set(card["claim_ids"]) <= known:
        problems.append(f"unknown claim ids {sorted(set(card['claim_ids']) - known)}")
    case = next((c for c in data["cases"] if c["task"] == card["task"]), None)
    if case is None:
        return problems + [f"task {card['task']} is not a cohort task"], rel
    if card.get("prompt") != case["prompt"] or card.get("pool_size") != case["pool_size"]:
        problems.append("request text or pool size differs")
    if card["a"].get("policy") != "entropy_rr" or card["b"].get("policy") not in POLICIES[1:]:
        problems.append("policies must be entropy_rr against one other policy")
    for side in ("a", "b"):
        got = card[side]
        want = case.get(got.get("policy"), {})
        for k in ("struct", "f1", "asked", "selected", "trace"):
            if k in want or k in got:
                if got.get(k) != want.get(k):
                    problems.append(f"{side}.{k} differs from task {card['task']}")
    diff = round(case["entropy_rr"]["struct"] - case.get(card["b"].get("policy"), {}).get("struct", float("nan")), 4)
    if abs(card["difference_struct"] - diff) > 1e-9:
        problems.append(f"difference_struct {card['difference_struct']} != {diff}")
    return problems, rel


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: python3 tools/check_export.py <case-card.json>")
    problems, rel = main(sys.argv[1])
    for p in problems:
        print("FAIL", p)
    if problems:
        sys.exit(1)
    with open(sys.argv[1], encoding="utf-8") as f:
        card = json.load(f)
    print(f"export ok: task {card['task']}, {card['a']['policy']} minus {card['b']['policy']} = {card['difference_struct']:+.4f} Structure, matches {rel}")
