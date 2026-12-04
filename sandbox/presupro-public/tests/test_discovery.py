import tempfile
import unittest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from discovery import discover


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "a.py").write_text("from b import Value\nLIMIT = 2\ndef run():\n    return Value()\n")
        (self.root / "b.py").write_text("class Value: pass\n")
        (self.root / "ui.js").write_text("function preview() {}")
        self.spec = {"module_paths": {"alpha": "a", "beta": "b"},
                     "module_functions": {"alpha": ["run", "LIMIT"], "beta": ["Value"]},
                     "imports": {"module_internal": {"alpha": {"beta": ["Value"]}}}}

    def test_end_to_end(self):
        result = discover(self.root, self.spec)
        self.assertEqual(result["python_file_count"], 2)
        self.assertEqual(result["javascript_files_pending"], ["ui.js"])
        self.assertEqual(result["reconciliation"]["missing_declared_symbols"], [])
        self.assertEqual(result["graph"]["observed_edges"], [["alpha", "beta"]])
        self.assertFalse(result["inventory_complete"])

    def test_missing_path(self):
        (self.root / "b.py").unlink()
        self.assertEqual(discover(self.root, self.spec)["missing_module_paths"], ["b.py"])

    def test_unmapped_file(self):
        (self.root / "extra.py").write_text("def helper(): pass")
        self.assertEqual(discover(self.root, self.spec)["reconciliation"]["unmapped_files"], ["extra.py"])

    def test_unsafe_path(self):
        self.spec["module_paths"]["alpha"] = "../a"
        with self.assertRaises(ValueError):
            discover(self.root, self.spec)

    def test_duplicate_path(self):
        self.spec["module_paths"]["beta"] = "a.py"
        with self.assertRaises(ValueError):
            discover(self.root, self.spec)

    def test_deterministic(self):
        self.assertEqual(discover(self.root, self.spec), discover(self.root, self.spec))


if __name__ == "__main__":
    unittest.main()
