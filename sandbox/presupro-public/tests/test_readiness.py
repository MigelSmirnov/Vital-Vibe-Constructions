import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from check_readiness import check_coverage
from check_public_surface import compare
from check_index_freshness import check
from build_index import build, mermaid, write_json

def load(name):
    return json.loads((ROOT / "architecture" / name).read_text())

class ReadinessTests(unittest.TestCase):
    def test_pending_blocks(self):
        errors = check_coverage(load("architecture.json"), load("migration_map.json"), load("rule_tests.json"), set())
        self.assertTrue(any("Private callable inventory incomplete" in e for e in errors))
        self.assertTrue(any("R01" in e for e in errors))

    def test_complete_fixture_and_missing_disposition(self):
        manifest = load("architecture.json")
        migration = load("migration_map.json")
        mapping = load("rule_tests.json")
        migration["callable_inventory_complete"] = True
        for group in migration["groups"]:
            group.update(verified=True, approved_disposition="ADAPT", target_modules=["models"], tests=["fixture"])
        for rule in mapping["rules"]:
            mapping["rules"][rule] = ["fixture"]
        self.assertEqual(check_coverage(manifest, migration, mapping, {"fixture"}), [])
        migration["groups"].pop()
        self.assertTrue(check_coverage(manifest, migration, mapping, {"fixture"}))

    def test_public_surface(self):
        expected = load("architecture.json")["public_mcp_tools"]
        self.assertEqual(compare(expected, list(reversed(expected))), [])
        self.assertTrue(compare(expected, expected + ["admin"]))
        self.assertTrue(compare(expected, expected[1:]))
        self.assertTrue(compare(expected, expected + expected[:1]))

    def test_freshness(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source, output = root / "src", root / "generated"
            package = source / "presupro_public"
            package.mkdir(parents=True)
            output.mkdir()
            file = package / "models.py"
            file.write_text("class Estimate: pass\n")
            manifest = load("architecture.json")
            self.assertTrue(check(source, manifest, output))
            index, graph = build(source, manifest)
            write_json(output / "code_index.json", index)
            write_json(output / "dependency_graph.json", graph)
            (output / "architecture.mmd").write_text(mermaid(graph))
            self.assertEqual(check(source, manifest, output), [])
            file.write_text("class Changed: pass\n")
            self.assertTrue(check(source, manifest, output))
