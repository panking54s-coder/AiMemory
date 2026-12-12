"""No-ID local saves and resume, in disposable Git worktrees."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

if __package__:
    from .test_handoff import SCRIPT, writer
else:
    from test_handoff import SCRIPT, writer


class CurrentTaskTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix="memory active ")
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        self.pointer = self.root / writer.CURRENT
        self.note = self.root / writer.LOCAL / "T-1.md"
        self.data = {"schema": 1, "status_ref": None, "work": {"kind": "none"},
                     "checks": [], "body": "明天继续。"}
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        (self.root / ".gitignore").write_bytes(b".agents/local/\n")

    def cli(self, *args, data=None):
        return subprocess.run([sys.executable, "-B", str(SCRIPT), "--root", str(self.root), *args],
                              input=json.dumps(data).encode(), capture_output=True)

    def save(self, task="T-1", rev=0, activate=True):
        return writer.run(self.root, task, rev, set_current=activate,
                          source=json.dumps({**self.data, "task": task}))

    def test_new_then_resume_without_id_and_without_writing(self):
        self.assertNotEqual(self.cli("--current").returncode, 0)
        self.assertFalse(self.pointer.parent.exists())
        result = self.cli("--new", "--expected-rev", "0", "--set-current", data=self.data)
        self.assertEqual(result.returncode, 0, result.stderr)
        saved = json.loads(result.stdout)
        self.assertTrue(saved.pop("current"))
        self.assertRegex(saved["task"], r"^T-[a-f0-9]+$")
        self.assertEqual(json.loads(self.pointer.read_bytes()), {"active_task": saved["task"], "rev": 1})
        self.note.write_bytes(b"unrelated malformed file")
        before = {p: p.stat().st_mtime_ns for p in self.pointer.parent.rglob("*")}
        self.assertEqual(json.loads(self.cli("--current").stdout), saved)
        self.assertEqual(before, {p: p.stat().st_mtime_ns for p in self.pointer.parent.rglob("*")})
        with mock.patch.object(Path, "iterdir", side_effect=AssertionError("no discovery scan")):
            self.assertEqual(writer.run(self.root, current=True), saved)

    def test_reject_incompatible_arguments_and_external_references(self):
        for args in [("--current", "--check"), ("--current", "--expected-rev", "0"),
                     ("--current", "--shared"), ("--current", "--task", "T-1"),
                     ("--set-current", "--task", "T-1", "--check"), ("--new", "--expected-rev", "1")]:
            with self.subTest(args=args):
                self.assertNotEqual(self.cli(*args).returncode, 0)
        for delta in [{"task": "T-1"}, {"status_ref": "issue:23"}]:
            result = self.cli("--new", "--expected-rev", "0", data={**self.data, **delta})
            self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.pointer.parent.exists())

    def test_explicit_switch_and_stale_pointer(self):
        self.save()
        self.save("T-2", activate=False)
        self.assertEqual(writer.run(self.root, current=True)["task"], "T-1")
        self.save("T-2", 1)
        self.assertEqual(writer.run(self.root, current=True)["task"], "T-2")
        self.save("T-2", 2, activate=False)
        with self.assertRaisesRegex(ValueError, "stale"):
            writer.run(self.root, current=True)
        self.assertEqual(writer.run(self.root, "T-2")["rev"], 3)
        self.save("T-2", 3)
        (self.note.parent / "T-2.md").unlink()
        with self.assertRaisesRegex(ValueError, "missing"):
            writer.run(self.root, current=True)

    def test_automatic_save_requires_unambiguous_local_opt_in(self):
        rules = self.root / "AGENTS.md"
        flag = "- Local checkpoints: `on-progress`\n"
        local = "- Persistence: `local`\n"
        args = ("--new", "--expected-rev", "0", "--set-current", "--auto")
        for case in (None, flag, local, local + "<!--\n" + flag + "-->\n",
                     local + flag + "- Local checkpoints: on-request\n",
                     "- Persistence: reply-only\n" + flag,
                     local + "- Local checkpoints: on-request\n"):
            if case is not None:
                rules.write_bytes(case.encode())
            self.assertNotEqual(self.cli(*args, data=self.data).returncode, 0, case)
            self.assertFalse(self.pointer.parent.exists())
        self.save()  # on-request permits explicit saves.
        rules.write_bytes((local + flag).encode())
        result = self.cli(*args, data=self.data)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(writer.run(self.root, current=True)["task"], json.loads(result.stdout)["task"])

    def test_invalid_pointer_never_triggers_fallback_or_overwrite(self):
        self.save()
        old = self.note.read_bytes()
        for invalid in [b"{", b'{"active_task":"../outside","rev":1}',
                        b'{"active_task":"T-1","rev":true}',
                        b'{"active_task":"T-1","rev":1,"rev":1}',
                        b'{"active_task":"T-1","rev":1,"status":"closed"}']:
            self.pointer.write_bytes(invalid)
            with self.assertRaises(ValueError):
                writer.run(self.root, current=True)
            with self.assertRaises(ValueError):
                self.save(rev=1)
            self.assertEqual(self.pointer.read_bytes(), invalid)
            self.assertEqual(self.note.read_bytes(), old)

    def test_unignored_tracked_and_unsafe_pointer(self):
        (self.root / ".gitignore").write_bytes(b".agents/local/handoff/\n")
        with self.assertRaisesRegex(ValueError, "ignore"):
            self.save()
        self.assertFalse(self.note.exists())
        (self.root / ".gitignore").write_bytes(b".agents/local/\n")
        self.save()
        os.link(self.pointer, self.root / "extra-link")
        with self.assertRaisesRegex(ValueError, "unsafe"):
            writer.run(self.root, current=True)
        (self.root / "extra-link").unlink()
        subprocess.run(["git", "-C", str(self.root), "add", "-f", writer.CURRENT.as_posix()], check=True)
        with self.assertRaisesRegex(ValueError, "tracked"):
            self.save(rev=1)
        self.assertEqual(writer.run(self.root, "T-1")["rev"], 1)

    def test_conflict_and_cross_task_lock_do_not_move_pointer(self):
        self.save()
        old = self.pointer.read_bytes()
        with self.assertRaisesRegex(ValueError, "conflict"):
            self.save()
        with writer.locked(self.pointer.parent / ".current.lock"):
            failed = self.cli("--new", "--expected-rev", "0", "--set-current", data=self.data)
            self.assertNotEqual(failed.returncode, 0)
        self.assertEqual(self.pointer.read_bytes(), old)
        self.assertEqual(list(self.note.parent.glob("*.md")), [self.note])

    def test_failed_pointer_publication_reports_saved_note_and_preserves_old_pointer(self):
        self.save()
        previous = self.pointer.read_bytes()
        replace = os.replace

        def deny_pointer(src, dst):
            if dst == self.pointer:
                raise PermissionError("pointer locked")
            replace(src, dst)

        with mock.patch.object(writer.os, "replace", side_effect=deny_pointer):
            result = self.save(rev=1)
        self.assertEqual((result["rev"], result["current"]), (2, False))
        self.assertEqual(writer.run(self.root, "T-1")["rev"], 2)
        self.assertEqual(self.pointer.read_bytes(), previous)
        self.assertFalse(list(self.pointer.parent.rglob("*.tmp")))
        if os.name == "nt":
            with self.pointer.open("rb"):
                reply = self.cli("--new", "--expected-rev", "0", "--set-current", data=self.data)
            self.assertEqual(reply.returncode, 2, reply.stderr)
            self.assertFalse(json.loads(reply.stdout)["current"])
            self.assertIn(b"Note saved", reply.stderr)


if __name__ == "__main__":
    unittest.main()
