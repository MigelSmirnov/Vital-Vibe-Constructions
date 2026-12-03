"""Static inventory only; never imports or executes application code."""
import argparse
import ast
import json
from pathlib import Path
import tokenize

ROOT = Path(__file__).resolve().parents[1]

def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")

def module_name(path):
    parts = list(path.with_suffix("").parts)
    if parts[-1] == "__init__":
        parts.pop()
    return ".".join(parts)

def owner(name, scopes):
    matches = [key for key, prefix in scopes.items() if name == prefix or name.startswith(prefix + ".")]
    return matches[0] if len(matches) == 1 else None

class Inventory(ast.NodeVisitor):
    def __init__(self, module, is_package):
        self.module = module
        self.package = module if is_package else module.rpartition(".")[0]
        self.stack = []
        self.symbols = []
        self.imports = []
        self.review = []

    def visit_ClassDef(self, node):
        self.symbols.append({"name": ".".join(self.stack + [node.name]), "kind": "class", "line": node.lineno})
        self.stack.append(node.name)
        self.generic_visit(node)
        self.stack.pop()

    def visit_FunctionDef(self, node):
        self.symbols.append({"name": ".".join(self.stack + [node.name]), "kind": "async_function" if isinstance(node, ast.AsyncFunctionDef) else "function", "line": node.lineno, "signature": ast.unparse(node.args), "returns": ast.unparse(node.returns) if node.returns else None, "decorators": [ast.unparse(d) for d in node.decorator_list]})
        self.stack.append(node.name)
        self.generic_visit(node)
        self.stack.pop()

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_Import(self, node):
        for alias in node.names:
            self.imports.append({"target": alias.name, "line": node.lineno, "kind": "import"})

    def visit_ImportFrom(self, node):
        base = node.module or ""
        if node.level:
            parts = self.package.split(".") if self.package else []
            if node.level > len(parts):
                self.review.append({"line": node.lineno, "reason": "unresolved relative import"})
                return
            base = ".".join(parts[:len(parts)-node.level+1] + ([base] if base else []))
        for alias in node.names:
            self.imports.append({"target": base, "member": alias.name, "line": node.lineno, "kind": "from"})
            if alias.name == "*":
                self.review.append({"line": node.lineno, "reason": "star import"})

    def visit_Call(self, node):
        name = ast.unparse(node.func)
        if name.split(".")[-1] in {"__import__", "import_module", "exec", "eval", "add_api_route", "add_tool", "include_router"}:
            self.review.append({"line": node.lineno, "reason": "dynamic or registration call", "expression": name})
        self.generic_visit(node)

def build(source, manifest):
    if not source.is_dir():
        raise ValueError("Source directory does not exist: " + str(source))
    scopes = {k: v["path"].replace("/", ".") for k, v in manifest["modules"].items()}
    files = []
    paths = sorted(source.rglob("*.py"))
    known_modules = {module_name(p.relative_to(source)) for p in paths}
    if len(known_modules) != len(paths):
        raise ValueError("Duplicate Python module names")
    edges = set()
    external = set()
    unresolved = []
    for path in paths:
        if path.is_symlink() or any(p.is_symlink() for p in path.parents if p != source and source in p.parents):
            raise ValueError("Symlink in source tree: " + str(path))
        rel = path.relative_to(source)
        name = module_name(rel)
        with tokenize.open(path) as stream:
            tree = ast.parse(stream.read(), filename=rel.as_posix())
        visitor = Inventory(name, path.name == "__init__.py")
        visitor.visit(tree)
        origin = owner(name, scopes)
        if origin is None:
            unresolved.append({"file": rel.as_posix(), "reason": "unmapped source module"})
        for imp in visitor.imports:
            target = imp["target"]
            candidate = target + "." + imp["member"] if imp.get("member") else target
            dest = owner(candidate, scopes) or owner(target, scopes)
            internal = target == manifest["package"] or target.startswith(manifest["package"] + ".")
            if internal and target not in known_modules and candidate not in known_modules:
                unresolved.append({"file": rel.as_posix(), "line": imp["line"], "reason": "missing internal import target", "target": target})
            if dest and origin and dest != origin:
                edges.add((origin, dest))
            elif not dest:
                if target == manifest["package"] or target.startswith(manifest["package"] + "."):
                    unresolved.append({"file": rel.as_posix(), "line": imp["line"], "reason": "unmapped internal import", "target": target})
                else:
                    external.add(target)
        files.append({"path": rel.as_posix(), "module": name, "owner": origin, "symbols": visitor.symbols, "imports": visitor.imports, "review": visitor.review})
    if not files:
        raise ValueError("No Python files found; refusing empty inventory")
    allowed = {(k, dep) for k, v in manifest["modules"].items() for dep in v["allowed_dependencies"]}
    graph = {"nodes": sorted(scopes), "allowed_edges": [list(e) for e in sorted(allowed)], "observed_edges": [list(e) for e in sorted(edges)], "unexpected_edges": [list(e) for e in sorted(edges-allowed)], "transport_edges": manifest.get("transport_edges", []), "external_imports": sorted(external), "unresolved": unresolved}
    return {"schema_version": 1, "files": files}, graph

def mermaid(graph):
    lines = ["flowchart TD"]
    for node in graph["nodes"]:
        lines.append('  ' + node + '["' + node + '"]')
    observed = {tuple(e) for e in graph["observed_edges"]}
    for a, b in graph["allowed_edges"]:
        lines.append(f"  {a} {'-->' if (a,b) in observed else '-.->'} {b}")
    for a, b in graph["unexpected_edges"]:
        lines.append(f"  {a} -->|unexpected| {b}")
    for edge in graph["transport_edges"]:
        lines.append(f"  {edge['from']} ==>|{edge['protocol']}| {edge['to']}")
    return "\n".join(lines) + "\n"

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=ROOT / "architecture/architecture.json")
    parser.add_argument("--source", type=Path)
    parser.add_argument("--output", type=Path, default=ROOT / "generated")
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    source = args.source or ROOT / manifest["source_root"]
    index, graph = build(source, manifest)
    args.output.mkdir(parents=True, exist_ok=True)
    write_json(args.output / "code_index.json", index)
    write_json(args.output / "dependency_graph.json", graph)
    (args.output / "architecture.mmd").write_text(mermaid(graph), encoding="utf-8")

if __name__ == "__main__":
    main()
