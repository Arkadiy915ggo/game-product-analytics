"""Check that editor adapters cannot become shared workflow prerequisites."""

import importlib.util
import json
import shutil
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("check_workflow", ROOT / "scripts/check_workflow.py")
WORKFLOW = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(WORKFLOW)


class WorkflowPortabilityTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.vault = self.root / "game-product-analytics"
        shutil.copytree(ROOT / "game-product-analytics", self.vault, ignore=shutil.ignore_patterns(".obsidian", "doc"))
        (self.vault / ".obsidian").mkdir()
        shutil.copy(ROOT / "game-product-analytics/.obsidian/templates.json", self.vault / ".obsidian/templates.json")
        shutil.copytree(ROOT / ".agents", self.root / ".agents")
        shutil.copytree(ROOT / "docs/workflow", self.root / "docs/workflow")
        shutil.copy(ROOT / "AGENTS.md", self.root / "AGENTS.md")

    def test_shared_workflow_without_opencode_files(self):
        self.assertFalse((self.root / "opencode.json").exists())
        self.assertFalse((self.root / ".opencode").exists())
        self.assertEqual(WORKFLOW.check(self.root, self.vault, include_adapters=False), [])
        self.assertEqual(WORKFLOW.check(self.root, self.vault), [])

    def test_broken_optional_adapter_does_not_block_core(self):
        shutil.copytree(ROOT / ".opencode/commands", self.root / ".opencode/commands")
        config = json.loads((ROOT / "opencode.json").read_text())
        config["skills"]["paths"] = []
        (self.root / "opencode.json").write_text(json.dumps(config))
        self.assertEqual(WORKFLOW.check(self.root, self.vault, include_adapters=False), [])
        self.assertTrue(any("does not register canonical skills" in error for error in WORKFLOW.check(self.root, self.vault)))


if __name__ == "__main__":
    unittest.main()
