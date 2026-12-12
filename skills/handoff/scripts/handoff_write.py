"""Validate a Schema v1 note, or publish an ignored local checkpoint using CAS."""

import argparse
from contextlib import contextmanager, nullcontext
import json
import os
from pathlib import Path, PureWindowsPath
import re
import secrets
import stat
import subprocess
import sys
from urllib.parse import urlsplit

sys.dont_write_bytecode = True
LOCAL = Path(".agents/local/handoff")
CURRENT = LOCAL.parent / "current.json"
SHARED = Path(".agents/tasks")
RESERVED = re.compile(r"CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9]", re.I)


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def check_task(task):
    require(text(task) and re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", task)
            and not RESERVED.fullmatch(task), "invalid task ID")


def unique(pairs):
    out = {}
    for key, value in pairs:
        require(isinstance(key, str) and key not in out, "duplicate or non-string key")
        out[key] = value
    return out


def parse_json(raw):
    def reject(name):
        raise ValueError(f"invalid JSON constant: {name}")
    return json.loads(raw, object_pairs_hook=unique, parse_constant=reject)


def read_note(path):
    raw = path.read_text(encoding="utf-8-sig")
    head, separator, body = raw[4:].partition("\n---\n")
    require(raw.startswith("---\n") and separator, "incomplete front matter")
    if head.lstrip().startswith("{"):
        data = parse_json(head)
    else:
        # Only old indented YAML notes need this optional dependency.
        try:
            import yaml
        except ImportError:
            raise ValueError("legacy YAML requires PyYAML, original note preserved") from None

        class StrictLoader(yaml.SafeLoader):
            def construct_mapping(self, node, deep=False):
                return unique(self.construct_pairs(node, deep=True))

        try:
            require(not any(isinstance(t, yaml.tokens.AliasToken) for t in yaml.scan(head)),
                    "YAML aliases are not supported")
            data = yaml.load(head, Loader=StrictLoader)
        except yaml.YAMLError:
            raise ValueError("invalid YAML front matter") from None
    require(isinstance(data, dict) and "body" not in data, "invalid front matter")
    return {**data, "body": body}


def safe_path(root, name):
    """Require portable repository paths and reject reparse points at any level."""
    require(isinstance(name, str) and name.strip(), "missing relative path")
    win = PureWindowsPath(name)
    require(not win.anchor and ".." not in win.parts and not re.search(r'[:*?"<>|\x00-\x1f]', name),
            f"unsafe path: {name}")
    path = root
    for part in win.parts:
        require(part == part.rstrip(" .") and not RESERVED.fullmatch(part.split(".")[0]),
                f"unsafe component: {part}")
        path /= part
        try:
            info = path.lstat()
        except FileNotFoundError:
            continue
        require(not stat.S_ISLNK(info.st_mode) and
                not getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT,
                f"link or junction: {name}")
    require(path.resolve().is_relative_to(root), f"path escapes repository: {name}")
    return path


def fields(obj, required, allowed=()):
    require(isinstance(obj, dict) and set(required) <= obj.keys() <= set(required) | set(allowed),
            f"invalid fields, expected {', '.join(required)}")


def text(value):
    return isinstance(value, str) and bool(value.strip())


def check_locator(value):
    require(text(value) and not re.search(r"[\s\x00-\x1f?#\\]", value),
            "use a credential-free locator without query or fragment")
    if re.fullmatch(r"[a-zA-Z0-9][\w.-]*|git@[\w.-]+:[^@:/][^@]*", value):
        return  # Git alias or SCP-style SSH remote
    uri = urlsplit(value)
    require(uri.scheme in ("https", "http", "ssh", "git") and uri.hostname and uri.path
            and (uri.port is None or uri.port > 0) and uri.password is None
            and (uri.username is None or uri.scheme == "ssh" and uri.username == "git"),
            "expected a credential-free Git URL or remote name")


def validate(data, task, root, oid_length, *, stored=False, shared=False):
    keys = ["schema", "task", "status_ref", "work", "checks", "body"]
    fields(data, keys + (["rev"] if stored else []) + (["status"] if shared else []))
    require(type(data["schema"]) is int and data["schema"] == 1, "expected schema 1")
    require(data["task"] == task and text(data["body"]), "task mismatch or empty body")
    if stored:
        require(type(data["rev"]) is int and data["rev"] > 0, "invalid rev")
    ref = data["status_ref"]
    if shared:
        require(ref == "self" and data["status"] in ("open", "closed"), "invalid authority")
    else:
        require(ref is None or ref == f"git:.agents/tasks/{task}.md" or
                text(ref) and re.fullmatch(r"(issue|pr):[1-9][0-9]*", ref), "invalid local status_ref")

    oid = r"[a-fA-F0-9]{%d}" % oid_length
    work = data["work"]
    fields(work, ["kind"], ["base", "oid", "locator", "required"])
    if work["kind"] == "local":
        fields(work, ["kind", "base"], ["required"])
        base = work["base"]
        require(base is None or text(base) and re.fullmatch(oid, base), "invalid local base")
    elif work["kind"] == "commit":
        fields(work, ["kind", "oid", "locator"], ["required"])
        require(text(work["oid"]) and re.fullmatch(oid, work["oid"]), "invalid commit oid")
        check_locator(work["locator"])
    else:
        require(work["kind"] == "none", "unknown work kind")
        fields(work, ["kind"])
    require(isinstance(work.get("required", []), list), "required must be a list")
    for item in work.get("required", []):
        fields(item, ["path", "change"])
        require(safe_path(root, item["path"]) != root and text(item["change"]), "invalid required item")

    require(isinstance(data["checks"], list), "checks must be a list")
    for check in data["checks"]:
        require(isinstance(check, dict) and all(map(text, check.values())), "invalid check")
        if check.get("outcome") in ("not_run", "no_entry"):
            fields(check, ["outcome", "reason"])
            continue
        require(check.get("outcome") in ("passed", "failed"), "invalid outcome")
        run = ["command", "cwd"] if "command" in check else ["procedure", "scope"]
        fields(check, ["outcome", "subject", *run], ["receipt"])
        subject = check["subject"]
        require(subject in ("local-unsealed", "unknown") or re.fullmatch("commit:" + oid, subject),
                "invalid check subject")
        if "cwd" in check:
            safe_path(root, check["cwd"])


def git(root, *args, stdin=None):
    cmd = ["git", "--no-optional-locks", "-c", "core.fsmonitor=false", "-C", str(root), *args]
    return subprocess.run(cmd, input=stdin, stdout=subprocess.PIPE, check=True).stdout


def check_storage(root, paths, shared=False):
    names = [p.relative_to(root).as_posix() for p in paths]
    tracked = git(root, "ls-files", "-z", "--", *(":(icase,literal)" + n for n in names))
    expected = b"".join(n.encode() + b"\0" for n in names)
    if shared:
        require(tracked == expected, "shared authority must be tracked with exact case")
    else:
        require(not tracked, "local note or helper file is already tracked")
        try:
            ignored = git(root, "check-ignore", "-z", "--no-index", "--stdin", stdin=expected)
        except subprocess.CalledProcessError as error:
            if error.returncode != 1:
                raise
            ignored = b""
        require(ignored == expected, "ignore .agents/local/ before saving")


def check_name(path, *, direct=False):
    if not direct:
        for entry in path.parent.iterdir():
            if entry.name.casefold() == path.name.casefold():
                require(entry.name == path.name, f"task case collision: {entry.name}")
    if path.exists():
        info = path.lstat()
        require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, f"unsafe file: {path.name}")
        if direct:
            require(path.resolve().name == path.name, f"incorrect case: {path.name}")


def check_local_policy(root, ref=..., *, auto=False):
    """Respect explicit root declarations. Ownership still needs a current assignment."""
    contract = safe_path(root, "AGENTS.md")
    if not contract.exists():
        require(not auto, "automatic checkpoint requires project opt-in")
        return
    fence = None
    settings = {}
    rules = contract.read_text(encoding="utf-8-sig")
    for line in re.sub(r"<!--.*?(?:-->|$)", "", rules, flags=re.S).splitlines():
        marker = re.match(r"^\s*(`{3,}|~{3,})", line)
        if marker:
            if not fence:
                fence = marker[1]
            elif marker[1].startswith(fence):
                fence = None
            continue
        field = re.match(r"^\s*-\s+(Persistence|Task authority|Local checkpoints):\s*(.*)$", line, re.I)
        if fence or not field:
            continue
        key, value = field[1].lower(), field[2].strip().strip("`")
        if auto:
            require(settings.setdefault(key, value) == value, f"conflicting {key} declarations")
        if key == "persistence":
            require(value in ("local", "local+shared"), "project does not allow local persistence")
        elif key == "task authority" and ref is not ...:
            kind = "none" if ref is None else ref.split(":", 1)[0]
            require(value == ("draft-pr" if kind == "pr" else kind),
                    "status_ref conflicts with project task authority")
    if auto:
        require("persistence" in settings and settings.get("local checkpoints") == "on-progress",
                "automatic checkpoint requires local persistence and on-progress opt-in")


def lock_task(fd):
    # Keep the inode between saves. Closing the descriptor releases the lock on crashes.
    if os.name == "nt":
        import msvcrt
        msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
    else:
        import fcntl
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)


@contextmanager
def locked(path):
    check_name(path)
    with os.fdopen(os.open(path, os.O_RDWR | os.O_CREAT, 0o600), "r+b") as handle:
        lock_task(handle.fileno())
        yield


def publish(path, temp, raw):
    fd = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(fd, "wb") as out:
            out.write(raw)
            out.flush()
            os.fsync(out.fileno())
        os.replace(temp, path)
    except BaseException:
        temp.unlink(missing_ok=True)
        raise


def read_current(path):
    check_name(path, direct=True)
    require(path.exists(), "missing current task pointer")
    entry = parse_json(path.read_text(encoding="utf-8-sig"))
    fields(entry, ["active_task", "rev"])
    check_task(entry["active_task"])
    require(type(entry["rev"]) is int and entry["rev"] > 0, "invalid pointer rev")
    return entry


def run(root, task=None, expected=None, *, shared=False, source=None,
        new=False, current=False, set_current=False, auto=False):
    require(not (new or current) or task is None, "unexpected explicit task")
    require(not new or expected == 0, "--new requires --expected-rev 0")
    require(not current or (expected is None and not shared), "--current only reads a local note")
    require(not set_current or expected is not None, "--set-current needs a save")
    require(not auto or expected is not None, "--auto needs a save")
    if new:
        task = "T-" + secrets.token_hex(8)
    if not current:
        check_task(task)
    root = root.resolve(strict=True)
    overrides = {"GIT_DIR", "GIT_INDEX_FILE", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_LITERAL_PATHSPECS"}
    require(not overrides.intersection(os.environ), "unset Git directory/index overrides first")
    info = git(root, "rev-parse", "--is-inside-work-tree", "--show-prefix", "--show-object-format")
    parts = info.splitlines()
    require(len(parts) == 3 and parts[:2] == [b"true", b""], "--root must be the Git worktree root")
    require(parts[2] in (b"sha1", b"sha256"), "unsupported Git object format")
    oid_length = 40 if parts[2] == b"sha1" else 64
    if current or set_current:
        pointer = safe_path(root, CURRENT.as_posix())
    if current:
        check_local_policy(root)
        check_storage(root, [pointer])
        active = read_current(pointer)
        task = active["active_task"]
    rel = (SHARED if shared else LOCAL) / f"{task}.md"
    path = safe_path(root, rel.as_posix())

    def revision():
        check_name(path, direct=current)
        if not path.exists():
            return 0
        old = read_note(path)
        validate(old, task, root, oid_length, stored=True, shared=shared)
        return old["rev"]

    if expected is None:
        check_storage(root, [path], shared)
        rev = revision()
        require(rev, "missing note")
        if current:
            require(active["rev"] == rev and active == read_current(pointer),
                    "stale or changed current task pointer, specify the task explicitly")
    else:
        require(not shared and expected >= 0, "only local saves with a nonnegative expected rev")
        data = parse_json(source)
        if new:
            require(isinstance(data, dict) and "task" not in data and data.get("status_ref") is None,
                    "--new expects no task and a null status_ref")
            data["task"] = task
        validate(data, task, root, oid_length)
        check_local_policy(root, data["status_ref"], auto=auto)
        if data["work"].get("base", "") is None:
            require(not git(root, "rev-parse", "--revs-only", "HEAD").strip(),
                    "null base is only allowed before the first commit")
        lock = safe_path(root, f"{LOCAL.as_posix()}/.{task.lower()}.lock")
        temp = path.with_name(f".{task}.{secrets.token_hex(12)}.tmp")
        paths = [path, lock, temp]
        if set_current:
            pointer_lock = safe_path(root, (LOCAL.parent / ".current.lock").as_posix())
            pointer_temp = pointer.with_name(f".current.{secrets.token_hex(12)}.tmp")
            paths.extend((pointer, pointer_lock, pointer_temp))
        check_storage(root, paths)
        path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        # Lock the worktree pointer first, then hold the note lock through both publications.
        with locked(pointer_lock) if set_current else nullcontext(), locked(lock):
            if set_current:
                check_name(pointer)
                if pointer.exists():
                    read_current(pointer)  # Preserve malformed pointers for explicit recovery.
            previous = revision()
            require(previous == expected, f"revision conflict: expected {expected}, found {previous}")
            rev = previous + 1
            body = data.pop("body")
            head = json.dumps({**data, "rev": rev}, indent=2, ensure_ascii=False)
            raw = f"---\n{head}\n---\n{body.rstrip()}\n".encode("utf-8")
            publish(path, temp, raw)
            if set_current:
                result = {"task": task, "rev": rev, "path": rel.as_posix(), "current": True}
                try:
                    raw = json.dumps({"active_task": task, "rev": rev}) + "\n"
                    publish(pointer, pointer_temp, raw.encode("utf-8"))
                except OSError as error:
                    result.update(current=False, pointer_error=str(error))
                return result
    return {"task": task, "rev": rev, "path": rel.as_posix()}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--task", help="explicit task ID")
    target.add_argument("--new", action="store_true", help="generate an ID for a first local save")
    target.add_argument("--current", action="store_true", help="check the active local note without writing")
    parser.add_argument("--set-current", action="store_true", help="make the saved note active")
    parser.add_argument("--auto", action="store_true", help="require explicit on-progress opt-in")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--check", action="store_true", help="validate a saved note without writing")
    action.add_argument("--expected-rev", type=int, help="save stdin JSON, use 0 for a first save")
    parser.add_argument("--shared", action="store_true", help="check tracked .agents/tasks/ note")
    args = parser.parse_args()
    if args.shared and not args.check:
        parser.error("--shared is read-only, use with --check")
    if args.current and (args.check or args.expected_rev is not None or args.set_current):
        parser.error("--current is a standalone read action")
    if not args.current and not args.check and args.expected_rev is None:
        parser.error("specify --check or --expected-rev")
    if args.new and args.expected_rev != 0:
        parser.error("--new requires --expected-rev 0")
    if (args.auto or args.set_current) and args.expected_rev is None:
        parser.error("--auto and --set-current only apply when saving")
    try:
        source = None if args.expected_rev is None else sys.stdin.buffer.read().decode("utf-8-sig")
        result = run(args.root, args.task, args.expected_rev, shared=args.shared, source=source,
                     new=args.new, current=args.current, set_current=args.set_current, auto=args.auto)
        print(json.dumps(result))
        if result.get("current") is False:
            print("Note saved, current pointer update failed:", result["pointer_error"], file=sys.stderr)
            return 2
    except (ValueError, OSError, RuntimeError, subprocess.CalledProcessError) as error:
        print("Check failed:" if args.check or args.current else "Save failed:", error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
