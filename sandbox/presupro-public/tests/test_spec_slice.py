import copy
import unittest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from spec_slice import build_slice


class SliceTests(unittest.TestCase):
    def setUp(self):
        self.spec = {"module_functions": {"a": ["compute"], "b": ["Value"], "c": ["other"]},
                     "contracts": {"compute": "compute() -> Value", "other": "other()"},
                     "models": {"Value": {"amount": "int"}}, "notes": ["compute: use Value", "other: unrelated"],
                     "imports": {"module_internal": {"a": {"b": ["Value"]}}}}

    def test_scope_and_neighbor(self):
        result = build_slice(self.spec, ["compute"])
        self.assertEqual(result["selected_modules"], ["a"])
        self.assertEqual(result["neighbor_modules"], ["b"])
        self.assertEqual(list(result["contracts"]), ["compute"])
        self.assertEqual(list(result["models"]), ["Value"])
        self.assertEqual(result["notes"], ["compute: use Value"])

    def test_unknown(self):
        self.assertEqual(build_slice(self.spec, ["absent"])["unresolved_scopes"], ["absent"])

    def test_duplicate(self):
        self.spec["module_functions"]["c"].append("compute")
        self.assertEqual(build_slice(self.spec, ["compute"])["ambiguous_scopes"], {"compute": ["a", "c"]})

    def test_deterministic_and_read_only(self):
        before = copy.deepcopy(self.spec)
        self.assertEqual(build_slice(self.spec, ["a", "b"]), build_slice(self.spec, ["b", "a"]))
        self.assertEqual(self.spec, before)

    def test_unknown_dependency(self):
        self.spec["imports"]["module_internal"]["a"]["missing"] = []
        self.assertEqual(build_slice(self.spec, ["a"])["unknown_dependency_edges"], [["a", "missing"]])

    def test_reverse_neighbor(self):
        self.assertEqual(build_slice(self.spec, ["b"])["neighbor_modules"], ["a"])

    def test_invalid_shape(self):
        self.spec["module_functions"]["a"] = "compute"
        with self.assertRaises(ValueError):
            build_slice(self.spec, ["a"])


if __name__ == "__main__":
    unittest.main()
