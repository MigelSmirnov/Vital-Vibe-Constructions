"""Read-only advisory module-level projection. Output may be private."""
import argparse
import json
import re
import sys


def mapping(spec, key):
    value = spec.get(key, {})
    if not isinstance(value, dict):
        raise ValueError(f"{key} must be an object")
    return value


def names(value):
    if not isinstance(value, list) or any(not isinstance(x, str) or not x for x in value):
        raise ValueError("Expected a list of nonempty strings")
    return value


def build_slice(spec, scopes):
    modules = mapping(spec, "module_functions")
    contracts = mapping(spec, "contracts")
    models = mapping(spec, "models")
    dependencies = mapping(mapping(spec, "imports"), "module_internal")
    owners = {}
    for module, symbols in modules.items():
        for symbol in names(symbols):
            owners.setdefault(symbol, set()).add(module)
    selected, unresolved, ambiguous = set(), [], {}
    for scope in sorted(set(names(scopes))):
        matches = owners.get(scope, set())
        if scope in modules:
            matches = matches | {scope}
        if len(matches) == 1:
            selected.update(matches)
        elif matches:
            ambiguous[scope] = sorted(matches)
        else:
            unresolved.append(scope)
    edges, unknown_edges = set(), []
    for origin, targets in dependencies.items():
        if not isinstance(targets, dict):
            raise ValueError("module_internal entries must be objects")
        for target in targets:
            if origin not in modules or target not in modules:
                unknown_edges.append([origin, target])
            else:
                edges.add((origin, target))
    neighbors = {b for a, b in edges if a in selected} | {a for a, b in edges if b in selected}
    included = selected | neighbors
    symbols = {s for s, os in owners.items() if os & included}
    selected_contracts = {s: contracts[s] for s in sorted(symbols & contracts.keys())}
    notes = [n for n in names(spec.get("notes", [])) if any(re.search(r"(?<![\w.])" + re.escape(s) + r"(?![\w.])", n) for s in symbols)]
    context = json.dumps([selected_contracts, notes], ensure_ascii=False)
    relevant_models = {m: models[m] for m in sorted(models) if m in symbols or re.search(r"(?<!\w)" + re.escape(m) + r"(?!\w)", context)}
    return {"schema_version": 1, "advisory_only": True, "closure": "one-hop-declared-module-edges", "private_output": True,
            "selected_modules": sorted(selected), "neighbor_modules": sorted(neighbors - selected),
            "unresolved_scopes": unresolved, "ambiguous_scopes": ambiguous,
            "duplicate_owners": {s: sorted(os) for s, os in sorted(owners.items()) if len(os) > 1},
            "unknown_dependency_edges": sorted(unknown_edges),
            "module_functions": {m: sorted(modules[m]) for m in sorted(included)},
            "edges": [list(e) for e in sorted(edges) if e[0] in selected or e[1] in selected],
            "contracts": selected_contracts, "models": relevant_models, "notes": notes,
            "limitations": ["No runtime or call graph evidence", "Model references are textual, not transitive", "Undeclared edges may exist"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", required=True, help="Local private JSON specification")
    parser.add_argument("scopes", nargs="+")
    args = parser.parse_args()
    try:
        with open(args.spec, encoding="utf-8") as stream:
            result = build_slice(json.load(stream), args.scopes)
    except (OSError, ValueError, TypeError) as exc:
        print(f"Invalid input: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))
    return int(any(result[k] for k in ("unresolved_scopes", "ambiguous_scopes", "duplicate_owners", "unknown_dependency_edges")))


if __name__ == "__main__":
    sys.exit(main())
