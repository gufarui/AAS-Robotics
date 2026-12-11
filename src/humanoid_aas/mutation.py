"""Run-7 checks that do not depend on hand-picked requests.

request_grid   every configuration x task class x environment kind x condition value
mutation_test  each evidence record is probed with a request built from the record itself, then each
               of its compared keys is changed in a fresh store; the record must turn into a mismatch
               on that key, and the declaration-only check must not change.
"""

from __future__ import annotations

from collections import Counter
from typing import Any, Callable

from basyx.aas import model

from . import schema
from .builder import build
from .query import (Request, Store, child, children, declaration_check, evidence_records,
                    offered_capabilities, query, ref_id, status, value)

GRID_VALUES = (0.25, 1.0, 3.0, 5.0)


def _task_key(iri: str) -> str | None:
    return next((k for k, v in schema.TASKS.items() if v == iri), None)


def _concept_key(iri: str) -> str | None:
    return next((k for k, (v, _) in schema.CONCEPTS.items() if v == iri), None)


def configurations(s: Store) -> list[str]:
    return [a.id for a in s.shells() if s.submodel(a.id, "HumanoidConfiguration") is not None]


def _record_conditions(rec) -> list[tuple[str, Any]]:
    """(concept key, element) for each tested condition of a record."""
    out = []
    conds = child(rec, "Conditions")
    for c in children(conds) if conds is not None else []:
        key = _concept_key(value(c, "Concept")[0])
        if key:
            out.append((key, c))
    return out


# ---- request grid ---------------------------------------------------------------------------

def _numeric_concepts(s: Store, task_iri: str) -> set[str]:
    found = set()
    for cfg in configurations(s):
        for cap in offered_capabilities(s, cfg):
            if cap.task == task_iri:
                found |= {_concept_key(i) for i in cap.ranges}
    for _, rec in evidence_records(s):
        if value(rec, "Task")[0] == task_iri:
            found |= {k for k, c in _record_conditions(rec) if child(c, "TestedRange") is not None}
    return {k for k in found if k}


def request_grid(s: Store) -> dict:
    rows = []
    for cfg in configurations(s):
        for task, iri in schema.TASKS.items():
            concepts = sorted(_numeric_concepts(s, iri))
            variants = [{}] + [{c: v} for c in concepts for v in GRID_VALUES]
            for env in schema.ENUMS["EnvironmentKind"]:
                for cond in variants:
                    req = Request(task, cfg, env, cond)
                    own = value(s.submodel(cfg, "HumanoidConfiguration"), "ExecutionEnvironment/Kind")[0]
                    rows.append((query(s, req).verdict, declaration_check(s, req), env == own))
    accepted = [q for q, d, _ in rows if d == "ACCEPTED"]
    own_env = [q for q, d, o in rows if d == "ACCEPTED" and o]
    return {
        "requests": len(rows),
        "configurations": len(configurations(s)),
        "task_classes": len(schema.TASKS),
        "verdicts": dict(Counter(q for q, _, _ in rows)),
        "declaration_only": dict(Counter(d for _, d, _ in rows)),
        "accepted": len(accepted),
        "accepted_by_query_verdict": dict(Counter(accepted)),
        "accepted_not_evidenced": sum(q != "EVIDENCED" for q in accepted),
        "accepted_own_environment": len(own_env),
        "accepted_own_environment_by_query_verdict": dict(Counter(own_env)),
    }


# ---- mutation test --------------------------------------------------------------------------

def _locate(s: Store, sm_id: str, rec_short: str):
    sm = s.get(sm_id)
    return next(r for r in children(sm) if r.id_short == rec_short)


def _probe(rec) -> Request:
    conds = {}
    for key, c in _record_conditions(rec):
        rng = child(c, "TestedRange")
        if rng is not None and rng.min is not None and rng.max is not None:
            conds[key] = (float(rng.min) + float(rng.max)) / 2
        elif rng is None and value(c, "TestedValue")[1] is None:
            conds[key] = value(c, "TestedValue")[0]
    return Request(_task_key(value(rec, "Task")[0]), ref_id(child(rec, "TestedConfiguration")),
                   value(rec, "Environment/Kind")[0], conds)


def _record_verdict(s: Store, req: Request, sm_id: str, rec_short: str):
    owner = s.owner_aas(sm_id) or sm_id
    tag = f"{owner.rsplit(':', 1)[-1]}/{rec_short}"
    ans = query(s, req)
    return next((c for c in ans.records if c.record == tag), None)


def _mutations(s: Store, rec, configs: list[str]) -> list[tuple[str, str, Callable[[Any], None]]]:
    """(key, mismatch text it must produce, function that mutates the record in a fresh store)."""
    muts = []
    tested = ref_id(child(rec, "TestedConfiguration"))
    other = next(c for c in configs if c != tested)

    def set_config(r, other=other):
        el = child(r, "TestedConfiguration")
        k = el.value.key[0]
        el.value = model.ModelReference((model.Key(k.type, other),), model.AssetAdministrationShell)
    muts.append(("configuration", "configuration", set_config))

    def flip_env(r):
        el = child(child(r, "Environment"), "Kind")
        el.value = "physical" if el.value == "simulation" else "simulation"
    muts.append(("environment", "environment", flip_env))

    for item in children(child(rec, "TestedSoftware")):
        ver = child(item, "Version")
        if ver is not None and status(ver) is None:
            def bump(r, sid=item.id_short):
                v = child(child(child(r, "TestedSoftware"), sid), "Version")
                v.value = f"{v.value}+mutated"
            muts.append((f"version {item.id_short}", "software", bump))

    for key, c in _record_conditions(rec):
        rng = child(c, "TestedRange")
        if rng is not None and rng.max is not None:
            def shift(r, sid=c.id_short):
                g = child(child(child(r, "Conditions"), sid), "TestedRange")
                hi = float(g.max)
                g.min, g.max = hi + 10.0, hi + 20.0
            muts.append((f"range {key}", "condition", shift))
        elif rng is None and value(c, "TestedValue")[1] is None:
            def other_value(r, sid=c.id_short):
                child(child(child(r, "Conditions"), sid), "TestedValue").value = "mutated"
            muts.append((f"value {key}", "condition", other_value))
    return muts


def mutation_test(shells: list[dict]) -> dict:
    base = Store(build(shells).store)
    configs = configurations(base)
    out = {"records": 0, "probes_matching": 0, "excluded": [], "mutants": 0, "detected": 0,
           "declaration_only_changed": 0, "by_key": Counter(), "detected_by_key": Counter(),
           "undetected": []}
    for sm_id, rec in list(evidence_records(base)):
        probe = _probe(rec)
        first = _record_verdict(base, probe, sm_id, rec.id_short)
        if first is None or first.verdict == "mismatch":
            # A record for a software version other than the configured one cannot match any request.
            out["excluded"].append({"record": f"{sm_id}#{rec.id_short}",
                                    "reason": first.mismatches if first else "not compared"})
            continue
        out["records"] += 1
        out["probes_matching"] += 1
        decl_before = declaration_check(base, probe)
        for key, expect, mutate in _mutations(base, rec, configs):
            s = Store(build(shells).store)
            mutate(_locate(s, sm_id, rec.id_short))
            chk = _record_verdict(s, probe, sm_id, rec.id_short)
            kind = key.split()[0]
            out["mutants"] += 1
            out["by_key"][kind] += 1
            ok = chk is not None and chk.verdict == "mismatch" and any(expect in m for m in chk.mismatches)
            if ok:
                out["detected"] += 1
                out["detected_by_key"][kind] += 1
            else:
                out["undetected"].append({"record": f"{sm_id}#{rec.id_short}", "key": key,
                                          "result": chk.verdict if chk else None})
            if declaration_check(s, probe) != decl_before:
                out["declaration_only_changed"] += 1
    out["by_key"] = dict(out["by_key"])
    out["detected_by_key"] = dict(out["detected_by_key"])
    return out
