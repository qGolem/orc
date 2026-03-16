# orc Skill Reference

> A visual guide to every orc plugin skill — what it does, when to use it, and how it flows.

The orc plugin organizes Claude Code into specialized skills for planning, building, analyzing, and documenting software. Each skill is a markdown file that gives Claude a structured workflow with specific tools and constraints. This page covers:

- [Quick reference](#quick-reference) — all 25 skills at a glance
- [Planning pipeline](#planning-pipeline) — turn a vision into phased plans
- [Implementation](#implementation) — execute plans with multi-agent teams
- [Analysis](#analysis) — map, review, and stress-test your codebase
- [Documentation](#documentation) — generate docs, diagrams, ADRs, and PR descriptions
- [Utilities](#utilities) — memory, setup, design, and conversation tools

**Tip:** Run `/orc:install` first to set up permissions and optional dependencies (draw.io, Exa, Ref).

***

## Quick reference

| Skill | Command | What it does | Duration |
| :---- | :------ | :----------- | :------- |
| **Spec** | `/orc:spec` | Full planning pipeline: vision → research → phased plans | 30-45 min |
| **Swarm** | `/orc:swarm` | Multi-agent implementation from a PLAN.md | 5 min + impl |
| **Map** | `/orc:map` | 16-document codebase analysis in 4 waves | 5-10 min |
| **Review** | `/orc:review` | 5-agent parallel code review | 2-5 min |
| **Stress Test** | `/orc:stress-test` | Adversarial plan testing with POC execution | 10-20 min |
| **Vibe Code** | `/orc:vibe-code` | Browser-automated UI iteration | 5-15 min |
| **Diagram** | `/orc:diagram` | Draw.io diagram from codebase analysis | 2-5 min |
| **Document** | `/orc:document` | Single-topic documentation page | 5-10 min |
| **ADR** | `/orc:adr` | Architectural decision record with research | 5-10 min |
| **Compound PR** | `/orc:compound-pr` | Research-backed PR description | 5-10 min |
| **Compound MD** | `/orc:compound-md` | CLAUDE.md improvement review | 3-5 min |
| **Compound Memory** | `/orc:compound-memory` | Extract patterns from current session | 2-3 min |
| **Phase Research** | `/orc:phase-research` | Research how to implement a specific phase | 3-5 min |
| **Design System** | `/orc:design-system` | Brand reference (read-only) | Instant |
| **Half Clone** | `/orc:half-clone` | Clone later half of conversation | Instant |
| **Install** | `/orc:install` | Setup wizard for the orc plugin | 2-3 min |

***

## Planning pipeline

The planning pipeline turns a rough idea into executable, phased plans. Six skills chain together sequentially, each producing artifacts that feed the next.

![Planning pipeline](./diagrams/skill-spec.png)

### Spec — the orchestrator

**Command:** `/orc:spec "build a user dashboard" my-dashboard`

Spec is the entry point. It chains five sub-skills in sequence, keeping interactive steps in your thread while forking exploration work into background agents.

| Step | Sub-skill | What happens | Output |
| :--- | :-------- | :----------- | :----- |
| 1 | `/orc:zed` | Conversational vision capture | `PROJECT.md` |
| 2 | `/orc:orc-discover` | Codebase pattern scan (forked) | `STATE.md` |
| 3 | `/orc:orc-research` | 4 parallel researchers + synthesis | `research/SUMMARY.md` |
| 4 | `/orc:orc-clarify` | 3 rounds of decision extraction | Updates to `PROJECT.md` |
| 5 | `/orc:orc-generate` | Team-based plan convergence | `ROADMAP.md` + `phases/*/PLAN.md` |

All artifacts land in `.claude/plans/{slug}/`.

### Zed — vision capture

![Zed flow](./diagrams/skill-zed.png)

Zed transforms your idea into a structured PROJECT.md through conversation. It opens with "walk me through the ideal experience," follows your energy, challenges vagueness, then validates understanding with visual previews before writing anything.

**When it asks questions:** Zed uses batched multi-select questions with visual previews (ASCII trees, tables, flow arrows). You pick which interpretations are correct rather than typing answers.

### Orc-Discover — codebase scan

![Discover flow](./diagrams/skill-orc-discover.png)

Runs forked (non-interactive). Scans your codebase for patterns relevant to the planned feature: naming conventions, API patterns, error handling, existing functionality that overlaps. Writes STATE.md with findings organized as integration maps with risk levels (H/M/L).

### Orc-Research — ecosystem research

![Research flow](./diagrams/skill-orc-research.png)

Spawns 4 parallel researchers (Stack, Features, Architecture, Pitfalls) that search the web for ecosystem context. A synthesis agent then merges their findings into `research/SUMMARY.md`. This prevents reinventing patterns that existing libraries handle well.

### Orc-Clarify — decision extraction

![Clarify flow](./diagrams/skill-orc-clarify.png)

Bridges vision and reality. Reads PROJECT.md and STATE.md, identifies conflicts (e.g., "you want X but the codebase uses Y"), and presents them as decision points with options and implications. Runs 3 times to progressively refine decisions. Challenges vague answers — "whatever you think" gets pushed back.

### Orc-Generate — plan generation

![Generate flow](./diagrams/skill-orc-generate.png)

Creates the ROADMAP.md (phase overview) and per-phase PLAN.md files. Uses team-based convergence: a planner agent drafts each plan, a checker agent verifies it against 9 quality dimensions, and an ADR sentinel checks for architectural drift. They iterate up to 3 rounds via SendMessage until the checker passes or you break the tie.

### Orc-Discuss — phase context gathering

![Discuss flow](./diagrams/skill-orc-discuss.png)

Interactive dialogue for a specific phase. Identifies "gray areas" (layout decisions, loading states, error recovery) and walks you through 4 questions per area with concrete options. Writes CONTEXT.md that enriches the phase plan with your implementation preferences.

***

## Implementation

### Swarm — multi-agent execution

**Command:** `/orc:swarm "implement phase 1"`

![Swarm flow](./diagrams/skill-swarm.png)

Swarm reads a PLAN.md and designs a team of executor-verifier pairs to implement it. It analyzes task dependencies (the `depends_on` DAG), partitions them into parallel chains, and writes a TEAM-PLAN.md for your approval.

| Component | Role | Coordination |
| :-------- | :--- | :----------- |
| **Executor** | Implements tasks sequentially, commits per task | Polls `VERIFIED-*.md` for upstream deps |
| **Verifier** | Checks implementation against plan must-haves | Sends gap reports back to executor |
| **Scout** | Pre-implementation codebase recon (on demand) | Writes `SCOUT.md` for executor |

**Caps:** Max 4 executor-verifier pairs, max 3 tasks per executor. Verification runs up to 3 rounds before escalating to you.

### Orc-Scout — codebase reconnaissance

![Scout flow](./diagrams/skill-orc-scout.png)

Runs forked when an executor needs codebase context. For each file the plan touches, it checks: existence, size, imports, importers, related tests, and dependency graph (via madge). Writes SCOUT.md with per-file analysis and cross-phase context from prior phases.

### Phase Research — implementation research

**Command:** `/orc:phase-research "my-project 2"`

![Phase Research flow](./diagrams/skill-phase-research.png)

Spawns an `orc-phase-researcher` agent in a fresh 200k context to research how to implement a specific phase. The agent reads all planning artifacts, searches the web for ecosystem patterns, and writes RESEARCH.md with sections: Standard Stack, Architecture Patterns, Don't Hand-Roll, Common Pitfalls, Code Examples.

***

## Analysis

### Map — codebase mapping

**Command:** `/orc:map` or `/orc:map "focus on auth layer"`

![Map flow](./diagrams/skill-map.png)

Deploys 16 specialized agents across 4 sequential waves to produce structured codebase documents in `.claude/context/`. Each wave builds on prior waves — later agents read earlier documents instead of re-exploring.

| Wave | Agents | Documents produced |
| :--- | :----- | :----------------- |
| 1 — Foundation | 3 | STACK, STRUCTURE, HISTORY |
| 2 — Architecture | 4 | ARCHITECTURE, CONVENTIONS, INTEGRATIONS, REPO |
| 3 — Deep analysis | 5 | PATTERNS, TYPES, TESTING, CODEMAP, UX-PATTERNS |
| 4 — Cross-cutting | 4 | BOUNDARIES, FLOWS, CONCERNS, TEST-QUALITY |

Wave 2+ agents can append addenda to prior-wave documents if they discover relevant information.

### Review — parallel code review

**Command:** `/orc:review`

![Review flow](./diagrams/skill-review.png)

Spawns 5 specialized reviewers in parallel, each examining different aspects of your changes:

| Reviewer | Focus |
| :------- | :---- |
| Code reviewer | CLAUDE.md compliance, code quality, style |
| Silent failure hunter | Empty catches, swallowed errors, missing logging |
| Test analyzer | Coverage gaps, brittle tests, missing edge cases |
| Type design analyzer | Type invariant strength, illegal state risks |
| Frontend verifier | Forms, interactions, visual regressions |

Findings are synthesized into Critical / Important / Suggestions tiers, presented in plan mode for your approval, then fixed in priority order.

### Stress Test — adversarial plan testing

**Command:** `/orc:stress-test "my-project 1"`

![Stress Test flow](./diagrams/skill-stress-test.png)

Decomposes a plan into testable claims (decisions, assumptions, dependencies, interfaces, ordering), then sends parallel agents to verify each claim via web search. Unverifiable claims get POC specs — minimal code experiments you approve before execution. Results are walked through one-by-one, and approved changes are applied directly to the plan files.

***

## Documentation

### Document — topic documentation

**Command:** `/orc:document "how the hook system works"`

![Document flow](./diagrams/skill-document.png)

Spawns 3-5 topic-adaptive agents (always includes an Explore agent for codebase grounding), collects their findings, and synthesizes a single documentation page following Claude Code doc style. Optionally generates draw.io diagrams. Updates `docs/MAP.md` index.

### Diagram — draw.io generation

**Command:** `/orc:diagram "architecture"`

![Diagram flow](./diagrams/skill-diagram.png)

Checks prerequisites (cli-anything-drawio), checks for existing diagrams (offers update/create/re-export), gathers codebase context, then spawns a drawio agent. The agent explores actual code to build accurate diagrams with explicit anchors and waypoints. Output is verified visually — overlaps and crossing edges are fixed before finishing.

**Output:** `docs/diagrams/{slug}.drawio` + `docs/diagrams/{slug}.png`

### ADR — architectural decision records

**Command:** `/orc:adr "my-project 1"`

![ADR flow](./diagrams/skill-adr.png)

Extracts research questions from a phase's PLAN.md, then spawns 4 parallel research agents (web search, Twitter/KOLs, GitHub repos, official docs). Synthesizes findings into 1-3 ADR files in `docs/adr/` following the project's ADR template.

### Compound PR — PR description pipeline

**Command:** `/orc:compound-pr` or `/orc:compound-pr main`

![Compound PR flow](./diagrams/skill-compound-pr.png)

Analyzes your branch changes with 7 parallel research agents (codebase context, UI verification, build check, dependency map, test analysis, type analysis, code review), asks you for context (why, user stories, breaking changes, testing), checks doc staleness, then synthesizes everything into a review-ready PR description and triaged fix plan.

**Output:** `docs/CHANGELOG/{branch}.md` + `docs/CHANGELOG/{branch}-fix-plan.md`

### Compound MD — CLAUDE.md review

**Command:** `/orc:compound-md`

![Compound MD flow](./diagrams/skill-compound-md.png)

Reads your 15-20 most recent conversations, spawns 6-8 parallel analysis agents to find patterns that should be CLAUDE.md rules, filters by universality score (discards niche findings), then walks you through each candidate one-by-one with diff previews. You accept, edit, or skip each suggestion.

***

## Utilities

### Compound Memory — session pattern extraction

**Command:** `/orc:compound-memory`

![Compound Memory flow](./diagrams/skill-compound-memory.png)

Extracts the current session's conversation, analyzes it for reusable patterns (error resolution paths, debugging decision trees, architecture seams), drafts them as memory files, deduplicates against existing memories, self-evaluates quality, then presents each for your approval before saving.

### Vibe Code — browser-automated UI iteration

**Command:** `/orc:vibe-code "dashboard page"`

![Design flow](./diagrams/skill-design.png)

Three-phase UI workflow: (0) analyze current state with screenshots and brand tokens, (1) spawn parallel design-iterator agents that each fix ONE visual issue per iteration, (2) verify with frontend-verifier agent across viewports and interactive states.

### Design System — brand reference

**Command:** `/orc:design-system`

Static reference page. Displays brand tokens: colors, typography, borders, layout patterns, and shared component library. No execution flow — read-only lookup for design skills.

### Half Clone — conversation splitting

**Command:** `/orc:half-clone`

![Half Clone flow](./diagrams/skill-half-clone.png)

Clones the later half of your current conversation into a new session, discarding earlier context. Uses a shell script that counts clean user messages, calculates the halfway point, generates a new session UUID, and writes the cloned conversation to your history. Access the clone via `claude -r`.

### Install — setup wizard

**Command:** `/orc:install`

![Install flow](./diagrams/skill-install.png)

Interactive setup: verifies Claude Code is installed, detects plugin context, grants script permissions one-by-one, then offers optional dependency installation (draw.io diagrams, Exa search, Ref docs, agent-browser). Ends with a tutorial option (quick overview, interactive walkthrough, or skip).

### Orc-ADR-Context — ADR loader

**Command:** (internal — called by compound-pr)

![ADR Context flow](./diagrams/skill-orc-adr-context.png)

Runs forked. Scans `docs/adr/` for existing ADRs, extracts titles and status, filters by keyword relevance to the current task, and returns a summary of applicable architectural constraints. Used by compound-pr before research agents to ground analysis in existing decisions.

***

## Data flow

All skills communicate through markdown files — documents are the API contract.

```
PROJECT.md ──→ STATE.md ──→ research/SUMMARY.md ──→ ROADMAP.md ──→ PLAN.md
     ↑                                                                  │
     │ orc-clarify updates                                              ↓
     └──────────────────────────────────── PROGRESS.md ──→ VERIFIED.md

CONTEXT.md ──→ RESEARCH.md ──→ PLAN.md (phase-level enrichment)
```

| Artifact | Created by | Consumed by | Mutated? |
| :------- | :--------- | :---------- | :------- |
| `PROJECT.md` | zed | discover, research, clarify, generate | Yes (clarify updates) |
| `STATE.md` | orc-discover | clarify, generate, planner | No |
| `research/SUMMARY.md` | orc-research | generate | No |
| `ROADMAP.md` | orc-generate | discuss, scout, swarm, phase-research | No |
| `PLAN.md` | orc-planner | executor, verifier, swarm | Yes (checker feedback) |
| `CONTEXT.md` | orc-discuss | phase-researcher, planner | No |
| `RESEARCH.md` | orc-phase-researcher | planner | No |
| `SCOUT.md` | orc-scout | executor | No |
| `PROGRESS-*.md` | executor | verifier, lead | Yes (task completion) |
| `VERIFIED-*.md` | verifier | downstream executor | No (write-once sentinel) |
| Context docs (16) | map agents | generate, planner, review | Yes (wave 2+ addenda) |
| `docs/CHANGELOG/*.md` | compound-pr | user (for PR) | Yes (user revisions) |
| `docs/adr/ADR*.md` | adr | adr-sentinel, compound-pr | No |

***

## See also

- [CODEMAP.md](./../.claude/context/CODEMAP.md) — full module dependency graph with fan-in/fan-out analysis
- [FLOWS.md](./../.claude/context/FLOWS.md) — detailed execution flow diagrams with file:line references
- [ARCHITECTURE.md](./../.claude/context/ARCHITECTURE.md) — system architecture patterns
