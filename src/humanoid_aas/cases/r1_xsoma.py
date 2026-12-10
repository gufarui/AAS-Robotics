"""Case C2: Unitree R1 with Dex1-1 grippers and a layered stack (XSoma RL leg policy, model-based
arm IK, planned UnifoLM-WLA task policy). Public sources only.

Two configurations of the same platform:
  C2a  the XSoma training and evaluation model (rigid gripper masses, MuJoCo Warp).
  C2b  a physical R1 (5-DoF arms) with actuated Dex1-1 grippers and a head camera, running a layered
       stack assembled from public components. It has no evaluation evidence of its own.

Sources checked on 2026-12-10 (all public):
  XS  https://github.com/gufarui/Xsoma4R1/blob/c1454e5f767c3f6cfd020c7a1fa09e40c9424a0b/docs/r1.md
  XR  https://github.com/unitreerobotics/xr_teleoperate at 7e5026e4732cf166bcd1210d7958a75575d5fc95
      (R1_A5_ArmIK in teleop/robot_control/robot_arm_ik.py; Dex1 gripper controller)
  UW  https://github.com/unitreerobotics/unifolm-wla at 0a1aa87be8f775c7883fcd27216e3666ac18a8c5
      (docs/robot_action_state_processing_en.md: masked 54-D action and 60-D state layouts)
"""

from __future__ import annotations

from ..builder import MLP, Cap, Ent, Prop, Ref, Rel, Rng
from .common import AAS, ASSET, R1_ID, numbered, sig, signals, sm, unknown

XSOMA_ID = AAS + "XSoma_R1_Dex1_LegPolicy"
IK_ID = AAS + "Unitree_XRTeleoperate_R1A5_ArmIK"
WLA_ID = AAS + "UnifoLM_WLA_1_0_Base"
ARMGEN_ID = AAS + "XSoma_RandomArmTrajectories"
C2A_ID = AAS + "R1_Dex1Rigid_XSomaEval_Sim"
C2B_ID = AAS + "R1_Dex1_HeadCam_Physical"

XS_REV = "c1454e5f767c3f6cfd020c7a1fa09e40c9424a0b"
XS = f"https://github.com/gufarui/Xsoma4R1/blob/{XS_REV}/docs/r1.md"
XR_REV = "7e5026e4732cf166bcd1210d7958a75575d5fc95"
XR = "https://github.com/unitreerobotics/xr_teleoperate"
UW_REV = "0a1aa87be8f775c7883fcd27216e3666ac18a8c5"
UW = "https://github.com/unitreerobotics/unifolm-wla"
UW_DOC = f"{UW}/blob/{UW_REV}/docs/robot_action_state_processing_en.md"
XSOMA_FIRST_VERSION = "run r1_first (branch r1)"
XSOMA_VERSION = "run r1_dex1_feet (branch r1)"
TASK = "urn:aas-robotics:humanoid:0:1:task/"
CONCEPT = "urn:aas-robotics:humanoid:0:1:concept/"

LEGS = "unitree-r1/legs-waist"     # XS: the policy drives 14 joints (legs and waist)
ARMS = "unitree-r1/arms"           # XS: 5 per arm

SOFTWARE = [
    {
        "id": XSOMA_ID, "idShort": "XSoma_R1_Dex1_LegPolicy", "assetKind": "Type",
        "globalAssetId": ASSET + "xsoma-r1-dex1-feet",
        "submodels": {
            "SoftwareNameplate": {"SoftwareNameplateType": {
                "URIOfTheProduct": "https://github.com/gufarui/Xsoma4R1",
                "ManufacturerName": MLP("AAS-Robotics project lead (fork of XSoma)"),
                "ManufacturerProductDesignation": MLP("XSoma leg and waist policy for R1 with Dex1-1"),
                "Version": XSOMA_VERSION,
            }},
            "SoftwareProvenance": {
                "RealizationKind": "learned-rl-policy",
                "SourceRepository": "https://github.com/gufarui/Xsoma4R1",
                "SourceRevision": XS_REV,
                "ArtifactId": "runs/r1_dex1_feet (exported as policies/xsoma_r1_dex1_feet.npz)",
                "ArtifactRevision": unknown("The checkpoint file is not published with a hash."),
                "License": unknown(),
                "Access": "public",
                "Documentation": XS,
            },
            "EmbodimentInterface": {
                **signals(
                    sig("LegWaistState", "requires-observation", "joint-position", LEGS, 14),
                    sig("ArmState", "requires-observation", "joint-position", ARMS, 10),
                    sig("BaseAngularVelocity", "requires-observation", "base-angular-velocity",
                        "unitree-r1/pelvis", 3),
                    sig("Gravity", "requires-observation", "projected-gravity", "unitree-r1/pelvis", 3),
                    sig("VelocityCommand", "requires-observation", "base-velocity-command",
                        "unitree-r1/base", 3, Frame="pelvis"),
                    sig("ArmTargets", "requires-observation", "joint-position-target", ARMS, 10),
                    sig("LegWaistTargets", "produces-command", "joint-position-target", LEGS, 14,
                        Representation="default pose + 0.25 x action"),
                ),
                "ControlRateHz": 50.0,
            },
        },
    },
    {
        "id": ARMGEN_ID, "idShort": "XSoma_RandomArmTrajectories", "assetKind": "Type",
        "globalAssetId": ASSET + "xsoma-r1-arm-trajectories",
        "description": "Evaluation-time arm motion generator: per-joint centre plus two sinusoids.",
        "submodels": {
            "SoftwareNameplate": {"SoftwareNameplateType": {
                "URIOfTheProduct": "https://github.com/gufarui/Xsoma4R1",
                "ManufacturerName": MLP("AAS-Robotics project lead (fork of XSoma)"),
                "ManufacturerProductDesignation": MLP("XSoma R1 external arm trajectory generator"),
                "Version": "task.sample_arm at " + XS_REV[:7],
            }},
            "SoftwareProvenance": {"RealizationKind": "scripted", "SourceRepository":
                                   "https://github.com/gufarui/Xsoma4R1", "SourceRevision": XS_REV,
                                   "Access": "public"},
            "EmbodimentInterface": signals(
                sig("ArmTargets", "produces-command", "joint-position-target", ARMS, 10)),
        },
    },
    {
        "id": IK_ID, "idShort": "Unitree_XRTeleoperate_R1A5_ArmIK", "assetKind": "Type",
        "globalAssetId": ASSET + "unitree-xr-teleoperate-r1a5-arm-ik",
        "description": "Pinocchio/CasADi IK for the R1 5-DoF arms (R1_A5_ArmIK) with the Dex1 gripper "
                       "controller; converts two wrist pose targets into arm joint targets.",
        "submodels": {
            "SoftwareNameplate": {"SoftwareNameplateType": {
                "URIOfTheProduct": XR,
                "ManufacturerName": MLP("Unitree Robotics"),
                "ManufacturerProductDesignation": MLP("xr_teleoperate R1_A5_ArmIK and Dex1 controller"),
                "Version": "commit " + XR_REV[:7],
            }},
            "SoftwareProvenance": {"RealizationKind": "model-based", "SourceRepository": XR,
                                   "SourceRevision": XR_REV, "License": unknown(), "Access": "public",
                                   "Documentation": XR + "/blob/" + XR_REV + "/README.md"},
            "EmbodimentInterface": {
                **signals(
                    sig("EETargets", "requires-observation", "ee-pose-target", "unitree-r1/grippers", 12,
                        Representation="absolute wrist poses"),
                    sig("GripperTargets", "requires-observation", "gripper-position-target",
                        "unitree-r1/grippers", 2),
                    sig("ArmState", "requires-observation", "joint-position", ARMS, 10),
                    sig("ArmTargets", "produces-command", "joint-position-target", ARMS, 10),
                    sig("GripperCommand", "produces-command", "gripper-position-target",
                        "unitree-r1/grippers", 2),
                ),
                "ControlRateHz": unknown(),
            },
        },
    },
    {
        "id": WLA_ID, "idShort": "UnifoLM_WLA_1_0_Base", "assetKind": "Type",
        "globalAssetId": ASSET + "unifolm-wla-1-0-base",
        "description": "Unitree's embodiment-masked VLA. The published layouts cover end effectors, grippers, "
                       "waist and base commands; R1 is not among the published training embodiments.",
        "submodels": {
            "SoftwareNameplate": {"SoftwareNameplateType": {
                "URIOfTheProduct": UW,
                "ManufacturerName": MLP("Unitree Robotics"),
                "ManufacturerProductDesignation": MLP("UnifoLM-WLA-1.0-Base"),
                "Version": "repository commit " + UW_REV[:7],
            }},
            "SoftwareProvenance": {
                "RealizationKind": "learned-vla",
                "SourceRepository": UW, "SourceRevision": UW_REV,
                "ArtifactRevision": unknown("No checkpoint hash is cited here."),
                "TrainingData": {"DatasetId": "UnifoLM G1 Dex1 datasets (Hugging Face collection)",
                                 "Size": unknown()},
                "License": unknown(),
                "Access": "public",
                "Documentation": UW_DOC,
            },
            "EmbodimentInterface": {
                **signals(
                    sig("HeadImage", "requires-observation", "rgb-image", "unitree-r1/head", 1),
                    sig("Instruction", "requires-observation", "language-instruction", "task", 1),
                    sig("EEState", "requires-observation", "ee-pose", "unitree-r1/grippers", 18,
                        Frame="pelvis"),
                    sig("GripperState", "requires-observation", "gripper-position", "unitree-r1/grippers", 2),
                    sig("WaistState", "requires-observation", "joint-position", "unitree-r1/waist", 3),
                    sig("EETargets", "produces-command", "ee-pose-target", "unitree-r1/grippers", 12,
                        Frame="pelvis", Representation="relative to the current end-effector pose"),
                    sig("GripperTargets", "produces-command", "gripper-position-target",
                        "unitree-r1/grippers", 2),
                    sig("BaseCommand", "produces-command", "base-velocity-command", "unitree-r1/base", 3),
                ),
                "ControlRateHz": unknown(),
                "ActionHorizon": unknown(),
            },
        },
    },
]

LOCO_PROPS = numbered("PropertyContainer", [
    {"PropertyRange": Rng(0.0, 3.0, "PayloadMass")},          # XS: box U[0.5, 3] kg, 25 % none
    {"PropertyRange": Rng(-0.5, 1.0, "ForwardSpeedCommand")},  # XS command ranges
    {"PropertyRange": Rng(-0.5, 0.5, "LateralSpeedCommand")},
    {"PropertyRange": Rng(-1.0, 1.0, "YawRateCommand")},
])

R1_MORPH_C2A = {
    "LocomotionMode": "legged-whole-body",
    **numbered("JointGroup", [{"Name": "legs", "ActuatedDoF": 12}, {"Name": "waist", "ActuatedDoF": 2},
                              {"Name": "arms", "ActuatedDoF": 10}]),
    "EndEffector1": {"Side": "left", "Type": "parallel-gripper", "Model": "Dex1-1 (rigid mass, fingers open)",
                     "ActuatedDoF": 0},
    "EndEffector2": {"Side": "right", "Type": "parallel-gripper", "Model": "Dex1-1 (rigid mass, fingers open)",
                     "ActuatedDoF": 0},
}

LOCO_CAP = "CapabilitySet/CapabilityContainer1/Capability"


def _xsoma_record(n_episodes: int, value: float, vel_err: float, yaw_err: float, posture: str,
                  locator: str, version: str = XSOMA_VERSION) -> dict:
    return {
        "EvidenceFor": Ref(sm(C2A_ID, "CapabilityDescription", LOCO_CAP)),
        "Task": TASK + "VelocityCommandedLocomotion",
        "TestedConfiguration": Ref("aas:" + C2A_ID),
        "TestedSoftware": {"Item1": {"Software": Ref("aas:" + XSOMA_ID), "Version": version}},
        "Environment": {"Kind": "simulation", "Simulator": "MuJoCo Warp",
                        "Scene": "rough terrain at scale 0.5",
                        "Randomization": "training randomization, pushes, box payloads, external arm motion"},
        "Conditions": numbered("Condition", [
            {"Concept": CONCEPT + "PayloadMass", "TestedRange": Rng(0.0, 3.0)},   # XS: no box or U[0.5, 3] kg
            {"Concept": CONCEPT + "ArmPosture", "TestedValue": posture},
            {"Concept": CONCEPT + "Terrain", "TestedValue": "rough, scale 0.5"},
        ]),
        "Procedure": {"Episodes": n_episodes, "EpisodeDurationS": 20.0,
                      "SuccessCriterion": "episode without a fall (pelvis, hip, thigh, torso, head or "
                                          "arm-link contact)",
                      "HeldOut": posture != "random arm trajectories"},
        "Outcome": numbered("Metric", [
            {"Name": "episodes without a fall", "Value": value, "Denominator": n_episodes},
            {"Name": "velocity tracking error", "Value": vel_err, "Unit": "m/s"},
            {"Name": "yaw-rate tracking error", "Value": yaw_err, "Unit": "rad/s"},
        ]),
        "Source": {"Kind": "project-measured", "Citation": XS, "Revision": XS_REV, "Locator": locator,
                   "Date": "2026-11-26", "Access": "public"},
        "Caveats": "One training run; self-collisions off. Three quarters of the episodes carry a box of "
                   "0.5-3 kg, the others none.",
    }


C2A = {
    "id": C2A_ID, "idShort": "R1_Dex1Rigid_XSomaEval_Sim", "assetKind": "Instance",
    "globalAssetId": ASSET + "r1-dex1rigid-xsoma-sim", "assetType": ASSET + "unitree-r1",
    "description": "R1 24-DoF MJCF with Dex1-1 grippers as rigid masses, used to train and evaluate "
                   "the XSoma leg policy.",
    "submodels": {
        "HierarchicalStructures": {
            "ArcheType": "OneDown",
            "EntryNode": Ent(ASSET + "r1-dex1rigid-xsoma-sim", {
                "Node1": Ent(ASSET + "unitree-r1"),
                "Node2": Ent(ASSET + "unitree-dex1-1", {"BulkCount": 2}),
                "HasPart1": Rel(sm(C2A_ID, "HierarchicalStructures", "EntryNode"),
                                sm(C2A_ID, "HierarchicalStructures", "EntryNode/Node1")),
                "HasPart2": Rel(sm(C2A_ID, "HierarchicalStructures", "EntryNode"),
                                sm(C2A_ID, "HierarchicalStructures", "EntryNode/Node2")),
            }),
        },
        "HumanoidConfiguration": {
            "Platform": Ref("aas:" + R1_ID),
            "PlatformVariant": "R1 24-DoF (5-DoF arms) from Unitree unitree_rl_mjlab with Dex1-1 masses",
            "ExecutionEnvironment": {
                "Kind": "simulation", "Simulator": "MuJoCo Warp", "SimulatorVersion": unknown(),
                "RobotModelSource": "Xsoma4R1 assets/r1_24dof.xml (tools/make_r1_xml.py --dex1)",
                "RobotModelRevision": XS_REV,
            },
            "Morphology": R1_MORPH_C2A,
            "ProvidedInterface": signals(
                sig("LegWaistState", "provides-observation", "joint-position", LEGS, 14),
                sig("ArmState", "provides-observation", "joint-position", ARMS, 10),
                sig("BaseAngularVelocity", "provides-observation", "base-angular-velocity",
                    "unitree-r1/pelvis", 3),
                sig("Gravity", "provides-observation", "projected-gravity", "unitree-r1/pelvis", 3),
                sig("VelocityCommand", "provides-observation", "base-velocity-command", "unitree-r1/base", 3),
                sig("LegWaistTargets", "accepts-command", "joint-position-target", LEGS, 14),
                sig("ArmTargets", "accepts-command", "joint-position-target", ARMS, 10),
            ),
            "ControlStack": {
                "Layer1": {"Order": 1, "Role": "trajectory-generator", "Software": Ref("aas:" + ARMGEN_ID),
                           "ControlledJointGroups": "arms", "Status": "evaluated"},
                "Layer2": {"Order": 2, "Role": "locomotion-policy", "Software": Ref("aas:" + XSOMA_ID),
                           "ControlledJointGroups": "legs, waist", "Status": "evaluated"},
            },
        },
        "CapabilityDescription": {"CapabilitySet": {"CapabilityContainer1": {
            "Capability": Cap("VelocityCommandedLocomotion"),
            "CapabilityComment": MLP("Track base velocity commands while the arms move or hold a box."),
            "PropertySet": LOCO_PROPS,
            "CapabilityRelations": {"CapabilityRealizedBy1": Rel(
                sm(C2A_ID, "CapabilityDescription", LOCO_CAP),
                sm(C2A_ID, "HumanoidConfiguration", "ControlStack/Layer2"))},
        }}},
        "CapabilityEvidence": {
            "EvidenceRecord1": _xsoma_record(2048, 0.995, 0.20, 0.15, "random arm trajectories",
                                             "Dex1-1 grippers, box payload, gait fix; r1_dex1_feet row"),
            "EvidenceRecord2": _xsoma_record(2048, 0.993, 0.19, 0.12, "two-handed holding pose (never trained)",
                                             "Box holding, never trained; r1_dex1_feet row"),
            "EvidenceRecord3": _xsoma_record(2048, 0.993, 0.18, 0.14, "random arm trajectories",
                                             "Dex1-1 table; first R1 policy row (trained without grippers)",
                                             XSOMA_FIRST_VERSION),
        },
    },
}

CARRY_CAP = "CapabilitySet/CapabilityContainer2/Capability"
GRASP_CAP = "CapabilitySet/CapabilityContainer3/Capability"
C2B_LOCO_CAP = "CapabilitySet/CapabilityContainer1/Capability"


C2B = {
    "id": C2B_ID, "idShort": "R1_Dex1_HeadCam_Physical", "assetKind": "Instance",
    "globalAssetId": ASSET + "r1-dex1-headcam-physical", "assetType": ASSET + "unitree-r1",
    "description": "Physical R1 with 5-DoF arms, two actuated Dex1-1 grippers and a head camera, running a "
                   "layered stack of public components. No evaluation of this configuration is published.",
    "submodels": {
        "HierarchicalStructures": {
            "ArcheType": "OneDown",
            "EntryNode": Ent(ASSET + "r1-dex1-headcam-physical", {
                "Node1": Ent(ASSET + "unitree-r1"),
                "Node2": Ent(ASSET + "unitree-dex1-1", {"BulkCount": 2}),
                "Node3": Ent(ASSET + "unitree-r1-head-stereo-camera"),
                **{f"HasPart{i}": Rel(sm(C2B_ID, "HierarchicalStructures", "EntryNode"),
                                      sm(C2B_ID, "HierarchicalStructures", f"EntryNode/Node{i}"))
                   for i in (1, 2, 3)},
            }),
        },
        "HumanoidConfiguration": {
            "Platform": Ref("aas:" + R1_ID),
            "PlatformVariant": "R1 with 5-DoF arms (R1_A5), two Dex1-1 grippers, head camera; "
                               "no wrist cameras",
            "ExecutionEnvironment": {"Kind": "physical"},
            "Morphology": {
                "LocomotionMode": "legged-whole-body",
                **numbered("JointGroup", [{"Name": "legs", "ActuatedDoF": 12},
                                          {"Name": "waist", "ActuatedDoF": 2},
                                          {"Name": "arms", "ActuatedDoF": 10}]),
                "EndEffector1": {"Side": "left", "Type": "parallel-gripper", "Model": "Dex1-1",
                                 "ActuatedDoF": 1},
                "EndEffector2": {"Side": "right", "Type": "parallel-gripper", "Model": "Dex1-1",
                                 "ActuatedDoF": 1},
            },
            "ProvidedInterface": signals(
                sig("HeadImage", "provides-observation", "rgb-image", "unitree-r1/head", 1),
                sig("Instruction", "provides-observation", "language-instruction", "task", 1),
                sig("LegWaistState", "provides-observation", "joint-position", LEGS, 14),
                sig("ArmState", "provides-observation", "joint-position", ARMS, 10),
                sig("WaistState", "provides-observation", "joint-position", "unitree-r1/waist", 3),
                sig("EEState", "provides-observation", "ee-pose", "unitree-r1/grippers", 18, Frame="pelvis"),
                sig("GripperState", "provides-observation", "gripper-position", "unitree-r1/grippers", 2),
                sig("BaseAngularVelocity", "provides-observation", "base-angular-velocity",
                    "unitree-r1/pelvis", 3),
                sig("Gravity", "provides-observation", "projected-gravity", "unitree-r1/pelvis", 3),
                sig("LegWaistTargets", "accepts-command", "joint-position-target", LEGS, 14),
                sig("ArmTargets", "accepts-command", "joint-position-target", ARMS, 10),
                sig("GripperCommand", "accepts-command", "gripper-position-target", "unitree-r1/grippers", 2),
            ),
            "ControlStack": {
                "Layer1": {"Order": 1, "Role": "task-policy", "Software": Ref("aas:" + WLA_ID),
                           "ControlledJointGroups": "end-effector poses, grippers, base velocity",
                           "Status": "planned"},
                "Layer2": {"Order": 2, "Role": "arm-controller", "Software": Ref("aas:" + IK_ID),
                           "ControlledJointGroups": "arms, grippers", "Status": "planned",
                           "Note": "UnifoLM-WLA emits relative end-effector deltas; this IK takes absolute "
                                   "wrist poses, so an integration step accumulates them."},
                "Layer3": {"Order": 3, "Role": "locomotion-policy", "Software": Ref("aas:" + XSOMA_ID),
                           "ControlledJointGroups": "legs, waist", "Status": "planned",
                           "Note": "Evaluated only on configuration C2a in simulation; no sim-to-real yet "
                                   "(Xsoma4R1 docs/r1.md)."},
            },
        },
        "CapabilityDescription": {"CapabilitySet": {
            "CapabilityContainer1": {
                "Capability": Cap("VelocityCommandedLocomotion"),
                "PropertySet": LOCO_PROPS,
                "CapabilityRelations": {"CapabilityRealizedBy1": Rel(
                    sm(C2B_ID, "CapabilityDescription", C2B_LOCO_CAP),
                    sm(C2B_ID, "HumanoidConfiguration", "ControlStack/Layer3"))},
            },
            "CapabilityContainer2": {
                "Capability": Cap("BimanualBinCarry"),
                "CapabilityComment": MLP("Pick up a VDA KLT 3215 bin with both grippers at station A, "
                                         "carry it and place it at station B."),
                "PropertySet": numbered("PropertyContainer", [
                    {"PropertyProperty": Prop("VDA KLT 3215 bin", "ManipulatedObject")},
                    {"PropertyRange": Rng(0.0, 3.0, "PayloadMass")},
                ]),
                "CapabilityRelations": {
                    **{f"CapabilityRealizedBy{i}": Rel(
                        sm(C2B_ID, "CapabilityDescription", CARRY_CAP),
                        sm(C2B_ID, "HumanoidConfiguration", f"ControlStack/Layer{i}")) for i in (1, 2, 3)},
                    "ComposedOfSet": {"ComposedOfContainer1": {
                        "CapabilityComposedOf1": Rel(sm(C2B_ID, "CapabilityDescription", CARRY_CAP),
                                                     sm(C2B_ID, "CapabilityDescription", C2B_LOCO_CAP)),
                        "CapabilityComposedOf2": Rel(sm(C2B_ID, "CapabilityDescription", CARRY_CAP),
                                                     sm(C2B_ID, "CapabilityDescription", GRASP_CAP)),
                    }},
                },
            },
            "CapabilityContainer3": {
                "Capability": Cap("BimanualGrasp"),
                "CapabilityRelations": {
                    f"CapabilityRealizedBy{i}": Rel(
                        sm(C2B_ID, "CapabilityDescription", GRASP_CAP),
                        sm(C2B_ID, "HumanoidConfiguration", f"ControlStack/Layer{i}")) for i in (1, 2)},
            },
        }},
    },
}

SHELLS = [*SOFTWARE, C2A, C2B]
