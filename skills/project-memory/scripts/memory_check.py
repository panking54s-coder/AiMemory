"""Read-only, scoped static checks. Does not invoke project commands or parse note commands."""

import argparse
import os
from pathlib import Path, PureWindowsPath
import re
import stat
import subprocess
import sys

BUDGET = 12288
INCLUDE = re.compile(r"@\[([^\]\n]*)\]\(([^)\n]+)\)")
PRIVATE = {".git", ".codex", ".env", ".ssh"}
RESERVED = re.compile(r"CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9]", re.I)


def safe_path(root, value):
    """Reject lexical escapes before resolving, including Windows paths on Unix."""
    win = PureWindowsPath(value)
    if not value or win.anchor or ":" in value or ".." in win.parts or any(
            part.endswith((" ", ".")) or RESERVED.fullmatch(part.split(".")[0])
            or re.search(r'[*?"<>|\x00-\x1f]', part) for part in win.parts):
        raise ValueError(f"expected a project-relative path: {value}")
    parts = [p.lower() for p in win.parts]
    if PRIVATE.intersection(parts) or any(a == ".agents" and b in {"local", "tasks"}
                                         for a, b in zip(parts, parts[1:])):
        raise ValueError("use the task-specific flags for notes; private paths are excluded")
    path = root
    for part in win.parts:
        path = path / part
        if path.is_symlink() or (path.exists() and
                getattr(path.lstat(), "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
            raise ValueError(f"link requires manual verification: {path.relative_to(root)}")
    if not path.resolve().is_relative_to(root):
        raise ValueError("path escapes project")
    return path


def policy(text):
    # Only interpret the template's explicit fields. Ignore examples inside code fences.
    fields = {}
    fence = None
    for line in re.sub(r"<!--.*?(?:-->|$)", "", text, flags=re.S).splitlines():
        marker = re.match(r"^\s*(`{3,}|~{3,})", line)
        if marker:
            if not fence:
                fence = marker[1]
            elif marker[1].startswith(fence):
                fence = None
        if fence:
            continue
        match = re.match(r"^\s*-\s+(Task authority|Task lookup|Persistence|Local checkpoints):\s*(.*)$",
                         line, re.I)
        if match:
            key, value = match[1].lower(), match[2].strip().strip("`")
            if key in fields and value != fields[key]:
                raise ValueError(f"conflicting {key} declarations")
            fields[key] = value
    mode, authority = fields.get("persistence"), fields.get("task authority")
    if mode is not None and mode not in {"local", "local+shared", "reply-only"}:
        raise ValueError("invalid Persistence declaration")
    timing = fields.get("local checkpoints")
    if timing is not None and timing not in {"on-progress", "on-request"}:
        raise ValueError("invalid Local checkpoints declaration")
    if timing == "on-progress" and mode not in {"local", "local+shared"}:
        raise ValueError("on-progress requires local persistence")
    if authority is not None and authority not in {"none", "issue", "draft-pr", "git"}:
        raise ValueError("use one Task authority: none, issue, draft-pr or git")
    if mode == "local+shared" and authority in {None, "none"}:
        raise ValueError("local+shared requires one authority")
    if authority not in {None, "none"} and not fields.get("task lookup"):
        raise ValueError("missing Task lookup for declared authority")
    return fields


class Audit:
    def __init__(self, root):
        self.root = root
        self.errors = []
        self.warnings = set()
        self.cache = {}
        self.include_sizes = {}

    def read(self, path):
        if path not in self.cache:
            if not path.is_file():
                raise ValueError(f"missing file: {path.relative_to(self.root)}")
            if path.stat().st_size > 1024 * 1024:
                raise ValueError(f"rule too large to inspect: {path.relative_to(self.root)}")
            self.cache[path] = path.read_bytes().decode("utf-8")
        return self.cache[path]

    def expanded(self, file, parents=()):
        if file in parents or len(parents) >= 32:
            raise ValueError(f"cyclic or overly deep include: {file.relative_to(self.root)}")
        if parents and file in self.include_sizes:
            return self.include_sizes[file]
        body = self.read(file)
        if parents:
            body = re.sub(r"\A---\r?\n.*?\r?\n---(?:\r?\n|$)", "", body, count=1, flags=re.S)
        size = start = 0
        for m in INCLUDE.finditer(body):
            ref = m[2].strip()
            if PureWindowsPath(ref).anchor or ref.startswith("~") or ":" in ref:
                raise ValueError("external include requires manual review")
            # Permit ../ to a shared document inside the same approved project only.
            dest = Path(os.path.normpath(file.parent / ref.replace("\\", "/")))
            if not dest.is_relative_to(self.root) or dest.suffix.lower() != ".md":
                raise ValueError("unapproved include outside project or non-Markdown include")
            dest = safe_path(self.root, str(dest.relative_to(self.root)))
            size += len(body[start:m.start()].encode()) + self.expanded(dest, parents + (file,))
            start = m.end()
            if size > BUDGET:
                return size
        size += len(body[start:].encode())
        if parents:
            self.include_sizes[file] = size
        return size

    def route(self, route):
        target = safe_path(self.root, route)
        if not target.is_dir():
            raise ValueError(f"missing route directory: {route}")
        codex = antigravity = 0
        relative = target.relative_to(self.root)
        for directory in [*reversed(relative.parents), relative]:
            override, agents, gemini = (safe_path(self.root, str(directory / name))
                                        for name in ("AGENTS.override.md", "AGENTS.md", "GEMINI.md"))
            selected = override if override.exists() else agents
            if selected.exists():
                contents = self.read(selected)
                if not contents.lstrip("\ufeff").strip():
                    raise ValueError(f"empty {selected.relative_to(self.root)}")
                codex += len(contents.encode())
            if agents.exists() and gemini.exists():
                self.warnings.add(f"{directory}: AGENTS.md and GEMINI.md both counted for Antigravity")
            for file in [agents, gemini]:
                if file.exists():
                    antigravity += self.expanded(file)
            rules = safe_path(self.root, str(directory / ".agents/rules"))
            if rules.is_dir():
                for item in sorted(rules.glob("*.md")):
                    file = safe_path(self.root, str(item.relative_to(self.root)))
                    body = self.read(file)
                    if re.match(r"^---\r?\n", body) and not re.search(
                            r"""(?m)^trigger:\s*['"]?always_on['"]?\s*$""", body.split("---", 2)[1]):
                        self.warnings.add(f"conditional/unknown rule not counted: {file.relative_to(self.root)}")
                        continue
                    antigravity += self.expanded(file)
            manifest = safe_path(self.root, str(directory / ".agents/rules.json"))
            if manifest.exists():
                self.warnings.add(f"{directory}: review additional rules.json entries manually")
        print(f"STATIC {relative.as_posix()} Codex={codex} B Antigravity={antigravity} B limit={BUDGET} B")
        if max(codex, antigravity) > BUDGET:
            raise ValueError(f"over {BUDGET} B on route {relative}")

    def run(self, args):
        primary = safe_path(self.root, "AGENTS.md")
        if not primary.is_file():
            self.errors.append("missing root AGENTS.md")
        else:
            try:
                body = self.read(primary)
                fields = policy(body)
                if "persistence" not in fields or "task authority" not in fields:
                    self.warnings.add("task routing not fully declared in root AGENTS.md")
                if args.shared_task and fields.get("task authority") not in {None, "git"}:
                    self.errors.append("shared file conflicts with declared Task authority")
                    args.shared_task = []
                if not body.lstrip("\ufeff").strip():
                    raise ValueError("empty root AGENTS.md")
                if len(body.encode()) > 6144:
                    self.warnings.add("root AGENTS.md exceeds the 6 KiB target")
            except (ValueError, OSError) as err:
                self.errors.append(str(err))
        for route in dict.fromkeys([".", *args.route]):
            try:
                self.route(route)
            except (OSError, ValueError) as err:
                self.errors.append(str(err))
        for required in args.require:
            if not safe_path(self.root, required).is_file():
                self.errors.append(f"missing required file: {required}")
        # Only invoke our trusted sibling distribution, never a checker found in the target.
        for shared, tasks in [(False, args.local_task), (True, args.shared_task)]:
            for task in tasks:
                helper = Path(__file__).resolve().parents[2] / "handoff/scripts/handoff_write.py"
                if not helper.is_file():
                    self.errors.append("task check unavailable: sibling handoff helper missing")
                    continue
                command = [sys.executable, "-I", "-B", str(helper), "--root", str(self.root),
                           "--check", f"--task={task}"]
                if shared:
                    command.append("--shared")
                if subprocess.run(command, check=False).returncode:
                    self.errors.append(f"invalid or unavailable task {task}")
        for warning in sorted(self.warnings):
            print(f"WARN {warning}")
        for error in dict.fromkeys(self.errors):
            print(f"ERROR {error}", file=sys.stderr)
        print("Static estimates only. Verify client selection, cross-module edits and external evidence separately.")
        return int(bool(self.errors))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path, help="approved project root")
    for option, help_text in [("route", "directory to check from root"),
                              ("require", "required project-relative file"),
                              ("local-task", "one approved local task ID"),
                              ("shared-task", "one tracked pure-Git task ID")]:
        parser.add_argument("--" + option, action="append", default=[], help=help_text + " (repeatable)")
    args = parser.parse_args()
    try:
        return Audit(args.root.resolve(strict=True)).run(args)
    except (OSError, ValueError, RuntimeError) as err:
        print(f"ERROR {err}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
