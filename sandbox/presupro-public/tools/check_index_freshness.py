"""Compare existing generated artifacts against a fresh deterministic AST build."""
import argparse
import json
from pathlib import Path
from build_index import ROOT, build, mermaid

def check(source, manifest, output):
    index, graph = build(source, manifest)
    def serialize(value):
        return json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    expected = {"code_index.json": serialize(index), "dependency_graph.json": serialize(graph), "architecture.mmd": mermaid(graph)}
    return [f"Missing or stale index artifact: {name}" for name, value in expected.items()
            if not (output / name).is_file() or (output / name).read_bytes() != value.encode("utf-8")]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "generated")
    args = parser.parse_args()
    manifest = json.loads((ROOT / "architecture/architecture.json").read_text())
    errors = check(ROOT / manifest["source_root"], manifest, args.output)
    for error in errors:
        print(error)
    return int(bool(errors))

if __name__ == "__main__":
    raise SystemExit(main())
