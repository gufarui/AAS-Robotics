"""Build BaSyx AAS objects from case specifications and check them against the field dictionary.

A case is a list of shell specs. Nested dicts become SubmodelElementCollections, Python scalars
become Properties, and the wrapper classes below cover the other element kinds and missing values.
Every element path is validated against ``schema.FIELDS``; an undefined path is a schema change
and raises ``SchemaViolation``.
"""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass, field
from typing import Any

from basyx.aas import model

from . import schema


class SchemaViolation(ValueError):
    pass


@dataclass
class Unknown:
    """A value that the sources do not establish. status: unknown | undisclosed | not-applicable."""
    reason: str
    status: str = "unknown"


@dataclass
class MLP:
    text: str


@dataclass
class Rng:
    min: float | None
    max: float | None
    concept: str | None = None  # key of schema.CONCEPTS, stored as supplementalSemanticId


@dataclass
class Prop:
    """A Property with an explicit concept (supplementalSemanticId)."""
    value: Any
    concept: str | None = None


@dataclass
class Ref:
    """Target: 'aas:<id>' or 'sm:<submodel id>#Path/To/Element'."""
    target: str


@dataclass
class Rel:
    first: str
    second: str


@dataclass
class Cap:
    task: str               # key of schema.TASKS
    role: str = "Offered"


@dataclass
class Ent:
    global_asset_id: str
    statements: dict = field(default_factory=dict)


def ext_ref(iri: str) -> model.ExternalReference:
    return model.ExternalReference((model.Key(model.KeyTypes.GLOBAL_REFERENCE, iri),))


_PY_TYPES = {"str": str, "int": int, "float": float, "bool": bool,
             "date": model.datatypes.Date, "anyURI": model.datatypes.AnyURI}


def _status_qualifier(status: str) -> model.Qualifier:
    if status not in schema.ENUMS["ValueStatus"]:
        raise SchemaViolation(f"unknown ValueStatus {status}")
    return model.Qualifier("ValueStatus", str, status, semantic_id=ext_ref(schema.proj("ValueStatus")))


def _text(s: str) -> model.MultiLanguageTextType:
    return model.MultiLanguageTextType({"en": s})


class Builder:
    def __init__(self) -> None:
        self.store: model.DictIdentifiableStore = model.DictIdentifiableStore()
        self._pending: list[tuple[Any, str, str]] = []  # (element, attribute, target)
        self.used_paths: dict[str, set[str]] = {}       # aas id -> dictionary paths used

    # ---- shells -------------------------------------------------------------
    def add_shell(self, spec: dict) -> model.AssetAdministrationShell:
        aas_id = spec["id"]
        self.used_paths.setdefault(aas_id, set())
        submodels = []
        for sm_short, elements in spec.get("submodels", {}).items():
            if sm_short not in schema.SUBMODELS:
                raise SchemaViolation(f"{aas_id}: submodel {sm_short} is not in the dictionary")
            sm_spec = schema.SUBMODELS[sm_short]
            sm = model.Submodel(
                id_=f"{aas_id}/sm/{sm_short}", id_short=sm_short,
                semantic_id=ext_ref(sm_spec.semantic_id),
                description=_text(sm_spec.description))
            for name, val in elements.items():
                sm.submodel_element.add(self._element(aas_id, [sm_short, name], val))
            self._check_required(aas_id, sm_short, sm)
            self.store.add(sm)
            submodels.append(sm)
        info = model.AssetInformation(
            asset_kind=model.AssetKind.TYPE if spec.get("assetKind") == "Type" else model.AssetKind.INSTANCE,
            global_asset_id=spec["globalAssetId"], asset_type=spec.get("assetType"))
        aas = model.AssetAdministrationShell(
            asset_information=info, id_=aas_id, id_short=spec["idShort"],
            description=_text(spec.get("description", "")) if spec.get("description") else None,
            submodel={model.ModelReference.from_referable(s) for s in submodels})
        self.store.add(aas)
        return aas

    # ---- elements -----------------------------------------------------------
    def _field(self, aas_id: str, path: list[str]) -> schema.Field:
        p = schema.normalize(path)
        if p is None:
            raise SchemaViolation(f"{aas_id}: element path {'/'.join(path)} is not in the dictionary")
        self.used_paths[aas_id].add(p)
        return schema.FIELDS[p]

    def _element(self, aas_id: str, path: list[str], val: Any) -> model.SubmodelElement:
        f = self._field(aas_id, path)
        id_short = path[-1]
        sem = ext_ref(schema.semantic_id_for(f))
        quals: list[model.Qualifier] = []
        desc = None
        supp: list[model.Reference] = []

        if isinstance(val, Unknown):
            quals.append(_status_qualifier(val.status))
            desc = _text(val.reason)
            if f.kind == "Range":
                return model.Range(id_short, value_type=float, semantic_id=sem, qualifier=quals,
                                   description=desc)
            if f.kind == "MLP":
                return model.MultiLanguageProperty(id_short, semantic_id=sem, qualifier=quals,
                                                   description=desc)
            if f.kind != "Property":
                raise SchemaViolation(f"{'/'.join(path)}: Unknown is only allowed for value fields")
            return model.Property(id_short, _PY_TYPES[f.value_type or "str"], None, semantic_id=sem,
                                  qualifier=quals, description=desc)

        if f.kind == "Property":
            concept = None
            if isinstance(val, Prop):
                concept, val = val.concept, val.value
            if f.enum and val not in schema.ENUMS[f.enum]:
                raise SchemaViolation(f"{'/'.join(path)}: {val!r} not in enum {f.enum}")
            vt = _PY_TYPES[f.value_type or "str"]
            if f.value_type == "date" and isinstance(val, str):
                d = dt.date.fromisoformat(val)
                val = model.datatypes.Date(d.year, d.month, d.day)
            elif f.value_type == "float" and isinstance(val, int):
                val = float(val)
            elif f.value_type == "anyURI":
                val = model.datatypes.AnyURI(val)
            if concept:
                supp.append(ext_ref(schema.CONCEPTS[concept][0]))
            return model.Property(id_short, vt, val, semantic_id=sem, supplemental_semantic_id=supp)
        if f.kind == "MLP":
            if not isinstance(val, MLP):
                raise SchemaViolation(f"{'/'.join(path)}: expected MLP")
            return model.MultiLanguageProperty(id_short, value=_text(val.text), semantic_id=sem)
        if f.kind == "Range":
            if not isinstance(val, Rng):
                raise SchemaViolation(f"{'/'.join(path)}: expected Rng")
            if val.concept:
                supp.append(ext_ref(schema.CONCEPTS[val.concept][0]))
            return model.Range(id_short, value_type=float, min=val.min, max=val.max, semantic_id=sem,
                               supplemental_semantic_id=supp)
        if f.kind == "Capability":
            if not isinstance(val, Cap):
                raise SchemaViolation(f"{'/'.join(path)}: expected Cap")
            q = model.Qualifier(val.role, bool, True, kind=model.QualifierKind.VALUE_QUALIFIER,
                                semantic_id=ext_ref(
                                    f"https://admin-shell.io/idta/CapabilityDescription/"
                                    f"CapabilityRoleQualifier/{val.role}/1/0"))
            return model.Capability(id_short, semantic_id=sem, qualifier=[q],
                                    supplemental_semantic_id=[ext_ref(schema.TASKS[val.task])])
        if f.kind == "Ref":
            el = model.ReferenceElement(id_short, semantic_id=sem)
            self._pending.append((el, "value", val.target))
            return el
        if f.kind == "Rel":
            el = model.RelationshipElement(id_short, semantic_id=sem)
            self._pending.append((el, "first", val.first))
            self._pending.append((el, "second", val.second))
            return el
        if f.kind == "Entity":
            if not isinstance(val, Ent):
                raise SchemaViolation(f"{'/'.join(path)}: expected Ent")
            ent = model.Entity(id_short, model.EntityType.SELF_MANAGED_ENTITY,
                               global_asset_id=val.global_asset_id, semantic_id=sem)
            for k, v in val.statements.items():
                ent.statement.add(self._element(aas_id, path + [k], v))
            return ent
        if f.kind == "SMC":
            if not isinstance(val, dict):
                raise SchemaViolation(f"{'/'.join(path)}: expected dict")
            smc = model.SubmodelElementCollection(id_short, semantic_id=sem)
            for k, v in val.items():
                smc.value.add(self._element(aas_id, path + [k], v))
            return smc
        raise SchemaViolation(f"unhandled kind {f.kind}")

    def _check_required(self, aas_id: str, sm_short: str, sm: model.Submodel) -> None:
        """Every required child of a present parent must be present (value may be Unknown)."""
        def walk(container, segs: list[str]):
            children = list(_children(container))
            norm = sm_short if len(segs) == 1 else schema.normalize(segs)
            present = {schema.normalize(segs + [c.id_short]) for c in children}
            prefix = norm + "/"
            for f in schema.SUBMODELS[sm_short].fields:
                if f.required and f.path.startswith(prefix) and "/" not in f.path[len(prefix):]:
                    if f.path not in present:
                        raise SchemaViolation(f"{aas_id}: required field {f.path} missing under "
                                              f"{'/'.join(segs)}")
            for c in children:
                if isinstance(c, (model.SubmodelElementCollection, model.Entity)):
                    walk(c, segs + [c.id_short])

        walk(sm, [sm_short])

    # ---- references ---------------------------------------------------------
    def resolve(self) -> None:
        for el, attr, target in self._pending:
            setattr(el, attr, self._reference(target))
        self._pending.clear()

    def _reference(self, target: str) -> model.Reference:
        if target.startswith("aas:"):
            obj = self.store.get_item(target[4:])
            return model.ModelReference.from_referable(obj)
        if target.startswith("sm:"):
            sm_id, _, path = target[3:].partition("#")
            obj: Any = self.store.get_item(sm_id)
            for part in [p for p in path.split("/") if p]:
                obj = obj.get_referable(part)
            return model.ModelReference.from_referable(obj)
        raise SchemaViolation(f"bad reference target {target}")


def _children(container) -> list:
    if isinstance(container, model.Submodel):
        return list(container.submodel_element)
    if isinstance(container, model.Entity):
        return list(container.statement)
    return list(container.value)


def build(shell_specs: list[dict]) -> Builder:
    b = Builder()
    for spec in shell_specs:
        b.add_shell(spec)
    b.resolve()
    return b
