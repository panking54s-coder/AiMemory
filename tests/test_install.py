"""All installation tests use an isolated, synthetic home directory."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import install


class InstallTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name).resolve()
        self.repo = root / "source repo"
        self.home = root / "test home"
        self.dest = self.home / ".agents" / "skills"
        self.config = self.home / ".gemini" / "config" / "skills.json"
        for name, files in install.REQUIRED.items():
            for rel in files:
                path = self.repo / "skills" / name / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("v1", encoding="utf-8")

    def run_install(self, **options):
        with contextlib.redirect_stdout(io.StringIO()):
            install.install(self.repo, self.home, **options)

    def set_config(self, data):
        self.config.parent.mkdir(parents=True, exist_ok=True)
        self.config.write_text(json.dumps(data), encoding="utf-8")

    def test_preview_and_copy(self):
        self.run_install(dry_run=True)
        self.assertFalse(self.home.exists())
        self.run_install()
        data = json.loads(self.config.read_bytes())
        self.assertEqual(data["entries"], [{"path": self.dest.as_posix(),
                                           "include_only": list(install.REQUIRED)}])
        for name in install.REQUIRED:
            self.assertEqual((self.dest / name / "SKILL.md").read_text(), "v1")
        with self.assertRaises(FileExistsError):
            self.run_install()
        self.run_install(force=True)
        self.assertEqual(json.loads(self.config.read_bytes()), data)

    def test_migrates_legacy_entry_and_preserves_other_settings(self):
        custom = {"path": "/custom", "include_only": ["other"]}
        self.set_config({"user_setting": "示例", "entries": [custom, {"path": "~/.agents/skills"}]})
        self.run_install()
        data = json.loads(self.config.read_bytes())
        self.assertEqual(data["entries"][0], custom)
        self.assertEqual(data["user_setting"], "示例")
        self.assertEqual(data["entries"][1]["path"], self.dest.as_posix())
        self.assertEqual(data["entries"][1]["include_only"], list(install.REQUIRED))

    def test_preserves_user_filters(self):
        data = {"entries": [{"path": self.dest.as_posix(), "include_only": ["other"]}]}
        self.set_config(data)
        with contextlib.redirect_stderr(io.StringIO()) as output:
            self.run_install()
        self.assertIn("hide handoff", output.getvalue())
        self.assertEqual(json.loads(self.config.read_bytes()), data)

    def test_empty_manifest_initializes(self):
        self.config.parent.mkdir(parents=True)
        self.config.write_bytes(b"\xef\xbb\xbf \n")
        self.run_install()
        self.assertEqual(json.loads(self.config.read_bytes())["entries"][0]["path"], self.dest.as_posix())

    def test_legacy_does_not_duplicate_or_override_a_filtered_registration(self):
        existing = {"path": self.dest.as_posix(), "exclude": ["handoff"]}
        self.set_config({"entries": [{"path": "~/.agents/skills"}, existing]})
        with contextlib.redirect_stderr(io.StringIO()) as output:
            self.run_install()
        self.assertIn("hide handoff", output.getvalue())
        self.assertEqual(json.loads(self.config.read_bytes()), {"entries": [existing]})

    def test_invalid_config_prevents_overwrite(self):
        self.run_install()
        (self.repo / "skills/project-memory/SKILL.md").write_text("v2")
        for invalid in (b'{"entries":{}}', b"null", b'{"entries":[],"entries":[]}', b"{",
                        b'{"x":NaN}', b'{"x":Infinity}', b'{"x":-Infinity}'):
            with self.subTest(invalid=invalid):
                self.config.write_bytes(invalid)
                with self.assertRaises(ValueError):
                    self.run_install(force=True)
                self.assertEqual(self.config.read_bytes(), invalid)
                self.assertEqual((self.dest / "project-memory/SKILL.md").read_text(), "v1")

    def test_never_replace_non_directory(self):
        self.dest.mkdir(parents=True)
        file = self.dest / "handoff"
        file.write_text("user data")
        with self.assertRaises(ValueError):
            self.run_install(force=True)
        self.assertEqual(file.read_text(), "user data")
        self.assertFalse((self.dest / "project-memory").exists())

    def test_never_replace_stale_backups(self):
        stage = self.dest / ".memory-install"
        stage.mkdir(parents=True)
        backup = stage / "old-handoff"
        backup.write_text("retained")
        for dry_run in (True, False):
            with self.assertRaises(FileExistsError):
                self.run_install(force=True, dry_run=dry_run)
        self.assertEqual(backup.read_text(), "retained")

    def test_missing_second_source_prevents_overwrite(self):
        self.run_install()
        (self.repo / "skills/project-memory/SKILL.md").write_text("v2")
        (self.repo / "skills/handoff/scripts/handoff_write.py").unlink()
        with self.assertRaises(ValueError):
            self.run_install(force=True)
        self.assertEqual((self.dest / "project-memory/SKILL.md").read_text(), "v1")

    def test_failed_config_publish_restores_both_skills(self):
        self.run_install()
        self.set_config({"entries": []})
        for name in install.REQUIRED:
            (self.repo / "skills" / name / "SKILL.md").write_text("v2")
        with patch("install.os.replace", side_effect=PermissionError("locked")):
            with self.assertRaises(PermissionError):
                self.run_install(force=True)
        self.assertEqual(json.loads(self.config.read_bytes()), {"entries": []})
        for name in install.REQUIRED:
            self.assertEqual((self.dest / name / "SKILL.md").read_text(), "v1")
        self.assertFalse((self.dest / ".memory-install").exists())
        self.assertEqual(list(self.config.parent.iterdir()), [self.config])

    def test_link_idempotent_and_link_to_copy_never_removes_source(self):
        self.run_install(mode="link")
        self.run_install(mode="link")
        src = self.repo / "skills/handoff"
        self.assertEqual((self.dest / "handoff").resolve(), src)
        self.run_install(mode="copy", force=True)
        self.assertFalse(install.linked(self.dest / "handoff"))
        self.assertEqual((src / "SKILL.md").read_text(), "v1")

    def test_reject_destination_parent_pointing_at_source(self):
        self.dest.parent.mkdir(parents=True)
        install.make_link(self.repo / "skills", self.dest)
        with self.assertRaisesRegex(ValueError, "Overlapping"):
            self.run_install(force=True)
        self.assertTrue((self.repo / "skills/handoff/SKILL.md").is_file())


if __name__ == "__main__":
    unittest.main()
