#!/usr/bin/env bash
set -euo pipefail

MODE="copy"
FORCE=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --mode)
      MODE="${2:-}"
      shift 2
      ;;
    --force|-f)
      FORCE=1
      shift
      ;;
    -h|--help)
      echo "Usage: ./install.sh [--mode copy|link] [--force]"
      exit 0
      ;;
    *)
      echo "Unknown argument: $1" >&2
      exit 1
      ;;
  esac
done

if [[ "$MODE" != "copy" && "$MODE" != "link" ]]; then
  echo "Invalid --mode '$MODE' (expected: copy or link)" >&2
  exit 1
fi

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC_DIR="$REPO_ROOT/skills"
DST_DIR="$HOME/.agents/skills"
GEMINI_DIR="$HOME/.gemini/config"
GEMINI_JSON="$GEMINI_DIR/skills.json"
SKILLS=("project-memory" "handoff")

mkdir -p "$DST_DIR"

for name in "${SKILLS[@]}"; do
  src="$SRC_DIR/$name"
  dst="$DST_DIR/$name"

  if [[ ! -f "$src/SKILL.md" ]]; then
    echo "Invalid skill source (missing SKILL.md): $src" >&2
    exit 1
  fi

  if [[ -L "$dst" || -e "$dst" ]]; then
    if [[ "$MODE" == "link" && -L "$dst" && "$(readlink "$dst")" == "$src" ]]; then
      echo "[SKIP] $name already linked -> $src"
      continue
    fi
    if [[ "$FORCE" -ne 1 ]]; then
      echo "Target already exists: $dst (re-run with --force to replace)" >&2
      exit 1
    fi
    if [[ -L "$dst" ]]; then
      rm "$dst"
    else
      rm -rf "$dst"
    fi
  fi

  if [[ "$MODE" == "link" ]]; then
    ln -s "$src" "$dst"
    echo "[LINK] $dst -> $src"
  else
    cp -R "$src" "$dst"
    echo "[COPY] $src -> $dst"
  fi
done

mkdir -p "$GEMINI_DIR"
if command -v python3 >/dev/null 2>&1; then
  python3 - "$GEMINI_JSON" <<'PY'
import json, pathlib, sys

p = pathlib.Path(sys.argv[1])
entry_path = "~/.agents/skills"
data = {}
if p.exists() and p.read_text(encoding="utf-8").strip():
    data = json.loads(p.read_text(encoding="utf-8"))
entries = data.get("entries")
if not isinstance(entries, list):
    entries = []
if any(isinstance(e, dict) and e.get("path") == entry_path for e in entries):
    print(f"[SKIP] {entry_path} already registered in {p}")
else:
    entries.append({"path": entry_path})
    data["entries"] = entries
    p.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[CONF] Registered {entry_path} in {p}")
PY
elif [[ ! -f "$GEMINI_JSON" ]]; then
  cat > "$GEMINI_JSON" <<'JSON'
{
  "entries": [
    {
      "path": "~/.agents/skills"
    }
  ]
}
JSON
  echo "[CONF] Created $GEMINI_JSON"
else
  echo "[WARN] python3 not found; please ensure '~/.agents/skills' is listed in $GEMINI_JSON"
fi

echo ""
echo "Done! Open a new session in Codex or Antigravity to use 'project-memory' and 'handoff'."
