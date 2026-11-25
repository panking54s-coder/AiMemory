# Mode 1: New / Empty Project Cold-Start

Use this mode when initializing a brand-new or empty repository. Keep Day-0 output minimal so premature docs do not rot before code exists.

## Stage 1: Focused Interview (No File Writes)

Ask **4–5 concise questions in a single turn**, skipping anything the user already answered and focusing only on decisions that shape the first milestone or engineering contract:

1. **Core goal & first verifiable milestone** (including explicit non-goals).
2. **Tech stack, runtime environment, and irreplaceable external dependencies**.
3. **Hard engineering invariants or explicitly rejected approaches** not yet enforced by linters/CI.
4. **Expected minimal build/verification entry point** (for pure research, GUI, simulation, or doc repos, capture the actual verification procedure instead of fabricating shell commands).
5. **First concrete task** and whether the user wants to enable local persistent handoff right now (or stick to chat-only handoff until needed).

Wait for the user's answers and explicit approval before writing any file.

## Stage 2: Minimal Creation (Only Approved Items)

1. **Default output**: Create **only** root `AGENTS.md` adapted from `../assets/agents-template.md`:
   - Keep it lean (an empty project can be well under 4 KiB). Omit empty sections and never list nonexistent files under `Pointers`.
   - Tag all planned commands/procedures that have not been run yet as `[planned-unverified]`.
   - Include the three-way authority matrix, permission isolation, subtree rule lookup, and explicit resume rules.
2. **Prohibited premature files**: Do **not** create `docs/ARCHITECTURE.md`, `docs/adr/`, `progress.md`, `tasks/_index.md`, `GEMINI.md`, or an empty `AGENTS.override.md`.
3. **Optional local persistent handoff (only if explicitly approved in Stage 1)**:
   - List every `.gitignore` edit, any repo-local skill file (if the project will be shared across machines/teammates rather than relying on the user's global `handoff` skill), and the actual save mechanism in the confirmation checklist before executing.
   - Before storing any local handoff under `.agents/local/`, confirm the ignore rule actually applies to the target path and that the path is not tracked by Git. If already tracked, report it and do **not** untrack it automatically.
