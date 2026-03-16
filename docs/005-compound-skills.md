# Compound Skills

> Multi-phase pipelines that combine research agents, synthesis agents, and user review loops — PR descriptions, diagram quality audits, CLAUDE.md improvements, and session memory extraction.

Four compound skills share a common architecture: spawn multiple agents to gather data, synthesize findings, and walk the user through results. They differ in what they analyze (git diffs, draw.io XML, conversation transcripts) and what they produce (changelogs, fixed diagrams, CLAUDE.md edits, memory files). This page covers:

- [Compare the four skills](#compare-the-four-skills) — inputs, agent counts, outputs
- [Describe PRs with /orc:compound-pr](#describe-prs) — 7 research agents + synthesis agents
- [Audit diagrams with /orc:compound-diagram](#audit-diagrams) — Python scripts + agent escalation
- [Improve CLAUDE.md with /orc:compound-md](#improve-claudemd) — multi-session transcript analysis
- [Extract session patterns with /orc:compound-memory](#extract-session-patterns) — current-session pattern crystallization
- [Troubleshoot common issues](#troubleshoot-common-issues)

**Tip:** For standalone analysis skills (map, review, stress-test, document, diagram, adr), see [Code Analysis & Quality](./004-code-analysis.md).

***

## Compare the four skills

| Skill | Input | Agents | Output |
| :---- | :---- | :----- | :----- |
| **compound-pr** | Git diff | 7 research + 2-3 synthesis | `docs/CHANGELOG/$BRANCH_SLUG.md` + fix plan |
| **compound-diagram** | `.drawio` files | 1 per diagram | Fixed `.drawio` + re-exported `.png` |
| **compound-md** | 15-20 past sessions | 6-8 Sonnet subagents | Edits to CLAUDE.md |
| **compound-memory** | Current session | 0 (orchestrator only) | Memory files in `$MEMORY_DIR/` |

|                      | compound-pr                | compound-diagram           | compound-md                | compound-memory            |
| :------------------- | :------------------------- | :------------------------- | :------------------------- | :------------------------- |
| **Pattern**          | Research → synthesis       | Audit → mechanical fix → agent fix | JSONL extract → score → walkthrough | JSONL extract → rubric → approve |
| **Primary worker**   | Parallel agents            | Python scripts + agent     | Sonnet subagents           | Orchestrator itself        |
| **User gates**       | Context fill + review + fix plan | Scope decision       | One-by-one approval        | One-by-one approval        |
| **External access**  | No                         | No                         | No                         | No                         |

***

## Describe PRs

![compound-pr skill flow](./diagrams/skill-compound-pr.png)

The `/orc:compound-pr` skill is the most complex compound pipeline. It runs 7 research agents, fills context gaps with user input, checks for stale docs, then spawns 2-3 synthesis agents to produce a PR description and a separate fix plan.

```bash
/orc:compound-pr          # Diff against main
/orc:compound-pr develop  # Diff against develop
```

### Two-phase agent architecture

**Phase 1: Research (7 parallel agents)**

| Agent | Output | Condition |
| :---- | :----- | :-------- |
| `orc:repo-research-analyst` | `codebase-context.md` | Always |
| `orc:frontend-verifier` | `ui-verification.md` + screenshots | If diff touches `.tsx/.jsx/.css/.html` |
| `orc:build-error-resolver` | `build-report.md` + fixed source | Always |
| `orc:codemap-generator` | `codemap.md` | Always |
| `orc:test-analyzer` | `test-analysis.md` | Always |
| `orc:type-design-analyzer` | `type-analysis.md` | Always |
| `orc:code-reviewer` | `code-review.md` | Always |

Research files land in `docs/CHANGELOG/.research/$BRANCH_SLUG/` (gitignored).

**Phase 2: Synthesis (2-3 agents)**

| Agent | Reads | Writes |
| :---- | :---- | :----- |
| PR Description | codebase-context + codemap + user answers | `docs/CHANGELOG/$BRANCH_SLUG.md` |
| Fix Plan (`Plan` subagent) | test + type + code-review + build reports | `docs/CHANGELOG/$BRANCH_SLUG-fix-plan.md` |
| UX Detail (conditional) | ui-verification + screenshots | Appends to PR description |

Between phases, the orchestrator fills context gaps via AskUserQuestion (why, user stories, breaking changes, testing) and checks CLAUDE.md, README.md, and ADRs for staleness.

### Fix plan triage

| Bucket | Description | Examples |
| :----- | :---------- | :------- |
| **Fixable** | Code issues that can be fixed directly | Hook bugs, stale references, broken links |
| **User action** | Decisions only the user can make | Delete ambiguous files, choose approach |
| **Out of scope** | Valid findings for a separate PR | Major refactors, new test infrastructure |

***

## Audit diagrams

The `/orc:compound-diagram` skill audits and fixes draw.io diagram quality. It uses Python scripts for programmatic XML analysis, applies mechanical fixes first, then spawns agents for remaining judgment calls.

```bash
/orc:compound-diagram                                    # Audit all diagrams
/orc:compound-diagram docs/diagrams/auth-flow.drawio     # Specific diagram
/orc:compound-diagram "fix edge routing"                  # Fix-only mode
/orc:compound-diagram "verify all diagrams"               # Verify-only mode
```

### Three-tier fix strategy

| Tier | Method | Handles |
| :--- | :----- | :------ |
| **Programmatic audit** | `audit-diagrams.py` | Detect unanchored edges, edge-through-shape, overlapping shapes, bidirectional overlap, self-loops |
| **Mechanical fixes** | `fix-diagrams.py` + `fix-overlaps.py` | Add anchors, convert edge styles, push overlapping shapes apart |
| **Agent fixes** | `orc:drawio` agents (1 per diagram) | Waypoint routing, complex overlap resolution, logic drift from source code |

### Severity classification

| Severity | Threshold | Action |
| :------- | :-------- | :----- |
| **Critical** | >5 errors | Fix required |
| **Moderate** | 1-5 errors or >5 warnings | Fix recommended |
| **Clean** | 0 errors and <=5 warnings | No action needed |

**What makes it unique:** The only skill where Python scripts are the primary workers and agents are the escalation path. Maximum 3 fix iterations per diagram before flagging for manual review.

***

## Improve CLAUDE.md

![compound-md skill flow](./diagrams/skill-compound-md.png)

The `/orc:compound-md` skill analyzes 15-20 recent conversation transcripts to find improvements for CLAUDE.md files. It uses jq to extract JSONL logs, parallel Sonnet subagents to analyze them, and walks the user through filtered findings one by one.

```bash
/orc:compound-md
```

### How it works

1. **Extract transcripts** — jq filter extracts USER/ASSISTANT/TOOL messages from `~/.claude/projects/` JSONL files. Skips current session. Writes filter to file first (avoids zsh `!=` history expansion)
2. **Batch and analyze** — 6-8 parallel Sonnet subagents, each reading global + local CLAUDE.md plus a batch of conversations. Each returns findings with universality score (1-5) and frequency
3. **Filter ruthlessly** — Discard universality < 3, frequency=1 unless universality >= 4, duplicates of existing rules, things derivable from code/git, session-specific debugging artifacts
4. **Walk through** — Present findings one at a time via AskUserQuestion: Accept / Edit / Skip / Stop. Apply edits only on explicit Accept

**Warning:** CLAUDE.md is loaded into every context. Every line has a token cost. Only add rules that will prevent bugs or waste in virtually every future session.

***

## Extract session patterns

![compound-memory skill flow](./diagrams/skill-compound-memory.png)

The `/orc:compound-memory` skill extracts non-trivial patterns from the current session and saves them as individual memory files with frontmatter.

```bash
/orc:compound-memory
```

### How it works

1. **Extract current session** — jq filter on the most recent JSONL file (opposite of compound-md which skips current)
2. **Analyze for patterns** — Look for error resolution paths, debugging decision trees, architecture seams, workaround branches. If nothing qualifies: "Nothing worth saving"
3. **Draft as decision tree** — Not prose summaries. Tree-structured patterns with branches, seams, and pitfalls
4. **Dedup check** — Glob existing memory files, skip if already covered
5. **Self-evaluate** — 5-dimension rubric (Specificity, Actionability, Scope Fit, Non-redundancy, Coverage). All must score >= 4/5. One re-draft allowed
6. **Present** — AskUserQuestion per pattern: Save / Skip. Only write on explicit approval
7. **Write** — Individual file to `$MEMORY_DIR/{type}_{kebab-topic}.md` + update MEMORY.md index (200-line cap)

**What makes it unique:** The only skill with `disable-model-invocation: true` (cannot be auto-triggered). Zero agents spawned — the orchestrator does all analysis itself. Lightest-weight compound skill.

***

## Troubleshoot common issues

| Issue | Cause | Solution |
| :---- | :---- | :------- |
| compound-diagram audit finds 0 issues | Diagrams already clean, or script not detecting all patterns | Check `docs/diagrams/*.drawio` manually; verify audit script exists |
| compound-md finds nothing | Fewer than 2 JSONL files, or all findings below threshold | Need more conversation history; check universality threshold |
| compound-memory says "nothing worth saving" | Session was trivial (no debugging, architecture decisions, or workarounds) | Expected for simple sessions; only meaningful patterns are saved |
| compound-pr research files persist | User chose "Keep all" at cleanup step | Run `/orc:compound-pr` again or manually `rm -rf docs/CHANGELOG/.research/` |

***

## See also

- [Code Analysis & Quality](./004-code-analysis.md) — Standalone skills: map, review, stress-test, document, diagram, adr
- [Planning Pipeline](./002-planning-pipeline-deep-dive.md) — The skills that produce plans documented by compound-pr
- [Implementation Skills](./003-implementation.md) — Executor and verifier agents
- [orc Skill Reference](./001-orc-skill-reference.md) — Quick-reference for all skills with flow diagrams
