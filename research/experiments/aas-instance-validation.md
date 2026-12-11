# Experiment: AAS instance validation

Status: **Running** (run 7 planned 11 December 2026; results below are run 6). Current run `2026-12-10-run6`. [Design](../designs/aas-submodels.md) · [Project status](../CONTEXT.md)

## Question

Can one field dictionary describe humanoid configurations that differ in platform, control stack and environment, and can a query over the exported AAS return the verdict the case sources support for each planned task request and interface check? How many dictionary changes does a case need that was not used to design the dictionary?

## Sample

| Case | Configuration(s) | Control stack | Environment | Evidence |
| --- | --- | --- | --- | --- |
| C1 | G1_GR00T_AppleToPlate_Sim | GR00T N1.7 apple-to-plate checkpoint (learned VLA) above the Isaac Lab-Arena G1 whole-body controller (`IsaacLabArena_G1_WBC`) | Isaac Lab-Arena | Vendor-reported 9,842 / 10,000 |
| C2 | R1_Dex1Rigid_XSomaEval_Sim (C2a), R1_Dex1_HeadCam_Physical (C2b) | C2a: XSoma RL leg policy and scripted arm motion. C2b, all planned: UnifoLM-WLA-1.0-Base → xr_teleoperate R1_A5 arm IK → XSoma leg policy | MuJoCo Warp (C2a); physical (C2b) | Project-measured (Xsoma4R1 at c1454e5): 2,048 episodes per record for two policy versions on C2a; none for C2b |
| C3 (held out) | G1_SONIC_Physical, G1_SONIC_Sim | GEAR-SONIC RL whole-body motion tracking | Physical G1; Isaac Lab | Author-reported 123 / 124 real motions; 124 / 124 and 99.6 % (mean of n = 6) on 7,016 clips in simulation |

Source facts are listed in each case module (`src/humanoid_aas/cases/`); details read from a model-written summary are marked `[S]` there.

## Controls and criteria

- Expected verdicts are written in `tests/test_cases.py` before each run that adds or changes a check; corrected expectations are marked in the file.
- The dictionary and query code were frozen before C3 was written (`schema.py` 509ce135…, `builder.py` 17b64972…, `query.py` 8f6f0d2e…). A new vocabulary term is a minor change; a new element path is a structural change and counts against the design.
- The same checks run on the in-memory objects, on the AASX read back with the BaSyx Python SDK, and on the shells and submodels served by a BaSyx AAS environment that loaded the AASX.
- A declaration-only check (offered task class and declared ranges, no evidence) answers every task query as a comparison point.
- COMPONENT_EVIDENCE_ONLY and frame or rate conflicts have no public example and are covered by synthetic tests outside the counts.

## Current result (run 6)

| Check | Result |
| --- | --- |
| Planned checks | 21 / 21 expected verdicts (14 task queries, 7 interface checks) from AASX and from BaSyx REST, identical |
| Declaration-only | 14 / 14 as expected; accepts 11 requests, 8 of them without complete evidence (Q1, Q2, Q5, Q7, Q8, Q9, Q10, Q14) |
| BaSyx load | 14 shells, 42 submodels |
| IDTA AAS Test Engines 1.0.3 | Metamodel and constraint checks pass (`aas-test-engines.txt`); its template checks cover none of the templates used here |
| Held-out C3 | 3 vocabulary terms, 0 structural changes |
| Dictionary use | 131 fields; C1 116, C2 119, C3 96; 93 used by all cases, 127 by at least one (field definitions, not reused asset data) |
| Missing-value markers | C1 11, C2 10, C3 13, all `unknown` |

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

Interface checks: I1 GR00T into C2b → INCOMPATIBLE (G1-scoped signals). I2 XSoma into C2b → COMPATIBLE. I3 whole-body controller in C1 → INCOMPLETE (output dimension unknown). I4 UnifoLM-WLA into C2b and I7 xr_teleoperate IK into C2b → INCOMPATIBLE (relative versus absolute end-effector poses; an adapter is needed). I5 GR00T in C1 → COMPATIBLE. I6 GEAR-SONIC in place of C1's whole-body controller → INCOMPATIBLE (body-29 signals have no counterpart).

## Run 7 plan

Planned 11 December 2026, before any run-7 code, to answer two review concerns: the 14 queries were chosen by the designer, and no case comes from an industrial site.

- **C4, second held-out case.** Humanoid HMND 01 wheeled Alpha in tote handling at the Siemens Erlangen electronics factory, modeled only from the [Siemens press release of 16 April 2026](https://press.siemens.com/global/en/pressrelease/siemens-and-humanoid-bring-physical-ai-factory-floor-deploying-humanoids-industrial) against the run-6 dictionary and query code (`schema.py`, `builder.py`, `query.py` unchanged). Counted as in C3: vocabulary versus structural changes. Expected verdicts Q15–Q17 are written in `tests/test_cases.py` before the first query.
- **Request grid.** Every configuration × every task class × both environment kinds × {no condition, and for tasks whose declarations or records name a numeric concept: 0.25, 1, 3, 5}. Reported: verdict counts, requests the declaration-only check accepts, and how many of those the query does not answer EVIDENCED. No expected verdicts; the grid replaces hand-picked requests.
- **Mutation test.** For each evidence record, a probe request built from the record itself (its task, tested configuration, environment, and the midpoint of each tested range) must first match. Each applicable key is then mutated in a copy of the store: tested configuration, environment kind, each known tested software version, each tested range moved off the probe value. Criterion: every mutant turns that record into a mismatch on the mutated key; the declaration-only check, which reads no evidence, answers every mutant as before.

## Interpretation and limitations

- The structure carried over to an RL tracking controller in two environments without new elements; the vocabularies are not closed and need a governance rule.
- The checks show that the model carries enough information for the verdicts the designer expected; they do not show that the verdict logic is the right decision rule for users.
- C3 is weakly held out: the designer chose it knowing its sources. A factory case modeled by someone else is the stronger test.
- The interface check is a static comparison of declared kind, body scope, dimension, representation, frame and rate. Cross-platform scopes never match.
- All evidence is self-reported by the software developer (vendor, author or project); C2b has none.
- C2a's outcomes are pooled over sampled loads (none, or 0.5–3 kg); the query matches the 0–3 kg range but no load-specific success rate exists.

## Runs

| Run | Code | Result | Change | Output |
| --- | --- | --- | --- | --- |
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
