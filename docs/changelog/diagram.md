# feat/diagram: Draw.io diagram pipeline, skill/agent migration to repo root
_Generated: 2026-03-15_
_Branch: feat/diagram -> main_
_Commits: 13_

## Summary

Adds a three-tier draw.io diagram generation pipeline (skill, agent, audit scripts) with 40+ auto-generated per-skill flow diagrams, while migrating all agents and skills from `.claude/` to version-controlled repo root directories. Splits `compound-docs` into separate `compound-pr` and `document` skills, ships six numbered documentation guides, and decouples `/orc:adr` from the planning pipeline with user gates.

## Changes

### Skills (new)
- `skills/diagram/SKILL.md` -- Orchestrator: parses request, gathers `.claude/context/` files, spawns `orc:drawio` agent, verifies PNG export
- `skills/compound-diagram/SKILL.md` -- Seven-step audit/fix pipeline: discover, audit XML, verify logic, scope selection, mechanical fixes, agent fixes, re-audit
- `skills/compound-diagram/scripts/audit-diagrams.py` -- Detects unanchored edges, edge-through-shape, overlapping shapes, bidirectional overlap, self-loops, text overflow (stdlib `xml.etree` only)
- `skills/compound-diagram/scripts/fix-diagrams.py` -- Adds anchors, converts straight edges to orthogonal
- `skills/compound-diagram/scripts/fix-overlaps.py` -- Pushes overlapping shapes apart (20px gap), reroutes edges
- `skills/compound-diagram/examples/verify-all-logic.md` -- Worked example of verify-only flow
- `skills/document/SKILL.md` -- Single-page doc generation with topic-adaptive agent selection
- `skills/install/SKILL.md` -- Interactive setup wizard for orc plugin and draw.io CLI

### Skills (renamed / modified)
- `skills/compound-pr/SKILL.md` -- Renamed from `compound-docs`; output path now `docs/changelog/$BRANCH_SLUG.md` (lowercase)
- `skills/adr/SKILL.md` -- Decoupled from pipeline: accepts free-form topics, added direction signoff (Step 2b) and user review gate (Step 4b), `AskUserQuestion` in allowed-tools
- `skills/adr-context/SKILL.md` -- Renamed from `orc-adr-context` (was `/orc:orc-adr-context`, now `/orc:adr-context`), fixed `docs/ADR/` → `docs/adr/` path, made user-invocable
- `skills/compound-md/SKILL.md` -- Added `AskUserQuestion` tool, interactive walkthrough instead of wall-of-findings
- `skills/compound-memory/SKILL.md` -- Same interactive walkthrough pattern
- `skills/map/SKILL.md`, `skills/phase-research/SKILL.md`, `skills/review/SKILL.md`, `skills/swarm/SKILL.md` -- Format and clarity updates

### Agents
- `agents/drawio.md` (new) -- Draw.io specialist agent with `Edit` tool for surgical XML modifications. 334 lines including CLI reference, shape types, color palette, edge routing rules, layout templates
- `agents/orc-executor.md`, `agents/orc-impl-verifier.md` -- Updated `/orc:adr-context` references (renamed from `orc-adr-context`), fixed `docs/ADR/` → `docs/adr/` paths

### Docs
- `docs/001-orc-skill-reference.md` through `docs/006-setup-and-utilities.md` -- Six numbered guides covering skill reference, planning pipeline, implementation, code analysis, compound skills, setup/utilities
- `docs/MAP.md` -- Documentation index linking to all six guides
- `docs/diagrams/skill-*.drawio` + `docs/diagrams/skill-*.png` -- 40+ per-skill flow diagrams (swim-lane flowcharts, 1200x1800 canvas)
- `docs/adr/ADR1.001-skill-creation-standard.md` -- Research-backed skill creation standard (Claude Code Extended Spec)
- `docs/changelog/` -- PR changelogs and fix plans (lowercase, was CHANGELOG)

### Context Maps
- `.claude/context/` -- All 13 existing maps regenerated (net -1557 lines from tighter generation)
- `.claude/context/UX-PATTERNS.md` -- New 14th context doc from `/orc:map`'s UX Patterns agent

### Config
- `CLAUDE.md` -- New project-level instructions (runtime, hooks, safety, parallel-agent directive)
- `.claude/settings.json` -- New: permission allowlist, hook registration (empty hooks block)
- `.claude/hooks/index.ts` + `tsconfig.json` -- Stop hook stub (not wired in settings, WIP)
- `.gitignore` -- Added `docs/changelog/.research/` (lowercase, ephemeral research artifacts), removed duplicate line

### Cleanup
- Deleted `.claude/agents/` (24 files migrated to `agents/`)
- Deleted `.claude/skills/` (37 directories migrated to `skills/`)
- Deleted `.claude/plans/` (completed migration plans)
- Deleted `docs/001-orc-document-skill.md` (replaced by numbered series)
- Deleted `skills/compound-docs/` (split into `compound-pr` + `document`)
- Deleted `half-clone-conversation.sh` (575 lines, obsolete)
- Deleted `docs/ADR1.001-plugin-namespace-resolution-strategy.md` (resolved decision)
- Deleted `.claude/skills/build/SKILL.md` (use `/build` global skill instead)

## User-Facing Changes

| Command | Status |
|---------|--------|
| `/orc:diagram <type+focus>` | New -- generates `.drawio` + `.png` in `docs/diagrams/` |
| `/orc:compound-diagram [path] [instructions]` | New -- audits and fixes diagram quality |
| `/orc:document <topic>` | New -- generates single documentation page |
| `/orc:install` | New -- interactive setup wizard |
| `/orc:compound-pr [base-ref]` | Renamed from `/orc:compound-docs`; 8-step pipeline with research agents, fix plan, cleanup |
| `/orc:adr [topic]` | Changed -- accepts free-form topics (was `slug phase-num` only), adds direction signoff + per-ADR review gate |
| `/orc:adr-context` | Renamed from `/orc:orc-adr-context`, now user-invocable, fixed `docs/adr/` path |
| `/orc:compound-md` | Changed -- per-item `AskUserQuestion` with preview instead of batch output |
| `/orc:compound-memory` | Changed -- individual memory files with frontmatter, per-pattern user approval |
| `/orc:map` | Changed -- 11th agent (UX Patterns), now produces 14 context docs including `UX-PATTERNS.md` |

## Breaking Changes

- `/orc:compound-docs` removed, replaced by `/orc:compound-pr` (PR workflow) and `/orc:document` (doc generation)
- `/orc:build` removed (use `/build` instead)
- `/orc:orc-adr-context` renamed to `/orc:adr-context` (directory `orc-adr-context` → `adr-context`)
- `.claude/skills/*` moved to `skills/*` -- any local references to `.claude/skills/` will break
- `.claude/agents/*` moved to `agents/*` -- any local references to `.claude/agents/` will break
- `compound-pr` output path changed from `docs/PR/` to `docs/changelog/$BRANCH_SLUG.md` (lowercase)
- `/orc:adr` no longer requires `slug phase-num` args -- accepts free-form topics, adds user review gates

## Migration

1. Install draw.io CLI: `brew install drawio`
2. Install `cli-anything-drawio` (required by `orc:drawio` agent for programmatic diagram construction)
3. Update any scripts or aliases referencing `.claude/agents/` or `.claude/skills/` to use root-level `agents/` and `skills/`
4. Replace `/orc:compound-docs` invocations with `/orc:compound-pr` (for PR descriptions) or `/orc:document` (for documentation)
5. Replace `/orc:orc-adr-context` with `/orc:adr-context` in any custom agent definitions or scripts
6. `/orc:adr` now accepts `"Prisma vs Drizzle"` style topics directly -- `slug phase-num` still works for plan-scoped use

## Testing

- `/orc:diagram` -- end-to-end: request parsing, agent spawn, `.drawio` creation, PNG export, visual verification
- `/orc:compound-diagram` -- full audit pipeline: Python scripts on generated diagrams, mechanical fixes, re-audit
- `/orc:compound-pr` -- research + synthesis + changelog generation on this branch
- `/orc:document` -- single-page doc generation with agent selection
- `/orc:install` -- setup wizard flow
- `/orc:adr` -- ADR creation with updated template paths
- Python scripts tested directly: `audit-diagrams.py`, `fix-diagrams.py`, `fix-overlaps.py` against `docs/diagrams/`

## Docs Updated
- [x] CLAUDE.md -- New; defines project structure, Bun runtime, hook wiring, safety constraints, parallel-agent directive
- [x] README.md -- Updated skill references, added new skills to index
- [x] ADR -- `docs/adr/` directory added; `skills/adr/templates/ADR.md` preserved
