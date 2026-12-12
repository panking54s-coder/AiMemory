"""Exercise the public writer in disposable Git worktrees."""

import concurrent.futures
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


SCRIPT = Path(__file__).resolve().parents[1] / "skills/handoff/scripts/handoff_write.py"
spec = importlib.util.spec_from_file_location("handoff_write", SCRIPT)
writer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(writer)


class HandoffTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="memory test ")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.note = self.root / writer.LOCAL / "T-42.md"
        self.ignore = self.root / ".gitignore"
        self.git("init", "-q", "--object-format=sha1")
        self.ignore.write_text(".agents/local/\n", encoding="utf-8")
        self.data = dict(schema=1, task="T-42", status_ref=None, checks=[], body="等待新样例",
                         work={"kind": "local", "base": None,
                               "required": [{"path": "src/a.py", "change": "修正空输入"}]})

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.root), *args], check=True)

    def cli(self, *args, data=None):
        raw = json.dumps(data or self.data, ensure_ascii=False).encode()
        return subprocess.run([sys.executable, "-B", str(SCRIPT), "--root", str(self.root),
                               "--task", "T-42", *args], input=raw, capture_output=True)

    def save(self, expected=0):
        return writer.run(self.root, "T-42", expected, source=json.dumps(self.data))

    def test_roundtrip_and_read_only_check(self):
        self.assertNotEqual(self.cli("--check").returncode, 0)
        self.assertFalse(self.note.parent.exists())
        result = self.cli("--expected-rev", "0")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["rev"], 1)
        self.assertEqual(writer.read_note(self.note)["body"].strip(), self.data["body"])
        self.data.update(status_ref="issue:42", body="锁文件后来修改了")
        self.assertEqual(self.save(1)["rev"], 2)
        self.note.with_suffix(".tmp").write_bytes(b"interrupted")
        before = {p: p.stat().st_mtime_ns for p in self.note.parent.iterdir()}
        result = self.cli("--check")
        self.assertEqual(json.loads(result.stdout)["rev"], 2)
        self.assertEqual(before, {p: p.stat().st_mtime_ns for p in self.note.parent.iterdir()})

    def test_explicit_reply_only_and_wrong_authority_do_not_write(self):
        rules = self.root / "AGENTS.md"
        rules.write_bytes(b"- Persistence: `reply-only`\n- Task authority: `none`\n")
        with self.assertRaisesRegex(ValueError, "persistence"):
            self.save()
        self.assertFalse(self.note.parent.exists())
        rules.write_bytes(b"- Persistence: `local+shared`\n- Task authority: `draft-pr`\n"
                          b"```markdown\n- Persistence: `reply-only`\n```\n")
        with self.assertRaisesRegex(ValueError, "authority"):
            self.save()
        self.assertFalse(self.note.parent.exists())
        self.data["status_ref"] = "pr:123"
        self.assertEqual(self.save()["rev"], 1)

    def test_single_winner_across_processes(self):
        self.save()
        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            attempts = list(pool.map(lambda n: self.cli("--expected-rev", "1",
                                 data={**self.data, "body": str(n)}), [1, 2]))
        self.assertEqual(sum(p.returncode == 0 for p in attempts), 1)
        self.assertEqual(writer.read_note(self.note)["rev"], 2)
        with self.assertRaisesRegex(ValueError, "conflict"):
            self.save(1)

    def test_failed_replace_preserves_old_record(self):
        self.save()
        before = self.note.read_bytes()
        with mock.patch.object(writer.os, "replace", side_effect=PermissionError("locked")):
            with self.assertRaises(PermissionError):
                self.save(1)
        self.assertEqual(before, self.note.read_bytes())
        self.assertFalse(list(self.note.parent.glob("*.tmp")))
        if os.name == "nt":
            # An existing Windows reader can deny delete sharing on the old file.
            with self.note.open("rb") as reader:
                attempt = self.cli("--expected-rev", "1")
                self.assertNotEqual(attempt.returncode, 0)
                self.assertEqual(before, reader.read())
            self.assertEqual(before, self.note.read_bytes())
            self.assertFalse(list(self.note.parent.glob("*.tmp")))
            self.assertEqual(self.save(1)["rev"], 2)

    def test_corruption_and_duplicate_key_preserve_original(self):
        self.save()
        raw = self.note.read_text(encoding="utf-8")
        for bad in [raw[:25], raw.replace('"rev": 1', '"rev": true'),
                    raw.replace('"base": null', '"base": null, "base": null')]:
            with self.subTest(bad=bad):
                self.note.write_text(bad, encoding="utf-8")
                old = self.note.read_bytes()
                with self.assertRaises(ValueError):
                    self.save(1)
                self.assertEqual(old, self.note.read_bytes())
        with self.assertRaisesRegex(ValueError, "duplicate"):
            writer.parse_json('{"work":{"kind":"none","kind":"local"}}')

    def test_old_yaml_not_overwritten_if_dependency_missing(self):
        self.note.parent.mkdir(parents=True)
        self.note.write_bytes(b"---\nschema: 1\ntask: T-42\nrev: 1\nstatus_ref: null\n"
                              b"checks: []\nwork:\n  kind: none\n---\nPrevious\n")
        old = self.note.read_bytes()
        with mock.patch.dict(sys.modules, {"yaml": None}):
            with self.assertRaisesRegex(ValueError, "PyYAML"):
                self.save(1)
        self.assertEqual(old, self.note.read_bytes())
        if importlib.util.find_spec("yaml"):
            self.assertEqual(self.save(1)["rev"], 2)

    def test_ignored_untracked_only(self):
        for rule in ("", "*.tmp\n", ".agents/local/handoff/*\n!.agents/local/handoff/T-42.md\n"):
            with self.subTest(rule=rule):
                self.ignore.write_text(rule, encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "ignore"):
                    self.save()
                self.assertFalse(self.note.exists())
        self.ignore.write_text(".agents/local/\n", encoding="utf-8")
        self.save()
        self.git("add", "-f", self.note.relative_to(self.root).as_posix())
        with self.assertRaisesRegex(ValueError, "tracked"):
            self.save(1)

    def test_repository_guard_and_null_base(self):
        for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_LITERAL_PATHSPECS"):
            with self.subTest(key=key), mock.patch.object(writer.os, "environ", {key: "other"}):
                with self.assertRaisesRegex(ValueError, "overrides"):
                    self.save()
        nested = self.root / "nested"
        nested.mkdir()
        with self.assertRaisesRegex(ValueError, "root"):
            writer.run(nested, "T-42")
        bare = self.root / "bare.git"
        self.git("init", "-q", "--bare", str(bare))
        with self.assertRaisesRegex(ValueError, "root"):
            writer.run(bare, "T-42")
        self.git("-c", "user.name=Tester", "-c", "user.email=test@example.org",
                 "-c", "commit.gpgsign=false", "-c", "core.hooksPath=disabled",
                 "commit", "-qm", "test", "--allow-empty")
        with self.assertRaisesRegex(ValueError, "null base"):
            self.save()
        self.data["work"]["base"] = writer.git(self.root, "rev-parse", "HEAD").decode().strip()
        self.assertEqual(self.save()["rev"], 1)

    def test_locators(self):
        for locator in ("https://example.org/a/b", "ssh://git@example.org/a/b", "origin",
                        "git@example.org:a/b.git"):
            writer.check_locator(locator)
        for locator in ("https://token@host/a", "https://host/a#token", "token@host:a/b.git",
                        "https://example.org/repo?token=s", "file:///tmp/repo"):
            with self.subTest(locator=locator), self.assertRaises(ValueError):
                writer.check_locator(locator)

    def test_shared_requires_tracked_authority_and_cannot_write(self):
        shared = self.root / writer.SHARED / self.note.name
        shared.parent.mkdir(parents=True)
        data = {**self.data, "status_ref": "self", "status": "open", "rev": 1}
        body = data.pop("body")
        shared.write_text(f"---\n{json.dumps(data)}\n---\n{body}\n", encoding="utf-8")
        self.assertNotEqual(self.cli("--check", "--shared").returncode, 0)
        self.git("add", shared.relative_to(self.root).as_posix())
        checked = self.cli("--check", "--shared")
        self.assertEqual(checked.returncode, 0, checked.stderr)
        old = shared.read_bytes()
        self.assertNotEqual(self.cli("--shared", "--expected-rev", "1").returncode, 0)
        self.assertEqual(old, shared.read_bytes())

    def test_id_and_case_collisions(self):
        for task in ("con", "NUL", "LpT4", "COM9", "../bad", "T.2", "x" * 65):
            with self.subTest(task=task), self.assertRaisesRegex(ValueError, "task ID"):
                writer.run(self.root, task)
        self.save()
        with self.assertRaisesRegex(ValueError, "case collision"):
            writer.run(self.root, "t-42", 0, source=json.dumps({**self.data, "task": "t-42"}))

    def test_schema_and_path_guards(self):
        commit = {"kind": "commit", "oid": "1" * 40, "locator": "https://example.org/repo.git"}
        checks = [dict(outcome="passed", command="ignored command", cwd=".", subject="unknown"),
                  dict(outcome="failed", procedure="GUI", scope="parser", subject="commit:" + "1"*40),
                  dict(outcome="no_entry", reason="checked CI and README")]
        valid = {**self.data, "work": commit, "checks": checks}
        writer.validate(valid, "T-42", self.root, 40)
        for delta in ({"schema": True}, {"status": "open"}, {"rev": 1}, {"status_ref": "self"},
                      {"work": {"kind": "none", "base": None}}, {"work": {"kind": "local"}},
                      {"work": {**commit, "oid": "123"}}, {"work": {**commit, "locator": "https://u:p@host"}},
                      {"checks": [{**checks[0], "cwd": "../elsewhere"}]},
                      {"checks": [{**checks[1], "subject": "HEAD"}]},
                      {"checks": [{**checks[2], "command": "test"}]}):
            with self.subTest(delta=delta), self.assertRaises(ValueError):
                writer.validate({**valid, **delta}, "T-42", self.root, 40)
        for path in ("../etc", "C:/foo", "C:foo", "//host/foo", "/etc", "a/CON.txt", "a\\..\\b"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                writer.safe_path(self.root, path)

    def test_linked_storage_rejected(self):
        other = self.root / "other"
        other.mkdir()
        link = self.root / ".agents"
        if os.name == "nt":
            shell = shutil.which("pwsh") or "powershell"
            subprocess.run([shell, "-NoProfile", "-NonInteractive", "-Command",
                            "New-Item -ItemType Junction -Path .agents -Target (Resolve-Path ./other).Path | Out-Null"],
                           cwd=self.root, check=True)
        else:
            link.symlink_to(other, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "link or junction"):
            self.save()
        self.assertFalse(list(other.iterdir()))


if __name__ == "__main__":
    unittest.main()
