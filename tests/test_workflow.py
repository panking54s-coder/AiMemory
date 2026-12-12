"""Exercise the installed copy, with no dependency on the source checkout."""

import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import install


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="memory workflow ")
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name).resolve()
        with contextlib.redirect_stdout(io.StringIO()):
            install.install(Path(__file__).resolve().parents[1], root / "home")
        package = root / "home/.agents/skills"
        self.checker = package / "project-memory/scripts/memory_check.py"
        self.writer = package / "handoff/scripts/handoff_write.py"
        self.project = root / "项目 A"
        self.clone = root / "clone"
        self.project.mkdir()
        self.git("init", "-q")
        (self.project / ".gitignore").write_bytes(b".agents/local/\n")
        (self.project / "AGENTS.md").write_bytes(
            b"- Persistence: local+shared\n- Task authority: git\n"
            b"- Task lookup: .agents/tasks/<task-id>.md\n")
        self.git("add", ".gitignore", "AGENTS.md")
        self.commit("Initialize test project")
        self.oid = self.git("rev-parse", "HEAD").strip()
        self.data = {
            "schema": 1, "task": "T-42", "status_ref": "git:.agents/tasks/T-42.md",
            "work": {"kind": "local", "base": self.oid,
                     "required": [{"path": "parser.py", "change": "拒绝空字符串"}]},
            "body": "等待样例。", "checks": [{"outcome": "not_run", "reason": "缺少样例"}],
        }

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.project), *args], encoding="utf-8")

    def commit(self, title):
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                 "-c", "commit.gpgsign=false", "commit", "-qm", title)

    def helper(self, script, *args, data=None, ok=True, root=None):
        work = root or self.project
        result = subprocess.run([sys.executable, "-I", "-B", str(script), "--root", ".", *args],
                                input=json.dumps(data, ensure_ascii=False).encode() if data else b"",
                                cwd=work, capture_output=True)
        self.assertEqual(result.returncode, 0 if ok else 1, result.stderr + result.stdout)
        return result.stdout

    def test_fresh_conversation_resumes_without_a_user_supplied_id(self):
        (self.project / "AGENTS.md").write_bytes(
            b"- Persistence: `local`\n- Task authority: `none`\n"
            b"- Local checkpoints: `on-progress`\n- Writer assignment: project owner\n")
        data = {**self.data, "status_ref": None}
        del data["task"]
        result = json.loads(self.helper(self.writer, "--new", "--set-current", "--auto",
                                        "--expected-rev", "0", data=data))
        self.assertTrue(result["current"])
        self.assertEqual(result["rev"], 1)
        pointer = self.project / ".agents/local/current.json"
        first = pointer.read_bytes()
        current = json.loads(self.helper(self.writer, "--current"))
        self.assertEqual(current["task"], result["task"])
        self.assertEqual(pointer.read_bytes(), first)
        self.helper(self.checker, "--local-task", current["task"])
        data.update(task=current["task"], body="样例已到，下一步验证空输入。")
        update = json.loads(self.helper(self.writer, "--task", current["task"], "--set-current",
                                        "--expected-rev", "1", data=data))
        self.assertEqual(update["rev"], 2)
        self.assertEqual(json.loads(self.helper(self.writer, "--current"))["rev"], 2)
        self.assertIn(data["body"].encode(), (self.project / current["path"]).read_bytes())
        self.git("clone", "-q", "--no-local", ".", str(self.clone))
        self.helper(self.writer, "--current", root=self.clone, ok=False)
        self.assertFalse((self.clone / ".agents/local").exists())

    def test_local_checkpoint_invisible_in_clean_clone(self):
        (self.project / "parser.py").write_bytes(b"assert value\n")
        args = ["--task", "T-42", "--expected-rev", "0"]
        result = self.helper(self.writer, *args, data=self.data)
        self.assertEqual(json.loads(result)["rev"], 1)
        original = self.project / ".agents/local/handoff/T-42.md"
        raw = original.read_bytes()
        self.assertIn("等待样例".encode(), raw)
        self.helper(self.checker, "--local-task", "T-42")
        self.helper(self.writer, *args, data={**self.data, "body": "stale"}, ok=False)
        self.assertEqual(original.read_bytes(), raw)
        self.git("clone", "-q", "--no-local", ".", str(self.clone))
        self.assertFalse((self.clone / "parser.py").exists())
        self.helper(self.checker, "--local-task", "T-42", root=self.clone, ok=False)
        self.assertFalse((self.clone / ".agents/local").exists())

    def test_retrievable_shared_note_preserves_prior_code_commit(self):
        note = self.project / ".agents/tasks/T-42.md"
        note.parent.mkdir(parents=True)
        shared = {**self.data, "rev": 1, "status_ref": "self", "status": "open",
                  "work": {"kind": "commit", "oid": self.oid, "locator": "origin"}}
        body = shared.pop("body")
        note.write_bytes(f"---\n{json.dumps(shared)}\n---\n{body}\n".encode())
        self.git("add", ".agents/tasks/T-42.md")
        self.commit("Add shared record after code commit")
        self.git("clone", "-q", "--no-local", ".", str(self.clone))
        self.helper(self.checker, "--shared-task", "T-42", root=self.clone)
        self.assertEqual(self.git("-C", str(self.clone), "rev-parse", "HEAD^").strip(), self.oid)


if __name__ == "__main__":
    unittest.main()
