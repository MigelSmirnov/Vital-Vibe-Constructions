"""Structural pilot checks; not a migration or runtime security gate."""
import argparse
import json
from pathlib import Path
import re
import sys
from build_index import ROOT, build

def cycles(edges):
    graph = {}
    for a, b in edges:
        graph.setdefault(a, set()).add(b)
    active, done = set(), set()
    def visit(node):
        if node in active:
            return True
        if node in done:
            return False
        active.add(node)
        found = any(visit(child) for child in sorted(graph.get(node, ())))
        active.remove(node)
        done.add(node)
        return found
    return any(visit(node) for node in sorted(graph))

def validate_manifest(manifest):
    errors = []
    modules = manifest["modules"]
    if manifest["schema_version"] != 1 or not modules:
        errors.append("Invalid manifest version or empty modules")
    scopes, rules, edges = {}, {}, []
    for key, entry in modules.items():
        path = entry["path"]
        if not re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*(/[A-Za-z_][A-Za-z_0-9]*)*", path) or not path.startswith(manifest["package"] + "/"):
            errors.append(f"Invalid scope: {key}: {path}")
        for other, scope in scopes.items():
            if path == scope or path.startswith(scope + "/") or scope.startswith(path + "/"):
                errors.append(f"Overlapping scopes: {key}, {other}")
        scopes[key] = path
        for dep in entry["allowed_dependencies"]:
            if dep not in modules or dep == key:
                errors.append(f"Invalid dependency: {key} -> {dep}")
            edges.append((key, dep))
        for rule in entry["owns_rules"]:
            if rule in rules:
                errors.append(f"Duplicate rule owner: {rule}")
            rules[rule] = key
    if cycles(edges):
        errors.append("Cycle in allowed dependencies")
    if set(rules) != {f"R{i:02}" for i in range(1, 19)}:
        errors.append("Rule ownership must cover R01-R18")
    tools = manifest["public_mcp_tools"]
    if len(tools) != len(set(tools)):
        errors.append("Duplicate public MCP operation")
    return errors

def check(source, manifest):
    errors = validate_manifest(manifest)
    if errors:
        return errors
    index, graph = build(source, manifest)
    for item in graph["unresolved"]:
        errors.append(f"Unresolved: {item}")
    for a, b in graph["unexpected_edges"]:
        errors.append(f"Forbidden dependency: {a} -> {b}")
    if cycles(graph["observed_edges"]):
        errors.append("Cycle in observed dependencies")
    allowed = set(manifest.get("external_dependencies", []))
    forbidden = set(manifest.get("forbidden_internal_integrations", []))
    for target in graph["external_imports"]:
        root = target.split(".")[0]
        if root in forbidden:
            errors.append(f"Forbidden integration: {target}")
        elif root not in sys.stdlib_module_names and root not in allowed:
            errors.append(f"Unapproved external dependency: {target}")
    for file in index["files"]:
        for item in file["review"]:
            errors.append(f"Unresolved review: {file['path']}: {item}")
    return errors

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=ROOT / "architecture/architecture.json")
    parser.add_argument("--source", type=Path)
    args = parser.parse_args()
    try:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        errors = check(args.source or ROOT / manifest["source_root"], manifest)
    except (OSError, ValueError, KeyError, TypeError, SyntaxError) as exc:
        errors = [str(exc)]
    for error in errors:
        print(error, file=sys.stderr)
    return 1 if errors else 0

if __name__ == "__main__":
    sys.exit(main())
