# Setup & Utilities

> Set up the orc plugin, review code, stress-test plans, manage conversation tokens, and research architectural decisions.

Five utility and quality skills that work standalone — no pipeline context required. This page covers:

- [Set up the plugin with /orc:install](#set-up-the-plugin) — permissions, dependencies, guided tour
- [Review changes with /orc:review](#review-changes) — 5 parallel agents with plan-mode approval
- [Stress-test plans with /orc:stress-test](#stress-test-plans) — adversarial verification with real POC execution
- [Manage tokens with /orc:half-clone](#manage-tokens-with-half-clone) — clone conversation halves
- [Research decisions with /orc:adr](#research-decisions) — 4-channel web research into ADRs

**Tip:** For pipeline-oriented skills, see [Planning Pipeline](./002-planning-pipeline-deep-dive.md), [Implementation Skills](./003-implementation.md), [Code Analysis](./004-code-analysis.md), and [Compound Skills](./005-compound-skills.md).

***

## Set up the plugin

![install skill flow](./diagrams/skill-install.png)

The `/orc:install` skill is an interactive setup wizard that walks through permissions, optional dependencies, and a guided tour of all commands.

```bash
/orc:install
```

### Step-by-step setup flow

1. **Verify Claude Code** — Check version, warn if < 1.0.33
2. **Detect context** — Plugin repo (developer) vs consumer project (user)
3. **Script permissions** — For each `.sh` script found, present an AskUserQuestion with ASCII execution flow diagram and grant/skip options
4. **Optional dependencies** — User selects from multiSelect list, then guided through each setup
5. **Tutorial** — Quick overview (command reference table), interactive walkthrough (group-by-group tour), or skip

### Optional dependencies

| Dependency | What it enables | Requirements |
| :--------- | :-------------- | :----------- |
| **draw.io diagrams** | `/orc:diagram`, `/orc:compound-diagram` | Python 3.10+, cli-anything-drawio, draw.io desktop |
| **Exa search** | Code context search for research agents | API key from exa.ai |
| **Ref docs** | Public documentation search | Free, no API key |
| **agent-browser** | Browser automation for frontend verification | `npm install -g agent-browser` |
| **Diagram quality audit** | `/orc:compound-diagram` Python scripts | Python 3.9+ (stdlib only) |

### MCP server configuration

Install guides users to add MCP servers to `~/.claude/settings.json`:

```json
{
  "mcpServers": {
    "exa": {
      "command": "npx",
      "args": ["-y", "exa-mcp-server"],
      "env": { "EXA_API_KEY": "your-key-here" }
    },
    "Ref": {
      "command": "npx",
      "args": ["-y", "ref-mcp-server"]
    }
  }
}
```

### Draw.io setup

The draw.io dependency requires three components:

1. **CLI-Anything** — `git clone https://github.com/HKUDS/CLI-Anything.git ~/git/CLI-Anything`
2. **cli-anything-drawio** — `pip install -e ~/git/CLI-Anything/drawio/agent-harness`
3. **draw.io desktop** — `brew install --cask drawio` (macOS)

| Problem | Fix |
| :------ | :-- |
| `command not found: cli-anything-drawio` | Re-run `pip install -e ~/git/CLI-Anything/drawio/agent-harness` |
| `command not found: drawio` | `brew install --cask drawio` (macOS) |
| `pip install` fails with permissions | Use `pip install --user -e ...` |
| Python version < 3.10 | `brew install python@3.12` then retry with `pip3` |
| Export says "draw.io CLI not found" | Install draw.io desktop app |

### Tutorial options

After setup, install offers three tour modes:

| Option | What you get |
| :----- | :----------- |
| **Quick overview** | One-page command reference table with all `/orc:*` commands grouped by category |
| **Interactive walkthrough** | Group-by-group tour (Planning, Analysis, Implementation, Quality, Documentation) with examples |
| **Skip** | Minimal next-steps: start with `/orc:map` or `/orc:spec` |

***

## Review changes

![review skill flow](./diagrams/skill-review.png)

The `/orc:review` skill launches 5 specialized agents in parallel on the same diff, synthesizes findings into a severity-sorted plan, and implements approved fixes.

```bash
/orc:review              # Unstaged changes (git diff)
/orc:review staged       # Staged changes (git diff --cached)
/orc:review HEAD         # Last commit (git show HEAD)
/orc:review src/auth.ts  # Specific files
/orc:review feature-branch # Branch changes vs main
```

### The 5 review agents

All launched in a **single message** for maximum parallelism:

| Agent | Focus | Severity output |
| :---- | :---- | :-------------- |
| `orc:code-reviewer` | CLAUDE.md compliance, bugs, quality | Confidence >= 80% issues only |
| `orc:silent-failure-hunter` | Error handling, silent failures | CRITICAL / HIGH / MEDIUM |
| `orc:test-analyzer` | Test coverage gaps, edge cases | Gap criticality rated 1-10 |
| `orc:type-design-analyzer` | Type invariants, encapsulation | 4 dimensions rated 1-10 |
| `orc:frontend-verifier` | UI verification via browser automation | Broken flows, visual regressions |

### Review flow

1. **Enter plan mode** — `EnterPlanMode` transitions to read-only exploration
2. **Determine scope** — Parse `$ARGUMENTS` to select the right `git diff` variant
3. **Launch 5 agents** — All receive the full diff output in parallel
4. **Synthesize** — Merge findings into a plan with Critical / Important / Suggestions tiers
5. **Exit plan mode** — Present findings for user approval
6. **Implement fixes** — After approval: Critical first, Important second, Suggestions only if requested

### Plan output format

```markdown
# Code Review: unstaged changes

## Summary
| Agent | Status | Issues |
| code-reviewer | done | 2 critical, 1 important |
| silent-failure-hunter | done | 0 critical, 1 high |
| ... | | |

## Critical Issues (will fix)
- [ ] **File**: `src/auth.ts:45`
  **Issue**: Unvalidated user input in SQL query
  **Fix**: Use parameterized query

## Important Issues (will fix)
...

## Suggestions (optional, user decides)
...
```

**Warning:** Never skip the frontend-verifier based on file types in the diff. Backend API changes (routes, middleware, auth, state) can break frontend functionality even when no frontend files changed. Only skip if the user explicitly passes `--no-ui` or changes are purely documentation/CI.

### Skip flags

| Flag | Skips |
| :--- | :---- |
| `--no-tests` | test-analyzer |
| `--no-types` | type-design-analyzer |
| `--no-ui` | frontend-verifier |

Do NOT skip agents based on your own judgment — the user knows their system better.

***

## Stress-test plans

![stress-test skill flow](./diagrams/skill-stress-test.png)

The `/orc:stress-test` skill is an adversarial reviewer. It decomposes plans into verifiable claims, searches for evidence, executes real POC code to test assumptions, and walks through findings one by one for user approval.

```bash
/orc:stress-test my-app           # All phases of an orc plan
/orc:stress-test my-app 2         # Phase 2 only
/orc:stress-test path/to/plan.md  # Any plan file
# Or invoke with no args when plan is in conversation context
```

### Three operating modes

| Mode | Trigger | Reads |
| :--- | :------ | :---- |
| **Orc mode** | Slug (+ optional phase num) | PROJECT.md, ROADMAP.md, STATE.md, PLAN.md files |
| **File mode** | Path containing `/` or ending in `.md` | The file directly |
| **Conversation mode** | No args, no `.claude/plans/` | Plan from conversation context |

### Six-phase workflow

**Phase 1: Extract & Decompose** — Break the plan into 5 claim types:

| Claim type | What to look for |
| :--------- | :--------------- |
| **Decisions** | Concrete technical choices (library, pattern, protocol, data model) |
| **Assumptions** | Facts stated but not verified ("library X supports Y") |
| **Dependencies** | External reliances (APIs, packages, services, OS features) |
| **Interfaces** | Component boundaries where things can go wrong |
| **Ordering** | Implicit sequencing — what must happen before what |

**Phase 2: Verify via Search** — Launch parallel sub-agents, each verifying one claim using WebSearch and WebFetch. The guiding question: **"How do we know this works?"** Don't reason from memory — go verify.

**Phase 3: Identify POC Needs** — Separate findings into "Resolved by search" (with sources) and "Needs hands-on testing." For each POC, draft a minimal spec with: what to test, why it matters, concrete steps, and expected time (trivial/small/significant).

**Phase 4: Get User Approval** — Present POCs via AskUserQuestion grouped by risk. User chooses which to run, skip, or modify. **No POCs run without approval.**

**Phase 5: Execute POCs** — Run approved POCs in parallel via Task sub-agents. All work in `.poc-stress-test/` with subdirectories per POC. Each agent: creates directory, writes minimal test code, runs it, reports confirmed/disproved/inconclusive with raw output as evidence.

**Phase 6: Walk Through Findings** — Present each finding one at a time via AskUserQuestion. User approves, modifies, or rejects each recommendation individually. Then apply approved changes to the appropriate plan files and write `STRESS-TEST.md`.

### STRESS-TEST.md artifact

```markdown
# Stress Test Results
_Tested: 2026-03-15_
_Scope: phase 2_

## Confirmed
- WebSocket library supports 10k concurrent: [link to benchmark]

## Disproved
- CRDT library handles nested objects: fails on arrays → switched to Y-Doc

## Inconclusive
- Cold start under 200ms: varied 180-350ms across 5 runs

## POCs Run
- crdt-compat: disproved — nested array merge fails silently
- ws-scale: confirmed — 12k connections sustained for 60s

## Risks Accepted
- Redis cluster failover: user chose to accept risk
```

***

## Manage tokens with half-clone

![half-clone skill flow](./diagrams/skill-half-clone.png)

The `/orc:half-clone` skill clones the later half of a conversation into a new session, discarding earlier context to free tokens.

```bash
/orc:half-clone
```

### How it works

1. Get session ID and project path from `~/.claude/history.jsonl`
2. Preview the conversation to verify the right session
3. Run the bundled script: `scripts/half-clone-conversation.sh <session-id> <project-path>`
4. Access the half-cloned conversation with `claude -r` — look for `[HALF-CLONE timestamp]`

### What the script does (575 lines of bash)

The script performs a single-pass awk transformation:

- Counts clean user messages, calculates halfway point
- Skips the first N lines (earlier context)
- Remaps all session/message UUIDs to new values
- Strips `thinking` and `redacted_thinking` blocks
- Halves token counts (input_tokens, cache_read_input_tokens)
- Tags first kept message with `[HALF-CLONE timestamp]`
- Writes new `.jsonl` file + appends to `~/.claude/history.jsonl`

**Safe operation:** Reads original file, writes a new one. No destructive operations on the source conversation.

### When to use it

| Scenario | Action |
| :------- | :----- |
| Context window filling up during long session | Run `/orc:half-clone`, then `claude -r` to continue in the cloned session |
| Multi-phase implementation spanning many turns | Clone between phases to start fresh with recent context |
| Conversation has heavy tool output from early exploration | Clone to shed the exploration context while keeping implementation work |

### Tool restrictions

Half-clone has the tightest Bash allowlist of any skill — exactly three command prefixes:

```yaml
allowed-tools:
  - Bash(tail:*)
  - Bash(jq:*)
  - Bash(scripts/half-clone-conversation.sh:*)
```

This ensures the skill can only read history, parse JSON, and run its bundled script — nothing else.

***

## Research decisions

![adr skill flow](./diagrams/skill-adr.png)

The `/orc:adr` skill researches architectural decisions using 4 parallel agents with different search strategies, then synthesizes findings into evidence-backed ADRs.

```bash
/orc:adr my-dashboard 2    # Research decisions for phase 2
```

### Four research channels

| Agent | Focus | Tools | Queries like |
| :---- | :---- | :---- | :----------- |
| **Web Search** | Articles, blogs, tutorials | WebSearch | `"[topic] best practices 2025"` |
| **Twitter/X** | KOLs, trending opinions | WebSearch | `"site:twitter.com [expert] [topic]"` |
| **GitHub** | Production code (>100 stars) | WebSearch | `"site:github.com [technology] [pattern]"` |
| **Official Docs** | Framework docs, specs | WebFetch | Direct documentation URLs |

### ADR output format

ADRs use Dewey Decimal naming: `docs/adr/ADR{subject}.{NNN}-{kebab-case-title}.md`

Each ADR contains: Context (from PLAN.md), Research Findings (organized by source channel), Decision (recommended approach with evidence), Consequences (positive/negative/trade-offs), References.

**What makes it unique:** The only skill with WebSearch/WebFetch access for external research. All 4 agents use `general-purpose` type rather than specialized orc agents.

***

## See also

- [Planning Pipeline](./002-planning-pipeline-deep-dive.md) — The core planning workflow
- [Implementation Skills](./003-implementation.md) — Executor and verifier agents
- [Compound Skills](./005-compound-skills.md) — PR descriptions, CLAUDE.md improvements, memory extraction
- [orc Skill Reference](./001-orc-skill-reference.md) — Quick-reference for all skills with flow diagrams
