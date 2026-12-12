import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECK = ROOT / "skills/project-memory/scripts/memory_check.py"


class MemoryCheckTests(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.root = Path(workspace.name)
        self.rules = self.root / "AGENTS.md"
        self.rules.write_bytes(b"hello")

    def run_check(self, *args, success=True):
        result = subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", str(CHECK),
                                 "--root", str(self.root), *args],
                                capture_output=True, encoding="utf-8")
        out = result.stderr + result.stdout
        self.assertNotIn("Traceback", out)
        self.assertEqual(result.returncode, 0 if success else 1, out)
        return out

    def test_real_utf8_bytes_and_route_boundaries(self):
        self.rules.write_bytes("记忆\r\n".encode())
        module = self.root / "模块 A"
        module.mkdir()
        file = module / "AGENTS.md"
        file.write_bytes(b"x" * (12288 - 8))
        self.assertIn("Codex=12288 B", self.run_check("--route", module.name))
        file.write_bytes(b"x" * (12288 - 7))
        self.assertIn("over 12288", self.run_check("--route", module.name, success=False))
        self.assertIn("Codex=8 B", self.run_check())

    def test_codex_override_and_antigravity_real_double_load(self):
        override = self.root / "AGENTS.override.md"
        override.write_bytes(b" \n")
        self.assertIn("empty", self.run_check(success=False))
        override.write_bytes(b"X")
        (self.root / "GEMINI.md").write_bytes(b"hello")
        self.assertIn("Codex=1 B Antigravity=10 B", self.run_check())

    def test_expansion_repetition_cycle_and_missing(self):
        self.rules.write_bytes(b"@[A](doc.md)@[B](doc.md)")
        doc = self.root / "doc.md"
        self.assertIn("missing file", self.run_check(success=False))
        doc.write_bytes(b"---\nfoo: bar\n---\n123")
        self.assertIn("Antigravity=6 B", self.run_check())
        doc.write_bytes(b"@[back](AGENTS.md)")
        self.assertIn("cyclic", self.run_check(success=False))

    def test_never_walk_private_notes_or_escape_root(self):
        for route in ["../outside", "C:/tmp", r"\\host\file", ".agents/local", "CON.txt"]:
            self.run_check("--route", route, success=False)
        self.rules.write_bytes(b"@[note](.agents/local/handoff/T-42.md)")
        self.assertIn("private paths", self.run_check(success=False))

    def test_repeated_empty_includes_are_bounded(self):
        self.rules.write_bytes(b"@[rules](0.md)")
        for i in range(25):
            (self.root / f"{i}.md").write_bytes(f"@[more]({i+1}.md)".encode() * 2)
        (self.root / "25.md").write_bytes(b"")
        self.assertIn("Antigravity=0 B", self.run_check())

    def test_valid_expansion_can_shrink_large_input(self):
        (self.root / "GEMINI.md").write_bytes(b"@[remove](empty.md)" * 700)
        (self.root / "empty.md").write_bytes(b"")
        self.assertIn("Antigravity=5 B", self.run_check())

    def test_markdown_sample_is_not_a_second_authority(self):
        self.rules.write_bytes(b"- Persistence: `local`\n- Task authority: `none`\n"
                               b"```markdown\n- Task authority: `git`\n```\n")
        self.run_check()
        self.assertIn("conflicts with declared", self.run_check("--shared-task", "T-42", success=False))

    def test_declared_entry_and_root(self):
        self.run_check("--require", "AGENTS.md")
        self.assertIn("missing required", self.run_check("--require", "missing.md", success=False))
        self.rules.unlink()
        self.assertIn("missing root", self.run_check(success=False))

    def test_task_authority_and_lookup(self):
        settings = "- Persistence: local+shared\n- Task authority: issue\n"
        self.rules.write_bytes(settings.encode())
        self.assertIn("missing Task lookup", self.run_check(success=False))
        settings += "- Task lookup: project/orders issue number\n"
        self.rules.write_bytes(settings.encode())
        self.run_check()
        self.rules.write_bytes((settings + "- Task authority: git\n").encode())
        self.assertIn("conflicting", self.run_check(success=False))

    def test_checkpoint_timing_respects_persistence(self):
        for mode, timing, ok in (("local", "on-progress", True),
                                 ("local", "on-request", True),
                                 ("local", "on-guess", False),
                                 ("reply-only", "on-progress", False)):
            with self.subTest(mode=mode, timing=timing):
                self.rules.write_text(f"- Persistence: {mode}\n- Local checkpoints: {timing}\n",
                                      encoding="utf-8")
                self.run_check(success=ok)

    def test_real_template_and_assets_are_distributable(self):
        package = ROOT / "skills/project-memory"
        self.rules.write_bytes((package / "assets/agents-template.md").read_bytes())
        self.run_check()
        import re
        for path in re.findall(r"\]\(([^)]+)\)", (package / "SKILL.md").read_text(encoding="utf-8")):
            self.assertTrue((package / path).is_file(), path)

    def test_scoped_task_checks_do_not_write(self):
        before = list(self.root.rglob("*"))
        for option in ["--local-task", "--shared-task"]:
            self.run_check(option, "T-42", success=False)
        self.assertEqual(before, list(self.root.rglob("*")))


if __name__ == "__main__":
    unittest.main()
