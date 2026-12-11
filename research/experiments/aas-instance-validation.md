# Experiment: AAS instance validation

Status: **Completed**. Current run `2026-12-11-run7`. [Design](../designs/aas-submodels.md) · [Project status](../CONTEXT.md)

## Question

Can one field dictionary describe humanoid configurations that differ in platform, control stack and environment, and can a query over the exported AAS return the verdict the case sources support for each planned task request and interface check? How many dictionary changes does a case need that was not used to design the dictionary? Do the verdicts hold for requests and evidence changes the designer did not pick?

## Sample

| Case | Configuration(s) | Control stack | Environment | Evidence |
| --- | --- | --- | --- | --- |
| C1 | G1_GR00T_AppleToPlate_Sim | GR00T N1.7 apple-to-plate checkpoint (learned VLA) above the Isaac Lab-Arena G1 whole-body controller (`IsaacLabArena_G1_WBC`) | Isaac Lab-Arena | Vendor-reported 9,842 / 10,000 |
| C2 | R1_Dex1Rigid_XSomaEval_Sim (C2a), R1_Dex1_HeadCam_Physical (C2b) | C2a: XSoma RL leg policy and scripted arm motion. C2b, all planned: UnifoLM-WLA-1.0-Base → xr_teleoperate R1_A5 arm IK → XSoma leg policy | MuJoCo Warp (C2a); physical (C2b) | Project-measured (Xsoma4R1 at c1454e5): 2,048 episodes per record for two policy versions on C2a; none for C2b |
| C3 (held out) | G1_SONIC_Physical, G1_SONIC_Sim | GEAR-SONIC RL whole-body motion tracking | Physical G1; Isaac Lab | Author-reported 123 / 124 real motions; 124 / 124 and 99.6 % (mean of n = 6) on 7,016 clips in simulation |
| C4 (held out, industrial) | HMND01_Alpha_SiemensErlangen | Humanoid HMND 01 autonomy stack, modeled as one task-policy layer (structure and version undisclosed) | Physical, Siemens electronics factory Erlangen | Vendor-reported (Siemens press release, 16 April 2026): pick-and-place success above 90 %, 60 tote moves per hour, uptime above 8 h; no trial count |

Source facts are listed in each case module (`src/humanoid_aas/cases/`); details read from a model-written summary are marked `[S]` there.

## Controls and criteria

- Expected verdicts are written in `tests/test_cases.py` before each run that adds or changes a check; corrected expectations are marked in the file.
- The dictionary and query code were frozen before C3 was written (`schema.py` 509ce135…, `builder.py` 17b64972…, `query.py` 8f6f0d2e…). A new vocabulary term is a minor change; a new element path is a structural change and counts against the design.
- The same checks run on the in-memory objects, on the AASX read back with the BaSyx Python SDK, and on the shells and submodels served by a BaSyx AAS environment that loaded the AASX.
- A declaration-only check (offered task class and declared ranges, no evidence) answers every task query as a comparison point.
- COMPONENT_EVIDENCE_ONLY and frame or rate conflicts have no public example and are covered by synthetic tests outside the counts.

## Current result (run 7)

| Check | Result |
| --- | --- |
| Planned checks | 24 / 24 expected verdicts (17 task queries, 7 interface checks) from AASX and from BaSyx REST, identical |
| Declaration-only | 17 / 17 as expected; accepts 14 requests, 11 of them without complete evidence (Q1, Q2, Q5, Q7–Q10, Q14–Q17) |
| Request grid | 312 requests over 6 configurations and 6 task classes; the declaration-only check accepts 54, of which the query answers 4 EVIDENCED, 9 EVIDENCED_INCOMPLETE, 31 EVIDENCE_MISMATCH and 10 DECLARED_ONLY. Of the 27 accepted requests in the configuration's own environment, 23 lack complete evidence. AASX and BaSyx give the same grid |
| Mutation test | 7 records probed, all match before mutation; 24 / 24 mutants turn the record into a mismatch on the mutated key (configuration 7, environment 7, software version 3, tested value 5, tested range 2); the declaration-only check changes for 0 / 24 |
| BaSyx load | 17 shells, 49 submodels |
| IDTA AAS Test Engines 1.0.3 | Metamodel and constraint checks pass (`aas-test-engines.txt`) |
| Held-out C3 | 3 vocabulary terms, 0 structural changes |
| Held-out C4 | 2 vocabulary terms (`wheeled` locomotion mode, `ToteHandling` task class), 0 structural changes |
| Dictionary use | 131 fields; C1 116, C2 119, C3 96, C4 70; 69 used by all four cases |
| Missing-value markers | C1 11, C2 10, C3 13 `unknown`; C4 5 `unknown`, 7 `undisclosed` |

| ID | Request | Verdict | What decided it |
| --- | --- | --- | --- |
| Q1 | Apple to plate, C1, simulation | EVIDENCED_INCOMPLETE | Vendor record matches; whole-body controller version unknown |
| Q2 | Apple to plate, C1, physical | EVIDENCE_MISMATCH | Simulation evidence only |
| Q3 | Apple to plate, C2b | NOT_OFFERED | |
| Q4 | Locomotion 3 kg, C2a, simulation | EVIDENCED | Two records for the configured policy; the `r1_first` record is rejected on version |
| Q5 | Locomotion 3 kg, C2b, physical | EVIDENCE_MISMATCH | C2a records rejected on configuration and environment |
| Q6 | Locomotion 5 kg, C2b | OUTSIDE_DECLARED_RANGE | Declared 0–3 kg |
| Q7 | Bin carry 3 kg, C2b | DECLARED_ONLY | No records; all layers planned |
| Q8 | Locomotion 3 kg, C2a, physical | EVIDENCE_MISMATCH | C2a is a simulation configuration |
| Q9 | Motion tracking, C3 physical | EVIDENCED_INCOMPLETE | 123 / 124; evaluated checkpoint not stated |
| Q10 | Motion tracking, C3 simulation | EVIDENCED_INCOMPLETE | Same checkpoint gap |
| Q11 | Motion tracking, C1 | NOT_OFFERED | |
| Q12 | Locomotion 1 kg, C2a, simulation | EVIDENCED | As Q4 |
| Q13 | Locomotion 0.25 kg, C2a, simulation | EVIDENCED | Within the 0–3 kg tested range |
| Q14 | Motion tracking, C3 physical, simulation requested | EVIDENCE_MISMATCH | Physical record on the wrong environment; simulation records on another configuration |
| Q15 | Tote handling, C4, physical | EVIDENCED_INCOMPLETE | Vendor record matches; software version undisclosed |
| Q16 | Tote handling, C4, simulation | EVIDENCE_MISMATCH | Physical evidence only |
| Q17 | Tote handling 10 kg, C4, physical | EVIDENCED_INCOMPLETE | Version undisclosed; payload not reported |

Interface checks: I1 GR00T into C2b → INCOMPATIBLE (G1-scoped signals). I2 XSoma into C2b → COMPATIBLE. I3 whole-body controller in C1 → INCOMPLETE (output dimension unknown). I4 UnifoLM-WLA into C2b and I7 xr_teleoperate IK into C2b → INCOMPATIBLE (relative versus absolute end-effector poses; an adapter is needed). I5 GR00T in C1 → COMPATIBLE. I6 GEAR-SONIC in place of C1's whole-body controller → INCOMPATIBLE (body-29 signals have no counterpart).

## Request grid, mutation test and C4 (run 7)

Planned on 11 December 2026 and committed (`8db3045`) before the run-7 code. C4 was modeled from the Siemens press release only, against the run-6 dictionary and query code. The request grid crosses every configuration, task class and environment kind with no condition and, for tasks whose declarations or records name a numeric concept, 0.25, 1, 3 and 5; it has no expected verdicts. The mutation test probes each evidence record with a request built from the record (task, tested configuration, environment, midpoint of each tested range, tested values), then changes one compared key per fresh store. C2a record 3 documents an earlier policy version, so no request for the configured stack can match it; it is excluded from the probes, as planned in effect by Q12.

## Interpretation and limitations

- The structure carried over to an RL tracking controller in two environments without new elements; the vocabularies are not closed and need a governance rule.
- The checks show that the model carries enough information for the verdicts the designer expected; they do not show that the verdict logic is the right decision rule for users.
- C3 and C4 are weakly held out: the designer chose them knowing their sources. A factory case modeled by someone else from operator data is the stronger test.
- The grid and mutation test remove the choice of requests and show that every compared key is decisive; they do not show that the five keys are the right decision rule for users.
- The interface check is a static comparison of declared kind, body scope, dimension, representation, frame and rate. Cross-platform scopes never match.
- All evidence is self-reported by the developer or vendor; C4's industrial record has no trial count, so its outcome is a reported rate without a denominator.
- C2a's outcomes are pooled over sampled loads (none, or 0.5–3 kg); the query matches the 0–3 kg range but no load-specific success rate exists.

## Runs

| Run | Code | Result | Change | Output |
| --- | --- | --- | --- | --- |
| `2026-12-11-run7` | `8d321ad` | 24 / 24; grid 50 / 54; mutants 24 / 24 | Held-out industrial case C4, request grid, mutation test | [run7](../../results/aas-instance-validation/2026-12-11-run7/) |
| `2026-12-10-run6` | `c8eb844` + `code.diff`, committed as `939b9eb` (`25cffb4` in `results.json` predates a history rewrite that only removed review text) | 21 / 21 | Frame and rate compared; empty `specificAssetIds` omitted from the AASX | [run6](../../results/aas-instance-validation/2026-12-10-run6/) |
| `2026-12-10-run5` | `3ba9a83` + `code.diff` | 21 / 21 | Declaration-only comparison added | [run5](../../results/aas-instance-validation/2026-12-10-run5/) |
| `2026-12-10-run4` | `15aeb72` | 21 / 21 | C2a tested range back to 0–3 kg | [run4](../../results/aas-instance-validation/2026-12-10-run4/) |
| `2026-12-10-run3` | `3738f56` | 21 / 21 | C1 controller corrected, C3 split into two configurations, representations compared, Q13–Q14 added | [run3](../../results/aas-instance-validation/2026-12-10-run3/) |
| `2026-12-10-run2` | `0534a9b` (private archive) | 19 / 19 | C2b rebuilt from public components; Q5 expectation corrected | [run2](../../results/aas-instance-validation/2026-12-10-run2/) |
| `2026-12-09-run1` | `770dab1` + working tree (private archive) | 17 / 17 | First run, with non-public C2b records | Private archive |

Commits of runs 2–5 are in the earlier histories listed in [CONTEXT](../CONTEXT.md#environment). Each run directory holds the AASX, `results.json` (with code hashes), the BaSyx log and image digests. All runs are deterministic.

## Reproduction

Environment: macOS, Python 3.12, basyx-python-sdk 2.2.0, BaSyx `eclipsebasyx/aas-environment:2.0.0-milestone-15`.

```bash
uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python basyx-python-sdk==2.2.0 pytest
PYTHONPATH=src .venv/bin/python -m pytest -q tests
.venv/bin/python experiments/aas-instance-validation/run.py --run <run> --export-only
docker run -d --name aas-humanoid-env -p 8081:8081 -e BASYX_ENVIRONMENT=file:/application/aas \
  -v "$PWD/results/aas-instance-validation/<run>:/application/aas:ro" eclipsebasyx/aas-environment:2.0.0-milestone-15
.venv/bin/python experiments/aas-instance-validation/run.py --run <run> --basyx http://localhost:8081
```
