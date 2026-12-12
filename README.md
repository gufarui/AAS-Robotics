# AAS Modeling for Humanoid Robots

A reusable Asset Administration Shell (AAS) model for humanoid robots that connects a robot's hardware and software configuration to the capabilities it offers and the evidence behind them. It is implemented with the BaSyx Python SDK and instantiated from public sources for Unitree G1 and Unitree R1 cases with VLA, RL, model-based and scripted control layers. Part of the PRIME-6G Innovation Challenge; this repository contains public sources only.

[Project status](research/CONTEXT.md) · [Modeling design](research/designs/aas-submodels.md) · [Validation](research/experiments/aas-instance-validation.md) · [Sources](research/LANDSCAPE.md)

## Repository structure

```text
research/                      Project status, design, validation record, and sources
src/humanoid_aas/              Field dictionary, AAS builder, case instances, queries
tests/                         Expected query and interface verdicts
experiments/<experiment>/      Experiment entry points
results/<experiment>/<run>/    AASX, results and logs of each run
```

## Reproduce

```bash
uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python basyx-python-sdk==2.2.0 pytest
PYTHONPATH=src .venv/bin/python -m pytest -q tests
.venv/bin/python experiments/aas-instance-validation/run.py --run <run>
```

The BaSyx steps are in the [validation record](research/experiments/aas-instance-validation.md#reproduction).

## License

Code (`src/`, `tests/`, `experiments/`) is under the [MIT License](LICENSE). The research records, case data and run outputs (`research/`, `results/`) are under [CC BY 4.0](LICENSE-DATA). Facts taken from the cited public sources remain subject to those sources' terms.

Agent setup, skills, and Zotero: [HARNESS.md](HARNESS.md)
