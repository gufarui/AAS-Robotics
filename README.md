# AAS Modeling for Humanoid Robots

This PRIME-6G Innovation Challenge project develops a reusable Asset Administration Shell (AAS) model for humanoid robots. It connects a robot's hardware and software configuration to the capabilities it offers and the evidence available for those capabilities.

[Project scope and progress](research/CONTEXT.md) · [Modeling design](research/designs/aas-submodels.md) · [Sources](research/LANDSCAPE.md)

The model (design v0.2) is implemented with the BaSyx Python SDK and instantiated from public sources for three cases on two platforms with five configurations: a Unitree G1 with a GR00T policy in simulation, a Unitree R1 with an RL leg policy evaluated in simulation and a planned physical stack assembled from public components (Unitree's UnifoLM-WLA and arm IK above the same leg policy), and a Unitree G1 with the GEAR-SONIC controller on hardware and in simulation, the last held out from the design. The exported AASX package loads in Eclipse BaSyx, and all 21 planned checks return the expected verdicts. The ETFA 2027 manuscript is kept in the project's Overleaf and is not part of this repository. This repository contains public sources only. Factory examples can follow when the relevant configuration or task data is available. [Case strategy](research/CONTEXT.md#case-strategy) · [Research workflow](research/WORKFLOW.md)

## Repository structure

```text
README.md                      Project overview
HARNESS.md                     Agent setup, skills, and Zotero
AGENTS.md                      Agent handoff and delivery rules
CLAUDE.md                      Imports the same rules
.agents/skills/                On-demand research and writing skills
.claude/skills/                Links to the same skills
research/
  WORKFLOW.md                  Research outputs and where to record them
  CONTEXT.md                   Plan, milestones, current progress, and next steps
  LANDSCAPE.md                 Literature and technical evidence
  LOG.md                       Key changes and links to results
  designs/aas-submodels.md     Humanoid modeling design and generated field dictionary
  experiments/                 Experiment records
src/humanoid_aas/              Field dictionary, AAS builder, case instances, queries
tests/                         Expected query and interface verdicts
experiments/<experiment>/      Experiment entry points
results/<experiment>/<run>/    AASX, results and logs of each run
```

Run the checks with `PYTHONPATH=src .venv/bin/python -m pytest -q` after installing `basyx-python-sdk==2.2.0` and `pytest` into `.venv`. Reproduce a validation run, including the AASX export, with `.venv/bin/python experiments/aas-instance-validation/run.py --run <run>`; the BaSyx steps are in the validation record. [Validation record](research/experiments/aas-instance-validation.md)

Agent setup, skills, and Zotero: [HARNESS.md](HARNESS.md)
