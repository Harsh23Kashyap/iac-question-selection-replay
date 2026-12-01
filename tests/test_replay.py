import json
import os
import sys

import pytest

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))

from clarify import analysis, cohort, replay  # noqa: E402
from clarify.score import reference_spec, res_attr_f1, structure  # noqa: E402
from clarify.spec import parse_spec  # noqa: E402


def spec(res, topo=None, attrs=None):
    return {"resources": res, "topology": topo or {}, "attributes": attrs or {}}


def test_entropy_floor_values():
    assert replay.entropy([5, 5]) == pytest.approx(1.0)
    assert replay.entropy([1, 9]) < replay.THETA < replay.entropy([2, 8])


def test_parse_fence_singleton_and_recovery():
    s, how = parse_spec('```json\n{"resources": {"v": ["aws_vpc.v"]}}\n```')
    assert how is True and s["resources"] == {"v": "aws_vpc.v"}
    s, how = parse_spec('Here it is: {"resources": {"b": "aws_s3_bucket.b"}} done')
    assert how == "recovered" and s["resources"] == {"b": "aws_s3_bucket.b"}
    s, how = parse_spec("not json")
    assert s["resources"] == {}


def test_disagreements_entropy_rule_and_pruning():
    pool = [spec({"v": "aws_vpc.v"}),
            spec({"v": "aws_vpc.v", "n": "aws_nat_gateway.n"}),
            spec({"v": "aws_vpc.v", "n": "aws_nat_gateway.n", "s": "aws_subnet.s"}, {"s": ["v"]}),
            spec({"b": "aws_s3_bucket.b"})]
    ds = replay.disagreements(pool, [0, 1, 2, 3])
    axes = {d["axis"] for d in ds}
    assert axes == {"resource", "topology"}
    ref = spec({"v": "aws_vpc.v", "n": "aws_nat_gateway.n"})
    idx, asked, trace, alive = replay.run(pool, ref, "entropy_rr", 5)
    assert trace[0]["axis"] == "resource"
    assert all(t["alive"] >= 1 for t in trace)
    assert idx == 1 and alive == [1]


def test_attribute_oracle_uses_plan_constants():
    ref = spec({"v": "aws_vpc.v"}, attrs={"v": {"cidr_block": {"constant_value": "10.0.0.0/16"}}})
    pool = [spec({"v": "aws_vpc.v"}, attrs={"v": {"cidr_block": "10.1.0.0/16"}}),
            spec({"v": "aws_vpc.v"}, attrs={"v": {"cidr_block": "10.0.0.0/16"}})]
    idx, asked, trace, alive = replay.run(pool, ref, "entropy_rr", 5)
    assert alive == [1] and asked == 1


def test_f1_canonical_and_exclusions():
    ref = spec({"d": "aws_db_instance.d"}, attrs={"d": {"allocated_storage": {"constant_value": 20}, "name": {"constant_value": "x"},
                                                       "vpc_id": {"references": ["aws_vpc.v.id"]}}})
    gen = spec({"d": "aws_db_instance.d"}, attrs={"d": {"allocated_storage": "20", "name": "other", "subnet": "${aws_subnet.s.id}"}})
    assert res_attr_f1(ref, gen) == pytest.approx(1.0)
    assert res_attr_f1(ref, spec({})) == 0.0


def test_released_structure_self_score_is_one():
    ref = reference_spec(0)
    s, ged, sec = structure(ref, ref)
    assert s == 1.0 and ged == 0.0


def test_cohort_rule_fixed_and_disjoint():
    ids = cohort.evaluation_ids()
    assert len(ids) == 100 and ids == cohort.evaluation_ids()
    assert not set(ids) & set(cohort.DEV)


def test_decision_rule():
    assert analysis.decide(-0.01, 0.01, 40).startswith("tie")
    assert analysis.decide(0.01, 0.05, 40) == "a higher than b"
    assert analysis.decide(-0.05, -0.03, 40) == "a lower than b"
    assert analysis.decide(-0.05, 0.05, 40) == "inconclusive"
    assert analysis.decide(0.01, 0.05, 10).startswith("inconclusive")


def test_runner_checks_seal_and_refuses_overwrite(tmp_path):
    import run_extension
    pkg = tmp_path / "pkg"
    (pkg / "results").mkdir(parents=True)
    out, rec = pkg / "results" / "extension", pkg / "results" / "extension-run.json"
    assert run_extension.check_ready(str(pkg), str(out), str(rec)) == ["no seal: results/freeze.json missing"]
    (pkg / "a.txt").write_text("x")
    (pkg / "results" / "freeze.json").write_text(json.dumps({"files": {"a.txt": "0" * 64}}))
    assert any("changed: a.txt" in p for p in run_extension.check_ready(str(pkg), str(out), str(rec)))
    from prt import integrity
    (pkg / "results" / "freeze.json").write_text(json.dumps({"files": {"a.txt": integrity.sha256_file(str(pkg / "a.txt"))}}))
    assert run_extension.check_ready(str(pkg), str(out), str(rec)) == []
    out.mkdir()
    assert any("refusing to overwrite" in p for p in run_extension.check_ready(str(pkg), str(out), str(rec)))


def test_task_outcomes_and_contrast_keys():
    from clarify.policies import task_outcomes
    from clarify.pool import score_all
    ref = spec({"v": "aws_vpc.v", "n": "aws_nat_gateway.n"}, {"n": ["v"]})
    pool = [spec({"v": "aws_vpc.v"}), spec({"v": "aws_vpc.v", "n": "aws_nat_gateway.n"}, {"n": ["v"]}),
            spec({"b": "aws_s3_bucket.b"})]
    o = task_outcomes(ref, pool, score_all(ref, pool[0], pool))
    assert o["pool_best"]["struct"] == 1.0
    for p in ("entropy_rr", "entropy_global", "random"):
        assert {"struct", "f1", "asked", "survivor_mean_struct", "anchor_kept"} <= set(o[p])
    empty = task_outcomes(ref, [], score_all(ref, spec({}), []))
    assert empty["random"]["struct"] == 0.0 and empty["entropy_rr"]["survivor_mean_struct"] == 0.0
    rows = [o, empty] * 20
    c = analysis.contrast(rows, "entropy_rr", "random", key="survivor_mean_struct")
    assert c["n"] == 40 and len(c["ci95"]) == 2
