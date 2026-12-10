# Technical landscape and evidence

## AAS modeling of software and services

Question: which existing AAS concepts should the humanoid model build on? Checked 9 December 2026 against the authors' extended version.

Rentschler et al. analyze IDTA templates for software and service products. They find redundancy between Digital Nameplate, Software Nameplate and Technical Data, recommend modeling product features in Technical Data and functional capabilities in Capability Description (IDTA 02020), and propose LicensingInformation and CommercialInformation collections. They note that IDTA 02020 gives no guidance on capability-specific properties or constraints, which limits matching of required and offered capabilities. The paper does not discuss robots, learned models, or evidence for a capability. The humanoid model follows its separation of concerns and adds what the cases need: a layered realization, provenance of learned artifacts, and evidence records. [Authors' extended version](https://wwwlehre.dhbw-stuttgart.de/~rentschler/Publications/IN4PL2026__Modelling_of_Software_and_Services_with_AAS__Extended_Version_.pdf) · [Humanoid manuscript](https://www.overleaf.com/project/6b19707ab09fad2aa5669535)

## AAS templates and tooling

Checked 9 December 2026 in the IDTA template repository and the IDTA 02020 specification.

| Template | Version read | Finding for this project |
| --- | --- | --- |
| IDTA 02020 Capability Description | 1.0 (April 2026); repository folder 1.0.3 | Offered, Required and NotAssigned role qualifiers; PropertySet, ComposedOfSet, GeneralizedBySet, ConstraintSet. CapabilityRealizedBy expects a skill submodel that has "yet to be developed" (Sec. 1.8.4). No element for evidence or assurance. |
| IDTA 02007 Software Nameplate | 1.0.3 | Type and instance collections with Version and ReleaseDate; no source revision, checkpoint, base model or training data. The JSON's administration block says v0.15, inconsistent with its folder. |
| IDTA 02006 Digital Nameplate | 3.0.3 (4.0 folder also present) | Used for platform identity. The content hub lists 4.0 as in development, so 3.0 is used. |
| IDTA 02011 Hierarchical Structures enabling BoM | 1.1.4 | EntryNode, Node, HasPart, BulkCount used for hardware composition. |
| IDTA 02058/02059/02060 AI Dataset, Deployment, Model Nameplate | 1.0 | Model Nameplate has Inputs/Outputs without frame, rate or body scope, and placeholder result fields. No model version, training-data link or licence in the part read. Not used. |
| IDTA 02015/02016 Control Component Type/Instance | 2.0 | Skill execution interfaces for control components; not a generic skill submodel. Not used. |

[IDTA 02020 specification](https://industrialdigitaltwin.org/en/wp-content/uploads/sites/2/2026/04/IDTA-02020_Submodel_Capability_Description.pdf) · [Template repository](https://github.com/admin-shell-io/submodel-templates/tree/main/published) · [Software Nameplate 1.0.3 JSON](https://raw.githubusercontent.com/admin-shell-io/submodel-templates/main/published/Software%20Nameplate/1/0/3/IDTA%2002007-1-0-3_Template_Software%20Nameplate.json) · [AI Model Nameplate](https://github.com/admin-shell-io/submodel-templates/tree/main/published/Artificial%20Intelligence%20Model%20Nameplate/1/0)

BaSyx Python SDK 2.2.0 builds, serializes and reads the model. The BaSyx AAS environment (2.0.0-milestone-15) loads the exported AASX, and the BaSyx Web UI displays it. [BaSyx Web UI](https://wiki.basyx.org/en/latest/content/user_documentation/basyx_components/web_ui/index.html)

## Humanoid reference cases

Question: which documented humanoid configurations expose different modeling needs and have usable evidence? Checked 9 December 2026. A factory instance may use a different hardware variant and software stack from a public example of the same platform. All three cases are now instantiated. [Validation record](experiments/aas-instance-validation.md)

| Case | Stack and evidence | Gaps in the sources |
| --- | --- | --- |
| **C1 Unitree G1 + NVIDIA GR00T N1.7 apple-to-plate (simulation)** | Fine-tuned from GR00T-N1.7-3B for 55,000 steps on 2,500 generated demonstrations; 35-D action (31 arm, hand and waist joints, base height, 3-D navigation), horizon 40; one 640x480 egocentric camera. Legs are left to a separate whole-body controller; the workflow records demonstrations with Pink IK and AGILE (`g1_wbc_agile_pink`). Vendor-reported 9,842 / 10,000 closed-loop successes in Isaac Lab-Arena with ±0.02 m apple jitter. Model revision d3075997, dataset revision 36234f4b. | Hand model, runtime controller and its version, control rate, Isaac Lab version, and whether actions are absolute or relative. No held-out test set. |
| **C2 Unitree R1 + Dex1-1 (C2a simulation; C2b physical, planned)** | C2a: XSoma RL leg and waist policy trained with gripper masses and 0.5–3 kg box payloads: 99.5 % of 2,048 episodes without a fall and 99.3 % in a never-trained holding pose, on Xsoma4R1 at c1454e5; an earlier policy version (`r1_first`) reached 99.3 %. C2b (since 10 December 2026, public components only): UnifoLM-WLA-1.0-Base above Unitree xr_teleoperate R1_A5 arm IK (commit 7e5026e) above the XSoma leg policy, all planned. | Checkpoint hash and licenses not published; XSoma has no sim-to-real yet; UnifoLM-WLA is not trained on R1; C2b has no evidence. |
| **C3 Unitree G1 + NVIDIA GEAR-SONIC (physical; held out)** | RL motion-tracking controller producing joint targets at 50 Hz from 64-D motion tokens. Authors report 123 / 124 real-world motions tracked (one trial each, 25.7 mm MPJPE-L) and 99.6 % on 7,016 held-out simulated clips. | Which released checkpoint the paper evaluated; hand type; whether the real-world motions were held out. Some details read from a model summary of the paper. |
| **Factory cases (G1, R1, Waveye)** | Candidate platforms from the project discussion. | Installed variants, software stacks, tasks, data and permission. Waveye product name unverified. |

[GR00T model card](https://huggingface.co/nvidia/GR00T-E2E-Reference-Workflow-SIM-G1-N1.7-AppletoPlate-Model) · [GR00T dataset](https://huggingface.co/datasets/nvidia/GR00T-E2E-Reference-Workflow-SIM-G1-N1.7-AppletoPlate-Dataset) · [Workflow g1-static-apple](https://github.com/nvidia-isaac/GR00T-E2E-Reference-Workflow/blob/release/v0.2/docs/workflows/g1-static-apple.md) · [Xsoma4R1 R1 results](https://github.com/gufarui/Xsoma4R1/blob/c1454e5f767c3f6cfd020c7a1fa09e40c9424a0b/docs/r1.md) · [xr_teleoperate](https://github.com/unitreerobotics/xr_teleoperate) · [GR00T-WholeBodyControl (SONIC)](https://github.com/NVlabs/GR00T-WholeBodyControl) · [SONIC, arXiv:2511.07820](https://arxiv.org/abs/2511.07820) · [Unitree robot descriptions](https://github.com/unitreerobotics/unitree_ros/blob/master/robots/README.md)

Not used as cases: Unitree RL Gym (H1, H1-2, G1 locomotion) and ASAP publish no quantitative evaluation in their READMEs; UnifoLM-WLA-1.0 reports none in its README. [unitree_rl_gym](https://github.com/unitreerobotics/unitree_rl_gym) · [ASAP](https://github.com/LeCAR-Lab/ASAP) · [UnifoLM-WLA](https://github.com/unitreerobotics/unifolm-wla)

## Closest prior work and novelty

Question: has anyone modeled learned robot policies in the AAS with evidence tied to configuration and software version? Searched 9 December 2026 (web search for AAS with humanoids, VLA, learned policies, capability evidence; abstracts and available full texts read). The search was not exhaustive: Zotero holds no further related items, and Google Scholar and IEEE Xplore were not searched directly.

| Work | Overlap | Difference |
| --- | --- | --- |
| Nagrath et al., AAS for skill-based service robots (2022) | AAS for robot components and systems, skill-level commanding | No learned policies, no evidence or versions |
| Walter et al., AAS for robot-based disassembly (MODELS Companion 2024) | Robot model data in AAS for autonomous planning | Static models and state; no capabilities with evidence |
| Pantano et al., survey of capability-based robot skill frameworks (CASE 2022) | Task, skill, primitive taxonomy | No AAS, no learned policies |
| Ellwein et al., software-heavy AAS (2026); AAS maturity model (2026) | Software services in AAS; comparing AAS instances | No robots or policy evidence |
| XPolicyLab (2026) | Common observation and action schemas, checkpoint-specific policy adapters and robot-specific evaluation profiles | Its focus is policy serving and evaluation infrastructure. No AAS evidence record that ties an offered capability to the versioned control stack of a configured humanoid. [Paper](https://arxiv.org/abs/2608.09892) · [Official adapter example](https://github.com/XPolicyLab/XPolicyLab/blob/main/policy/Evo_1/README.md) |
| Rentschler et al. (2026) | Software and service modeling with IDTA 02020 | No robots, learned models or evidence |
| Kim et al., AAS digital twin framework for industrial robot systems (Advanced Engineering Informatics 76, 2026), checked 10 December 2026 | Neutral AAS model for robot systems; measures that 84 % of twin data is reused after a configuration change (three systems) | Industrial robots; no learned policies, capabilities or evaluation evidence. Its reuse measure is the nearest baseline for our field-reuse result |
| da Silva et al. (2026) | Requirement-to-capability checks against IDTA 02020. Sixteen cases test taxonomy-based semantic alignment and conservative verification of declared properties | Evaluates semantic matching of declarations. This prototype filters records of evaluations by applicability to versioned humanoid configurations. [Publisher full text](https://doi.org/10.1007/s00170-026-18632-2) |
| Johne et al. (Machines, 2026) | Derive an IDTA-style SMT for serial manipulators from ISO 9946 (and ISO 14539 for grippers); the case study is a sim-to-real workflow for learned control policies | Treats the manipulator as one asset and states that the control policy, its software stack and their relationships are out of scope; this project models exactly those relationships. [DOI 10.3390/machines14121446](https://doi.org/10.3390/machines14121446) |
| Richard et al. (ETFA 2025) | AAS records ROS 2 software components, packages, configuration files and version information to support automated commissioning of autonomous mobile robots | Establishes prior art for AAS-based robot software-stack traceability. The reported demonstration configures a mobile robot and has no evaluation-record query for humanoid capabilities. [DFKI publication](https://www.dfki.de/web/forschung/projekte-publikationen/publikation/16131) |

The 10 December 2026 follow-up checked the Zotero collection, used public web searches for AAS robot software configuration, IDTA 02020 capability matching and humanoid evaluation provenance, and read the primary materials linked above for the new comparisons. Direct queries in Google Scholar and IEEE Xplore could not be opened. The sources checked support positioning the contribution as an AAS representation and evidence-applicability query for configured humanoids with heterogeneous, versioned control stacks. A first-in-literature claim remains unverified. Existing AAS capability checking and robot software-stack traceability should be cited explicitly.

[arXiv:2208.01273](https://arxiv.org/abs/2208.01273) · [DOI 10.1145/3652620.3688262](https://doi.org/10.1145/3652620.3688262) · [arXiv:2203.00538](https://arxiv.org/abs/2203.00538) · [arXiv:2602.16499](https://arxiv.org/abs/2602.16499) · [arXiv:2609.17084](https://arxiv.org/abs/2609.17084) · [arXiv:2608.09892](https://arxiv.org/abs/2608.09892) · [DOI 10.1016/j.aei.2026.105045](https://doi.org/10.1016/j.aei.2026.105045)

## ETFA venue conventions

Question: what do ETFA reviewers expect from a regular paper on AAS modeling, calibrated on the most recent edition, ETFA 2026 (Västerås, 8 to 11 September 2026)? Checked 10 December 2026 on the ETFA 2026 site, its published program and open-access author versions.

**Call and limits.** Regular papers 6 to 8 pages, maximum 8, under 5 may be rejected; work-in-progress papers 4 pages including references; IEEE conference template unmodified, A4 preferred; CrossCheck screening; PDF eXpress for camera-ready. The author instructions do not state the review mode. [ETFA 2026 author instructions](https://etfa2026.ieee-ies.org/for_authors/index.html)

**Sessions that fit this paper.** Track TT01 "Asset Administration Shell and Digital Representations for Industry 4.0", Special Session SS06 "Capability- and Skill-based Engineering of Manufacturing Systems", TT04 "Digital Twins, Virtual Commissioning, and Asset Administration Shells", TT07 "Intelligent Robots and Systems", and the ImplAAS workshop, where Markus Rentschler presented. [ETFA 2026 program sheet](https://docs.google.com/spreadsheets/d/e/2PACX-1vT5WU5dGyZjaKif1JwaHmLtMBvn-v-IhlKi8Iwut4yrkFmv-luGH-LqYvzutQ3wXw/pubhtml)

**Awards.** The ETFA 2026 site, its program and web searches name no best paper or finalists for 2026. A search result points to an IEEE IES Society News item on ETFA 2025 awards, which was not opened. Unverified. [Society News, ETFA 2025](https://ieeexplore.ieee.org/document/11301979/)

**Papers read in full** (open-access author versions):

| Paper | Type and framing | Structure and evidence | What to take |
| --- | --- | --- | --- |
| Dorn, Auer, Barth: Intent Semantics: Explicit Verification Status demonstrated on the AAS (ImplAAS workshop, ETFA 2026) [DOI 10.1109/ETFA68377.2026.11724821](https://doi.org/10.1109/ETFA68377.2026.11724821) · [author version](https://doi.org/10.5445/IR/1000195296) | Concept and model extension of AAS values; motivation from industrial policy and interoperability cost | Introduction with three numbered claims C1–C3 → formal problem formulation → related work → approach → evaluation with one subsection per claim (metamodel integration, coverage by three lifecycle scenarios, regression prevention by construction) → discussion → conclusion. No statistics; a JSON listing of the AAS qualifier; code and concept descriptions on GitHub in footnotes | Numbered claims, each answered by one evaluation subsection. Fig. 1: single-column state diagram whose arrow colors encode the three operation types, explained in the caption |
| Haller et al.: Insights from Applying the AAS to Model Manufacturing Capabilities for MaaS (ImplAAS workshop, ETFA 2026) [DOI 10.1109/ETFA68377.2026.11724661](https://doi.org/10.1109/ETFA68377.2026.11724661) · [author version](https://doi.org/10.5281/zenodo.24396684) | Cross-case study of IDTA 02020 in four projects | One research question → methodology with a table of comparison attributes → cross-case table → detailed comparison → lessons learned and recommendations for the SMT | Recommendations addressed to IDTA working groups; AASX explorer screenshots in (a)/(b) panels as evidence of instantiation. Two of four cases needed extensions beyond IDTA 02020, which supports the adaptation of `CapabilityRealizedBy` in this project |

**Close papers identified in the program, full text not accessible on 10 December 2026:** Simon, Legler, Rübel, Ruskowski, "From Manufacturing Data to Evidence-Aware Capability Effects" (WiP); Persson, Andersson, Larsson, "Teaching a Humanoid an Industrial Kitting Task with Vision-Language-Action Policies" (TT07a, WiP slot); Otto et al., "Semantic Quality of AAS Submodel Templates: Dataset and LLM-Based Validation Approach" (TT01a); Nowinski, Chen, Wortmann, "Change Impact Analysis in Virtual Commissioning: Unified Continuous Parameterization of Robotic Systems" (TT04b); Gill, da Silva, Topalis, Gehlhoff, "Extending the Capability-Skill Paradigm to Digital Twins and Large Language Models" (SS06); Witucki, Barth, "Automatic Generation of Finite State Machines for Modular Robot Systems" (SS06b). Content unverified beyond titles and sessions.

**Conventions.** Concept or model-extension papers framed by an industrial interoperability need; requirements, claims or a research question stated in the introduction and answered section by section; evaluation by prototype, representative scenarios or cross-case comparison, without trial statistics; AAS listings, explorer screenshots and comparison tables rather than teaser figures; recommendations to standardization bodies; related work of about one column, grouped by theme.


## Claims in the ETFA 2027 manuscript draft

Question: which factual claims in the Overleaf draft (see [CONTEXT](CONTEXT.md#target-manuscript)) hold against primary sources? Checked 10 December 2026.

| Claim | Result | Source |
| --- | --- | --- |
| IEEE Humanoid Study Group pathway study, September 2025, classifies by function with integer levels rather than defining "humanoid" | Holds. Levels 0 to 4 for manipulation, locomotion, human interaction, interaction complexity; 0 to 5 for interaction type; classes 0 to 4 for reason for human form. The study calls the levels examples. The draft's HumanoidClassification omits the behavior dimensions (dynamic behavior generation, dynamic payload compensation, applied learning, locomotion planning, e-stop behavior). Applied learning is the dimension closest to our control-stack layers | [Report PDF](https://www.therobotreport.com/wp-content/uploads/2025/09/IEEE-Humanoid-Report-of-Future-Standards-Development.pdf) |
| ISO/CD 25785-1 is a committee draft for dynamically stable industrial mobile robots | Holds (status: under development) | [ISO 91469](https://www.iso.org/standard/91469.html) |
| IEEE 1872-2015 inactive-reserved since March 2026 | Holds (inactivated 26 March 2026); a revision P1872 is an active project, which the draft does not mention | [IEEE SA](https://standards.ieee.org/ieee/1872/5354/) |
| Kim et al.: 84 % of twin data reused after a configuration change | Holds | [Abstract](https://pure.korea.ac.kr/en/publications/an-aas-based-digital-twin-framework-for-model-reusability-and-app/) |
| Ellwein et al., Production Engineering, vol. 20, no. 1 | Title and authors hold; the article is vol. 20, article 23 (2026). It is a different paper from arXiv:2602.16499 | [DOI 10.1007/s11740-025-01378-3](https://doi.org/10.1007/s11740-025-01378-3) |

Venue: the ETFA 2027 site (Pisa, 7 to 10 September 2027) has no call for papers yet. ETFA 2026 allowed regular papers of 6 to 8 pages (maximum 8, under 5 may be rejected) and work-in-progress papers of 4 pages including references; assume the same until the 2027 call appears. [ETFA 2027](https://etfa2027.ieee-ies.org/) · [ETFA 2026 author instructions](https://etfa2026.ieee-ies.org/for_authors/index.html)

Not checked: the remaining references of the draft (CSS model, Volkmann, Tantik and Anderl, Järvenpää, Dietrich, Stolze, Uhl, OPC 40010-1, CycloneDX, IDTA template versions and URLs).

