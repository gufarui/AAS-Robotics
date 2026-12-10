"""Task queries and interface checks over an AAS object store.

The functions read only the AAS content (they work the same on objects built in memory, read back
from an AASX file, or fetched from a BaSyx server). Verdicts, strongest first:

  EVIDENCED              a record matches task, configuration, software versions, environment
                         and every requested condition
  EVIDENCED_INCOMPLETE   no field contradicts the request, but some cannot be confirmed (unknown)
  EVIDENCE_MISMATCH      records exist for the task, each contradicts the request in some field
  COMPONENT_EVIDENCE_ONLY no record for the capability itself; some capabilities it is composed
                         of have evidence
  DECLARED_ONLY          the capability is offered, no evidence for it or its components
  OUTSIDE_DECLARED_RANGE a requested value lies outside the declared property range
  NOT_OFFERED            the configuration offers no capability of that task class
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Iterable

from basyx.aas import model

from . import schema

ORDER = ["EVIDENCED", "EVIDENCED_INCOMPLETE", "EVIDENCE_MISMATCH", "COMPONENT_EVIDENCE_ONLY",
         "DECLARED_ONLY", "OUTSIDE_DECLARED_RANGE", "NOT_OFFERED"]


# ---- generic access -------------------------------------------------------------------------

def children(el) -> list:
    if isinstance(el, model.Submodel):
        return list(el.submodel_element)
    if isinstance(el, model.Entity):
        return list(el.statement)
    if isinstance(el, (model.SubmodelElementCollection, model.SubmodelElementList)):
        return list(el.value)
    return []


def child(el, id_short: str):
    for c in children(el):
        if c.id_short == id_short:
            return c
    return None


def status(el) -> str | None:
    for q in getattr(el, "qualifier", ()):
        if q.type == "ValueStatus":
            return q.value
    return None


def value(el, path: str = "") -> tuple[Any, str | None]:
    """(value, status). status is None for a known value, else the ValueStatus qualifier."""
    for part in [p for p in path.split("/") if p]:
        el = child(el, part) if el is not None else None
    if el is None:
        return None, "absent"
    st = status(el)
    if isinstance(el, model.Range):
        return (el.min, el.max), st
    if isinstance(el, model.MultiLanguageProperty):
        return (el.value.get("en") if el.value else None), st
    v = el.value
    if v is not None and not isinstance(v, (bool, int, float)):
        v = str(v)
    return v, st


def ref_id(el) -> str | None:
    """First key value of a ReferenceElement (or a Reference)."""
    ref = el.value if isinstance(el, model.ReferenceElement) else el
    return ref.key[0].value if ref is not None and ref.key else None


def supp(el) -> list[str]:
    return [r.key[0].value for r in getattr(el, "supplemental_semantic_id", ()) if r.key]


class Store:
    def __init__(self, store: model.AbstractObjectStore):
        self.store = store

    def get(self, ident: str):
        return self.store.get_item(ident)

    def shells(self) -> Iterable[model.AssetAdministrationShell]:
        return (o for o in self.store if isinstance(o, model.AssetAdministrationShell))

    def submodel(self, aas_id: str, id_short: str) -> model.Submodel | None:
        aas = self.get(aas_id)
        for r in aas.submodel:
            sm = self.get(r.key[0].value)
            if sm.id_short == id_short:
                return sm
        return None

    def resolve(self, ref: model.Reference):
        return ref.resolve(self.store)

    def owner_aas(self, sm_id: str) -> str | None:
        for aas in self.shells():
            if any(r.key[0].value == sm_id for r in aas.submodel):
                return aas.id
        return None


# ---- capabilities ---------------------------------------------------------------------------

@dataclass
class OfferedCapability:
    config_id: str
    container: Any
    task: str
    ranges: dict[str, tuple[float | None, float | None]]
    values: dict[str, str]
    layers: list[Any]
    components: list[Any]   # Capability elements this one is composed of


def offered_capabilities(s: Store, config_id: str) -> list[OfferedCapability]:
    sm = s.submodel(config_id, "CapabilityDescription")
    out: list[OfferedCapability] = []
    if sm is None:
        return out
    for cset in children(sm):
        for cont in children(cset):
            cap = child(cont, "Capability")
            if cap is None or not any(q.type == "Offered" and q.value for q in cap.qualifier):
                continue
            ranges, values = {}, {}
            for pc in children(child(cont, "PropertySet")) if child(cont, "PropertySet") else []:
                for p in children(pc):
                    for c in supp(p):
                        if isinstance(p, model.Range):
                            ranges[c] = (p.min, p.max)
                        elif isinstance(p, model.Property):
                            values[c] = p.value
            layers, comps = [], []
            rels = child(cont, "CapabilityRelations")
            for r in children(rels) if rels is not None else []:
                if r.id_short.startswith("CapabilityRealizedBy"):
                    layers.append(s.resolve(r.second))
                elif r.id_short == "ComposedOfSet":
                    for coc in children(r):
                        for rel in children(coc):
                            if isinstance(rel, model.RelationshipElement):
                                comps.append(s.resolve(rel.second))
            out.append(OfferedCapability(config_id, cont, supp(cap)[0], ranges, values, layers, comps))
    return out


def software_of_layer(s: Store, layer) -> tuple[str, Any, str | None]:
    sw_id = ref_id(child(layer, "Software"))
    sn = s.submodel(sw_id, "SoftwareNameplate")
    ver, st = value(sn, "SoftwareNameplateType/Version")
    return sw_id, ver, st


# ---- evidence -------------------------------------------------------------------------------

@dataclass
class Request:
    task: str                          # key of schema.TASKS
    configuration: str                 # configuration AAS id
    environment: str                   # simulation | physical
    conditions: dict[str, Any] = field(default_factory=dict)   # concept key -> value


@dataclass
class RecordCheck:
    record: str
    tested_configuration: str
    mismatches: list[str]
    gaps: list[str]
    outcome: list[dict]
    source: dict

    @property
    def verdict(self) -> str:
        if self.mismatches:
            return "mismatch"
        return "match_incomplete" if self.gaps else "match"


@dataclass
class Answer:
    request: Request
    verdict: str
    records: list[RecordCheck] = field(default_factory=list)
    components: list["Answer"] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)


def evidence_records(s: Store) -> Iterable[tuple[str, Any]]:
    for o in list(s.store):
        if isinstance(o, model.Submodel) and o.id_short == "CapabilityEvidence":
            for rec in children(o):
                yield o.id, rec


def _short(ident: str) -> str:
    return ident.rsplit(":", 1)[-1]


def check_record(s: Store, rec_sm: str, rec, req: Request, cap: OfferedCapability) -> RecordCheck:
    mism, gaps = [], []
    task, _ = value(rec, "Task")
    if task != schema.TASKS[req.task]:
        mism.append("task differs")
    tested = ref_id(child(rec, "TestedConfiguration"))
    if tested != req.configuration:
        mism.append(f"configuration: tested {_short(tested)}, requested {_short(req.configuration)}")
    env, _ = value(rec, "Environment/Kind")
    if env != req.environment:
        mism.append(f"environment: tested {env}, requested {req.environment}")
    tested_sw = {}
    for item in children(child(rec, "TestedSoftware")):
        tested_sw[ref_id(child(item, "Software"))] = value(item, "Version")
    for layer in cap.layers:
        sw_id, ver, st = software_of_layer(s, layer)
        if sw_id not in tested_sw:
            mism.append(f"software {_short(sw_id)} not in the tested stack")
            continue
        tver, tst = tested_sw[sw_id]
        if st or tst:
            gaps.append(f"version of {_short(sw_id)} cannot be compared "
                        f"(configured: {ver if not st else st}, tested: {tver if not tst else tst})")
        elif tver != ver:
            mism.append(f"software {_short(sw_id)}: tested {tver}, configured {ver}")
    conds = {}
    for c in children(child(rec, "Conditions")) if child(rec, "Conditions") is not None else []:
        concept, _ = value(c, "Concept")
        rng = child(c, "TestedRange")
        conds[concept] = ("range", (rng.min, rng.max)) if rng is not None else ("value", value(c, "TestedValue")[0])
    for key, want in req.conditions.items():
        iri = schema.CONCEPTS[key][0]
        if iri not in conds:
            gaps.append(f"condition {key} not reported")
            continue
        kind, got = conds[iri]
        if kind == "range" and isinstance(want, (int, float)):
            lo, hi = got
            if (lo is not None and want < lo) or (hi is not None and want > hi):
                mism.append(f"condition {key}={want} outside tested range [{lo}, {hi}]")
        elif str(want) != str(got):
            mism.append(f"condition {key}: tested {got}, requested {want}")
    outcome = []
    for m in children(child(rec, "Outcome")):
        outcome.append({k: value(m, k)[0] for k in ("Name", "Value", "Unit", "Numerator", "Denominator")
                        if value(m, k)[1] is None})
    src = {k: value(rec, f"Source/{k}")[0] for k in ("Kind", "Citation", "Locator", "Access")}
    src["Episodes"] = value(rec, "Procedure/Episodes")[0]
    return RecordCheck(f"{_short(s.owner_aas(rec_sm) or rec_sm)}/{rec.id_short}", _short(tested),
                       mism, gaps, outcome, src)


def _outside(cap: OfferedCapability, req: Request) -> list[str]:
    outside = []
    for key, want in req.conditions.items():
        iri = schema.CONCEPTS[key][0]
        if iri in cap.ranges and isinstance(want, (int, float)):
            lo, hi = cap.ranges[iri]
            if (lo is not None and want < lo) or (hi is not None and want > hi):
                outside.append(f"{key}={want} outside declared range [{lo}, {hi}]")
    return outside


def declaration_check(s: Store, req: Request) -> str:
    """Comparison point: what matching against declared capabilities alone answers.

    ACCEPTED when the configuration offers a capability of the task class and every requested
    value lies in its declared range, otherwise NOT_OFFERED or OUTSIDE_DECLARED_RANGE. Evidence
    records, environment kind and software versions are not consulted."""
    caps = [c for c in offered_capabilities(s, req.configuration) if c.task == schema.TASKS[req.task]]
    if not caps:
        return "NOT_OFFERED"
    return "OUTSIDE_DECLARED_RANGE" if _outside(caps[0], req) else "ACCEPTED"


def query(s: Store, req: Request, _depth: int = 0) -> Answer:
    caps = [c for c in offered_capabilities(s, req.configuration) if c.task == schema.TASKS[req.task]]
    if not caps:
        return Answer(req, "NOT_OFFERED")
    cap = caps[0]
    notes = []
    if len(caps) > 1:   # the query assumes one offered capability per task class and configuration
        notes.append(f"{len(caps)} offered capabilities of this task class; the first is used")
    outside = _outside(cap, req)
    checks = [check_record(s, sm_id, rec, req, cap) for sm_id, rec in evidence_records(s)
              if value(rec, "Task")[0] == schema.TASKS[req.task]]
    order = {"match": 0, "match_incomplete": 1, "mismatch": 2}
    checks.sort(key=lambda c: order[c.verdict])
    if any(c.verdict == "match" for c in checks):
        verdict = "EVIDENCED"
    elif any(c.verdict == "match_incomplete" for c in checks):
        verdict = "EVIDENCED_INCOMPLETE"
    elif checks:
        verdict = "EVIDENCE_MISMATCH"
    else:
        verdict = "DECLARED_ONLY"
    comps: list[Answer] = []
    if verdict == "DECLARED_ONLY" and cap.components and _depth < 5:
        for comp in cap.components:
            task_key = next(k for k, v in schema.TASKS.items() if v == supp(comp)[0])
            comp_caps = [c for c in offered_capabilities(s, req.configuration)
                         if c.container is comp.parent]
            declared = set(comp_caps[0].ranges) | set(comp_caps[0].values) if comp_caps else set()
            sub_conds = {k: v for k, v in req.conditions.items() if schema.CONCEPTS[k][0] in declared}
            comps.append(query(s, Request(task_key, req.configuration, req.environment, sub_conds),
                               _depth + 1))
        if any(a.verdict in ("EVIDENCED", "EVIDENCED_INCOMPLETE") for a in comps):
            verdict = "COMPONENT_EVIDENCE_ONLY"
    if outside:
        notes += outside
        if checks and checks[0].verdict != "mismatch":
            notes.append(f"evidence exists beyond the declaration ({checks[0].record})")
        verdict = "OUTSIDE_DECLARED_RANGE"
    for layer in cap.layers:
        st, _ = value(layer, "Status")
        if st == "planned":
            notes.append(f"layer {value(layer, 'Role')[0]} is planned, not yet evaluated")
    return Answer(req, verdict, checks, comps, notes)


# ---- interface check ------------------------------------------------------------------------

@dataclass
class InterfaceResult:
    software: str
    configuration: str
    verdict: str            # COMPATIBLE | INCOMPLETE | INCOMPATIBLE
    problems: list[str]
    unverifiable: list[str]


def _signals(sm_or_smc) -> list[dict]:
    out = []
    for c in children(sm_or_smc):
        if c.id_short.startswith("Signal"):
            d = {}
            for k in ("Name", "Direction", "Kind", "BodyScope", "Dimension", "Resolution", "Representation",
                      "Frame", "RateHz"):
                v, st = value(c, k)
                d[k] = None if st else v
            out.append(d)
    return out


def check_interface(s: Store, software_id: str, config_id: str, replace_role: str | None = None
                    ) -> InterfaceResult:
    """Can ``software_id`` run in ``config_id``? Observations must come from the robot or another
    layer's output; commands must be accepted by the robot or consumed by another layer. Layers with
    ``replace_role`` and the software itself are left out of the stack."""
    hc = s.submodel(config_id, "HumanoidConfiguration")
    robot = _signals(child(hc, "ProvidedInterface"))
    available = [x for x in robot if x["Direction"] == "provides-observation"]
    accepted = [x for x in robot if x["Direction"] == "accepts-command"]
    for layer in children(child(hc, "ControlStack")):
        sw = ref_id(child(layer, "Software"))
        if sw == software_id or (replace_role and value(layer, "Role")[0] == replace_role):
            continue
        sigs = _signals(s.submodel(sw, "EmbodimentInterface"))
        available += [x for x in sigs if x["Direction"] == "produces-command"]
        accepted += [x for x in sigs if x["Direction"] == "requires-observation"]
    mine = _signals(s.submodel(software_id, "EmbodimentInterface"))
    problems, unverifiable = [], []
    for need in mine:
        pool = available if need["Direction"] == "requires-observation" else accepted
        what = "input" if need["Direction"] == "requires-observation" else "output"
        same = [x for x in pool if x["Kind"] == need["Kind"] and x["BodyScope"] == need["BodyScope"]]
        if not same:
            problems.append(f"{what} {need['Name']} ({need['Kind']}, {need['BodyScope']}) has no counterpart")
            continue
        if any(x["Dimension"] is None for x in same) or need["Dimension"] is None:
            unverifiable.append(f"{what} {need['Name']}: dimension unknown")
            continue
        if not any(x["Dimension"] == need["Dimension"] for x in same):
            problems.append(f"{what} {need['Name']}: dimension {need['Dimension']} vs "
                            f"{sorted({x['Dimension'] for x in same})}")
            continue
        if need["Resolution"] and not any(x["Resolution"] == need["Resolution"] for x in same):
            problems.append(f"{what} {need['Name']}: resolution {need['Resolution']} not provided")
            continue
        # Representation, frame and rate are compared where both sides declare one.
        for key, label in (("Representation", "representation"), ("Frame", "frame"), ("RateHz", "rate")):
            declared = {x[key] for x in same if x["Dimension"] == need["Dimension"] and x[key] is not None}
            if need[key] is not None and declared and need[key] not in declared:
                problems.append(f"{what} {need['Name']}: {label} '{need[key]}' vs "
                                f"{sorted(declared, key=str)}; an adapter is needed")
    verdict = "INCOMPATIBLE" if problems else ("INCOMPLETE" if unverifiable else "COMPATIBLE")
    return InterfaceResult(_short(software_id), _short(config_id), verdict, problems, unverifiable)
