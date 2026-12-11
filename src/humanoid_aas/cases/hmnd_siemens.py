"""Case C4 (held out): Humanoid HMND 01 wheeled Alpha in tote handling at the Siemens electronics
factory in Erlangen. Written on 2026-12-11 against the run-6 field dictionary and query code, which
were not changed for it.

Source checked on 2026-12-11 (the only source used):
  PR  https://press.siemens.com/global/en/pressrelease/siemens-and-humanoid-bring-physical-ai-factory-floor-deploying-humanoids-industrial
      Siemens press release, 16 April 2026.
"""

from __future__ import annotations

from ..builder import MLP, Cap, Ent, Ref, Rel
from .common import AAS, ASSET, numbered, sm, unknown

PLATFORM_ID = AAS + "HumanoidHMND01"
CONFIG_ID = AAS + "HMND01_Alpha_SiemensErlangen"
STACK_ID = AAS + "HMND01_AutonomyStack"
PR = ("https://press.siemens.com/global/en/pressrelease/"
      "siemens-and-humanoid-bring-physical-ai-factory-floor-deploying-humanoids-industrial")
NOT_IN_PR = "Not stated in the Siemens press release of 16 April 2026."

PLATFORM = {
    "id": PLATFORM_ID, "idShort": "HumanoidHMND01", "assetKind": "Type",
    "globalAssetId": ASSET + "humanoid-hmnd01",
    "description": "Humanoid HMND 01 platform type (wheeled Alpha variant used in the Siemens test).",
    "submodels": {"Nameplate": {
        "URIOfTheProduct": "https://thehumanoid.ai",
        "ManufacturerName": MLP("Humanoid"),                       # PR: "Humanoid's HMND 01"
        "ManufacturerProductDesignation": MLP("HMND 01 humanoid robot"),
        "ManufacturerProductType": "HMND 01",
    }},
}

SOFTWARE = [{
    "id": STACK_ID, "idShort": "HMND01_AutonomyStack", "assetKind": "Type",
    "globalAssetId": ASSET + "humanoid-hmnd01-autonomy",
    "submodels": {
        "SoftwareNameplate": {"SoftwareNameplateType": {
            "URIOfTheProduct": "https://thehumanoid.ai",
            "ManufacturerName": MLP("Humanoid"),
            "ManufacturerProductDesignation": MLP("HMND 01 autonomy software used in the Siemens test"),
            "Version": unknown("The software exists but its version is not published.", "undisclosed"),
        }},
        "SoftwareProvenance": {
            # PR: Isaac Lab "for reinforcement learning and policy training"; whether the deployed
            # tote-handling behavior is one learned policy or a layered stack is not stated.
            "RealizationKind": unknown("PR names Isaac Lab for RL and policy training but not the "
                                       "structure of the deployed stack."),
            "SourceRepository": unknown("Proprietary; not published.", "undisclosed"),
            "SourceRevision": unknown(NOT_IN_PR, "undisclosed"),
            "ArtifactId": unknown(NOT_IN_PR, "undisclosed"),
            "ArtifactRevision": unknown(NOT_IN_PR, "undisclosed"),
            "TrainingData": {"DatasetId": unknown(NOT_IN_PR, "undisclosed")},
            "License": unknown(NOT_IN_PR),
            "Access": "restricted",
            "Documentation": PR,
        },
    },
}]

CAP = "CapabilitySet/CapabilityContainer1/Capability"

CONFIG = {
    "id": CONFIG_ID, "idShort": "HMND01_Alpha_SiemensErlangen", "assetKind": "Instance",
    "globalAssetId": ASSET + "hmnd01-alpha-siemens-erlangen", "assetType": ASSET + "humanoid-hmnd01",
    "submodels": {
        "HierarchicalStructures": {
            "ArcheType": "OneDown",
            "EntryNode": Ent(ASSET + "hmnd01-alpha-siemens-erlangen", {
                "Node1": Ent(ASSET + "humanoid-hmnd01"),
                "HasPart1": Rel(sm(CONFIG_ID, "HierarchicalStructures", "EntryNode"),
                                sm(CONFIG_ID, "HierarchicalStructures", "EntryNode/Node1")),
            }),
        },
        "HumanoidConfiguration": {
            "Platform": Ref("aas:" + PLATFORM_ID),
            "PlatformVariant": "HMND 01 wheeled Alpha",              # PR
            "ExecutionEnvironment": {"Kind": "physical"},
            "Morphology": {
                "LocomotionMode": "wheeled",                          # PR: "wheeled Alpha"
                "EndEffector1": {"Side": "left", "Type": unknown(NOT_IN_PR)},
                "EndEffector2": {"Side": "right", "Type": unknown(NOT_IN_PR)},
            },
            "ProvidedInterface": {},                                  # no signal is published
            "ControlStack": {"Layer1": {"Order": 1, "Role": "task-policy",
                                        "Software": Ref("aas:" + STACK_ID), "Status": "deployed",
                                        "Note": "Modeled as one layer because the release does not "
                                                "describe the stack; edge compute NVIDIA Jetson Thor (PR)."}},
        },
        "CapabilityDescription": {"CapabilitySet": {"CapabilityContainer1": {
            "Capability": Cap("ToteHandling"),
            "CapabilityComment": MLP("Pick, transport and place containers for human operators in "
                                     "factory logistics."),
            "CapabilityRelations": {"CapabilityRealizedBy1": Rel(
                sm(CONFIG_ID, "CapabilityDescription", CAP),
                sm(CONFIG_ID, "HumanoidConfiguration", "ControlStack/Layer1"))},
        }}},
        "CapabilityEvidence": {"EvidenceRecord1": {
            "EvidenceFor": Ref(sm(CONFIG_ID, "CapabilityDescription", CAP)),
            "Task": "urn:aas-robotics:humanoid:0:1:task/ToteHandling",
            "TestedConfiguration": Ref("aas:" + CONFIG_ID),
            "TestedSoftware": {"Item1": {"Software": Ref("aas:" + STACK_ID),
                                         "Version": unknown(NOT_IN_PR, "undisclosed")}},
            "Environment": {"Kind": "physical",
                            "Scene": "Siemens electronics factory, Erlangen; logistics operations"},
            "Procedure": {"Episodes": unknown("The number of pick-and-place attempts is not stated."),
                          "SuccessCriterion": "autonomous pick-and-place of a tote"},
            "Outcome": numbered("Metric", [
                {"Name": "autonomous pick-and-place success rate (reported as above 90 percent)",
                 "Value": 0.9},
                {"Name": "throughput", "Value": 60.0, "Unit": "tote moves per hour"},
                {"Name": "uptime (reported as exceeding 8 hours)", "Value": 8.0, "Unit": "h"},
            ]),
            "Source": {"Kind": "vendor-reported", "Citation": PR, "Date": "2026-04-16",
                       "Access": "public"},
        }},
    },
}

SHELLS = [PLATFORM, *SOFTWARE, CONFIG]
