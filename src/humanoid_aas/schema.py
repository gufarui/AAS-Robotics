"""Field dictionary for the humanoid AAS model (version 0.2).

Version 0.2 adds three vocabulary terms that the held-out case C3 required (motion-command-token,
motion-tracking-policy, WholeBodyMotionTracking); its structure is unchanged from 0.1.

Every element that the builder writes must match one entry here. The dictionary is the
single source for element kinds, value types, units, required flags and the template each
field comes from. IDTA semantic IDs were read from the published templates on 2026-12-09
(see research/designs/aas-submodels.md for the source links). Project extension IDs use the
placeholder namespace ``urn:aas-robotics:humanoid:0:1:`` until a registered namespace exists.
"""

from __future__ import annotations

from dataclasses import dataclass, field

PROJECT_NS = "urn:aas-robotics:humanoid:0:1:"


def proj(name: str) -> str:
    return PROJECT_NS + name


# Controlled vocabularies (project extension). Extending one is a schema change.
ENUMS: dict[str, tuple[str, ...]] = {
    "EnvironmentKind": ("simulation", "physical"),
    "LocomotionMode": ("legged-whole-body", "legged-stationary", "fixed-base", "wheeled"),
    "EndEffectorType": ("parallel-gripper", "dexterous-hand", "none"),
    "LayerRole": ("task-policy", "whole-body-controller", "locomotion-policy", "arm-controller",
                  "trajectory-generator", "motion-tracking-policy"),
    "RealizationKind": ("learned-vla", "learned-rl-policy", "model-based", "scripted"),
    "LayerStatus": ("deployed", "evaluated", "planned"),
    "SignalDirection": ("provides-observation", "accepts-command", "requires-observation",
                        "produces-command"),
    "SignalKind": ("rgb-image", "language-instruction", "joint-position", "joint-velocity",
                   "base-angular-velocity", "projected-gravity", "ee-pose", "gripper-position",
                   "joint-position-target", "gripper-position-target", "ee-pose-target",
                   "base-velocity-command", "base-height-command", "motion-command-token"),
    "SourceKind": ("vendor-reported", "author-reported", "project-measured", "independent"),
    "SourceAccess": ("public", "gated", "restricted"),
    "ValueStatus": ("unknown", "undisclosed", "not-applicable"),
}

# Task classes referenced by Capability.supplementalSemanticId and by evidence records.
TASKS = {
    "TabletopPickAndPlace": proj("task/TabletopPickAndPlace"),
    "VelocityCommandedLocomotion": proj("task/VelocityCommandedLocomotion"),
    "BimanualGrasp": proj("task/BimanualGrasp"),
    "BimanualBinCarry": proj("task/BimanualBinCarry"),
    "WholeBodyMotionTracking": proj("task/WholeBodyMotionTracking"),
    "ToteHandling": proj("task/ToteHandling"),   # held-out C4, 2026-12-11
}

# Concepts used in capability properties and evidence conditions, with their SI unit.
CONCEPTS = {
    "PayloadMass": (proj("concept/PayloadMass"), "kg"),
    "ForwardSpeedCommand": (proj("concept/ForwardSpeedCommand"), "m/s"),
    "LateralSpeedCommand": (proj("concept/LateralSpeedCommand"), "m/s"),
    "YawRateCommand": (proj("concept/YawRateCommand"), "rad/s"),
    "ObjectPositionJitter": (proj("concept/ObjectPositionJitter"), "m"),
    "ManipulatedObject": (proj("concept/ManipulatedObject"), None),
    "PlacementTarget": (proj("concept/PlacementTarget"), None),
    "ArmPosture": (proj("concept/ArmPosture"), None),
    "Terrain": (proj("concept/Terrain"), None),
}


@dataclass(frozen=True)
class Field:
    path: str            # Submodel idShort / element idShorts; "{n}" marks numbered siblings
    kind: str            # Property | MLP | Range | SMC | Capability | Ref | Rel | Entity
    origin: str          # template the field comes from, or "extension"
    required: bool = False
    value_type: str | None = None   # str | int | float | bool | date | anyURI
    unit: str | None = None
    enum: str | None = None
    semantic_id: str | None = None  # None: derived from origin (see semantic_id_for)
    description: str = ""


@dataclass(frozen=True)
class SubmodelSpec:
    id_short: str
    origin: str
    semantic_id: str
    attached_to: str     # which AAS kind carries it
    description: str
    fields: tuple[Field, ...] = field(default_factory=tuple)


NP = "IDTA 02006-3-0 Digital Nameplate"
HS = "IDTA 02011-1-1 Hierarchical Structures enabling BoM"
SN = "IDTA 02007-1-0 Software Nameplate"
CD = "IDTA 02020-1-0 Capability Description"
EXT = "extension"

_SN = "https://admin-shell.io/idta/SoftwareNameplate/1/0/SoftwareNameplate/SoftwareNameplateType"
_CD = "https://admin-shell.io/idta/CapabilityDescription/"
_CPT = "https://admin-shell.io/idta/CapabilityPropertyType/"
_HS = "https://admin-shell.io/idta/HierarchicalStructures/"


def _signal_fields(prefix: str) -> tuple[Field, ...]:
    p = prefix + "/Signal{n}"
    return (
        Field(p, "SMC", EXT, description="One observation or command signal."),
        Field(p + "/Name", "Property", EXT, True, "str"),
        Field(p + "/Direction", "Property", EXT, True, "str", enum="SignalDirection"),
        Field(p + "/Kind", "Property", EXT, True, "str", enum="SignalKind"),
        Field(p + "/BodyScope", "Property", EXT, True, "str",
              description="Platform-qualified joint set or body part, e.g. unitree-r1/arms."),
        Field(p + "/Dimension", "Property", EXT, True, "int"),
        Field(p + "/Frame", "Property", EXT, False, "str"),
        Field(p + "/Representation", "Property", EXT, False, "str",
              description="Absolute or relative, joint or end-effector space."),
        Field(p + "/Resolution", "Property", EXT, False, "str", description="Image width x height."),
        Field(p + "/RateHz", "Property", EXT, False, "float", "Hz"),
    )


SUBMODELS: dict[str, SubmodelSpec] = {}


def _register(sm: SubmodelSpec) -> None:
    SUBMODELS[sm.id_short] = sm


_register(SubmodelSpec(
    "Nameplate", NP, "https://admin-shell.io/idta/nameplate/3/0/Nameplate", "platform",
    "Manufacturer identification of a robot platform type (subset of IDTA 02006).",
    (
        Field("Nameplate/URIOfTheProduct", "Property", NP, True, "str",
              semantic_id="0112/2///61987#ABN590#002"),
        Field("Nameplate/ManufacturerName", "MLP", NP, True, semantic_id="0112/2///61987#ABA565#009"),
        Field("Nameplate/ManufacturerProductDesignation", "MLP", NP, True,
              semantic_id="0112/2///61987#ABA567#009"),
        Field("Nameplate/ManufacturerProductFamily", "MLP", NP, False,
              semantic_id="0112/2///61987#ABP464#002"),
        Field("Nameplate/ManufacturerProductType", "Property", NP, False, "str",
              semantic_id="0112/2///61987#ABA300#008"),
        Field("Nameplate/SerialNumber", "Property", NP, False, "str",
              semantic_id="0112/2///61987#ABA951#009"),
    ),
))

_register(SubmodelSpec(
    "HierarchicalStructures", HS, _HS + "1/1/Submodel", "configuration",
    "Hardware composition of a robot configuration (subset of IDTA 02011).",
    (
        Field("HierarchicalStructures/ArcheType", "Property", HS, True, "str",
              semantic_id=_HS + "ArcheType/1/0"),
        Field("HierarchicalStructures/EntryNode", "Entity", HS, True, semantic_id=_HS + "EntryNode/1/0"),
        Field("HierarchicalStructures/EntryNode/Node{n}", "Entity", HS, False,
              semantic_id=_HS + "Node/1/0"),
        Field("HierarchicalStructures/EntryNode/Node{n}/BulkCount", "Property", HS, False, "int",
              semantic_id=_HS + "BulkCount/1/0"),
        Field("HierarchicalStructures/EntryNode/HasPart{n}", "Rel", HS, False,
              semantic_id=_HS + "HasPart/1/0"),
    ),
))

_register(SubmodelSpec(
    "SoftwareNameplate", SN, "https://admin-shell.io/idta/SoftwareNameplate/1/0", "software",
    "Identification and version of a policy, controller or other software (subset of IDTA 02007).",
    (
        Field("SoftwareNameplate/SoftwareNameplateType", "SMC", SN, True, semantic_id=_SN),
        Field("SoftwareNameplate/SoftwareNameplateType/URIOfTheProduct", "Property", SN, True, "str",
              semantic_id="0173-1#02-AAY811#001"),
        Field("SoftwareNameplate/SoftwareNameplateType/ManufacturerName", "MLP", SN, True,
              semantic_id="0173-1#02-AAO677#002"),
        Field("SoftwareNameplate/SoftwareNameplateType/ManufacturerProductDesignation", "MLP", SN, True,
              semantic_id="0173-1#02-AAW338#001"),
        Field("SoftwareNameplate/SoftwareNameplateType/Version", "Property", SN, True, "str",
              semantic_id=_SN + "/Version"),
        Field("SoftwareNameplate/SoftwareNameplateType/ReleaseDate", "Property", SN, False, "date",
              semantic_id=_SN + "/ReleaseDate"),
    ),
))

_register(SubmodelSpec(
    "SoftwareProvenance", EXT, proj("SoftwareProvenance"), "software",
    "Where a software artifact comes from: source revision, checkpoint, base model, training data, licence.",
    (
        Field("SoftwareProvenance/RealizationKind", "Property", EXT, True, "str", enum="RealizationKind"),
        Field("SoftwareProvenance/SourceRepository", "Property", EXT, False, "anyURI"),
        Field("SoftwareProvenance/SourceRevision", "Property", EXT, False, "str",
              description="Commit, tag or branch. A branch name does not pin the code."),
        Field("SoftwareProvenance/ArtifactId", "Property", EXT, False, "str",
              description="Checkpoint repository, file or run name."),
        Field("SoftwareProvenance/ArtifactRevision", "Property", EXT, False, "str"),
        Field("SoftwareProvenance/BaseModel", "Property", EXT, False, "str"),
        Field("SoftwareProvenance/TrainingData", "SMC", EXT, False),
        Field("SoftwareProvenance/TrainingData/DatasetId", "Property", EXT, True, "str"),
        Field("SoftwareProvenance/TrainingData/DatasetRevision", "Property", EXT, False, "str"),
        Field("SoftwareProvenance/TrainingData/Size", "Property", EXT, False, "str"),
        Field("SoftwareProvenance/License", "Property", EXT, False, "str"),
        Field("SoftwareProvenance/Access", "Property", EXT, True, "str", enum="SourceAccess"),
        Field("SoftwareProvenance/Documentation", "Property", EXT, False, "anyURI"),
    ),
))

_register(SubmodelSpec(
    "EmbodimentInterface", EXT, proj("EmbodimentInterface"), "software",
    "Observations a software requires and commands it produces, for interface checks.",
    (
        *_signal_fields("EmbodimentInterface"),
        Field("EmbodimentInterface/ControlRateHz", "Property", EXT, False, "float", "Hz"),
        Field("EmbodimentInterface/ActionHorizon", "Property", EXT, False, "int"),
    ),
))

_HC = "HumanoidConfiguration"
_register(SubmodelSpec(
    _HC, EXT, proj(_HC), "configuration",
    "A robot configuration: platform variant, execution environment, morphology, interface and "
    "the ordered control stack that runs on it.",
    (
        Field(_HC + "/Platform", "Ref", EXT, True, description="Reference to the platform type AAS."),
        Field(_HC + "/PlatformVariant", "Property", EXT, True, "str"),
        Field(_HC + "/ExecutionEnvironment", "SMC", EXT, True),
        Field(_HC + "/ExecutionEnvironment/Kind", "Property", EXT, True, "str", enum="EnvironmentKind"),
        Field(_HC + "/ExecutionEnvironment/Simulator", "Property", EXT, False, "str"),
        Field(_HC + "/ExecutionEnvironment/SimulatorVersion", "Property", EXT, False, "str"),
        Field(_HC + "/ExecutionEnvironment/RobotModelSource", "Property", EXT, False, "str"),
        Field(_HC + "/ExecutionEnvironment/RobotModelRevision", "Property", EXT, False, "str"),
        Field(_HC + "/Morphology", "SMC", EXT, True),
        Field(_HC + "/Morphology/LocomotionMode", "Property", EXT, True, "str", enum="LocomotionMode"),
        Field(_HC + "/Morphology/JointGroup{n}", "SMC", EXT, False),
        Field(_HC + "/Morphology/JointGroup{n}/Name", "Property", EXT, True, "str"),
        Field(_HC + "/Morphology/JointGroup{n}/ActuatedDoF", "Property", EXT, True, "int"),
        Field(_HC + "/Morphology/EndEffector{n}", "SMC", EXT, False),
        Field(_HC + "/Morphology/EndEffector{n}/Side", "Property", EXT, True, "str"),
        Field(_HC + "/Morphology/EndEffector{n}/Type", "Property", EXT, True, "str", enum="EndEffectorType"),
        Field(_HC + "/Morphology/EndEffector{n}/Model", "Property", EXT, False, "str"),
        Field(_HC + "/Morphology/EndEffector{n}/ActuatedDoF", "Property", EXT, False, "int"),
        Field(_HC + "/ProvidedInterface", "SMC", EXT, True),
        *_signal_fields(_HC + "/ProvidedInterface"),
        Field(_HC + "/ControlStack", "SMC", EXT, True),
        Field(_HC + "/ControlStack/Layer{n}", "SMC", EXT, True),
        Field(_HC + "/ControlStack/Layer{n}/Order", "Property", EXT, True, "int",
              description="1 is the top layer (closest to the task)."),
        Field(_HC + "/ControlStack/Layer{n}/Role", "Property", EXT, True, "str", enum="LayerRole"),
        Field(_HC + "/ControlStack/Layer{n}/Software", "Ref", EXT, True,
              description="Reference to the software AAS."),
        Field(_HC + "/ControlStack/Layer{n}/ControlledJointGroups", "Property", EXT, False, "str"),
        Field(_HC + "/ControlStack/Layer{n}/Status", "Property", EXT, True, "str", enum="LayerStatus"),
        Field(_HC + "/ControlStack/Layer{n}/Note", "Property", EXT, False, "str"),
    ),
))

_C = "CapabilityDescription/CapabilitySet/CapabilityContainer{n}"
_register(SubmodelSpec(
    "CapabilityDescription", CD, "https://admin-shell.io/idta/SubmodelTemplate/CapabilityDescription/1/0",
    "configuration",
    "Offered capabilities of a configuration (subset of IDTA 02020). CapabilityRealizedBy points to a "
    "control-stack layer because IDTA has no generic skill submodel yet.",
    (
        Field("CapabilityDescription/CapabilitySet", "SMC", CD, True, semantic_id=_CD + "CapabilitySet/1/0"),
        Field(_C, "SMC", CD, True, semantic_id=_CD + "CapabilityContainer/1/0"),
        Field(_C + "/Capability", "Capability", CD, True, semantic_id=_CD + "Capability/1/0",
              description="Role qualifier Offered; supplementalSemanticId names the task class."),
        Field(_C + "/CapabilityComment", "MLP", CD, False, semantic_id=_CD + "CapabilityComment/1/0"),
        Field(_C + "/PropertySet", "SMC", CD, False, semantic_id=_CD + "PropertySet/1/0"),
        Field(_C + "/PropertySet/PropertyContainer{n}", "SMC", CD, False,
              semantic_id=_CD + "PropertyContainer/1/0"),
        Field(_C + "/PropertySet/PropertyContainer{n}/PropertyRange", "Range", CD, False, "float",
              semantic_id=_CPT + "Range/1/0",
              description="Declared operating range; supplementalSemanticId names the concept."),
        Field(_C + "/PropertySet/PropertyContainer{n}/PropertyProperty", "Property", CD, False, "str",
              semantic_id=_CPT + "Property/1/0"),
        Field(_C + "/CapabilityRelations", "SMC", CD, False, semantic_id=_CD + "CapabilityRelations/1/0"),
        Field(_C + "/CapabilityRelations/CapabilityRealizedBy{n}", "Rel", CD, False,
              semantic_id=_CD + "CapabilityRealizedBy/1/0"),
        Field(_C + "/CapabilityRelations/ComposedOfSet", "SMC", CD, False,
              semantic_id=_CD + "ComposedOfSet/1/0"),
        Field(_C + "/CapabilityRelations/ComposedOfSet/ComposedOfContainer{n}", "SMC", CD, False,
              semantic_id=_CD + "ComposedOfContainer/1/0"),
        Field(_C + "/CapabilityRelations/ComposedOfSet/ComposedOfContainer{n}/CapabilityComposedOf{n}",
              "Rel", CD, False, semantic_id=_CD + "CapabilityComposedOf/1/0"),
    ),
))

_E = "CapabilityEvidence/EvidenceRecord{n}"
_register(SubmodelSpec(
    "CapabilityEvidence", EXT, proj("CapabilityEvidence"), "configuration",
    "Reported or measured results for a capability, tied to the tested configuration, software "
    "versions, environment, conditions, procedure and source.",
    (
        Field(_E, "SMC", EXT, True),
        Field(_E + "/EvidenceFor", "Ref", EXT, True, description="Capability element the record supports."),
        Field(_E + "/Task", "Property", EXT, True, "anyURI", description="Task class IRI."),
        Field(_E + "/TaskDescription", "Property", EXT, False, "str"),
        Field(_E + "/TestedConfiguration", "Ref", EXT, True, description="Configuration AAS."),
        Field(_E + "/TestedSoftware", "SMC", EXT, True),
        Field(_E + "/TestedSoftware/Item{n}", "SMC", EXT, True),
        Field(_E + "/TestedSoftware/Item{n}/Software", "Ref", EXT, True),
        Field(_E + "/TestedSoftware/Item{n}/Version", "Property", EXT, True, "str"),
        Field(_E + "/Environment", "SMC", EXT, True),
        Field(_E + "/Environment/Kind", "Property", EXT, True, "str", enum="EnvironmentKind"),
        Field(_E + "/Environment/Simulator", "Property", EXT, False, "str"),
        Field(_E + "/Environment/Scene", "Property", EXT, False, "str"),
        Field(_E + "/Environment/Randomization", "Property", EXT, False, "str"),
        Field(_E + "/Conditions", "SMC", EXT, False),
        Field(_E + "/Conditions/Condition{n}", "SMC", EXT, True),
        Field(_E + "/Conditions/Condition{n}/Concept", "Property", EXT, True, "anyURI"),
        Field(_E + "/Conditions/Condition{n}/TestedRange", "Range", EXT, False, "float"),
        Field(_E + "/Conditions/Condition{n}/TestedValue", "Property", EXT, False, "str"),
        Field(_E + "/Procedure", "SMC", EXT, True),
        Field(_E + "/Procedure/Episodes", "Property", EXT, True, "int"),
        Field(_E + "/Procedure/EpisodeDurationS", "Property", EXT, False, "float", "s"),
        Field(_E + "/Procedure/SuccessCriterion", "Property", EXT, False, "str"),
        Field(_E + "/Procedure/HeldOut", "Property", EXT, False, "bool",
              description="Whether test conditions were excluded from training."),
        Field(_E + "/Outcome", "SMC", EXT, True),
        Field(_E + "/Outcome/Metric{n}", "SMC", EXT, True),
        Field(_E + "/Outcome/Metric{n}/Name", "Property", EXT, True, "str"),
        Field(_E + "/Outcome/Metric{n}/Value", "Property", EXT, True, "float"),
        Field(_E + "/Outcome/Metric{n}/Unit", "Property", EXT, False, "str"),
        Field(_E + "/Outcome/Metric{n}/Numerator", "Property", EXT, False, "int"),
        Field(_E + "/Outcome/Metric{n}/Denominator", "Property", EXT, False, "int"),
        Field(_E + "/Source", "SMC", EXT, True),
        Field(_E + "/Source/Kind", "Property", EXT, True, "str", enum="SourceKind"),
        Field(_E + "/Source/Citation", "Property", EXT, True, "str"),
        Field(_E + "/Source/Revision", "Property", EXT, False, "str"),
        Field(_E + "/Source/Locator", "Property", EXT, False, "str"),
        Field(_E + "/Source/Date", "Property", EXT, False, "date"),
        Field(_E + "/Source/Access", "Property", EXT, True, "str", enum="SourceAccess"),
        Field(_E + "/Caveats", "Property", EXT, False, "str"),
    ),
))

FIELDS: dict[str, Field] = {f.path: f for sm in SUBMODELS.values() for f in sm.fields}


def semantic_id_for(f: Field) -> str:
    if f.semantic_id:
        return f.semantic_id
    leaf = f.path.split("/")[-1].replace("{n}", "")
    sm = f.path.split("/")[0]
    return proj(f"{sm}/{leaf}")


def normalize(path_segments: list[str]) -> str | None:
    """Map a concrete idShort path to a dictionary path, or None if it is not defined."""
    import re
    out: list[str] = []
    for seg in path_segments:
        cand = "/".join(out + [seg])
        if cand in FIELDS or not out:
            out.append(seg)
            continue
        base = re.sub(r"\d+$", "", seg) + "{n}"
        if "/".join(out + [base]) in FIELDS:
            out.append(base)
        else:
            return None
    p = "/".join(out)
    return p if p in FIELDS else None
