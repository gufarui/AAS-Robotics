# AAS Modeling for Humanoid Robots

PRIME-6G Innovation Challenge

Last updated 10 December 2026

## Goal

Develop a reusable Asset Administration Shell (AAS) modeling approach for humanoid robots. The model should describe the robot and its configuration, the capabilities it offers under stated conditions, the software or controllers that realize those capabilities, and the available evidence.

The research question is whether the same model can describe meaningfully different humanoid configurations and support a task query with traceable evidence. Robot platforms are case instances. Select them for the modeling differences they expose and the evidence available. The model must not assume a VLA: stacks mix VLA policies, RL policies, model-based controllers and scripted code (project lead, 9 December 2026).

Markus Rentschler invited the project lead to participate and would like to include examples collected in a factory setting when possible. His paper and the [humanoid manuscript](https://www.overleaf.com/project/6b19707ab09fad2aa5669535) inform the work. Choose template reuse and extensions based on the needs of the cases. [Research background](LANDSCAPE.md#aas-modeling-of-software-and-services)

## Case strategy

- **Instantiated cases.** C1 Unitree G1 with the GR00T N1.7 apple-to-plate checkpoint above a whole-body controller (simulation, vendor evidence). C2 Unitree R1 with Dex1-1 grippers in two configurations: C2a in simulation with the XSoma RL leg policy (public project evidence), and C2b on hardware with a planned stack of UnifoLM-WLA, Unitree xr_teleoperate arm IK and the XSoma leg policy (public components, no evidence). C3 Unitree G1 with GEAR-SONIC RL motion tracking (physical, author evidence), held out from the dictionary design. [Cases and sources](LANDSCAPE.md#humanoid-reference-cases)
- **Factory cases.** Consider G1 and R1 as candidates for later data collection. Waveye was also mentioned. Confirm its product name, model and availability before inclusion. Use approved descriptions, configuration metadata and evidence where available. A factory case written by someone other than the designer is the strongest remaining reuse test.
- **Evaluation scope.** Use public or approved existing evidence. Model training and project-run robot or simulator rollouts are outside the current validation plan. C2 reuses the project lead's public Xsoma4R1 measurements. The cases and the paper use public sources only (project lead, 10 December 2026).

## Project plan

| Phase | Status | Deliverable or completion criterion |
| --- | --- | --- |
| 1. Set the research scope | Complete | Define the humanoid modeling question, the public-first case strategy and the role of later factory cases. |
| 2. Verify the public reference case | Complete | G1 GR00T configuration, task, checkpoint revision, evidence and gaps recorded. [Landscape](LANDSCAPE.md#humanoid-reference-cases) |
| 3. Specify submodels and fields | Complete (v0.2, proposal) | Field dictionary of 131 fields with types, units, required flags, IDTA mappings and a missing-value policy; query semantics. [Design](designs/aas-submodels.md) |
| 4. Build and verify the first instance | Complete | AASX with 14 shells loaded by BaSyx; 21 / 21 planned checks as expected from AASX and BaSyx REST, with a declaration-only comparison; the AASX passes the IDTA AAS Test Engines metamodel and constraint checks (run 6, public sources only). [Validation](experiments/aas-instance-validation.md) |
| 5. Check reuse | First result | Held-out C3 needed 3 vocabulary terms and no structural change. Factory case pending. |
| 6. Write up the design and validation | Ready for co-author review | Seven-page regular-paper draft in Overleaf, revised after an external review and a writing-skill review on 10 December 2026, without disclaimer passages (project lead); artifact tag `etfa2027-draft3`. [Manuscript](../paper/main.tex) · [Review and response](LOG.md#response-to-the-manuscript-and-artifact-review-10-december-2026) |

## Blockers

- The Overleaf project refuses Git access (`no git access`): the keychain credential is accepted, but Git integration is not enabled for this project, or the account is not a collaborator. The draft is in `paper/` and must be uploaded or merged by hand, or Git access enabled by the project owner.

## Target manuscript

The Overleaf project (read in the browser on 10 December 2026) is the ETFA 2027 draft "Modelling of Humanoid Robots with Asset Administration Shells" by Fang Gu, Markus Rentschler and Emre Selbuz, written as a position paper (6 pages, IEEEtran). It proposes composition via component AAS, the SMCs HumanoidClassification and StabilityAndSafety, capability patterns (stance-dependent properties, binding to software versions, link to runtime interfaces), LicensingInformation, and roles and drop-ins. It states that the proposals are not yet validated in a reference AAS environment. Each claim of that draft was kept only after checking. Checked claims and venue limits: [LANDSCAPE](LANDSCAPE.md#claims-in-the-etfa-2027-manuscript-draft).

Outcome of the rewrite (10 December 2026; the earlier text is in the Overleaf history):
- Regular paper of 7 pages (ETFA 2026 limit: 8) whose contribution is the validated model. `paper/` mirrors the Overleaf project.
- Kept after checking: the hybrid-product framing, the standardization background, the template coverage table, and HumanoidClassification and StabilityAndSafety as product-level proposals marked as not validated.
- Dropped: the nameplate and technical-data comparison table (not checked against the templates), LicensingInformation, roles and drop-ins, and the unchecked references.
- Replaced by the project model: capability patterns (configurations, control-stack layers, evidence records, verdicts) and a validation section. Public sources only (validation run 2: 19 / 19, [record](experiments/aas-instance-validation.md)).

## Repository

Public repository [gufarui/AAS-Robotics](https://github.com/gufarui/AAS-Robotics), started on 10 December 2026 from a snapshot that contains public sources only; all further work happens here. The earlier history and run `2026-12-09-run1` are kept in the private archive repository `gufarui/AAS-Robotics-private`. Before adding a file, check that it contains no non-public records. The manuscript (`paper/`) is excluded from the repository until the authors agree on a version (project lead, 10 December 2026); it stays in Overleaf and in the local checkout. The public history was then restarted from a single commit without the manuscript; the earlier public history (commits `144fbc3` to `6357be7`, tags `etfa2027-draft1` to `draft3`) is kept as a Git bundle in `~/Desktop/AAS-Robotics-history-backup/`. Commit IDs cited in the experiment record for runs 2 to 5 refer to that history.

## Reference management

Zotero collection `AAS-Robotics` (key `S36GU7YJ`). Automatic additions are off.

Members (10 December 2026): Rentschler et al. (background), SONIC, IDTA 02020 v1.0, Nagrath et al., Walter et al., XPolicyLab, Pantano et al., Ellwein et al. (software-heavy AAS and communication types), Kim et al., IEEE Humanoid Study Group pathway study, Dorn et al. and Haller et al. (ETFA 2026), Johne et al. (Machines 2026).

Pending proposals (10 December 2026): add da Silva et al. (2026) for direct overlap on IDTA 02020 capability checking and Richard et al. (ETFA 2025) for overlap on versioned robot software stacks in AAS. Neither is in the project collection. [Novelty check](LANDSCAPE.md#closest-prior-work-and-novelty)

## Next step

Ask Markus Rentschler and Emre Selbuz to review the rewritten draft, especially the scope of the contribution, the `CapabilityRealizedBy` adaptation and whether the product-level proposals belong in the main text. The public ORCID API confirms Markus's identifier and Emre's (0009-0002-8023-3615, supplied by Emre on 11 December 2026); all three authors now carry an ORCID in the draft. Confirm author metadata, funding text and consent before posting.

The review's case-source and evidence-query issues were resolved in run 3 and the revised draft. Before any preprint: co-author consent on the version, author data and license, an arXiv build check, and searches in Scholar and IEEE Xplore (still not done directly). A factory case modeled by someone outside the design team remains the external reuse test.

Items 1–4 of the writing-skill review are applied (project lead). Open: items 5–9, including moving the product-level proposals out of the conclusion and revising Fig. 1. [Review](LOG.md#writing-skill-review-of-the-manuscript-10-december-2026)
