"""Advisory comparison of a spec slice and static Python inventory.

Inputs and output can contain private information. Never publish real reports.
"""
import argparse
import json
import sys
from collections import Counter


def reconcile(spec_slice, index, graph):
    if any(x.get("schema_version") != 1 for x in (spec_slice, index)):
        raise ValueError("Unsupported input schema")
    modules = spec_slice["module_functions"]
    selected = set(spec_slice["selected_modules"])
    included = set(modules)
    if not selected or not selected <= included:
        raise ValueError("No resolved selected modules")
    expected = {(m, s) for m in selected for s in modules[m]}
    observed = Counter()
    unmapped = []
    review = []
    for file in index["files"]:
        owner = file["owner"]
        if owner is None:
            unmapped.append(file["path"])
        if owner in selected:
            observed.update((owner, s["name"]) for s in file["symbols"])
            review.extend({"path": file["path"], **item} for item in file.get("review", []))
    actual = set(observed)
    declared = {tuple(e) for e in spec_slice["edges"] if e[0] in selected}
    measured = {tuple(e) for e in graph["observed_edges"] if e[0] in selected}
    def pairs(values):
        return [list(v) for v in sorted(values)]
    return {
        "schema_version": 1, "advisory_only": True, "private_output": True,
        "selected_modules": sorted(selected),
        "matched_symbols": pairs(expected & actual),
        "missing_declared_symbols": pairs(expected - actual),
        "undeclared_symbols": pairs(actual - expected),
        "duplicate_observed_symbols": pairs(k for k, n in observed.items() if n > 1),
        "observed_only_edges": pairs(measured - declared),
        "declared_only_edges": pairs(declared - measured),
        "unmapped_files": sorted(unmapped),
        "source_review": sorted(review, key=lambda x: json.dumps(x, sort_keys=True)),
        "graph_unresolved": graph.get("unresolved", []),
        "scope_diagnostics": {k: spec_slice.get(k, []) for k in (
            "unresolved_scopes", "ambiguous_scopes", "duplicate_owners", "unknown_dependency_edges")},
        "limitations": [
            "Owner IDs must be aligned explicitly before comparison",
            "Name match is not signature, behavior or migration equivalence",
            "Declared and observed edges may have different semantics",
            "Python only; dynamic registrations and JavaScript require separate evidence",
            "Group migration dispositions are not callable-level coverage",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("slice", "index", "graph"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    try:
        inputs = []
        for path in (args.slice, args.index, args.graph):
            with open(path, encoding="utf-8") as stream:
                inputs.append(json.load(stream))
        report = reconcile(*inputs)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        print(f"Invalid input: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
