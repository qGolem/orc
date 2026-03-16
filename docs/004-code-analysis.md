# Code Analysis & Quality

> Analyze, document, and diagram your codebase — three standalone skills covering codebase mapping, documentation generation, and diagram creation.

Three user-invocable skills handle codebase analysis and documentation. Map is **generative** (produces context docs), document is **narrative** (writes doc pages), and diagram is **visual** (creates draw.io assets). This page covers:

- [Map your codebase with /orc:map](#map-your-codebase) — 4-wave, 16-agent analysis producing `.claude/context/`
- [Generate doc pages with /orc:document](#generate-doc-pages) — topic-adaptive research agents + orchestrator synthesis
- [Create diagrams with /orc:diagram](#create-diagrams) — draw.io generation via orc:drawio agent
- [Troubleshoot common issues](#troubleshoot-common-issues)

**Tip:** For code review and stress testing, see [Setup & Utilities](./006-setup-and-utilities.md). For compound multi-phase pipelines, see [Compound Skills](./005-compound-skills.md). For planning and implementation, see [Planning Pipeline](./002-planning-pipeline-deep-dive.md) and [Implementation Skills](./003-implementation.md).

***

## Map your codebase

![map skill flow](./diagrams/skill-map.png)

The `/orc:map` skill deploys 16 specialized agents across 4 sequential waves, each building on prior-wave output. Later agents read earlier documents instead of re-exploring the same ground — eliminating duplication and producing focused, non-overlapping output.

```bash
/orc:map                          # Map entire codebase
/orc:map "focus on the auth layer" # Shaped mapping with focus hint
```

### Wave architecture

| Wave | Agents | Documents produced | Reads from |
| :--- | :----- | :----------------- | :--------- |
| **Wave 1 — Foundation** | 3 parallel | STACK.md, STRUCTURE.md, HISTORY.md | Nothing (discovery) |
| **Wave 2 — Architecture** | 4 parallel | ARCHITECTURE.md, CONVENTIONS.md, INTEGRATIONS.md, REPO.md | Wave 1 docs |
| **Wave 3 — Deep Analysis** | 5 parallel | PATTERNS.md, TYPES.md, TESTING.md, CODEMAP.md, UX-PATTERNS.md | Waves 1+2 |
| **Wave 4 — Cross-Cutting** | 4 parallel | BOUNDARIES.md, FLOWS.md, CONCERNS.md, TEST-QUALITY.md | All prior |

Each wave waits for the prior wave to complete (verified via `ls -la` file-existence check) before launching. Within each wave, all agents run in parallel via `Task` with `run_in_background=true`.

### Agent types used

| Agent type | Instances | Waves | Focus |
| :--------- | :-------- | :---- | :---- |
| `orc:orc-codebase-mapper` | 10 | 1-4 | General-purpose codebase exploration |
| `orc:git-history-analyzer` | 1 | 1 | Git evolution, contributor domains, hotspots |
| `orc:repo-research-analyst` | 1 | 2 | CI/CD, contribution guidelines, branch strategy |
| `orc:pattern-recognition-specialist` | 1 | 3 | Design patterns, anti-patterns, duplication |
| `orc:type-design-analyzer` | 1 | 3 | Type invariant strength (4 dimensions, rated 1-10) |
| `orc:codemap-generator` | 1 | 3 | Module dependency graph, circular deps, fan-in/out |
| `orc:test-analyzer` | 1 | 4 | Behavioral coverage gaps, brittleness |

### Three mechanisms that make waves work

**1. Document dependency chain.** Wave 2 agents read Wave 1 docs before exploring. Each agent prompt includes explicit instructions like: "Before exploring, read these documents from prior waves: `.claude/context/STRUCTURE.md`, `.claude/context/STACK.md`"

**2. Upstream enrichment.** Later-wave agents can append findings to earlier-wave documents under `## Addendum from [focus]` headings. A Wave 3 patterns agent might add a convention it discovered to CONVENTIONS.md. The rule: append only, never delete or rewrite existing content.

**3. Deduplication directives.** Each agent is told what NOT to document. ARCHITECTURE.md's instructions say: "DO NOT DOCUMENT: Directory layout (see STRUCTURE.md), Technology listing (see STACK.md)." Without waves, deduplication is impossible because agents cannot reference documents that don't yet exist.

### Document constraints

- **Max 200 lines per document** — tables over prose, examples over explanations
- **Always include file paths** — formatted with backticks for direct navigation
- **Reference, don't repeat** — "See STACK.md" instead of re-describing dependencies
- **CONCERNS.md is the only document with recommendations** — all others identify issues but defer fixes there

### When to use map

| Scenario | Action |
| :------- | :----- |
| Brownfield project before planning | Run `/orc:map` first to understand existing code |
| After significant changes | Refresh with `/orc:map` (choose "Refresh" when prompted) |
| Onboarding to unfamiliar codebase | Run to get structured understanding |
| Greenfield with no code | Skip — nothing to map |

***

## Generate doc pages

![document skill flow](./diagrams/skill-document.png)

The `/orc:document` skill spawns 3-5 research agents selected from a pool of 14 agent types based on topic fit, then synthesizes findings into a single documentation page.

```bash
/orc:document "how the hook system works"
```

### How it works

1. **Parse topic** — Derive slug, check for collisions with existing docs, auto-increment number
2. **Select agents** — Pick 3-5 from the pool (always at least 1 Explore agent). Present selection table with justification
3. **Spawn in parallel** — All agents in a single turn with `run_in_background=true`. Each returns analysis text
4. **Synthesize** — Orchestrator writes the doc directly (no synthesis agent) following the Claude Code doc style guide
5. **Generate diagrams** — Optionally spawn `orc:drawio` agent if topic warrants visuals. Reuses existing diagrams when available
6. **Review** — Present preview via AskUserQuestion. Loop until user approves
7. **Update index** — Add entry to `docs/MAP.md`

### Agent pool

| Agent type | Best for |
| :--------- | :------- |
| `Explore` | Any topic — deep codebase search |
| `orc:repo-research-analyst` | Structure, conventions, onboarding |
| `orc:codemap-generator` | Dependency maps, module graphs |
| `orc:code-reviewer` | Quality, patterns, risks |
| `claude-code-guide` | Claude Code features, tools, API |
| `orc:pattern-recognition-specialist` | Design patterns, anti-patterns |
| `orc:spec-flow-analyzer` | User flow completeness |
| `orc:drawio` | Architecture and flow diagrams |

**What makes it unique:** Dynamic agent selection — the only skill where agent count and composition vary at runtime based on topic analysis.

***

## Create diagrams

![diagram skill flow](./diagrams/skill-diagram.png)

The `/orc:diagram` skill generates draw.io diagrams from codebase exploration. It checks prerequisites, reuses existing diagrams when available, spawns a single `orc:drawio` agent, and verifies the output visually.

```bash
/orc:diagram "architecture"           # Architecture overview
/orc:diagram "vote submission flow"   # Execution flow
/orc:diagram "package dependencies"   # Dependency graph
```

### Diagram types

| Type keyword | Canvas | Template |
| :----------- | :----- | :------- |
| `architecture` | 1600x1000 | 3-tier layered (apps/packages/infra) |
| `flow`, `lifecycle`, `sequence` | 1200x1800 | Swim lane flowchart |
| `dependency`, `packages` | 1200x800 | Package DAG |
| `seams`, `boundaries` | 1400x800 | Interface boundary diagram |

### How it works

1. **Check prerequisites** — Verify `cli-anything-drawio` is installed. If missing: "Run `/orc:install` and select draw.io diagrams"
2. **Check existing** — If a matching `.drawio` exists, offer: Update / Create new / Just re-export PNGs
3. **Gather context** — Read `.claude/context/` files relevant to diagram type
4. **Generate** — Spawn `orc:drawio` agent with type, focus, and context. Agent uses `cli-anything-drawio` CLI for programmatic creation
5. **Verify** — Read exported PNG. Check for label overlaps, edge crossings, missing anchors. Fix directly if issues found
6. **Present** — Show diagram to user with file paths

**Warning:** Never rely on draw.io auto-routing. Programmatic diagrams need explicit `exitX/exitY` and `entryX/entryY` anchor points on every edge, plus waypoints to route around obstacles.

***

## Troubleshoot common issues

| Issue | Cause | Solution |
| :---- | :---- | :------- |
| Map agent produces empty document | Agent failed or codebase has no relevant content | Check `ls -la .claude/context/` after each wave; re-run map for missing docs |
| Map documents exceed 200 lines | Agent wrote too verbosely | Manual trim; prefer tables over prose |
| Diagram skill says "NOT FOUND" | `cli-anything-drawio` not installed | Run `/orc:install` and select "draw.io diagrams" |
| Document agents produce overlapping content | Topic too broad for the selected agents | Use a more focused topic prompt; or increase agent count for better coverage |

***

## See also

- [Compound Skills](./005-compound-skills.md) — Multi-phase pipelines: compound-pr, compound-diagram, compound-md, compound-memory
- [Planning Pipeline](./002-planning-pipeline-deep-dive.md) — The skills that produce plans consumed by stress-test
- [Implementation Skills](./003-implementation.md) — The skills that consume map's context documents
- [orc Skill Reference](./001-orc-skill-reference.md) — Quick-reference for all skills with flow diagrams
