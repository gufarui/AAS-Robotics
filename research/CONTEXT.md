# AAS Modeling for Humanoid Robots

PRIME-6G Innovation Challenge. Current state only: replace outdated text and delete what no longer applies.

## Goal

Develop a reusable Asset Administration Shell (AAS) model for humanoid robots that describes the configured robot, the capabilities it offers under stated conditions, the software that realizes them, and the evidence for them. Research question: can one model describe meaningfully different humanoid configurations and answer a task query with traceable evidence?

Markus Rentschler invited the project lead; his paper on software and service modeling informs the work. [Background](LANDSCAPE.md#aas-modeling-of-software-and-services)

## Cases

Four public cases on three platforms with six configurations; sources and gaps in [LANDSCAPE](LANDSCAPE.md#humanoid-reference-cases), instances in `src/humanoid_aas/cases/`.

- **C1** Unitree G1, GR00T N1.7 apple-to-plate above a whole-body controller (simulation, vendor evidence).
- **C2** Unitree R1 with Dex1-1 grippers: C2a simulation with the XSoma RL leg policy (project evidence); C2b physical, planned stack of public components, no evidence.
- **C3** Unitree G1, GEAR-SONIC RL motion tracking, physical and simulation (author evidence); held out from the dictionary design.
- **C4** Humanoid HMND 01 wheeled Alpha, tote handling at the Siemens Erlangen electronics factory (vendor-reported, from the Siemens press release of 16 April 2026); held out.
- **Factory cases** (G1, R1, possibly Waveye; product unverified): pending data. A factory case modeled by someone outside the design team is the strongest remaining reuse test.

## Environment

- Manuscript: INDIN 2027 full paper (Fang Gu, Markus Rentschler, Emre Selbuz), IEEEtran, six pages; the eight-page ETFA version is `paper/` commit `826c260`. Venue limits: [INDIN](LANDSCAPE.md#indin-venue-conventions), [ETFA](LANDSCAPE.md#etfa-venue-conventions). `paper/` is a Git checkout of the Overleaf project [6b1bc64ddf1b46f42757666b](https://www.overleaf.com/project/6b1bc64ddf1b46f42757666b) (`git pull` / `git push` to sync); the earlier project 6b19707ab09fad2aa5669535 has no Git access and is no longer synced.
- Repository: public [gufarui/AAS-Robotics](https://github.com/gufarui/AAS-Robotics), public sources only. History before 10 December 2026 and run 1 are in the private repository `gufarui/AAS-Robotics-private`; the first public history (commits `144fbc3` to `6357be7`, tags `etfa2027-draft1` to `draft3`, referenced by runs 2–5) is a Git bundle in `~/Desktop/AAS-Robotics-history-backup/`.
- Zotero collection `AAS-Robotics` (key `S36GU7YJ`). Automatic additions: off. Pending proposals: add the seven capability-ontology sources and the Siemens press release now cited in the manuscript (IEEE 1872.2-2021, Gonçalves et al. 2021, Diedrich et al. 2022, Bock et al. 2025, Köcher et al. 2023, Vieira da Silva et al. 2023, Weser et al. 2020). [Capability ontologies](LANDSCAPE.md#capability-ontologies)

## Plan and current progress

| Phase | Status |
| --- | --- |
| 1. Research scope and public-first case strategy | Complete |
| 2. Public reference cases | Complete; factory cases pending |
| 3. Submodels and field dictionary | Design v0.2, proposal. [Design](designs/aas-submodels.md) |
| 4. Instances and validation | Complete. [Validation](experiments/aas-instance-validation.md) |
| 5. Reuse check | Held-out C3 and industrial C4 done; request grid and mutation test done; factory case pending |
| 6. Manuscript | Submitted to INDIN 2027, track TT5, as INDIN27-000069 on 11 December 2026; the submitted PDF was replaced the same day by the revision with run 7 and capability ontologies (`paper/` `78f1b58`) and can be edited until 12 January 2027; notification due 16 February 2027 |

## Key decisions

- The model must not assume a VLA; stacks mix VLA, RL, model-based and scripted layers (project lead, 9 Dec 2026).
- Capabilities attach to configurations, and `CapabilityRealizedBy` points to control-stack layers because IDTA 02020 has no skill submodel yet. [Design decisions](designs/aas-submodels.md#decisions)
- GitHub links are taken to identify software sources until a source establishes a release identifier.
- Cases and manuscript use public sources only (project lead, 10 Dec 2026).
- `paper/` stays out of the public repository until the authors agree on a version; the public history was restarted without it (project lead, 10 Dec 2026).
- Payload is a continuous quantity, so the C2a evaluation covers 0–3 kg (project lead, 10 Dec 2026).
- The manuscript states what the model and checks do and carries no limitations section or disclaimer passages; open gaps appear as next steps in the conclusion (project lead, 10 Dec 2026).
- Submit first to INDIN 2027 as a six-page full paper, framed for Physical AI in industrial systems; ETFA 2027 is the fallback (project lead, 11 Dec 2026).
- IDTA 02022 Wireless Communication stays in related work, Table I and the next steps, not in the model, because no case has wireless-link data (project lead, 11 Dec 2026).
- AI-use statement: Claude polished the language of the whole manuscript, corrected grammar and wording, and revised the figures (project lead, 11 Dec 2026).
- Manuscript style: American spelling, requirements R1–R6, robots always written Unitree R1 and Unitree G1 (project lead).

## Next steps and blockers

- Map task classes and condition concepts to a CSS capability ontology so the query can match by subsumption. [Capability ontologies](LANDSCAPE.md#capability-ontologies)
- Await the INDIN decision (16 February 2027); if accepted, camera-ready with PDF eXpress by 2 March 2027, otherwise revise the eight-page version for ETFA 2027.
- Confirm with Markus Rentschler the venue of Rentschler et al. (2026), cited as EI2N 2026 while the extended-version file is named IN4PL2026.
- Before any preprint: co-author consent on version, author data and license; an arXiv build check; direct searches in Google Scholar and IEEE Xplore.
- Independent request sets and a factory case.
