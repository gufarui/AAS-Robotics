"""Expected verdicts for the C1 and C2 queries, fixed before the first run (2026-12-09).

Revised 2026-12-10, before rerunning: C2b was rebuilt from public components as a physical
configuration without evidence of its own (the non-public records were removed), so Q3 and
Q5-Q8 changed. Q12, I7 and the synthetic composite test were added at the same time.

Revised 2026-12-10 after an external review, before rerunning (run 3): C3 is split into a physical and a simulation configuration,
and the interface check compares declared representations. Q10 now targets the C3 simulation
configuration; Q13, Q14 are new; I4 and I7 become INCOMPATIBLE (relative vs absolute poses).
The same day the project lead decided that payload is a continuous quantity tested from 0 to 3 kg
(no box and 0.5-3 kg boxes), so the C2a range is 0-3 kg again and Q13 expects EVIDENCED (run 4).

Added 2026-12-10 before running (run 5): the declaration-only comparison point. Its expected answers
follow from the offered capabilities and declared ranges alone: NOT_OFFERED for Q3 and Q11,
OUTSIDE_DECLARED_RANGE for Q6, ACCEPTED for the other eleven.

Added 2026-12-10 before running (run 6): the interface check also compares frame and rate where both
sides declare one. Only end-effector state signals declare a frame (pelvis on both sides) and no signal
declares a rate, so I1-I7 keep their expected verdicts.

Added 2026-12-11 before the first C4 query (run 7): C4, the Humanoid HMND 01 wheeled Alpha at Siemens
Erlangen, held out like C3. Its one record is physical and vendor-reported with an undisclosed software
version, so Q15 and Q17 are EVIDENCED_INCOMPLETE (Q17 also asks for a payload the record does not
report) and Q16, a simulation request, is EVIDENCE_MISMATCH. The declaration-only check accepts all
three. The mutation test expects every applicable mutant to turn its record into a mismatch.
"""

import tempfile
from pathlib import Path

import pytest

from humanoid_aas import io
from humanoid_aas.builder import SchemaViolation, build
from humanoid_aas.cases import common, g1_gr00t, g1_sonic, hmnd_siemens, r1_xsoma
from humanoid_aas.query import Request, Store, check_interface, declaration_check, query

C1 = g1_gr00t.CONFIG_ID
C2A = r1_xsoma.C2A_ID
C2B = r1_xsoma.C2B_ID
C3 = g1_sonic.CONFIG_ID
C3S = g1_sonic.SIM_CONFIG_ID
C4 = hmnd_siemens.CONFIG_ID

QUERIES = [
    ("Q1", Request("TabletopPickAndPlace", C1, "simulation"), "EVIDENCED_INCOMPLETE"),
    ("Q2", Request("TabletopPickAndPlace", C1, "physical"), "EVIDENCE_MISMATCH"),
    ("Q3", Request("TabletopPickAndPlace", C2B, "physical"), "NOT_OFFERED"),
    ("Q4", Request("VelocityCommandedLocomotion", C2A, "simulation", {"PayloadMass": 3.0}), "EVIDENCED"),
    # Q5 was first expected as DECLARED_ONLY; the run gave EVIDENCE_MISMATCH because the C2a records
    # for the task are found and rejected on the configuration key. That is the documented semantics,
    # so the expectation was wrong, not the model (corrected 2026-12-10 after the first rerun).
    ("Q5", Request("VelocityCommandedLocomotion", C2B, "physical", {"PayloadMass": 3.0}), "EVIDENCE_MISMATCH"),
    ("Q6", Request("VelocityCommandedLocomotion", C2B, "physical", {"PayloadMass": 5.0}),
     "OUTSIDE_DECLARED_RANGE"),
    ("Q7", Request("BimanualBinCarry", C2B, "physical", {"PayloadMass": 3.0}), "DECLARED_ONLY"),
    ("Q8", Request("VelocityCommandedLocomotion", C2A, "physical", {"PayloadMass": 3.0}), "EVIDENCE_MISMATCH"),
    # Held-out case C3, expectations written before its first query run.
    ("Q9", Request("WholeBodyMotionTracking", C3, "physical"), "EVIDENCED_INCOMPLETE"),
    ("Q10", Request("WholeBodyMotionTracking", C3S, "simulation"), "EVIDENCED_INCOMPLETE"),
    ("Q11", Request("WholeBodyMotionTracking", C1, "simulation"), "NOT_OFFERED"),
    ("Q12", Request("VelocityCommandedLocomotion", C2A, "simulation", {"PayloadMass": 1.0}), "EVIDENCED"),
    ("Q13", Request("VelocityCommandedLocomotion", C2A, "simulation", {"PayloadMass": 0.25}), "EVIDENCED"),
    ("Q14", Request("WholeBodyMotionTracking", C3, "simulation"), "EVIDENCE_MISMATCH"),
    # Held-out case C4, expectations written before its first query run (2026-12-11).
    ("Q15", Request("ToteHandling", C4, "physical"), "EVIDENCED_INCOMPLETE"),
    ("Q16", Request("ToteHandling", C4, "simulation"), "EVIDENCE_MISMATCH"),
    ("Q17", Request("ToteHandling", C4, "physical", {"PayloadMass": 10.0}), "EVIDENCED_INCOMPLETE"),
]

DECLARATION_ONLY = {"Q3": "NOT_OFFERED", "Q11": "NOT_OFFERED", "Q6": "OUTSIDE_DECLARED_RANGE"}

INTERFACES = [
    ("I1", g1_gr00t.GR00T_ID, C2B, "task-policy", "INCOMPATIBLE"),
    ("I2", r1_xsoma.XSOMA_ID, C2B, None, "COMPATIBLE"),
    ("I3", g1_gr00t.WBC_ID, C1, None, "INCOMPLETE"),
    ("I4", r1_xsoma.WLA_ID, C2B, None, "INCOMPATIBLE"),
    ("I5", g1_gr00t.GR00T_ID, C1, None, "COMPATIBLE"),
    ("I6", g1_sonic.SONIC_ID, C1, "whole-body-controller", "INCOMPATIBLE"),
    ("I7", r1_xsoma.IK_ID, C2B, None, "INCOMPATIBLE"),
]


ALL_SHELLS = common.PLATFORMS + g1_gr00t.SHELLS + r1_xsoma.SHELLS + g1_sonic.SHELLS + hmnd_siemens.SHELLS


@pytest.fixture(scope="module")
def stores():
    b = build(ALL_SHELLS)
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "cases.aasx"
        io.write_aasx(b.store, p)
        reread = io.read_aasx(p)
    return {"memory": Store(b.store), "aasx": Store(reread)}


@pytest.mark.parametrize("which", ["memory", "aasx"])
@pytest.mark.parametrize("qid,req,expected", QUERIES, ids=[q[0] for q in QUERIES])
def test_query(stores, which, qid, req, expected):
    assert query(stores[which], req).verdict == expected


@pytest.mark.parametrize("which", ["memory", "aasx"])
@pytest.mark.parametrize("qid,req,expected", QUERIES, ids=[q[0] for q in QUERIES])
def test_declaration_only(stores, which, qid, req, expected):
    assert declaration_check(stores[which], req) == DECLARATION_ONLY.get(qid, "ACCEPTED")


@pytest.mark.parametrize("which", ["memory", "aasx"])
@pytest.mark.parametrize("iid,sw,cfg,role,expected", INTERFACES, ids=[i[0] for i in INTERFACES])
def test_interface(stores, which, iid, sw, cfg, role, expected):
    assert check_interface(stores[which], sw, cfg, role).verdict == expected


def test_undefined_field_is_rejected():
    spec = dict(common.PLATFORMS[0])
    spec["submodels"] = {"Nameplate": {**spec["submodels"]["Nameplate"], "Colour": "grey"}}
    with pytest.raises(SchemaViolation):
        build([spec])


def test_missing_required_field_is_rejected():
    spec = dict(common.PLATFORMS[0])
    np = dict(spec["submodels"]["Nameplate"])
    del np["ManufacturerName"]
    spec["submodels"] = {"Nameplate": np}
    with pytest.raises(SchemaViolation):
        build([spec])


def test_version_key(stores):
    """The C2a record for the earlier policy version must not count for the configured version."""
    ans = query(stores["memory"], Request("VelocityCommandedLocomotion", C2A, "simulation"))
    by_record = {c.record.split("/")[-1]: c.verdict for c in ans.records}
    assert by_record["EvidenceRecord3"] == "mismatch"
    assert by_record["EvidenceRecord1"] == "match"


def test_component_evidence_synthetic():
    """No public case has evidence for a component only, so this verdict is checked on a synthetic
    copy of C2b with one invented locomotion record. The record is not part of the case data."""
    import copy
    from humanoid_aas.builder import Ref
    from humanoid_aas.cases.common import sm
    c2b = copy.deepcopy(r1_xsoma.C2B)
    rec = r1_xsoma._xsoma_record(10, 1.0, 0.1, 0.1, "holding pose", "synthetic")
    rec["EvidenceFor"] = Ref(sm(C2B, "CapabilityDescription", r1_xsoma.C2B_LOCO_CAP))
    rec["TestedConfiguration"] = Ref("aas:" + C2B)
    rec["Environment"] = {"Kind": "physical"}
    rec["Source"]["Citation"] = "synthetic test fixture"
    c2b["submodels"]["CapabilityEvidence"] = {"EvidenceRecord1": rec}
    shells = [s for s in r1_xsoma.SHELLS if s["id"] != C2B] + [c2b]
    s = Store(build(common.PLATFORMS + shells).store)
    ans = query(s, Request("BimanualBinCarry", C2B, "physical", {"PayloadMass": 3.0}))
    assert ans.verdict == "COMPONENT_EVIDENCE_ONLY"



def test_interface_frame_and_rate_synthetic():
    """No public case declares conflicting frames or any signal rate, so the frame and rate comparison
    is checked on a synthetic copy of C2b: the robot reports end-effector state in a world frame and
    its head image at 30 Hz, while UnifoLM-WLA requires the pelvis frame and 15 Hz images."""
    import copy
    from humanoid_aas.cases.common import sig
    shells = copy.deepcopy(r1_xsoma.SHELLS)
    c2b = next(s for s in shells if s["id"] == C2B)
    wla = next(s for s in shells if s["id"] == r1_xsoma.WLA_ID)
    provided = c2b["submodels"]["HumanoidConfiguration"]["ProvidedInterface"]
    for k, v in provided.items():
        if v["Name"] == "EEState":
            provided[k] = sig("EEState", "provides-observation", "ee-pose", "unitree-r1/grippers", 18,
                              Frame="world")
        if v["Name"] == "HeadImage":
            provided[k] = {**v, "RateHz": 30.0}
    for k, v in wla["submodels"]["EmbodimentInterface"].items():
        if isinstance(v, dict) and v.get("Name") == "HeadImage":
            wla["submodels"]["EmbodimentInterface"][k] = {**v, "RateHz": 15.0}
    s = Store(build(common.PLATFORMS + shells).store)
    r = check_interface(s, r1_xsoma.WLA_ID, C2B)
    assert r.verdict == "INCOMPATIBLE"
    assert any("EEState: frame" in p for p in r.problems)
    assert any("HeadImage: rate" in p for p in r.problems)


def test_mutations_detected():
    """Run 7: every applicable mutant of every evidence record is detected on the mutated key, and the
    declaration-only check answers every mutant as for the unmutated store."""
    from humanoid_aas.mutation import mutation_test
    res = mutation_test(ALL_SHELLS)
    assert res["probes_matching"] == res["records"]
    assert res["detected"] == res["mutants"] > 0
    assert res["declaration_only_changed"] == 0
