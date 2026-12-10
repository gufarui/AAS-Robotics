"""Case C1: Unitree G1 in simulation with the NVIDIA GR00T N1.7 apple-to-plate checkpoint.

Sources checked on 2026-12-09:
  MC  https://huggingface.co/nvidia/GR00T-E2E-Reference-Workflow-SIM-G1-N1.7-AppletoPlate-Model
  DS  https://huggingface.co/datasets/nvidia/GR00T-E2E-Reference-Workflow-SIM-G1-N1.7-AppletoPlate-Dataset
  WF  https://github.com/nvidia-isaac/GR00T-E2E-Reference-Workflow/blob/release/v0.2/docs/workflows/g1-static-apple.md
"""

from __future__ import annotations

from ..builder import MLP, Cap, Ent, Prop, Ref, Rel
from .common import AAS, ASSET, G1_ID, numbered, sig, signals, sm, unknown

CONFIG_ID = AAS + "G1_GR00T_AppleToPlate_Sim"
GR00T_ID = AAS + "GR00T_N1_7_G1_AppleToPlate"
WBC_ID = AAS + "IsaacLabArena_G1_WBC"

MC = "https://huggingface.co/nvidia/GR00T-E2E-Reference-Workflow-SIM-G1-N1.7-AppletoPlate-Model"
DS = "https://huggingface.co/datasets/nvidia/GR00T-E2E-Reference-Workflow-SIM-G1-N1.7-AppletoPlate-Dataset"
WF_REPO = "https://github.com/nvidia-isaac/GR00T-E2E-Reference-Workflow"
MODEL_REV = "d3075997eb71095238324746f0507f5d707cd895"
DATA_REV = "36234f4b48dad27f218d8e29ec7710ad5a90b48c"
GR00T_VERSION = "v0.2 (checkpoint at training step 55,000)"
WBC_VERSION_UNKNOWN = unknown("The workflow pins the AGILE artifact used by Isaac Lab-Arena but states no "
                              "version for the combined WBC action term; the model card does not name "
                              "the runtime controller.")

UPPER = "unitree-g1/arms-hands-waist"   # MC: 31-D state, legs excluded

SOFTWARE = [
    {
        "id": GR00T_ID, "idShort": "GR00T_N1_7_G1_AppleToPlate", "assetKind": "Type",
        "globalAssetId": ASSET + "nvidia-gr00t-n1.7-g1-appletoplate",
        "submodels": {
            "SoftwareNameplate": {"SoftwareNameplateType": {
                "URIOfTheProduct": MC,
                "ManufacturerName": MLP("NVIDIA"),
                "ManufacturerProductDesignation": MLP(
                    "GR00T-E2E-Reference-Workflow-SIM-G1-N1.7-AppletoPlate-Model"),
                "Version": GR00T_VERSION,                       # MC
                "ReleaseDate": "2026-10-01",                    # MC
            }},
            "SoftwareProvenance": {
                "RealizationKind": "learned-vla",
                "SourceRepository": WF_REPO,
                "SourceRevision": "release/v0.2",               # branch: does not pin a commit
                "ArtifactId": "nvidia/GR00T-E2E-Reference-Workflow-SIM-G1-N1.7-AppletoPlate-Model",
                "ArtifactRevision": MODEL_REV,
                "BaseModel": "nvidia/GR00T-N1.7-3B",
                "TrainingData": {
                    "DatasetId": "nvidia/GR00T-E2E-Reference-Workflow-SIM-G1-N1.7-AppletoPlate-Dataset",
                    "DatasetRevision": DATA_REV,
                    "Size": "2,500 generated demonstrations from 25 teleoperated seeds; 330,175 frames",
                },
                "License": "NVIDIA Open Model License",
                "Access": "gated",                              # files need accepting HF conditions
                "Documentation": MC,
            },
            "EmbodimentInterface": {
                **signals(
                    sig("EgocentricImage", "requires-observation", "rgb-image", "unitree-g1/head", 1,
                        Resolution="640x480"),
                    sig("Instruction", "requires-observation", "language-instruction", "task", 1),
                    sig("UpperBodyState", "requires-observation", "joint-position", UPPER, 31),
                    sig("UpperBodyAction", "produces-command", "joint-position-target", UPPER, 31,
                        Representation=unknown("The model card lists absolute non-EEF actions in the "
                                               "training config and a relative-action flag whose runtime "
                                               "handling it says requires confirmation.")),
                    sig("BaseHeight", "produces-command", "base-height-command", "unitree-g1/base", 1),
                    sig("Navigation", "produces-command", "base-velocity-command", "unitree-g1/base", 3),
                ),
                "ControlRateHz": unknown(),
                "ActionHorizon": 40,                            # MC
            },
        },
    },
    {
        "id": WBC_ID, "idShort": "IsaacLabArena_G1_WBC", "assetKind": "Type",
        "globalAssetId": ASSET + "isaac-lab-arena-g1-wbc",
        "description": "Isaac Lab-Arena's combined Unitree G1 whole-body-control action term (upper and "
                       "lower body), which runs a separately pinned AGILE artifact. The evaluation runs in "
                       "Isaac Lab-Arena; Pink IK with AGILE is the workflow's demonstration-recording path "
                       "(docs/explanation/architecture.md, docs/how-to/evaluate-checkpoint.md).",
        "submodels": {
            "SoftwareNameplate": {"SoftwareNameplateType": {
                "URIOfTheProduct": WF_REPO,
                "ManufacturerName": MLP("NVIDIA"),
                "ManufacturerProductDesignation": MLP("Isaac Lab-Arena G1 WBC action term"),
                "Version": WBC_VERSION_UNKNOWN,
            }},
            "SoftwareProvenance": {
                "RealizationKind": unknown("The documentation names the AGILE artifact without stating "
                                           "how it is realized."),
                "SourceRepository": WF_REPO,
                "SourceRevision": "release/v0.2",
                "Access": "public",
            },
            "EmbodimentInterface": signals(
                sig("UpperBodyCommand", "requires-observation", "joint-position-target", UPPER, 31),
                sig("BaseHeight", "requires-observation", "base-height-command", "unitree-g1/base", 1),
                sig("Navigation", "requires-observation", "base-velocity-command", "unitree-g1/base", 3),
                sig("JointTargets", "produces-command", "joint-position-target", "unitree-g1/full-body",
                    unknown()),
            ),
        },
    },
]

CAP = "CapabilitySet/CapabilityContainer1/Capability"

CONFIG = {
    "id": CONFIG_ID, "idShort": "G1_GR00T_AppleToPlate_Sim", "assetKind": "Instance",
    "globalAssetId": ASSET + "g1-gr00t-appletoplate-sim", "assetType": ASSET + "unitree-g1",
    "description": "Simulated Unitree G1 in NVIDIA's Static Apple Pick & Place workflow.",
    "submodels": {
        "HierarchicalStructures": {
            "ArcheType": "OneDown",
            "EntryNode": Ent(ASSET + "g1-gr00t-appletoplate-sim", {
                "Node1": Ent(ASSET + "unitree-g1"),
                "HasPart1": Rel(sm(CONFIG_ID, "HierarchicalStructures", "EntryNode"),
                                sm(CONFIG_ID, "HierarchicalStructures", "EntryNode/Node1")),
            }),
        },
        "HumanoidConfiguration": {
            "Platform": Ref("aas:" + G1_ID),
            "PlatformVariant": "G1 whole-body humanoid as simulated in the workflow; 43 DoF stored "
                               "in the dataset; hand model not stated",
            "ExecutionEnvironment": {
                "Kind": "simulation",
                "Simulator": "Isaac Lab-Arena",
                "SimulatorVersion": unknown(),
                "RobotModelSource": WF_REPO + " (Isaac Lab-Arena G1 embodiment)",
                "RobotModelRevision": "release/v0.2",
            },
            "Morphology": {
                "LocomotionMode": "legged-whole-body",
                **numbered("JointGroup", [
                    {"Name": "all stored joints (legs, waist, arms, hands)", "ActuatedDoF": 43},  # DS
                    {"Name": "arms, hands and waist (policy state)", "ActuatedDoF": 31},           # MC
                ]),
                "EndEffector1": {"Side": "left", "Type": unknown(), "Model": unknown()},
                "EndEffector2": {"Side": "right", "Type": unknown(), "Model": unknown()},
            },
            "ProvidedInterface": signals(
                sig("EgocentricImage", "provides-observation", "rgb-image", "unitree-g1/head", 1,
                    Resolution="640x480", RateHz=50.0),          # DS: 640x480 at 50 fps
                sig("UpperBodyState", "provides-observation", "joint-position", UPPER, 31),
                sig("FullBodyState", "provides-observation", "joint-position", "unitree-g1/full-body", 43),
                sig("Instruction", "provides-observation", "language-instruction", "task", 1),
                sig("JointTargets", "accepts-command", "joint-position-target", "unitree-g1/full-body", 43),
            ),
            "ControlStack": {
                "Layer1": {"Order": 1, "Role": "task-policy", "Software": Ref("aas:" + GR00T_ID),
                           "ControlledJointGroups": "arms, hands, waist; base height and navigation "
                                                    "commands", "Status": "evaluated"},
                "Layer2": {"Order": 2, "Role": "whole-body-controller", "Software": Ref("aas:" + WBC_ID),
                           "ControlledJointGroups": "full body", "Status": "evaluated",
                           "Note": "From the workflow's evaluation guide and architecture document; the "
                                   "model card only says that a separate whole-body controller handles "
                                   "locomotion."},
            },
        },
        "CapabilityDescription": {"CapabilitySet": {"CapabilityContainer1": {
            "Capability": Cap("TabletopPickAndPlace"),
            "CapabilityComment": MLP("Move the apple to the plate from egocentric images and a "
                                     "language instruction."),
            "PropertySet": numbered("PropertyContainer", [
                {"PropertyProperty": Prop("apple", "ManipulatedObject")},
                {"PropertyProperty": Prop("plate", "PlacementTarget")},
            ]),
            "CapabilityRelations": {
                "CapabilityRealizedBy1": Rel(sm(CONFIG_ID, "CapabilityDescription", CAP),
                                             sm(CONFIG_ID, "HumanoidConfiguration", "ControlStack/Layer1")),
                "CapabilityRealizedBy2": Rel(sm(CONFIG_ID, "CapabilityDescription", CAP),
                                             sm(CONFIG_ID, "HumanoidConfiguration", "ControlStack/Layer2")),
            },
        }}},
        "CapabilityEvidence": {"EvidenceRecord1": {
            "EvidenceFor": Ref(sm(CONFIG_ID, "CapabilityDescription", CAP)),
            "Task": "urn:aas-robotics:humanoid:0:1:task/TabletopPickAndPlace",
            "TaskDescription": "move the apple to the plate",
            "TestedConfiguration": Ref("aas:" + CONFIG_ID),
            "TestedSoftware": {
                "Item1": {"Software": Ref("aas:" + GR00T_ID), "Version": GR00T_VERSION},
                "Item2": {"Software": Ref("aas:" + WBC_ID), "Version": WBC_VERSION_UNKNOWN},
            },
            "Environment": {"Kind": "simulation", "Simulator": "Isaac Lab-Arena",
                            "Scene": "Static Apple Pick & Place",
                            "Randomization": "apple XY reset jitter +/-0.02 m; plate fixed"},
            "Conditions": {"Condition1": {"Concept": "urn:aas-robotics:humanoid:0:1:concept/ObjectPositionJitter",
                                          "TestedValue": "+/-0.02 m"}},
            "Procedure": {"Episodes": 10000,
                          "SuccessCriterion": "apple on plate with low motion and confirmed contact",
                          "HeldOut": False},
            "Outcome": {"Metric1": {"Name": "success rate", "Value": 0.9842, "Numerator": 9842,
                                    "Denominator": 10000}},
            "Source": {"Kind": "vendor-reported", "Citation": MC, "Revision": MODEL_REV,
                       "Locator": "Evaluation dataset section", "Date": "2026-10-01", "Access": "public"},
            "Caveats": "No held-out test set; all 2,500 demonstrations were used for training. The "
                       "card states that the result does not establish real-robot safety or broad "
                       "out-of-distribution robustness.",
        }},
    },
}

SHELLS = [*SOFTWARE, CONFIG]
