"""Read-only Python discovery over a local private checkout.

Reports contain private evidence. Redirect stdout only to private storage.
No product imports, source writes, or Factory execution.
"""
import argparse
import ast
import json
from pathlib import Path
import sys
import tokenize
from build_index import Inventory, module_name
from spec_slice import build_slice
from reconcile import reconcile


def discover(source, spec):
    source = Path(source).resolve(strict=True)
    paths = spec["module_paths"]
    if set(paths) != set(spec["module_functions"]):
        raise ValueError("Module path and ownership keys differ")
    owners = {}
    for owner, raw in paths.items():
        path = Path(raw)
        if path.is_absolute() or ".." in path.parts:
            raise ValueError("Unsafe module path")
        if path.suffix != ".py":
            path = Path(str(path) + ".py")
        key = path.as_posix()
        if key in owners:
            raise ValueError("Duplicate module path")
        owners[key] = owner
    files, missing, js = [], [], []
    actual = {}
    for path in sorted(source.rglob("*")):
        if path.is_symlink():
            raise ValueError("Symlink in source tree")
        if not path.is_file():
            continue
        rel = path.relative_to(source)
        if path.suffix == ".js":
            js.append(rel.as_posix())
        if path.suffix != ".py":
            continue
        name = module_name(rel)
        if name in actual:
            raise ValueError("Duplicate Python module name")
        actual[name] = owners.get(rel.as_posix())
        with tokenize.open(path) as stream:
            tree = ast.parse(stream.read(), filename=rel.as_posix())
        visitor = Inventory(name, path.name == "__init__.py")
        visitor.visit(tree)
        for node in tree.body:
            targets = node.targets if isinstance(node, ast.Assign) else [node.target] if isinstance(node, ast.AnnAssign) else []
            for target in targets:
                if isinstance(target, ast.Name) and target.id.isupper():
                    visitor.symbols.append({"name": target.id, "kind": "constant", "line": node.lineno})
        files.append({"path": rel.as_posix(), "module": name, "owner": actual[name],
                      "symbols": visitor.symbols, "imports": visitor.imports, "review": visitor.review})
    if not files:
        raise ValueError("Empty Python inventory")
    missing = sorted(set(owners) - {f["path"] for f in files})
    edges, unresolved = set(), []
    for file in files:
        for imp in file["imports"]:
            target = imp["target"]
            candidate = target + "." + imp["member"] if imp.get("member") else target
            dest = actual.get(candidate) or actual.get(target)
            if dest and file["owner"] and dest != file["owner"]:
                edges.add((file["owner"], dest))
            elif candidate not in actual and target not in actual:
                unresolved.append({"path": file["path"], "target": target, "reason": "external or unresolved import"})
    index = {"schema_version": 1, "files": files}
    graph = {"observed_edges": [list(e) for e in sorted(edges)], "unresolved": unresolved}
    sliced = build_slice(spec, sorted(paths))
    report = reconcile(sliced, index, graph)
    return {"schema_version": 1, "private_output": True, "advisory_only": True,
            "missing_module_paths": missing, "python_file_count": len(files),
            "javascript_files_pending": js, "index": index, "graph": graph,
            "reconciliation": report, "inventory_complete": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--spec", required=True, type=Path)
    args = parser.parse_args()
    try:
        result = discover(args.source, json.loads(args.spec.read_text(encoding="utf-8")))
    except (OSError, ValueError, KeyError, TypeError, SyntaxError) as exc:
        print(f"Discovery failed: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
