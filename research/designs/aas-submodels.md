# AAS modeling design for humanoid robots

Status: proposal, version 0.2 (9 December 2026). Implemented in `src/humanoid_aas/` and checked on three cases, one held out from the design. Used in the ETFA 2027 manuscript (`paper/`). Not yet reviewed by Markus Rentschler or with factory data. [Project scope](../CONTEXT.md) · [Validation record](../experiments/aas-instance-validation.md) · [Sources](../LANDSCAPE.md#humanoid-reference-cases)

## Problem

A humanoid robot's ability to do a task depends on the platform variant, its end effectors and sensors, the execution environment, and a stack of software layers. These layers can be a vision-language-action (VLA) policy, a reinforcement-learning (RL) locomotion or tracking policy, a model-based whole-body controller or inverse kinematics (IK), or scripted code. Learned layers make capability an empirical matter: a capability is only as good as the evaluations behind it, and those evaluations hold for a specific configuration, software version, environment and set of conditions.

IDTA 02020 Capability Description specifies what a resource offers, its properties and constraints, and how capabilities compose. Its specification states that the realizing skill should come from a skill submodel that IDTA has not yet developed. It has no element for evidence or assurance. The model therefore has to add two things: a description of the layered realization, and evidence records that a query can compare against a requested configuration. [IDTA 02020 v1.0, Sec. 1.8.4](https://industrialdigitaltwin.org/en/wp-content/uploads/sites/2/2026/04/IDTA-02020_Submodel_Capability_Description.pdf)

## Constraints

- Reuse IDTA templates where they cover a field, and keep their idShorts and semantic IDs. Add project extensions only where a case needs them.
- The model must not assume a VLA. A stack can contain any mix of learned, model-based and scripted layers.
- Public and restricted sources must both fit. A restricted artifact is cited by an identifier and marked restricted.
- Missing information is common in public releases (hand model, controller version, checkpoint hash). The model must record it as missing, not guess or omit it.

## Structure

Each case uses three kinds of shells.

| Shell | Asset kind | Submodels | Purpose |
| --- | --- | --- | --- |
| Platform | Type | Nameplate (IDTA 02006) | The robot product, e.g. Unitree G1 |
| Software | Type | SoftwareNameplate (IDTA 02007), SoftwareProvenance, EmbodimentInterface | A policy, controller or other software artifact with its version, origin and interface |
| Configuration | Instance | HierarchicalStructures (IDTA 02011), HumanoidConfiguration, CapabilityDescription (IDTA 02020), CapabilityEvidence | A configured robot in an environment running a specific control stack |

The configuration is the unit that capabilities and evidence attach to. A simulation model and a physical robot are separate configurations, as are two simulation models of the same platform. This choice decides whether evidence carries over, so it is explicit.

![Model structure](../../paper/figures/model-structure.svg)

### Decisions

1. **Capabilities are offered by configurations, not by software.** A checkpoint does not move the apple; the G1 running that checkpoint above a particular whole-body controller in a particular simulator does. The software shell carries only what is true of the artifact everywhere: version, provenance and interface.
2. **CapabilityRealizedBy points to control-stack layers.** IDTA 02020 expects a skill submodel that does not exist yet. A capability is realized by one or more ordered layers in `HumanoidConfiguration/ControlStack`, and each layer references a software shell. This records which software versions a capability depends on. A future IDTA skill submodel could replace the layer as the relationship target.
3. **The realization kind is a property of the software, not of the model structure.** `RealizationKind` is one of learned-vla, learned-rl-policy, model-based or scripted. The same structure describes GR00T above a whole-body controller, an RL leg policy below an IK controller, and a single RL tracking controller.
4. **Evidence is a separate submodel with explicit match keys.** A `CapabilityEvidence/EvidenceRecord` references the capability, the tested configuration and each tested software version, and records environment, conditions, procedure, outcome (numerator and denominator where reported) and source kind (vendor-reported, author-reported, project-measured, independent) with access level (public, gated, restricted).
5. **Missing values are explicit.** Any value field may be empty with a `ValueStatus` qualifier: unknown (sources do not say), undisclosed (exists but not shared), or not-applicable (e.g. a version of a policy not yet trained). The element description says why.
6. **Interface signals are typed and platform-qualified.** Each signal has a direction, kind, body scope (e.g. `unitree-r1/arms`), dimension, and optional frame, representation, resolution and rate. The interface check compares these fields.
7. **Composition uses IDTA 02020 ComposedOfSet.** Loco-manipulation (carry a bin) is composed of locomotion and bimanual grasping. Component evidence is reported but does not count as evidence for the composite.

## Query semantics

A task request names a task class, a target configuration, an environment kind and optional condition values (e.g. payload 3 kg). The query returns one verdict and the per-record comparison behind it. A record is compared on five keys: task class, tested configuration, the version of every software layer that realizes the capability, environment kind, and each requested condition against the tested range or value. A key that cannot be compared because a value is missing is a gap, not a match.

| Verdict | Meaning |
| --- | --- |
| EVIDENCED | At least one record matches on every key |
| EVIDENCED_INCOMPLETE | No key contradicts the request, but at least one cannot be confirmed |
| EVIDENCE_MISMATCH | Records exist for the task; each contradicts the request on some key |
| COMPONENT_EVIDENCE_ONLY | No record for the capability; some of its components have evidence |
| DECLARED_ONLY | Offered, with no evidence for it or its components |
| OUTSIDE_DECLARED_RANGE | A requested value lies outside the declared property range (matching evidence beyond the declaration is reported) |
| NOT_OFFERED | The configuration offers no capability of that task class |

The verdict does not rank or pool results. It reports the outcome, trial count and source kind of each record, and leaves it to the reader to judge evidence strength (for example a vendor's 10,000 trials against an author's 124 physical motions).

What a verdict means, precisely:
- EVIDENCED says that a record's protocol covers the request on the five keys; a condition matches when the requested value lies in the tested range, which is treated as continuous.
- The environment key compares the kind (simulation or physical), not the simulator or scene. Software versions are compared as the Software Nameplate version strings, not through provenance fields such as checkpoint revisions.
- Only layers linked by `CapabilityRealizedBy` are version-checked; other layers in the stack (e.g. C2a's scripted arm motion, part of the test setup) are not.
- Precedence: NOT_OFFERED is decided first; a requested value outside the declared range overrides any evidence verdict; otherwise the strongest record decides.
- The query assumes one offered capability per task class and configuration and uses the first if there are several (it then adds a note). It selects records by task class, not by `EvidenceFor`, so that records for other configurations of the same task are reported as mismatches.
- `CapabilityRealizedBy` pointing to a control-stack layer is this project's adaptation of IDTA 02020, which expects a skill as the second endpoint. The builder checks instances against the project's field dictionary; conformance to the IDTA templates as a whole is not checked.

The interface check asks whether a software can run in a configuration. Every required observation must be provided by the robot or produced by another layer, and every produced command must be accepted by the robot or consumed by another layer, with equal kind, body scope and dimension, equal resolution where required, and equal representation where both sides declare one. The result is COMPATIBLE, INCOMPLETE (a dimension is unknown) or INCOMPATIBLE. It is a static comparison of declared metadata: it does not compare frames, units or rates, and COMPATIBLE does not mean the software has been run in that configuration.

## Mapping to IDTA templates

| Need | Template used | Gap and extension |
| --- | --- | --- |
| Platform identity | IDTA 02006 Digital Nameplate 3.0 (subset) | None for the cases |
| Hardware composition | IDTA 02011 Hierarchical Structures 1.1 (EntryNode, Node, HasPart, BulkCount) | Mounting position and the simulation model of a part are not expressible; kept in HumanoidConfiguration |
| Software identity and version | IDTA 02007 Software Nameplate 1.0 (SoftwareNameplateType subset) | No source revision, checkpoint hash, base model or training data; added in SoftwareProvenance |
| Learned model metadata | IDTA 02060 AI Model Nameplate 1.0 was checked and not used | Its Inputs and Outputs have no frame, rate or body scope, and the published template has placeholder metrics; EmbodimentInterface covers the interface |
| Capability, properties, composition | IDTA 02020 Capability Description 1.0 | Realizing skill submodel missing (decision 2); ConstraintSet not used in v0.2 |
| Evidence | None | CapabilityEvidence |
| Configuration and control stack | None | HumanoidConfiguration |

## Implementation boundary

The implementation builds AAS objects with the BaSyx Python SDK 2.2.0, validates every element path, enum value and required field against the field dictionary, writes AASX, and reads AASX or a BaSyx AAS environment through its REST API. Queries read only AAS content. Semantic IDs of extension elements use the placeholder namespace `urn:aas-robotics:humanoid:0:1:` until the project registers one. Task classes and concepts are project terms with no external ontology yet.

## Verification and falsification

The design is falsified for a case if instantiating it needs a structural change (a new element path) rather than a new vocabulary term, or if a query verdict contradicts the case sources. The [validation record](../experiments/aas-instance-validation.md) reports the result for three cases: the held-out case needed three vocabulary terms and no structural change, and all planned checks returned the expected verdict from AASX and from BaSyx (19 / 19 in run 2, which uses public sources only).

Open points:
- The held-out case was chosen and written by the same designer after the cases that shaped the dictionary. A factory case written by someone else is the stronger test.
- C3 showed two expressiveness gaps that v0.2 does not fix: no field for variability across repeated evaluations (mean and spread), and no way to state that a simulation and a physical record come from the same evaluation protocol.
- Body scopes are strings, so equivalent scopes across platforms never match. A SameAs mapping between scopes would allow cross-embodiment checks.
- Constraint semantics (IDTA 02020 ConstraintSet) and transition constraints are not used yet.

## Field dictionary (generated)

Generated by `python -m humanoid_aas.dictionary_md` from `src/humanoid_aas/schema.py`. Paths are relative to the submodel; `{n}` marks numbered siblings.

#### Nameplate

Manufacturer identification of a robot platform type (subset of IDTA 02006). Origin: IDTA 02006-3-0 Digital Nameplate. Attached to the platform AAS. semanticId `https://admin-shell.io/idta/nameplate/3/0/Nameplate`.

| Field | Kind | Type / unit | Req. | Origin |
| --- | --- | --- | --- | --- |
| `URIOfTheProduct` | Property | str | yes | IDTA |
| `ManufacturerName` | MLP |  | yes | IDTA |
| `ManufacturerProductDesignation` | MLP |  | yes | IDTA |
| `ManufacturerProductFamily` | MLP |  |  | IDTA |
| `ManufacturerProductType` | Property | str |  | IDTA |
| `SerialNumber` | Property | str |  | IDTA |

#### HierarchicalStructures

Hardware composition of a robot configuration (subset of IDTA 02011). Origin: IDTA 02011-1-1 Hierarchical Structures enabling BoM. Attached to the configuration AAS. semanticId `https://admin-shell.io/idta/HierarchicalStructures/1/1/Submodel`.

| Field | Kind | Type / unit | Req. | Origin |
| --- | --- | --- | --- | --- |
| `ArcheType` | Property | str | yes | IDTA |
| `EntryNode` | Entity |  | yes | IDTA |
| `EntryNode/Node{n}` | Entity |  |  | IDTA |
| `EntryNode/Node{n}/BulkCount` | Property | int |  | IDTA |
| `EntryNode/HasPart{n}` | Rel |  |  | IDTA |

#### SoftwareNameplate

Identification and version of a policy, controller or other software (subset of IDTA 02007). Origin: IDTA 02007-1-0 Software Nameplate. Attached to the software AAS. semanticId `https://admin-shell.io/idta/SoftwareNameplate/1/0`.

| Field | Kind | Type / unit | Req. | Origin |
| --- | --- | --- | --- | --- |
| `SoftwareNameplateType` | SMC |  | yes | IDTA |
| `SoftwareNameplateType/URIOfTheProduct` | Property | str | yes | IDTA |
| `SoftwareNameplateType/ManufacturerName` | MLP |  | yes | IDTA |
| `SoftwareNameplateType/ManufacturerProductDesignation` | MLP |  | yes | IDTA |
| `SoftwareNameplateType/Version` | Property | str | yes | IDTA |
| `SoftwareNameplateType/ReleaseDate` | Property | date |  | IDTA |

#### SoftwareProvenance

Where a software artifact comes from: source revision, checkpoint, base model, training data, licence. Origin: extension. Attached to the software AAS. semanticId `urn:aas-robotics:humanoid:0:1:SoftwareProvenance`.

| Field | Kind | Type / unit | Req. | Origin |
| --- | --- | --- | --- | --- |
| `RealizationKind` | Property | str, enum RealizationKind | yes | ext. |
| `SourceRepository` | Property | anyURI |  | ext. |
| `SourceRevision` | Property | str |  | ext. |
| `ArtifactId` | Property | str |  | ext. |
| `ArtifactRevision` | Property | str |  | ext. |
| `BaseModel` | Property | str |  | ext. |
| `TrainingData` | SMC |  |  | ext. |
| `TrainingData/DatasetId` | Property | str | yes | ext. |
| `TrainingData/DatasetRevision` | Property | str |  | ext. |
| `TrainingData/Size` | Property | str |  | ext. |
| `License` | Property | str |  | ext. |
| `Access` | Property | str, enum SourceAccess | yes | ext. |
| `Documentation` | Property | anyURI |  | ext. |

#### EmbodimentInterface

Observations a software requires and commands it produces, for interface checks. Origin: extension. Attached to the software AAS. semanticId `urn:aas-robotics:humanoid:0:1:EmbodimentInterface`.

| Field | Kind | Type / unit | Req. | Origin |
| --- | --- | --- | --- | --- |
| `Signal{n}` | SMC |  |  | ext. |
| `Signal{n}/Name` | Property | str | yes | ext. |
| `Signal{n}/Direction` | Property | str, enum SignalDirection | yes | ext. |
| `Signal{n}/Kind` | Property | str, enum SignalKind | yes | ext. |
| `Signal{n}/BodyScope` | Property | str | yes | ext. |
| `Signal{n}/Dimension` | Property | int | yes | ext. |
| `Signal{n}/Frame` | Property | str |  | ext. |
| `Signal{n}/Representation` | Property | str |  | ext. |
| `Signal{n}/Resolution` | Property | str |  | ext. |
| `Signal{n}/RateHz` | Property | float (Hz) |  | ext. |
| `ControlRateHz` | Property | float (Hz) |  | ext. |
| `ActionHorizon` | Property | int |  | ext. |

#### HumanoidConfiguration

A robot configuration: platform variant, execution environment, morphology, interface and the ordered control stack that runs on it. Origin: extension. Attached to the configuration AAS. semanticId `urn:aas-robotics:humanoid:0:1:HumanoidConfiguration`.

| Field | Kind | Type / unit | Req. | Origin |
| --- | --- | --- | --- | --- |
| `Platform` | Ref |  | yes | ext. |
| `PlatformVariant` | Property | str | yes | ext. |
| `ExecutionEnvironment` | SMC |  | yes | ext. |
| `ExecutionEnvironment/Kind` | Property | str, enum EnvironmentKind | yes | ext. |
| `ExecutionEnvironment/Simulator` | Property | str |  | ext. |
| `ExecutionEnvironment/SimulatorVersion` | Property | str |  | ext. |
| `ExecutionEnvironment/RobotModelSource` | Property | str |  | ext. |
| `ExecutionEnvironment/RobotModelRevision` | Property | str |  | ext. |
| `Morphology` | SMC |  | yes | ext. |
| `Morphology/LocomotionMode` | Property | str, enum LocomotionMode | yes | ext. |
| `Morphology/JointGroup{n}` | SMC |  |  | ext. |
| `Morphology/JointGroup{n}/Name` | Property | str | yes | ext. |
| `Morphology/JointGroup{n}/ActuatedDoF` | Property | int | yes | ext. |
| `Morphology/EndEffector{n}` | SMC |  |  | ext. |
| `Morphology/EndEffector{n}/Side` | Property | str | yes | ext. |
| `Morphology/EndEffector{n}/Type` | Property | str, enum EndEffectorType | yes | ext. |
| `Morphology/EndEffector{n}/Model` | Property | str |  | ext. |
| `Morphology/EndEffector{n}/ActuatedDoF` | Property | int |  | ext. |
| `ProvidedInterface` | SMC |  | yes | ext. |
| `ProvidedInterface/Signal{n}` | SMC |  |  | ext. |
| `ProvidedInterface/Signal{n}/Name` | Property | str | yes | ext. |
| `ProvidedInterface/Signal{n}/Direction` | Property | str, enum SignalDirection | yes | ext. |
| `ProvidedInterface/Signal{n}/Kind` | Property | str, enum SignalKind | yes | ext. |
| `ProvidedInterface/Signal{n}/BodyScope` | Property | str | yes | ext. |
| `ProvidedInterface/Signal{n}/Dimension` | Property | int | yes | ext. |
| `ProvidedInterface/Signal{n}/Frame` | Property | str |  | ext. |
| `ProvidedInterface/Signal{n}/Representation` | Property | str |  | ext. |
| `ProvidedInterface/Signal{n}/Resolution` | Property | str |  | ext. |
| `ProvidedInterface/Signal{n}/RateHz` | Property | float (Hz) |  | ext. |
| `ControlStack` | SMC |  | yes | ext. |
| `ControlStack/Layer{n}` | SMC |  | yes | ext. |
| `ControlStack/Layer{n}/Order` | Property | int | yes | ext. |
| `ControlStack/Layer{n}/Role` | Property | str, enum LayerRole | yes | ext. |
| `ControlStack/Layer{n}/Software` | Ref |  | yes | ext. |
| `ControlStack/Layer{n}/ControlledJointGroups` | Property | str |  | ext. |
| `ControlStack/Layer{n}/Status` | Property | str, enum LayerStatus | yes | ext. |
| `ControlStack/Layer{n}/Note` | Property | str |  | ext. |

#### CapabilityDescription

Offered capabilities of a configuration (subset of IDTA 02020). CapabilityRealizedBy points to a control-stack layer because IDTA has no generic skill submodel yet. Origin: IDTA 02020-1-0 Capability Description. Attached to the configuration AAS. semanticId `https://admin-shell.io/idta/SubmodelTemplate/CapabilityDescription/1/0`.

| Field | Kind | Type / unit | Req. | Origin |
| --- | --- | --- | --- | --- |
| `CapabilitySet` | SMC |  | yes | IDTA |
| `CapabilitySet/CapabilityContainer{n}` | SMC |  | yes | IDTA |
| `CapabilitySet/CapabilityContainer{n}/Capability` | Capability |  | yes | IDTA |
| `CapabilitySet/CapabilityContainer{n}/CapabilityComment` | MLP |  |  | IDTA |
| `CapabilitySet/CapabilityContainer{n}/PropertySet` | SMC |  |  | IDTA |
| `CapabilitySet/CapabilityContainer{n}/PropertySet/PropertyContainer{n}` | SMC |  |  | IDTA |
| `CapabilitySet/CapabilityContainer{n}/PropertySet/PropertyContainer{n}/PropertyRange` | Range | float |  | IDTA |
| `CapabilitySet/CapabilityContainer{n}/PropertySet/PropertyContainer{n}/PropertyProperty` | Property | str |  | IDTA |
| `CapabilitySet/CapabilityContainer{n}/CapabilityRelations` | SMC |  |  | IDTA |
| `CapabilitySet/CapabilityContainer{n}/CapabilityRelations/CapabilityRealizedBy{n}` | Rel |  |  | IDTA |
| `CapabilitySet/CapabilityContainer{n}/CapabilityRelations/ComposedOfSet` | SMC |  |  | IDTA |
| `CapabilitySet/CapabilityContainer{n}/CapabilityRelations/ComposedOfSet/ComposedOfContainer{n}` | SMC |  |  | IDTA |
| `CapabilitySet/CapabilityContainer{n}/CapabilityRelations/ComposedOfSet/ComposedOfContainer{n}/CapabilityComposedOf{n}` | Rel |  |  | IDTA |

#### CapabilityEvidence

Reported or measured results for a capability, tied to the tested configuration, software versions, environment, conditions, procedure and source. Origin: extension. Attached to the configuration AAS. semanticId `urn:aas-robotics:humanoid:0:1:CapabilityEvidence`.

| Field | Kind | Type / unit | Req. | Origin |
| --- | --- | --- | --- | --- |
| `EvidenceRecord{n}` | SMC |  | yes | ext. |
| `EvidenceRecord{n}/EvidenceFor` | Ref |  | yes | ext. |
| `EvidenceRecord{n}/Task` | Property | anyURI | yes | ext. |
| `EvidenceRecord{n}/TaskDescription` | Property | str |  | ext. |
| `EvidenceRecord{n}/TestedConfiguration` | Ref |  | yes | ext. |
| `EvidenceRecord{n}/TestedSoftware` | SMC |  | yes | ext. |
| `EvidenceRecord{n}/TestedSoftware/Item{n}` | SMC |  | yes | ext. |
| `EvidenceRecord{n}/TestedSoftware/Item{n}/Software` | Ref |  | yes | ext. |
| `EvidenceRecord{n}/TestedSoftware/Item{n}/Version` | Property | str | yes | ext. |
| `EvidenceRecord{n}/Environment` | SMC |  | yes | ext. |
| `EvidenceRecord{n}/Environment/Kind` | Property | str, enum EnvironmentKind | yes | ext. |
| `EvidenceRecord{n}/Environment/Simulator` | Property | str |  | ext. |
| `EvidenceRecord{n}/Environment/Scene` | Property | str |  | ext. |
| `EvidenceRecord{n}/Environment/Randomization` | Property | str |  | ext. |
| `EvidenceRecord{n}/Conditions` | SMC |  |  | ext. |
| `EvidenceRecord{n}/Conditions/Condition{n}` | SMC |  | yes | ext. |
| `EvidenceRecord{n}/Conditions/Condition{n}/Concept` | Property | anyURI | yes | ext. |
| `EvidenceRecord{n}/Conditions/Condition{n}/TestedRange` | Range | float |  | ext. |
| `EvidenceRecord{n}/Conditions/Condition{n}/TestedValue` | Property | str |  | ext. |
| `EvidenceRecord{n}/Procedure` | SMC |  | yes | ext. |
| `EvidenceRecord{n}/Procedure/Episodes` | Property | int | yes | ext. |
| `EvidenceRecord{n}/Procedure/EpisodeDurationS` | Property | float (s) |  | ext. |
| `EvidenceRecord{n}/Procedure/SuccessCriterion` | Property | str |  | ext. |
| `EvidenceRecord{n}/Procedure/HeldOut` | Property | bool |  | ext. |
| `EvidenceRecord{n}/Outcome` | SMC |  | yes | ext. |
| `EvidenceRecord{n}/Outcome/Metric{n}` | SMC |  | yes | ext. |
| `EvidenceRecord{n}/Outcome/Metric{n}/Name` | Property | str | yes | ext. |
| `EvidenceRecord{n}/Outcome/Metric{n}/Value` | Property | float | yes | ext. |
| `EvidenceRecord{n}/Outcome/Metric{n}/Unit` | Property | str |  | ext. |
| `EvidenceRecord{n}/Outcome/Metric{n}/Numerator` | Property | int |  | ext. |
| `EvidenceRecord{n}/Outcome/Metric{n}/Denominator` | Property | int |  | ext. |
| `EvidenceRecord{n}/Source` | SMC |  | yes | ext. |
| `EvidenceRecord{n}/Source/Kind` | Property | str, enum SourceKind | yes | ext. |
| `EvidenceRecord{n}/Source/Citation` | Property | str | yes | ext. |
| `EvidenceRecord{n}/Source/Revision` | Property | str |  | ext. |
| `EvidenceRecord{n}/Source/Locator` | Property | str |  | ext. |
| `EvidenceRecord{n}/Source/Date` | Property | date |  | ext. |
| `EvidenceRecord{n}/Source/Access` | Property | str, enum SourceAccess | yes | ext. |
| `EvidenceRecord{n}/Caveats` | Property | str |  | ext. |

#### Controlled vocabularies

- **EnvironmentKind**: simulation, physical
- **LocomotionMode**: legged-whole-body, legged-stationary, fixed-base
- **EndEffectorType**: parallel-gripper, dexterous-hand, none
- **LayerRole**: task-policy, whole-body-controller, locomotion-policy, arm-controller, trajectory-generator, motion-tracking-policy
- **RealizationKind**: learned-vla, learned-rl-policy, model-based, scripted
- **LayerStatus**: deployed, evaluated, planned
- **SignalDirection**: provides-observation, accepts-command, requires-observation, produces-command
- **SignalKind**: rgb-image, language-instruction, joint-position, joint-velocity, base-angular-velocity, projected-gravity, ee-pose, gripper-position, joint-position-target, gripper-position-target, ee-pose-target, base-velocity-command, base-height-command, motion-command-token
- **SourceKind**: vendor-reported, author-reported, project-measured, independent
- **SourceAccess**: public, gated, restricted
- **ValueStatus**: unknown, undisclosed, not-applicable
- **Task classes**: TabletopPickAndPlace, VelocityCommandedLocomotion, BimanualGrasp, BimanualBinCarry, WholeBodyMotionTracking
