"""Experiment aas-instance-validation: build the humanoid cases, export one AASX, read it back and
run the planned task queries and interface checks against the AASX and, optionally, a BaSyx AAS
environment that loaded the same file. Writes results/aas-instance-validation/<run>/.

  .venv/bin/python experiments/aas-instance-validation/run.py --run <name> [--basyx http://localhost:8081]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from collections import defaultdict
from dataclasses import asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))

from humanoid_aas import io, schema  # noqa: E402
from humanoid_aas.builder import build  # noqa: E402
from humanoid_aas.cases import common, g1_gr00t, g1_sonic, hmnd_siemens, r1_xsoma  # noqa: E402
from humanoid_aas.mutation import mutation_test, request_grid  # noqa: E402
from humanoid_aas.query import Store, check_interface, declaration_check, query  # noqa: E402
from test_cases import ALL_SHELLS, DECLARATION_ONLY, INTERFACES, QUERIES  # noqa: E402

CASES = {
    "C1 G1 + GR00T (VLA + WBC, sim)": [common.G1_ID] + [s["id"] for s in g1_gr00t.SHELLS],
    "C2 R1 + XSoma/IK/WLA (layered; sim and physical)": [common.R1_ID] + [s["id"] for s in r1_xsoma.SHELLS],
    "C3 G1 + GEAR-SONIC (RL tracking, physical and sim; held out)": [common.G1_ID] + [s["id"] for s in g1_sonic.SHELLS],
    "C4 HMND 01 at Siemens Erlangen (industrial, physical; held out)": [s["id"] for s in hmnd_siemens.SHELLS],
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_queries(store: Store) -> dict:
    out = {"queries": [], "interfaces": []}
    for qid, req, expected in QUERIES:
        a = query(store, req)
        out["queries"].append({
            "id": qid, "task": req.task, "configuration": req.configuration.rsplit(":", 1)[-1],
            "environment": req.environment, "conditions": req.conditions,
            "expected": expected, "verdict": a.verdict, "notes": a.notes,
            "declaration_only": declaration_check(store, req),
            "declaration_only_expected": DECLARATION_ONLY.get(qid, "ACCEPTED"),
            "records": [{"record": r.record, "verdict": r.verdict, "mismatches": r.mismatches,
                         "gaps": r.gaps, "outcome": r.outcome, "source": r.source} for r in a.records],
            "components": [{"task": c.request.task, "verdict": c.verdict} for c in a.components],
        })
    for iid, sw, cfg, role, expected in INTERFACES:
        r = check_interface(store, sw, cfg, role)
        out["interfaces"].append({"id": iid, "expected": expected, **asdict(r), "replace_role": role})
    return out


def reuse(builder) -> dict:
    per_case = {}
    for name, ids in CASES.items():
        paths = set().union(*(builder.used_paths[i] for i in ids))
        per_case[name] = paths
    all_fields = set(schema.FIELDS)
    common_paths = set.intersection(*per_case.values())
    by_origin = defaultdict(lambda: [0, 0])
    for f in schema.FIELDS.values():
        key = "IDTA" if f.origin != "extension" else "extension"
        by_origin[key][0] += 1
        if any(f.path in p for p in per_case.values()):
            by_origin[key][1] += 1
    return {
        "dictionary_fields": len(all_fields),
        "fields_used_per_case": {k: len(v) for k, v in per_case.items()},
        "fields_used_by_all_cases": len(common_paths),
        "fields_unused": sorted(all_fields - set().union(*per_case.values())),
        "fields_by_origin_defined_used": {k: {"defined": v[0], "used": v[1]} for k, v in by_origin.items()},
        "only_in_one_case": {k: sorted(v - set().union(*(o for n, o in per_case.items() if n != k)))
                             for k, v in per_case.items()},
    }


def unknown_values(builder) -> dict:
    from humanoid_aas.query import children
    counts = defaultdict(lambda: defaultdict(int))
    for name, ids in CASES.items():
        for o in builder.store:
            if getattr(o, "id", None) and hasattr(o, "submodel_element") and \
                    any(o.id.startswith(i + "/sm/") for i in ids):
                stack = list(o.submodel_element)
                while stack:
                    el = stack.pop()
                    for q in getattr(el, "qualifier", ()):
                        if q.type == "ValueStatus":
                            counts[name][q.value] += 1
                    stack += children(el)
    return {k: dict(v) for k, v in counts.items()}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--basyx", default=None, help="Base URL of a BaSyx AAS environment that loaded the AASX")
    ap.add_argument("--export-only", action="store_true")
    args = ap.parse_args()

    out_dir = ROOT / "results" / "aas-instance-validation" / args.run
    out_dir.mkdir(parents=True, exist_ok=True)
    b = build(ALL_SHELLS)
    aasx_path = out_dir / "humanoid-cases.aasx"
    if args.export_only or not aasx_path.exists():
        io.write_aasx(b.store, aasx_path)   # otherwise keep the file that BaSyx loaded
    if args.export_only:
        print(aasx_path)
        return

    reread = Store(io.read_aasx(aasx_path))
    results = {
        "code": {p: sha(ROOT / p) for p in ["src/humanoid_aas/schema.py", "src/humanoid_aas/builder.py",
                                            "src/humanoid_aas/query.py", "src/humanoid_aas/mutation.py",
                                            "tests/test_cases.py"]},
        "git_head": subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], capture_output=True,
                                   text=True).stdout.strip(),
        "aasx": {"file": aasx_path.name, "sha256": sha(aasx_path), "bytes": aasx_path.stat().st_size,
                 "shells": sum(1 for o in reread.shells()),
                 "submodels": sum(1 for o in reread.store if o.__class__.__name__ == "Submodel")},
        "reuse": reuse(b),
        "value_status_counts": unknown_values(b),
        "aasx_readback": run_queries(reread),
    }
    results["request_grid_aasx"] = request_grid(reread)
    results["mutation_test"] = mutation_test(ALL_SHELLS)
    if args.basyx:
        basyx_store = Store(io.load_rest(args.basyx))
        results["basyx"] = {"url": args.basyx, **run_queries(basyx_store)}
        results["request_grid_basyx"] = request_grid(basyx_store)

    def agree(block):
        return sum(q["verdict"] == q["expected"] for q in block["queries"] + block["interfaces"]), \
            len(block["queries"]) + len(block["interfaces"])
    def baseline(block):
        q = block["queries"]
        accepted = [x["id"] for x in q if x["declaration_only"] == "ACCEPTED"]
        return {"as_expected": "%d/%d" % (sum(x["declaration_only"] == x["declaration_only_expected"] for x in q), len(q)),
                "accepted": accepted,
                "accepted_without_full_evidence": [x["id"] for x in q
                                                   if x["id"] in accepted and x["verdict"] != "EVIDENCED"]}
    results["summary"] = {"aasx_readback": "%d/%d" % agree(results["aasx_readback"]),
                          "declaration_only_aasx": baseline(results["aasx_readback"])}
    if args.basyx:
        results["summary"]["basyx"] = "%d/%d" % agree(results["basyx"])
        results["summary"]["declaration_only_basyx"] = baseline(results["basyx"])
        same = [a["verdict"] == c["verdict"] for a, c in zip(
            results["aasx_readback"]["queries"] + results["aasx_readback"]["interfaces"],
            results["basyx"]["queries"] + results["basyx"]["interfaces"])]
        results["summary"]["basyx_equals_aasx"] = f"{sum(same)}/{len(same)}"
    results["summary"]["mutation_test"] = f"{results['mutation_test']['detected']}/{results['mutation_test']['mutants']}"
    g = results["request_grid_aasx"]
    results["summary"]["request_grid"] = f"{g['accepted_not_evidenced']}/{g['accepted']} accepted without EVIDENCED, {g['requests']} requests"
    (out_dir / "results.json").write_text(json.dumps(results, indent=2, default=str))
    print(json.dumps(results["summary"], indent=2))
    print(json.dumps({k: v for k, v in results["reuse"].items() if k != "fields_unused"}, indent=2)[:3000])


if __name__ == "__main__":
    main()
