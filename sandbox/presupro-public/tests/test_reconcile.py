import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from reconcile import reconcile


class ReconcileTests(unittest.TestCase):
    def setUp(self):
        self.spec = {"schema_version": 1, "selected_modules": ["a"],
                     "module_functions": {"a": ["run", "missing"], "b": ["run"]},
                     "edges": [["a", "b"]]}
        self.index = {"schema_version": 1, "files": [
            {"owner": "a", "path": "a.py", "symbols": [{"name": "run"}, {"name": "extra"}]},
            {"owner": "b", "path": "b.py", "symbols": [{"name": "missing"}]},
        ]}
        self.graph = {"observed_edges": [["a", "c"]]}

    def report(self):
        return reconcile(self.spec, self.index, self.graph)

    def test_owner_qualified_match(self):
        self.assertEqual(self.report()["matched_symbols"], [["a", "run"]])
        self.assertEqual(self.report()["missing_declared_symbols"], [["a", "missing"]])

    def test_undeclared(self):
        self.assertEqual(self.report()["undeclared_symbols"], [["a", "extra"]])

    def test_edges(self):
        self.assertEqual(self.report()["observed_only_edges"], [["a", "c"]])
        self.assertEqual(self.report()["declared_only_edges"], [["a", "b"]])

    def test_duplicate(self):
        self.index["files"][0]["symbols"].append({"name": "run"})
        self.assertEqual(self.report()["duplicate_observed_symbols"], [["a", "run"]])

    def test_unmapped(self):
        self.index["files"].append({"owner": None, "path": "unknown.py", "symbols": []})
        self.assertEqual(self.report()["unmapped_files"], ["unknown.py"])

    def test_empty_scope(self):
        self.spec["selected_modules"] = []
        with self.assertRaises(ValueError):
            self.report()

    def test_order_independent(self):
        before = self.report()
        self.index["files"].reverse()
        self.assertEqual(before, self.report())


if __name__ == "__main__":
    unittest.main()
