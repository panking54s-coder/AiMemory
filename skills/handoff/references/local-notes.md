# Local note helper · Schema v1

Use [handoff_write.py](../scripts/handoff_write.py) from this skill with Python 3.10+
and Git. Use `py -3` on Windows or `python3` on Unix. Substitute the approved helper's
absolute path. Run from the Git root. `.agents/local/` including locks, pointer and
temporary files must be ignored and untracked.

## Read without writing

```text
python3 -B "<helper>" --root . --current
python3 -B "<helper>" --root . --task T-42 --check
python3 -B "<helper>" --root . --task T-42 --check --shared
```

`--current` verifies the ignored `.agents/local/current.json` pointer and its exact
local task revision. `--check` verifies a named local record independently.
`--shared` checks a tracked pure-Git record with `status_ref: self` and
`status: open|closed`. Use the returned path only on success. Read the note
to assess the actual work. These checks do not attest to code availability.

## Write one local checkpoint

Add `--auto` for an automatic milestone or pause, only with approved
`on-progress` and enabled local persistence. A specific request to save does
not need this flag. Respect read-only and the writer assignment in either case.

```text
python3 -B "<helper>" --root . --new --expected-rev 0 --set-current
python3 -B "<helper>" --root . --task T-42 --expected-rev 3 --set-current
```

- For a new local-only task without an ID, use `--new` with `status_ref: null` and
  **omit** `task`. Keep the generated ID for this thread. Never create another task
  to bypass a failed lookup. Use an explicit mapped ID with a shared authority.
- For a named task, include the same ID in `--task` and `task`. First save uses
  revision 0. For updates read the current record and merge with the new information.
  Pass its actual revision. `--set-current` selects the foreground task when saving.
  Omit it for an unrelated side task. A recap cannot change the selection.
- Only trust the reported task, path and revision after publication.
  `current: false` with exit 2 means the **note was saved** but the pointer failed.
  Give the exact task ID for resumption. Never repeat a successful write to fix
  the pointer. Other errors mean `保存失败，未落盘`. Keep the previous record,
  reconcile any conflict, and never blindly retry.

Send one complete JSON object on UTF-8 stdin without `rev` or `status`.
In Windows PowerShell 5.1 set `$OutputEncoding = [Text.UTF8Encoding]::new($false)`
in a temporary script scope or use subprocess bytes. The following is a named
local task before the first Git commit. Never run sample inputs against live work.

```json
{
  "schema": 1,
  "task": "T-42",
  "status_ref": null,
  "work": {
    "kind": "local",
    "base": null,
    "required": [{"path":"src/parser.py","change":"Rejects an empty order ID"}]
  },
  "checks": [
    {"outcome":"passed","cwd":".","command":"python -m unittest tests.test_parser","subject":"local-unsealed"}
  ],
  "body": "Parser edit remains local. The lockfile changed after the run. Verify dependencies before relying on it."
}
```

- IDs must match `^[A-Za-z0-9_-]{1,64}$`, never be reused, match the filename
  and avoid reserved Windows devices and case collisions. `status_ref` is null
  without authority, otherwise `issue:42`, `pr:42` or `git:.agents/tasks/T-42.md`
  as actually mapped.
- `checks` may be empty. For `passed` or `failed` include `command` + relative
  `cwd` or `procedure` + `scope` and a contemporaneous `subject`. Use
  `commit:<full_oid>` only with run-time evidence, `local-unsealed` for known local
  inputs or `unknown`. Never backfill using current HEAD. Preserve the original
  subject and record later changes separately. Optional `receipt` names an immutable
  attestation or runtime manifest. For `not_run` or `no_entry` include only outcome
  and reason (with searched scope for no entry). Describe interrupted runs in prose.
- The helper locks, checks the old revision, writes JSON front matter (a YAML 1.2
  subset) and Markdown, then atomically replaces the local note. Legacy indented
  YAML requires PyYAML. Never overwrite an unreadable record. Distinguish a failed
  note from a failed pointer as described above.
