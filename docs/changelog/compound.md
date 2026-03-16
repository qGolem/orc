# feat/compound: New skills, project config, migration cleanup
_Generated: 2026-03-12_
_Branch: feat/compound → main_
_Commits: 8_

## Summary

Adds three new skills (compound-pr, document, install), establishes project conventions via `CLAUDE.md` and `.claude/settings.json`, and removes ~6,500 lines of completed migration plans and obsolete files. The compound-docs → compound-pr rename reflects a shift from generating docs to running a full 8-step pre-PR pipeline with dual synthesis output.

## Changes

### New Skills

- **`skills/compound-pr/SKILL.md`** (567 lines) — 8-step pre-PR pipeline replacing `skills/compound-docs/SKILL.md` (320 lines, deleted). Produces a tracked changelog at `docs/CHANGELOG/{branch}.md` and a gitignored fix plan in `.research/`. Dual synthesis: one agent writes the PR description, another writes a quality/fix plan.
- **`skills/document/SKILL.md`** (349 lines) — Topic-adaptive documentation generator. Selects 3–5 agents from a pool of 13 based on topic analysis. Output lands in `docs/{NNN}-{slug}.md`.
- **`skills/install/SKILL.md`** (504 lines) — Interactive setup wizard. Version checks, script permissions, optional dependency installation, command tutorial.

### Modified Skills

- **`skills/compound-md/SKILL.md`** — Per-item `AskUserQuestion` with preview (replaces batch presentation). Universality scoring gate. Fixed zsh `!=` history expansion via jq filter file pattern.
- **`skills/compound-memory/SKILL.md`** — Individual memory files with frontmatter instead of monolithic append. Per-pattern user approval. Same zsh jq fix.
- **`skills/map/SKILL.md`** — Added 11th agent (UX Patterns), now produces 14 context docs. New output: `.claude/context/UX-PATTERNS.md`.
- **`skills/zed/SKILL.md`** — Preview templates (tree/box/table) on all `AskUserQuestion` options. Rewritten invariants section.

### Project Config

- **`CLAUDE.md`** (55 lines) — Project conventions: Bun runtime, hook safety rules, parallel agent spawning directive, structure analysis guidance.
- **`.claude/settings.json`** — Permission allowlist, hook registration (empty hooks block), `pr-review-toolkit` plugin reference.
- **`.claude/hooks/index.ts`** + **`.claude/hooks/tsconfig.json`** — Stop hook stub. Currently blocks all responses; not wired in settings. WIP.
- **`.gitignore`** — Added `.research/` and settings backup ignores.

### Documentation

- **`docs/001-orc-document-skill.md`** (254 lines) — Self-documenting output of the document skill (the skill documented itself).
- **`docs/MAP.md`** — Documentation index.
- **`README.md`** — Fixed compound-pr output path (`docs/PR/` → `docs/CHANGELOG/`), added document and install to standalone skills table.

### Deletions

- **`.claude/plans/claude-code-plugin/`** — ~6,500 lines across `PROJECT.md`, `ROADMAP.md`, `STATE.md`, 4 phase plans with findings, and 5 research docs. All completed; no longer needed.
- **`.claude/agents/test-analyzer.md`** — Local copy removed; root `agents/` copy still exists.
- **`.claude/skills/build/SKILL.md`** — `/orc:build` skill removed.
- **`skills/compound-docs/SKILL.md`** — Superseded by `skills/compound-pr/SKILL.md`.
- **`docs/ADR1.001-plugin-namespace-resolution-strategy.md`** — Resolved decision, no longer relevant.
- **`.claude/context/`** — 13 context maps regenerated (net reduction from tighter generation).

## Breaking Changes

- **`/orc:compound-docs` → `/orc:compound-pr`** — Renamed. Old skill name no longer resolves. No migration needed; pull and the new name works.
- **`/orc:build` removed** — `.claude/skills/build/SKILL.md` deleted. Use `/build` (global skill) instead.
- **`test-analyzer` agent deleted from `.claude/agents/`** — The root `agents/test-analyzer.md` still exists if needed.

## User-Facing Changes

- Three new slash commands: `/orc:compound-pr`, `/orc:document`, `/orc:install`.
- All interactive skills now show previews (tree/box/table) before asking for user input, instead of presenting bare option lists.
- Compound skills ask per-item instead of batching all changes into one approval step.
- PR pipeline output goes to `docs/CHANGELOG/{branch}.md` (tracked) with research artifacts in `.research/` (gitignored).

## Testing

- All three new skills ran manually end-to-end.
- Modified skills (compound-md, compound-memory, zed) tested with the zsh jq fix and per-item approval flow.
- Map skill regenerated all 14 context docs (visible in diff as `.claude/context/` updates).

## Docs Updated
- [x] CLAUDE.md — Created (55 lines, project conventions)
- [x] README.md — Updated (compound-pr path fix, new skills in table)
- [x] ADR — Deleted (ADR1.001 — resolved, no longer applicable)
