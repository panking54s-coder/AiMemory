"""Install both skills and register them with Antigravity. Python 3.10+."""
import argparse
import json
import os
from pathlib import Path
import shutil
import stat
import sys
import tempfile


REQUIRED = {
    "project-memory": (
        "SKILL.md", "assets/agents-template.md", "scripts/memory_check.py",
        "references/init-new.md", "references/init-existing.md",
        "references/migrate-legacy.md", "references/consolidate.md",
        "references/knowledge-promotion.md",
    ),
    "handoff": ("SKILL.md", "scripts/handoff_write.py", "references/local-notes.md"),
}


def linked(path):
    """Detect symbolic links, including broken links and Windows junctions."""
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    return stat.S_ISLNK(info.st_mode) or (
        os.name == "nt" and bool(info.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT)
    )


def make_link(src, dest):
    if os.name == "nt":
        # CPython provides the junction primitive even before Path.is_junction().
        import _winapi
        _winapi.CreateJunction(str(src), str(dest))
    else:
        dest.symlink_to(src, target_is_directory=True)


def unique_keys(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Duplicate JSON keys in skills.json")
    return obj


def invalid_number(value):
    raise ValueError(f"Invalid JSON number in skills.json: {value}")


def check_filters(entry):
    for key in ("include_only", "exclude"):
        names = entry.get(key, [])
        if not isinstance(names, list) or not all(isinstance(n, str) for n in names):
            raise ValueError(f"Invalid skills.json {key} filter")


def merge_config(raw, target):
    """Preserve custom registrations. Migrate only v2.0's literal home path."""
    text = (raw or b"").decode("utf-8-sig").strip()
    data = json.loads(text or "{}", object_pairs_hook=unique_keys, parse_constant=invalid_number)
    if not isinstance(data, dict) or not isinstance(data.get("entries", []), list):
        raise ValueError("Expected an object with optional entries array in skills.json")
    check_filters(data)
    entries = data.setdefault("entries", [])
    legacy = []
    matches = []
    for entry in entries:
        if not isinstance(entry, dict) or not isinstance(entry.get("path"), str) or not entry["path"]:
            raise ValueError("Every skills.json entry needs a path")
        check_filters(entry)
        path = entry["path"]
        if path.replace("\\", "/").rstrip("/") == "~/.agents/skills":
            legacy.append(entry)
        elif Path(path).is_absolute() and Path(path).resolve() == target:
            matches.append(entry)
    # A stale v2.0 entry must never bypass a filter on a working registration.
    dirty = False
    for entry in legacy:
        if len(entry) == 1:
            entries.remove(entry)
            dirty = True
        elif matches:
            print("[WARN] Preserved legacy custom entry to avoid changing active filters.", file=sys.stderr)
        else:
            entry["path"] = target.as_posix()
            entry.setdefault("include_only", list(REQUIRED))
            matches.append(entry)
            dirty = True
    if not matches:
        entry = {"path": target.as_posix(), "include_only": list(REQUIRED)}
        entries.append(entry)
        matches.append(entry)
        dirty = True

    for name in REQUIRED:
        available = any(name in e.get("include_only", REQUIRED) and name not in e.get("exclude", [])
                        for e in matches)
        if not available or name in data.get("exclude", []):
            print(f"[WARN] Existing Antigravity filters hide {name}. Filters preserved.", file=sys.stderr)
    if not dirty:
        return raw
    return (json.dumps(data, ensure_ascii=False, allow_nan=False, indent=2) + "\n").encode()


def read_config(path):
    if linked(path):
        raise ValueError(f"Refusing to replace a linked configuration: {path}")
    return path.read_bytes() if path.exists() else None


def check_source(src, required):
    if linked(src):
        raise ValueError(f"Linked skill source: {src}")
    for rel in required:
        path = src / rel
        if not path.is_file() or not path.stat().st_size or not path.resolve().is_relative_to(src):
            raise ValueError(f"Missing, empty or external skill source: {path}")
    # Never follow a nested junction when copying the package.
    for base, dirs, files in os.walk(src):
        for name in dirs + files:
            if linked(Path(base) / name):
                raise ValueError(f"Linked source inside skill: {Path(base) / name}")


def publish_config(path, original, updated):
    """The final rename is the last operation in the transaction."""
    path.parent.mkdir(parents=True, exist_ok=True)
    file = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
    temp = Path(file.name)
    try:
        with file:
            file.write(updated)
            file.flush()
            os.fsync(file.fileno())
        if read_config(path) != original:
            raise RuntimeError(f"Configuration changed during installation: {path}")
        os.replace(temp, path)
    except BaseException:
        temp.unlink(missing_ok=True)
        raise


def install(repo, home, mode="copy", force=False, dry_run=False):
    if mode not in ("copy", "link"):
        raise ValueError("Expected copy or link")
    source = (repo / "skills").resolve()
    target = (home / ".agents" / "skills").resolve()
    config_dir = (home / ".gemini" / "config").resolve()
    config = config_dir / "skills.json"
    for left, right in ((source, target), (source, config_dir), (target, config_dir)):
        if left.is_relative_to(right) or right.is_relative_to(left):
            raise ValueError(f"Overlapping directories: {left} and {right}")
    original = read_config(config)
    updated = merge_config(original, target)
    pending = []
    for name, required in REQUIRED.items():
        src, dst = source / name, target / name
        check_source(src, required)
        if mode == "link" and linked(dst) and dst.resolve() == src:
            print(f"[SKIP] {dst} already linked")
            continue
        if (linked(dst) or dst.exists()) and not force:
            raise FileExistsError(f"Already installed: {dst}. Use --force or -Force to replace.")
        if dst.exists() and not dst.is_dir():
            raise ValueError(f"Expected a skill directory: {dst}")
        pending.append(name)
        print(f"[PLAN] {mode}: {src} -> {dst}")
    print(f"[PLAN] {'keep' if updated == original else 'update'}: {config}")
    stage = target / ".memory-install"
    if linked(stage) or stage.exists():
        raise FileExistsError(f"Installation in progress or interrupted. Inspect {stage} first.")
    if dry_run:
        return

    target.mkdir(parents=True, exist_ok=True)
    # Exclusive staging directory. If a process is killed, leave backups discoverable.
    stage.mkdir(mode=0o700)
    undo = []
    keep = False
    try:
        for name in pending:
            src, dest = source / name, stage / name
            if mode == "link":
                make_link(src, dest)
            else:
                shutil.copytree(src, dest, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            for rel in REQUIRED[name]:
                if (src / rel).read_bytes() != (dest / rel).read_bytes():
                    raise RuntimeError(f"Staged copy does not match: {dest / rel}")
        for name in pending:
            dst, backup = target / name, stage / ("old-" + name)
            if linked(dst) or dst.exists():
                if not force:
                    raise FileExistsError(f"Target appeared during installation: {dst}")
                dst.rename(backup)
                undo.append((backup, dst))
            (stage / name).rename(dst)
            undo.append((dst, stage / name))
        if updated != original:
            publish_config(config, original, updated)
        elif read_config(config) != original:
            raise RuntimeError(f"Configuration changed during installation: {config}")
    except BaseException:
        try:
            for src, dest in reversed(undo):
                src.rename(dest)
        except OSError as error:
            keep = True
            raise RuntimeError(f"Rollback interrupted. Inspect backups in {stage}") from error
        raise
    finally:
        if not keep and not linked(stage) and stage.resolve().parent == target:
            try:
                # Python 3.8+ removes directory junctions without walking their targets.
                shutil.rmtree(stage)
            except OSError as error:
                print(f"[WARN] Check leftover staging directory {stage}: {error}", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=["copy", "link"], default="copy")
    parser.add_argument("--force", "-f", action="store_true", help="replace existing skill folders")
    parser.add_argument("--dry-run", action="store_true", help="check and show changes without writing")
    args = parser.parse_args()
    if sys.version_info < (3, 10):
        parser.error("Python 3.10+ is required.")
    try:
        install(Path(__file__).resolve().parent, Path.home(), **vars(args))
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(1, f"[ERROR] {error}\n")
    if not args.dry_run:
        print("Files installed. Verify discovery in Codex and Antigravity in a new session.")


if __name__ == "__main__":
    main()
