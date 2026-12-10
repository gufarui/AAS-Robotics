"""Case C3 (held out): physical Unitree G1 running NVIDIA GEAR-SONIC, an RL whole-body
motion-tracking controller. Written after the field dictionary was frozen on 2026-12-09.

Sources checked on 2026-12-09:
  GH  https://github.com/NVlabs/GR00T-WholeBodyControl (README: GEAR-SONIC, Model Card)
  PP  https://arxiv.org/abs/2511.07820 (v4, 13 Aug 2026), Science Robotics 11(117) eaed4592
Values marked [S] were read from a model-written summary of the paper's HTML, not verbatim text.
"""

from __future__ import annotations

from ..builder import MLP, Cap, Ent, Ref, Rel
from .common import AAS, ASSET, G1_ID, numbered, sig, signals, sm, unknown

CONFIG_ID = AAS + "G1_SONIC_Physical"
SIM_CONFIG_ID = AAS + "G1_SONIC_Sim"
SONIC_ID = AAS + "GEAR_SONIC"
GH = "https://github.com/NVlabs/GR00T-WholeBodyControl"
PP = "https://arxiv.org/abs/2511.07820v4"
BODY = "unitree-g1/body-29"          # [S] 29 actuated joints; whether hands are included is not stated
SONIC_VERSION = "default release checkpoint (sonic_release/last.pt)"
PAPER_MODEL = unknown("The paper evaluates its largest model (42M parameters, [S]); it does not state "
                      "which released checkpoint corresponds to it.")

SOFTWARE = [{
    "id": SONIC_ID, "idShort": "GEAR_SONIC", "assetKind": "Type",
    "globalAssetId": ASSET + "nvidia-gear-sonic",
    "submodels": {
        "SoftwareNameplate": {"SoftwareNameplateType": {
            "URIOfTheProduct": GH,
            "ManufacturerName": MLP("NVIDIA"),
            "ManufacturerProductDesignation": MLP("GEAR-SONIC universal motion-tracking controller"),
            "Version": SONIC_VERSION,
            "ReleaseDate": "2026-02-19",                       # GH News: original release
        }},
        "SoftwareProvenance": {
            "RealizationKind": "learned-rl-policy",             # GH: PPO training in gear_sonic
            "SourceRepository": GH,
            "SourceRevision": unknown("README shows no tag or commit for the checkpoints."),
            "ArtifactId": "Hugging Face nvidia/GEAR-SONIC",
            "ArtifactRevision": unknown(),
            "TrainingData": {"DatasetId": "motion capture corpus (paper)",
                             "Size": "over 100 million frames from 700 hours"},  # PP abstract
            "License": unknown(),
            "Access": "public",
            "Documentation": PP,
        },
        "EmbodimentInterface": {
            **signals(
                sig("JointPosition", "requires-observation", "joint-position", BODY, 29),
                sig("JointVelocity", "requires-observation", "joint-velocity", BODY, 29),
                sig("RootAngularVelocity", "requires-observation", "base-angular-velocity",
                    "unitree-g1/pelvis", 3),
                sig("Gravity", "requires-observation", "projected-gravity", "unitree-g1/pelvis", 3),
                sig("MotionTokens", "requires-observation", "motion-command-token", "unitree-g1/body",
                    64),                                         # GH: 64-dimensional latent tokens
                sig("JointTargets", "produces-command", "joint-position-target", BODY, 29),
            ),
            "ControlRateHz": 50.0,                              # GH: controller at 50 Hz
        },
    },
}]

CAP = "CapabilitySet/CapabilityContainer1/Capability"


def _record(cfg: str, n: int, value: float, num: int | None, env: str, scene: str, held_out,
            mpjpe, locator: str, metric_note: str | None = None) -> dict:
    metric = {"Name": metric_note or "motions tracked without failure", "Value": value, "Denominator": n}
    if num is not None:
        metric["Numerator"] = num
    return {
        "EvidenceFor": Ref(sm(cfg, "CapabilityDescription", CAP)),
        "Task": "urn:aas-robotics:humanoid:0:1:task/WholeBodyMotionTracking",
        "TestedConfiguration": Ref("aas:" + cfg),
        "TestedSoftware": {"Item1": {"Software": Ref("aas:" + SONIC_ID), "Version": PAPER_MODEL}},
        "Environment": {"Kind": env, **({"Simulator": "Isaac Lab"} if env == "simulation" else {}),
                        "Scene": scene},
        "Procedure": {"Episodes": n, "SuccessCriterion": "root or end-effector height within 0.25 m "
                                                          "of the reference", "HeldOut": held_out},
        "Outcome": numbered("Metric", [metric] + ([{"Name": "MPJPE-L", "Value": mpjpe, "Unit": "mm"}]
                                                  if mpjpe is not None else [])),
        "Source": {"Kind": "author-reported", "Citation": PP, "Locator": locator, "Date": "2026-08-13",
                   "Access": "public"},
    }


def _config(cfg: str, short: str, asset: str, env: dict, records: dict) -> dict:
    return {
    "id": cfg, "idShort": short, "assetKind": "Instance",
    "globalAssetId": ASSET + asset, "assetType": ASSET + "unitree-g1",
    "submodels": {
        "HierarchicalStructures": {
            "ArcheType": "OneDown",
            "EntryNode": Ent(ASSET + asset, {
                "Node1": Ent(ASSET + "unitree-g1"),
                "HasPart1": Rel(sm(cfg, "HierarchicalStructures", "EntryNode"),
                                sm(cfg, "HierarchicalStructures", "EntryNode/Node1")),
            }),
        },
        "HumanoidConfiguration": {
            "Platform": Ref("aas:" + G1_ID),
            "PlatformVariant": "G1 with 29 actuated joints controlled by the policy [S]; hands not stated",
            "ExecutionEnvironment": env,
            "Morphology": {
                "LocomotionMode": "legged-whole-body",
                "JointGroup1": {"Name": "body joints tracked by the policy", "ActuatedDoF": 29},
                "EndEffector1": {"Side": "left", "Type": unknown()},
                "EndEffector2": {"Side": "right", "Type": unknown()},
            },
            "ProvidedInterface": signals(
                sig("JointPosition", "provides-observation", "joint-position", BODY, 29),
                sig("JointVelocity", "provides-observation", "joint-velocity", BODY, 29),
                sig("RootAngularVelocity", "provides-observation", "base-angular-velocity",
                    "unitree-g1/pelvis", 3),
                sig("Gravity", "provides-observation", "projected-gravity", "unitree-g1/pelvis", 3),
                sig("MotionTokens", "provides-observation", "motion-command-token", "unitree-g1/body", 64),
                sig("JointTargets", "accepts-command", "joint-position-target", BODY, 29),
            ),
            "ControlStack": {"Layer1": {"Order": 1, "Role": "motion-tracking-policy",
                                        "Software": Ref("aas:" + SONIC_ID),
                                        "ControlledJointGroups": "body (29 joints)", "Status": "deployed",
                                        "Note": "Motion commands come from teleoperation, a kinematic "
                                                "planner or a VLA through a shared token space."}},
        },
        "CapabilityDescription": {"CapabilitySet": {"CapabilityContainer1": {
            "Capability": Cap("WholeBodyMotionTracking"),
            "CapabilityComment": MLP("Track whole-body reference motions from robot, human or hybrid "
                                     "motion commands."),
            "CapabilityRelations": {"CapabilityRealizedBy1": Rel(
                sm(cfg, "CapabilityDescription", CAP),
                sm(cfg, "HumanoidConfiguration", "ControlStack/Layer1"))},
        }}},
        "CapabilityEvidence": records,
    },
}


CONFIG = _config(CONFIG_ID, "G1_SONIC_Physical", "g1-sonic-physical", {"Kind": "physical"}, {
    "EvidenceRecord1": _record(CONFIG_ID, 124, 123 / 124, 123, "physical", "124 diverse motion sequences, "
                               "one trial each", unknown(), 25.7, "Sec. 2.1 Real-World Evaluation; Fig. 2K-L"),
})

# Simulation configuration of the same platform and policy (simulation and hardware are separate
# configurations in the model; added 2026-12-10 after review, no dictionary change).
SIM_CONFIG = _config(SIM_CONFIG_ID, "G1_SONIC_Sim", "g1-sonic-sim",
                     {"Kind": "simulation", "Simulator": "Isaac Lab", "SimulatorVersion": unknown()}, {
    "EvidenceRecord1": _record(SIM_CONFIG_ID, 7016, 0.996, None, "simulation", "test-content split "
                               "(182 sub-categories absent from training)", True, 23.8,
                               "Sec. 2.1 Scaling Up Motion Tracking; Fig. 2A-C",
                               "motions tracked without failure (mean of n=6 reported evaluations)"),
    "EvidenceRecord2": _record(SIM_CONFIG_ID, 124, 1.0, 124, "simulation", "the same 124 motion sequences "
                               "as the physical evaluation", unknown(), None,
                               "Sec. 2.1 Real-World Evaluation; Fig. 2L (simulation bar)"),
})

SHELLS = [*SOFTWARE, CONFIG, SIM_CONFIG]
