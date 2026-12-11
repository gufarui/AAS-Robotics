# AAS Modeling for Humanoid Robots

PRIME-6G Innovation Challenge. Current state only: replace outdated text and delete what no longer applies.

## Goal

Develop a reusable Asset Administration Shell (AAS) model for humanoid robots that describes the configured robot, the capabilities it offers under stated conditions, the software that realizes them, and the evidence for them. Research question: can one model describe meaningfully different humanoid configurations and answer a task query with traceable evidence?

Markus Rentschler invited the project lead; his paper on software and service modeling informs the work. [Background](LANDSCAPE.md#aas-modeling-of-software-and-services)

## Cases

Three public cases on two platforms with five configurations; sources and gaps in [LANDSCAPE](LANDSCAPE.md#humanoid-reference-cases), instances in `src/humanoid_aas/cases/`.

- **C1** Unitree G1, GR00T N1.7 apple-to-plate above a whole-body controller (simulation, vendor evidence).
- **C2** Unitree R1 with Dex1-1 grippers: C2a simulation with the XSoma RL leg policy (project evidence); C2b physical, planned stack of public components, no evidence.
- **C3** Unitree G1, GEAR-SONIC RL motion tracking, physical and simulation (author evidence); held out from the dictionary design.
- **Factory cases** (G1, R1, possibly Waveye; product unverified): pending data. A factory case modeled by someone outside the design team is the strongest remaining reuse test.

## Environment

- Manuscript of record: the ETFA 2027 Overleaf project "Modelling of Humanoid Robots with Asset Administration Shells" (Fang Gu, Markus Rentschler, Emre Selbuz), regular paper, IEEEtran. Overleaf refuses Git access for this project, so `paper/` is a local mirror synced by hand in the browser. Venue limits: [LANDSCAPE](LANDSCAPE.md#etfa-venue-conventions).
- Repository: public [gufarui/AAS-Robotics](https://github.com/gufarui/AAS-Robotics), public sources only. History before 10 December 2026 and run 1 are in the private repository `gufarui/AAS-Robotics-private`; the first public history (commits `144fbc3` to `6357be7`, tags `etfa2027-draft1` to `draft3`, referenced by runs 2–5) is a Git bundle in `~/Desktop/AAS-Robotics-history-backup/`.
- Zotero collection `AAS-Robotics` (key `S36GU7YJ`). Automatic additions: off. Pending proposals: add da Silva et al. (2026) and Richard et al. (ETFA 2025), both cited in the manuscript. [Novelty check](LANDSCAPE.md#closest-prior-work-and-novelty)

## Plan and current progress

| Phase | Status |
| --- | --- |
| 1. Research scope and public-first case strategy | Complete |
| 2. Public reference cases | Complete; factory cases pending |
| 3. Submodels and field dictionary | Design v0.2, proposal. [Design](designs/aas-submodels.md) |
| 4. Instances and validation | Complete. [Validation](experiments/aas-instance-validation.md) |
| 5. Reuse check | Held-out C3 done; factory case pending |
| 6. Manuscript | Draft ready for co-author review in Overleaf; artifact tag `etfa2027-draft3` |

## Key decisions

- The model must not assume a VLA; stacks mix VLA, RL, model-based and scripted layers (project lead, 9 Dec 2026).
- Capabilities attach to configurations, and `CapabilityRealizedBy` points to control-stack layers because IDTA 02020 has no skill submodel yet. [Design decisions](designs/aas-submodels.md#decisions)
- GitHub links are taken to identify software sources until a source establishes a release identifier.
- Cases and manuscript use public sources only (project lead, 10 Dec 2026).
- `paper/` stays out of the public repository until the authors agree on a version; the public history was restarted without it (project lead, 10 Dec 2026).
- Payload is a continuous quantity, so the C2a evaluation covers 0–3 kg (project lead, 10 Dec 2026).
- The manuscript states what the model and checks do and carries no limitations section or disclaimer passages; open gaps appear as next steps in the conclusion (project lead, 10 Dec 2026).
- Manuscript style: American spelling, requirements R1–R6, robots always written Unitree R1 and Unitree G1 (project lead).
- Left to the co-authors or owners: title change, arXiv posting, and a license file.

## Next steps and blockers

- Ask Markus Rentschler and Emre Selbuz to review the draft, especially the contribution scope, the `CapabilityRealizedBy` adaptation, and the product-level proposals.
- Open manuscript revisions: move `HumanoidClassification` and `StabilityAndSafety` out of the conclusion; redesign Fig. 1 (draw `TestedConfiguration`, end references at the shell border, separate relation lanes, larger labels, takeaway caption); shorten the generic half of the first introduction paragraph so the running example comes earlier; use "Task class" consistently in Table IV; turn next step (vi) into two recommendations to IDTA.
- Before any preprint: co-author consent on version, author data and license; an arXiv build check; verifying the OPC 40010-1 reference and the IDTA template versions and URLs in the bibliography; direct searches in Google Scholar and IEEE Xplore.
- Independent request sets and a factory case.
