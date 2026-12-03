import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from build_index import build
from check_architecture import check, validate_manifest

class ArchitectureTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.source = Path(self.temp.name)
        self.manifest = json.loads((ROOT / "architecture/architecture.json").read_text())

    def write(self, name, content):
        path = self.source / "presupro_public" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def test_manifest(self):
        self.assertEqual(validate_manifest(self.manifest), [])

    def test_allowed_and_deterministic(self):
        self.write("models.py", "class Estimate: pass\n")
        self.write("calculation.py", "from .models import Estimate\ndef calculate(x: Estimate) -> int: return 1\n")
        self.assertEqual(check(self.source, self.manifest), [])
        self.assertEqual(build(self.source, self.manifest), build(self.source, self.manifest))

    def test_forbidden_edge(self):
        self.write("calculation.py", "from .draft_repository import save\n")
        self.write("draft_repository.py", "def save(): pass\n")
        self.assertTrue(any("Forbidden dependency" in e for e in check(self.source, self.manifest)))

    def test_unknown_module(self):
        self.write("unknown.py", "pass\n")
        self.assertTrue(check(self.source, self.manifest))

    def test_external(self):
        self.write("models.py", "import unapproved_package\n")
        self.assertTrue(any("Unapproved external" in e for e in check(self.source, self.manifest)))

    def test_dynamic(self):
        self.write("models.py", "__import__('unknown')\n")
        self.assertTrue(any("Unresolved review" in e for e in check(self.source, self.manifest)))

    def test_cycle(self):
        self.write("models.py", "from .calculation import calculate\n")
        self.write("calculation.py", "from .models import Estimate\n")
        self.assertTrue(any("Cycle in observed" in e for e in check(self.source, self.manifest)))

    def test_missing_internal_target(self):
        self.write("calculation.py", "from .models import Estimate\n")
        self.assertTrue(any("missing internal import target" in e for e in check(self.source, self.manifest)))

    def test_duplicate_module_name(self):
        self.write("models.py", "pass\n")
        self.write("models/__init__.py", "pass\n")
        with self.assertRaisesRegex(ValueError, "Duplicate Python module"):
            build(self.source, self.manifest)

    def test_empty(self):
        with self.assertRaises(ValueError):
            build(self.source, self.manifest)

if __name__ == "__main__":
    unittest.main()
