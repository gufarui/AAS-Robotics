# Experiment: AAS instance validation

Status: **Completed** (current run `2026-12-10-run4`; runs 2 and 3 are earlier public runs; `2026-12-09-run1` was the earlier run with non-public C2b records; its outputs are kept in the project's private archive, not in this repository). [Design](../designs/aas-submodels.md) · [Project status](../CONTEXT.md)

## Question

Can one field dictionary describe three humanoid configurations that differ in platform, control stack and environment, and can a query over the exported AAS return the verdict the case sources support for each planned task request and interface check? How many dictionary changes does a case need that was not used to design the dictionary?

## Sample

| Case | Configuration(s) | Control stack | Environment | Evidence used | Source access |
| --- | --- | --- | --- | --- | --- |
| C1 | G1_GR00T_AppleToPlate_Sim | GR00T N1.7 apple-to-plate checkpoint (learned VLA) above g1_wbc_agile_pink (Pink IK + AGILE) | Isaac Lab-Arena | Vendor-reported 9,842 / 10,000 | Public card; gated files |
| C2 | R1_Dex1Rigid_XSomaEval_Sim (C2a), R1_Dex1_HeadCam_Physical (C2b) | C2a: XSoma RL leg policy + scripted arm motion. C2b (all layers planned): UnifoLM-WLA-1.0-Base (learned VLA) → Unitree xr_teleoperate R1_A5 arm IK (model-based) → XSoma RL leg policy | MuJoCo Warp (C2a); physical R1 (C2b) | Project-measured, public (Xsoma4R1 at c1454e5): 2,048 episodes per condition for two policy versions on C2a. None for C2b | Public |
| C3 (held out) | G1_SONIC_Physical | GEAR-SONIC RL whole-body motion tracking | Physical G1; Isaac Lab for the simulation record | Author-reported 123 / 124 real motions; 99.6 % on 7,016 held-out simulated clips | Public |

C1 and C2 were instantiated while the dictionary was written. The dictionary and the query code were then frozen (SHA-256 below) before C3 was written. Source facts were taken from the pages listed in each case module (`src/humanoid_aas/cases/`) and checked on 9 December 2026. Some C3 details (29 joints, 42M-parameter model) come from a model-written summary of the paper's HTML and are marked `[S]` in the case module.

## Controls and criteria

- Expected verdicts for Q1–Q8 and I1–I5 were written in `tests/test_cases.py` before the first query run. Expectations for Q9–Q11 and I6 were added after C3 was built and before it was queried.
- Run 2 (10 December 2026): the project lead decided to use public sources only, so C2b was rebuilt from public components and its restricted records removed. New expectations for Q3, Q5–Q8 and new checks Q12, I7 were written before rerunning. One expectation was wrong: Q5 was expected as DECLARED_ONLY and returned EVIDENCE_MISMATCH, because the query collects every record for the task and rejects the C2a records on the configuration key, which is the documented semantics. The expectation was corrected and the correction is marked in the test file.
- COMPONENT_EVIDENCE_ONLY has no example in the public cases after run 2. It is checked by a synthetic copy of C2b with one invented record (`test_component_evidence_synthetic`), which is not part of the case data or the counts below.
- A check passes if the verdict equals the expectation. The per-record mismatch and gap reasons were also inspected by hand for the C1 and C2 queries.
- The same checks run on the in-memory objects, on the AASX read back with the BaSyx Python SDK, and on the shells and submodels fetched from a BaSyx AAS environment that loaded the AASX.
- Held-out criterion: count dictionary changes C3 needs. A vocabulary term (enum value, task class) is a minor change. A new element path is a structural change and would count against the design.

## Results

Run `2026-12-10-run6`: the interface check also compares frame and rate where both sides declare them (a synthetic test covers both, since no public case declares conflicting frames or any rate), and the AASX export omits empty `specificAssetIds` lists, which basyx-python-sdk 2.2.0 writes for every Entity and the AAS metamodel forbids. The AASX passes the metamodel and constraint checks of the IDTA AAS Test Engines 1.0.3 (`aas-test-engines.txt`; the run 5 file had 13 empty-list findings). Result: 21 / 21 from AASX and BaSyx, identical; declaration-only 14 / 14 as expected; 75 unit tests pass. Code: the run 6 diff over the public snapshot in `code.diff`; output [results/aas-instance-validation/2026-12-10-run6/](../../results/aas-instance-validation/2026-12-10-run6/) (AASX SHA-256 d9d54acb…). The test engines only check Nameplate 2.0 and ContactInformation templates, so the IDTA 02006 v3.0 subset used here is not template-checked.

Run `2026-12-10-run5` adds a comparison point: every task query is also answered by matching declared capabilities alone (`declaration_check`: offered task class and declared ranges; no evidence, environment or versions). Its expected answers were written in the test file before the run. Result: 21 / 21 planned checks from AASX and BaSyx, identical; the declaration-only answers 14 / 14 as expected on both paths. Declarations alone accept 11 of 14 requests; for 8 of them (Q1, Q2, Q5, Q7, Q8, Q9, Q10, Q14) the query finds no complete evidence. Case data unchanged from run 4; 74 unit tests pass. Code: `3ba9a83` plus the diff in `code.diff`; output [results/aas-instance-validation/2026-12-10-run5/](../../results/aas-instance-validation/2026-12-10-run5/) (AASX SHA-256 b29a3a4d…; the file differs from run 4 only by export, BaSyx loaded 14 shells and 42 submodels).

Run `2026-12-10-run4`: the project lead decided that payload is a continuous quantity and that the C2a evaluation, with no box in a quarter of the episodes and a 0.5–3 kg box in the others, covers 0–3 kg. The tested range is 0–3 kg again and Q13 (0.25 kg) expects EVIDENCED. Result: 21 / 21 from AASX and BaSyx, identical; all other verdicts as in run 3. Code `15aeb72`; output [results/aas-instance-validation/2026-12-10-run4/](../../results/aas-instance-validation/2026-12-10-run4/) (AASX SHA-256 f870e0eb…).

Run `2026-12-10-run3` (after an external review of the manuscript and artifact; expectations revised before the run):

Changes from run 2, each prompted by a review finding and checked against the source:
- C2a payload condition: set to 0.5–3 kg in run 3 and reverted in run 4 (see below).
- C1 whole-body controller: NVIDIA's evaluation guide runs the checkpoint in Isaac Lab-Arena, whose Unitree G1 embodiment combines upper- and lower-body control in one WBC action term with a pinned AGILE artifact; Pink IK with AGILE is the demonstration-recording path. The software shell is now `IsaacLabArena_G1_WBC`. [Evaluation guide](https://github.com/nvidia-isaac/GR00T-E2E-Reference-Workflow/blob/release/v0.2/docs/how-to/evaluate-checkpoint.md) · [Architecture](https://github.com/nvidia-isaac/GR00T-E2E-Reference-Workflow/blob/release/v0.2/docs/explanation/architecture.md)
- C3 configurations: the simulation record pointed to the physical configuration, against the model's rule that simulation and hardware are separate configurations. C3 now has `G1_SONIC_Physical` (123/124 real-world motions) and `G1_SONIC_Sim` (99.6 % on 7,016 clips, the mean of n = 6 reported evaluations; 124/124 on the same 124 motions as the physical test). Q10 targets the simulation configuration; Q14 asks for simulation evidence on the physical configuration. No dictionary change. [SONIC Sec. 2.1, Fig. 2](https://arxiv.org/html/2511.07820v4)
- Interface check: representations are compared where both sides declare one. UnifoLM-WLA emits end-effector targets relative to the current pose and the xr_teleoperate IK takes absolute wrist poses, so I4 and I7 are INCOMPATIBLE with "an adapter is needed".
- Query: a note is added when a configuration offers more than one capability of the requested task class; the query uses the first. No case does this.

| Check | Result |
| --- | --- |
| Planned checks, AASX read back | 21 / 21 expected verdicts (14 task queries, 7 interface checks) |
| Planned checks, BaSyx REST | 21 / 21; identical to AASX |
| BaSyx load | 14 shells and 42 submodels (56 log lines reporting success) |
| Unit tests | 46 passed |
| Sample | 3 cases on 2 platforms; 5 configurations (C1, C2a, C2b, C3 physical, C3 simulation) |
| Dictionary use | 131 fields; C1 116, C2 119, C3 96; 93 used by all three cases; 127 by at least one. These count field definitions used, including optional and missing-value fields, not reused asset data |
| Missing-value markers | C1 11, C2 10, C3 13, all unknown |

Changed verdicts against run 2: Q10 is now asked of `G1_SONIC_Sim` (same verdict, EVIDENCED_INCOMPLETE); I4 and I7 changed from COMPATIBLE to INCOMPATIBLE; Q13 and Q14 are new (both EVIDENCE_MISMATCH). All other verdicts are unchanged.

Run `2026-12-10-run2` (public sources only):

| Check | Result |
| --- | --- |
| Planned checks, AASX read back | 19 / 19 expected verdicts (12 task queries, 7 interface checks) |
| Planned checks, BaSyx REST | 19 / 19 expected verdicts; 19 / 19 identical to AASX |
| BaSyx load | 13 shells and 38 submodels uploaded without error (51 log lines reporting success) |
| Unit tests | 42 passed, including the version-key and synthetic composite tests |
| Held-out C3 against frozen dictionary | Unchanged from run 1: 3 vocabulary additions, 0 structural changes. The C2 rebuild needed no dictionary change |
| Dictionary use | 131 fields; C1 uses 116, C2 119, C3 94; 91 used by all three cases; 127 of 131 used by at least one |
| Template origin of used fields | IDTA: 28 of 30 defined fields used. Extension: 99 of 101 used |
| Missing-value markers | C1: 11 unknown. C2: 10 unknown. C3: 8 unknown. `undisclosed` and `not-applicable` are no longer exercised by a case |

Task queries:

| ID | Request | Verdict | What decided it |
| --- | --- | --- | --- |
| Q1 | Apple to plate, C1, simulation | EVIDENCED_INCOMPLETE | Vendor record matches; whole-body controller version unknown on both sides |
| Q2 | Apple to plate, C1, physical | EVIDENCE_MISMATCH | Only simulation evidence |
| Q3 | Apple to plate, C2b | NOT_OFFERED | |
| Q4 | Locomotion with 3 kg, C2a, simulation | EVIDENCED | Two records for the configured policy version, 2,048 episodes each (99.5 %, 99.3 % without a fall) |
| Q5 | Locomotion with 3 kg, C2b, physical | EVIDENCE_MISMATCH | The three C2a records are rejected on configuration and environment: same platform and leg policy, different configuration |
| Q6 | Locomotion with 5 kg, C2b | OUTSIDE_DECLARED_RANGE | Declared 0–3 kg |
| Q7 | Bin carry with 3 kg, C2b | DECLARED_ONLY | No record for the composite or its components on C2b; all layers planned |
| Q8 | Locomotion with 3 kg, C2a, physical | EVIDENCE_MISMATCH | C2a is a simulation configuration; only simulation evidence |
| Q9 | Whole-body motion tracking, C3, physical | EVIDENCED_INCOMPLETE | 123 / 124; the paper does not say which released checkpoint it evaluated |
| Q10 | Same, simulation | EVIDENCED_INCOMPLETE | 7,016-clip held-out record; same checkpoint gap |
| Q11 | Whole-body motion tracking, C1 | NOT_OFFERED | |
| Q12 | Locomotion with 1 kg, C2a, simulation | EVIDENCED | Records 1 and 2 match; record 3 (earlier policy version `r1_first`, 99.3 %) is rejected on the software-version key |

Interface checks: I1 GR00T in place of C2b's task policy → INCOMPATIBLE (all five signals are G1-scoped). I2 XSoma in C2b → COMPATIBLE. I3 whole-body controller in C1 → INCOMPLETE (output dimension unknown). I4 UnifoLM-WLA in C2b → COMPATIBLE: its masked layouts can be filled from R1 signals; this says nothing about whether the base model, not trained on R1, would work. I5 GR00T in C1 → COMPATIBLE. I6 GEAR-SONIC in place of C1's whole-body controller → INCOMPATIBLE. I7 xr_teleoperate IK in C2b → COMPATIBLE, although its absolute wrist-pose input differs from UnifoLM-WLA's relative deltas; the check does not compare representations, which the layer note records.

Run 1 (`2026-12-09-run1`, superseded) used non-public C2b records and returned 17 / 17; its outputs are kept unchanged in the project's private archive.

### Manuscript review replay on 10 December 2026

The public checkout at `0a79f68` passed all 42 unit tests. An isolated copy of the archived run 2 AASX (SHA-256 `0b81387fbea89e0d36addcab38c9a0c75c4ef3578d9d5ea7d148fca0ea2a21f4`) was read back with the SDK and loaded into the same local BaSyx image, ID `sha256:313da867059233e3c07e17a8ac21153a1f8fa0d02eada4e6b1b9f9e86afbd321`. The two paths reproduced all 19 verdicts and the full per-check results. The schema, builder and query hashes match run 2. The public test file hashes to `4e573298…` and the run 2 record lists `cd09b49d…`. Cause (established afterwards): when the public snapshot was made, one phrase in the test file's docstring was changed from "the private r1_sim records were removed" to "the non-public records were removed"; reverting that phrase in the public file gives `cd09b49d…`. No test logic differs. The replay used recorded robot evidence and the existing [reproduction commands](#reproduction).

Two additional in-memory checks clarified the manuscript's claims. Removing the three C3 vocabulary entries from the current dictionary and invoking `heldout.required_changes` recovered exactly the motion-token signal kind, motion-tracking layer role and whole-body motion tracking task, with no new path. This reconstructs the vocabulary test from the public dictionary. A request for 0.25 kg in C2a returned `EVIDENCED` through the encoded 0–3 kg range. The source protocol sampled no load or a box from 0.5–3 kg, so the response overstates the documented coverage at 0.25 kg. The Q4 3 kg result is also an aggregate over sampled loads, with no payload-specific success rate reported. [Case source](https://github.com/gufarui/Xsoma4R1/blob/c1454e5f767c3f6cfd020c7a1fa09e40c9424a0b/docs/r1.md) · [Readiness review](../LOG.md#manuscript-and-artifact-review)

## Interpretation and limitations

- The structure carried over to an RL tracking controller on a physical robot without new elements, which is the main reuse result. The held-out case still needed new vocabulary, so the vocabularies are not closed and need a governance rule.
- The checks test that the model carries enough information for the verdict and that the verdict logic matches the expectations. They do not test that the verdict logic is the right decision rule for users. The expectations were written by the designer.
- C3 is weakly held out: the same person chose it and knew its sources when designing. The two expressiveness gaps it exposed (variability across repeated evaluations, and linking simulation and physical records of the same protocol) are recorded in the design.
- Interface checks compare kind, body scope and dimension only. Cross-platform scopes never match, so I1 and I6 would also fail for semantically compatible signals.
- Most evidence is self-reported by the developer of the software (vendor, author or project). No record is independent.
- After run 2, C2b has no evidence; the cross-configuration result rests on C2a records being rejected, and COMPONENT_EVIDENCE_ONLY is exercised only synthetically.
- Interface checks ignore signal representation (absolute versus relative poses), so I7 reports COMPATIBLE where an adapter is needed.

## Reproduction

```bash
uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python basyx-python-sdk==2.2.0 pytest
PYTHONPATH=src .venv/bin/python -m pytest -q tests
.venv/bin/python experiments/aas-instance-validation/run.py --run <run> --export-only
docker run -d --name aas-humanoid-env -p 8081:8081 -e BASYX_ENVIRONMENT=file:/application/aas \
  -v "$PWD/results/aas-instance-validation/<run>:/application/aas:ro" eclipsebasyx/aas-environment:2.0.0-milestone-15
.venv/bin/python experiments/aas-instance-validation/run.py --run <run> --basyx http://localhost:8081
```

Run `2026-12-09-run1`:
- Code: uncommitted working tree on top of commit `770dab1` of the private archive. SHA-256 of the code at run time is in `results.json` (`code`). Dictionary frozen before C3 at `schema.py` 509ce135…, `builder.py` 17b64972…, `query.py` 8f6f0d2e…; v0.2 then added the three vocabulary terms only.
- Environment: macOS, Python 3.12.12, basyx-python-sdk 2.2.0, pytest 9.2.0. BaSyx images `eclipsebasyx/aas-environment:2.0.0-milestone-15` (sha256:313da867…) and `eclipsebasyx/aas-gui:v2-260801` (sha256:cb3e7b74…), already present locally.
- Output: `results/aas-instance-validation/2026-12-09-run1/` in the private archive, with `humanoid-cases.aasx` (SHA-256 a19fd224…), `results.json`, `basyx-env.log`, `basyx-images.txt` and the Web UI screenshot. The screenshot was taken from an earlier export of the same code within this run session.
- Deterministic: no random seeds are involved.

Run `2026-12-10-run2`:
- Code: commit `0534a9b` of the private archive. SHA-256 hashes of selected files at run time are in `results.json` (`code`). See the [public replay](#manuscript-review-replay-on-10-december-2026) for the hash comparison.
- Environment: as run 1; BaSyx image digest in `basyx-images.txt`. No Web UI screenshot was taken for this run.
- Output: [results/aas-instance-validation/2026-12-10-run2/](../../results/aas-instance-validation/2026-12-10-run2/) with `humanoid-cases.aasx` (SHA-256 0b81387f…, the same file BaSyx served), `results.json`, `basyx-env.log`, `basyx-images.txt`.

Run `2026-12-10-run3`:
- Code: commit `3738f56`. SHA-256 of the code at run time is in `results.json` (`code`).
- Environment: as run 2; BaSyx image digest in `basyx-images.txt`.
- Output: [results/aas-instance-validation/2026-12-10-run3/](../../results/aas-instance-validation/2026-12-10-run3/) with `humanoid-cases.aasx` (SHA-256 663e24f9…), `results.json`, `basyx-env.log`, `basyx-images.txt`.

