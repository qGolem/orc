# Planning Pipeline

> Chain seven skills together to turn a vision into executable phase plans — from dream extraction through codebase discovery, domain research, interactive clarification, and team-based plan generation.

The planning pipeline is the core workflow of the orc plugin. You invoke `/orc:spec` with a feature description and a slug, and it sequences seven internal skills that progressively refine your idea into verified, phased implementation plans. Every intermediate artifact is a markdown file on disk — auditable, resumable, and human-readable. This page covers:

- [Understand the pipeline](#understand-the-pipeline) — the seven skills and how they chain together
- [Follow the document chain](#follow-the-document-chain) — how artifacts flow between skills
- [Compare skill capabilities](#compare-skill-capabilities) — frontmatter, tools, and context modes
- [Recognize the orchestration patterns](#recognize-the-orchestration-patterns) — thin orchestrator, convergence loops, fan-out/fan-in
- [Run the pipeline](#run-the-pipeline) — invocation, directory structure, and what to expect
- [Troubleshoot common issues](#troubleshoot-common-issues) — when things go wrong

**Tip:** For a quick-reference overview of all skills (not just planning), see [orc Skill Reference](./001-orc-skill-reference.md). To implement plans produced by this pipeline, see [Implementation Skills](./003-implementation.md).

***

## Understand the pipeline

The pipeline runs seven skills in sequence. A thin orchestrator (`spec`) invokes each one via `<skill>` directives — it contains zero domain logic and never does the work itself.

![spec skill flow](./diagrams/skill-spec.png)

```
/orc:spec "build a task dashboard" my-dashboard
    │
    ├── Step 2: /orc:zed ──────────── Vision capture → PROJECT.md
    ├── Step 3: /orc:orc-discover ─── Codebase analysis → STATE.md (forked)
    ├── Step 4: /orc:orc-research ─── Domain research → research/SUMMARY.md (4 parallel agents)
    ├── Step 5: /orc:orc-clarify ──── Resolve conflicts × 3 rounds → updates PROJECT.md, STATE.md
    │           /orc:orc-discuss ──── Phase-level gray areas → CONTEXT.md (optional, per-phase)
    └── Step 6: /orc:orc-generate ─── Roadmap + phase plans → ROADMAP.md + phases/0N-name/PLAN.md
```

|                      | Interactive skills                       | Non-interactive skills    |
| :------------------- | :--------------------------------------- | :------------------------ |
| **Context mode**     | `inherit` (shared conversation)          | `fork` (isolated)         |
| **User interaction** | AskUserQuestion, dialogue                | None — writes to disk     |
| **Skills**           | zed, clarify, discuss, research, generate | orc-discover              |
| **Use for**          | Decisions the user must own              | Exploration, analysis     |

### Meet the seven skills

| # | Skill | Purpose | Interaction | Output |
| :- | :---- | :------ | :---------- | :----- |
| 1 | **spec** | Thin orchestrator — sequences all others | Minimal (progress tracking) | Directory structure |
| 2 | **zed** | Dream extraction — conversational vision capture | Heavy (semantic token dialogue) | `PROJECT.md` |
| 3 | **orc-discover** | Codebase analysis — patterns, conventions, risks | None (forked) | `STATE.md` |
| 4 | **orc-research** | Domain ecosystem research — 4 parallel agents | Light (refresh/skip existing) | `research/SUMMARY.md` |
| 5 | **orc-clarify** | Bridge vision and codebase reality | Heavy (interview-style decisions) | Updates to `PROJECT.md`, `STATE.md` |
| 6 | **orc-discuss** | Phase-level gray area discussion | Heavy (4-question cadence) | `CONTEXT.md` per phase |
| 7 | **orc-generate** | Roadmap creation + team-based phase planning | Medium (validation, escalation) | `ROADMAP.md` + `PLAN.md` per phase |

***

## Follow the document chain

Skills communicate exclusively through markdown files in `.claude/plans/{slug}/`. There is no shared memory, no return values — documents are the API contract between stages.

```
PROJECT.md → STATE.md → research/SUMMARY.md → ROADMAP.md → PLAN.md
     ↑                                                        │
     │ orc-clarify updates                                    ↓
     └────────────────────────────── PROGRESS.md → VERIFIED.md

CONTEXT.md ──→ RESEARCH.md ──→ PLAN.md (phase-level enrichment)
```

### Document dependency map

| Document | Created by | Consumed by | Mutated by |
| :------- | :--------- | :---------- | :--------- |
| `PROJECT.md` | zed | discover, research, clarify, generate | clarify (3 rounds of edits) |
| `STATE.md` | orc-discover | clarify, generate, planner agent | clarify (resolves open questions) |
| `research/STACK.md` | researcher agent 1 | synthesizer | None |
| `research/FEATURES.md` | researcher agent 2 | synthesizer | None |
| `research/ARCHITECTURE.md` | researcher agent 3 | synthesizer | None |
| `research/PITFALLS.md` | researcher agent 4 | synthesizer | None |
| `research/SUMMARY.md` | synthesizer agent | clarify, generate, planner | None |
| `CONTEXT.md` | orc-discuss | planner agent | User updates via discuss |
| `ROADMAP.md` | orc-generate | planner, checker, sentinel | None (read-only after creation) |
| `PLAN.md` | orc-planner agent | checker, executor, verifier | Planner on checker ISSUES (max 3) |
| `FINDINGS.md` | orc-plan-checker | Lead (orchestrator) | Append-only per round |

### Directory structure

After a full pipeline run, `.claude/plans/{slug}/` contains:

```
.claude/plans/my-dashboard/
├── PROJECT.md              ← Vision (zed)
├── STATE.md                ← Codebase findings (orc-discover)
├── research/               ← Domain research (orc-research)
│   ├── STACK.md
│   ├── FEATURES.md
│   ├── ARCHITECTURE.md
│   ├── PITFALLS.md
│   └── SUMMARY.md
├── ROADMAP.md              ← Phase overview (orc-generate)
└── phases/
    ├── 01-foundation/
    │   ├── CONTEXT.md      ← User decisions (orc-discuss, optional)
    │   ├── PLAN.md         ← Verified phase plan (orc-planner + checker)
    │   └── FINDINGS.md     ← Checker verification rounds
    └── 02-features/
        ├── PLAN.md
        └── FINDINGS.md
```

***

## Walk through each pipeline stage

### Stage 1: Vision capture → `PROJECT.md`

![zed skill flow](./diagrams/skill-zed.png)

Zed is a thinking partner, not an interviewer. It transforms fuzzy ideas into a structured `PROJECT.md` through conversational dialogue with visual confirmations.

**How it works:**

1. **Conversational dialogue** — Invokes `zed-conversation` sub-skill for free-form dream extraction. Follows user energy, challenges vagueness, stops when what/why/who/done are understood.
2. **Visual review** — Presents 4 batched AskUserQuestion calls with `preview` fields showing tree diagrams, responsibility tables, scope boxes, and priority matrices.
3. **Gap clarification** — Two rounds of targeted questions using semantic tokens to disambiguate vague terms, verify testability, and concretize abstract statements.
4. **Architecture confirmation** — Full preview combining vision box, architecture tree, priority table, and success criteria checklist. User confirms or loops back.
5. **Write PROJECT.md** — Captures vision, success criteria, priority stack, core essence, and out-of-scope items with reasoning.

**Semantic tokens** are the key innovation. Instead of static question templates, zed uses `$token` placeholders that the LLM expands from conversation context:

| Token type | Example | Generates |
| :--------- | :------ | :-------- |
| **Static** | `$confirm` | Fixed options: Confirm / Cancel |
| **Generative** | `$user-story-arrows:4` | 4 user flows as `Actor → Action → Outcome` |
| **Review** | `$review-flow-question-from-context` | Question validating the user flow |
| **Clarification** | `$disambiguate-term-from-context` | Question clarifying undefined terms |

The `:n` suffix controls option count. Every option in Steps 2 and 4 must include a `preview` field with visual confirmation artifacts.

**Key invariants:** User's exact words quoted in Vision section. Success criteria must be testable. Core essence captures the ONE non-negotiable. No assumptions left unverified.

### Stage 2: Codebase analysis → `STATE.md`

![orc-discover skill flow](./diagrams/skill-orc-discover.png)

The only forked (non-interactive) skill in the pipeline. Reads `PROJECT.md`, searches the codebase for similar patterns, and writes findings to `STATE.md`.

**How it works:**

1. **Load vision** — Reads `PROJECT.md` to extract search targets
2. **Pattern discovery** — Finds 2-3 examples each of similar functionality, naming conventions, API patterns, and error handling via Glob/Grep
3. **Convention analysis** — Documents code style, error handling, and testing patterns with `file:line` references
4. **Integration mapping** — For each file to modify: current purpose, what changes, dependencies, risk level (H/M/L)
5. **Write STATE.md** — Uses template (`skills/orc-discover/templates/STATE.md`) with required sections: Current Phase, Decisions Made, Blockers

**Why forked?** Discovery generates heavy filesystem output (Glob, Grep, `find`, `rg`, `git`). Forking prevents this exploration noise from consuming the main conversation's token budget. Output is entirely artifact-based — STATE.md is the only hand-off.

**Warning:** Because it's forked, orc-discover cannot surface blockers interactively. If it encounters an unanalyzable codebase, it can only write that finding to STATE.md and rely on orc-clarify to catch it.

### Stage 3: Domain research → `research/SUMMARY.md`

![orc-research skill flow](./diagrams/skill-orc-research.png)

Spawns 4 parallel researcher agents (fan-out), waits for all to complete, then spawns a synthesizer (fan-in) that produces `SUMMARY.md`.

**The 4 research dimensions:**

| Agent | Question | Output | Downstream use |
| :---- | :------- | :----- | :------------- |
| **Stack** | "What's the standard stack for this domain?" | `research/STACK.md` | Technology choices in roadmap |
| **Features** | "Table stakes vs differentiators?" | `research/FEATURES.md` | Requirements definition |
| **Architecture** | "How are these systems structured?" | `research/ARCHITECTURE.md` | Phase structure, build order |
| **Pitfalls** | "What do projects commonly get wrong?" | `research/PITFALLS.md` | Risk mitigation in plans |

Each researcher receives a structured prompt with `<downstream_consumer>` telling it exactly how its output will be used. The Stack researcher, for example, gets: "Your STACK.md feeds into roadmap creation. Be prescriptive: specific libraries with versions, clear rationale for each choice, what NOT to use and why."

**After all 4 complete:** A single `orc-research-synthesizer` agent reads all files and produces `research/SUMMARY.md` with executive summary, cross-cutting themes, and roadmap implications.

**Tradeoff:** No cross-pollination during research. Researchers work independently — only the synthesizer sees all findings together. If one dimension fails, the synthesizer operates on partial data.

### Stage 4: Clarification → updates to `PROJECT.md`, `STATE.md`

![orc-clarify skill flow](./diagrams/skill-orc-clarify.png)

Surfaces conflicts between the user's vision (`PROJECT.md`) and codebase reality (`STATE.md`). The spec orchestrator invokes it **three times** in sequence for progressive depth.

**How it works:**

1. **Load context** — Reads PROJECT.md, STATE.md, and research/SUMMARY.md
2. **Identify decision points** — Scans for pattern conflicts, reuse opportunities, discovered constraints, and open questions
3. **Prioritize findings** — Must-discuss: approach-changing conflicts, multi-phase decisions, high-risk items. Can skip: minor conventions, low-risk integration, things already answered.
4. **Clarification dialogue** — Interview-style questions, not information dumps. Challenges vague answers like "whatever you think" or "either works."
5. **Update artifacts** — Uses Edit tool for targeted updates to PROJECT.md (new constraints, scope adjustments) and STATE.md (resolved questions, updated risks)

**Skip conditions:** Can abbreviate if STATE.md has no open questions, no high-risk items, no pattern conflicts, and it's a greenfield project. Even then, reads both files to confirm.

**The tool set is deliberately minimal:** Read, Edit, AskUserQuestion — just three tools. Gets Edit instead of Write because it modifies existing artifacts rather than creating new ones. No filesystem search tools because it reads known file paths.

### Stage 5: Phase-level discussion → `CONTEXT.md` (optional)

![orc-discuss skill flow](./diagrams/skill-orc-discuss.png)

An optional step invoked per-phase before planning. Identifies gray areas (implementation decisions the user cares about) and captures them in `CONTEXT.md` for downstream agents.

**How it works:**

1. **Analyze phase** — Reads ROADMAP.md to identify the phase goal, then generates phase-specific gray areas (not generic categories)
2. **Present gray areas** — User selects which to discuss via multiSelect AskUserQuestion
3. **Discuss areas** — 4-question cadence per area, then checkpoint: "More questions" / "Next area". After all areas: "Explore more" / "Ready"
4. **Write CONTEXT.md** — Phase Boundary, Implementation Decisions, Claude's Discretion, Specific Ideas, Deferred Ideas

**Scope guardrail:** The phase boundary from ROADMAP.md is fixed. Discussion clarifies HOW to implement what's scoped, never WHETHER to add new capabilities. Scope creep gets captured in "Deferred Ideas" — never lost, never acted on.

**CONTEXT.md feeds into:** `orc-phase-researcher` (knows WHAT to research) and `orc-planner` (honors locked decisions).

### Stage 6: Plan generation → `ROADMAP.md` + `PLAN.md` per phase

![orc-generate skill flow](./diagrams/skill-orc-generate.png)

The most complex skill. A thin sub-orchestrator that designs the phase breakdown, writes ROADMAP.md, then spawns a **three-agent team** (planner + checker + sentinel) per phase for plan generation.

**Phase breakdown (Steps 1-4):**

1. Load PROJECT.md, STATE.md, SUMMARY.md
2. Design atomic phases — each independently verifiable, ordered by dependencies
3. Present breakdown to user for validation via AskUserQuestion
4. Write ROADMAP.md with phase overview and requirement IDs

**Team-based convergence (Step 5):**

For each phase, orc-generate creates a team and spawns three agents:

| Agent | Role | Model | Reads | Writes |
| :---- | :--- | :---- | :---- | :----- |
| **orc-planner** | Create PLAN.md with goal-backward methodology | opus | PROJECT, STATE, ROADMAP, CONTEXT, RESEARCH | `PLAN.md` |
| **orc-plan-checker** | Verify PLAN.md across 9 quality dimensions | opus | PLAN, ROADMAP, CONTEXT | PASSED or structured ISSUES |
| **orc-adr-sentinel** | Check ADR compliance (async, non-blocking) | opus | `docs/adr/`, PLAN, ROADMAP | Deviation reports to lead |

**The convergence loop:**

```
TeamCreate("plan-{slug}-phase-{N}")
    │
    ├── Planner creates PLAN.md → SendMessage(checker)
    ├── Checker verifies 9 dimensions → sends PASSED or ISSUES
    │   └── If ISSUES: planner revises ("surgeon, not architect") → re-notify checker
    │       └── Max 3 rounds, then escalate to user: Force / Guidance / Abandon
    └── Sentinel checks ADR compliance → reports to lead (non-blocking)
    │
    └── SendMessage(shutdown) to all 3 → wait for confirmations → TeamDelete
```

**The checker's 9 verification dimensions:**

| # | Dimension | Checks |
| :- | :-------- | :----- |
| 1 | Requirement Coverage | Every ROADMAP requirement has implementing tasks |
| 2 | Task Completeness | All 7 task fields populated (name, files, context, action, verify, done, rollback) |
| 3 | Dependency Correctness | `depends_on` DAG is acyclic and references exist |
| 4 | Key Links Planned | `must_haves.key_links` are covered by tasks |
| 5 | Scope Sanity | Tasks don't exceed phase boundary |
| 6 | Must-Haves Derivation | `truths`, `artifacts`, `key_links` are goal-backward |
| 7 | Context Compliance | CONTEXT.md decisions are honored (not contradicted) |
| 8 | Nyquist Compliance | No 3 consecutive auto tasks without automated verify |
| 9 | User Flow Completeness | End-to-end flows are covered, not just individual steps |

***

## Compare skill capabilities

### Frontmatter comparison

| Field | spec | zed | orc-discover | orc-research | orc-clarify | orc-discuss | orc-generate |
| :---- | :--- | :-- | :----------- | :----------- | :---------- | :---------- | :----------- |
| **user-invocable** | true | false | false | false | false | false | false |
| **context** | inherit | inherit | **fork** | inherit | inherit | inherit | inherit |
| **AskUserQuestion** | yes | yes | no | yes | yes | yes | yes |
| **Write** | yes | yes | yes | yes | no | yes | yes |
| **Edit** | no | no | no | no | **yes** | no | no |
| **Skill** | yes | yes | no | no | no | no | yes |
| **Task** | no | no | no | yes | no | no | yes |
| **Team tools** | no | no | no | no | no | no | **yes** |
| **TodoWrite** | yes | no | no | no | no | no | yes |

### Tool permission tiers

The seven skills form a clear progression from minimal to maximal tool access:

| Tier | Skills | Tools | Purpose |
| :--- | :----- | :---- | :------ |
| **Conversational** | orc-clarify (3 tools) | Read, Edit, AskUserQuestion | Modify existing artifacts through dialogue |
| **Exploration** | orc-discover (8 tools) | Read, Write, Glob, Grep, Bash(ls,find,rg,wc,git) | Deep filesystem access, no interaction |
| **Research** | orc-research (7 tools) | Task, Read, Write, AskUserQuestion, Glob, Bash(ls,mkdir,wc) | Spawn parallel agents, light filesystem |
| **Orchestration** | spec (10), orc-generate (13) | All above + Skill, TodoWrite, TeamCreate, SendMessage | Coordinate skills and agent teams |

### Structural tag usage

| Tag | spec | zed | orc-discover | orc-research | orc-clarify | orc-discuss | orc-generate |
| :-- | :--- | :-- | :----------- | :----------- | :---------- | :---------- | :----------- |
| `<invariants>` | yes | yes | — | — | — | — | — |
| `<purpose>` | — | yes | — | — | — | yes | — |
| `<constraints>` | — | yes | — | — | — | — | — |
| `<antipatterns>` | — | yes | — | — | — | — | — |
| `<objective>` | — | — | — | yes | — | yes | — |
| `<progress>` | — | yes | — | — | — | — | — |
| `<process>` | — | — | — | yes | — | yes | — |

Two structural families emerge: "Interview" skills (zed) use `<purpose>`, `<constraints>`, `<antipatterns>` for conversational guardrails. "Process" skills (orc-research, orc-discuss) use `<objective>`, `<process>`, `<success_criteria>` for procedural execution.

***

## Recognize the orchestration patterns

### Pattern 1: Thin orchestrator

The `spec` skill contains ~30 lines of execution logic — all `<skill>` directives. It delegates ALL domain work to sub-skills. orc-generate applies the same pattern one level down, delegating all planning methodology to the planner and checker agents.

**Tradeoff:** No conditional branching at the spec level. If discovery reveals the project is trivial and research is unnecessary, the pipeline still runs all steps. Clarification has skip conditions, but that decision lives inside the sub-skill, not the orchestrator.

### Pattern 2: Document-passing coordination

Skills communicate by writing to `.claude/plans/{slug}/`. Each skill reads prior documents and writes new ones. This enables resumability (re-run from any step), auditability (every artifact is readable markdown), and context window independence (each skill gets fresh context).

**Tradeoff:** Schema coupling without validation. If STATE.md changes its heading structure, orc-clarify might fail to parse it. Templates enforce conventions but there's no programmatic schema check.

### Pattern 3: Fan-out / fan-in

orc-research spawns 4 researcher agents in parallel (`run_in_background=true`), waits for all, then spawns one synthesizer. Each researcher writes directly to disk — no results transferred through the orchestrator's context.

**Tradeoff:** No cross-pollination during research. Only the synthesizer sees all dimensions together. The fan-in is a single point of failure.

### Pattern 4: Team convergence loop

orc-generate's planner/checker/sentinel teams iterate via SendMessage with a 3-round cap. The checker itself uses nested fan-out — one subagent per verification dimension — making this a two-level parallel pattern.

**Tradeoff:** Token cost. Each planner/checker round consumes agent context. A 5-phase project with 3 rounds per phase could spawn 15+ agents for plan generation alone. The 3-round cap is not adaptive.

### Pattern 5: Interactive vs forked

Only orc-discover runs forked. The design is deliberate: heavy filesystem scanning generates large context that would pollute the main conversation. Its output is entirely artifact-based (STATE.md), so no interaction is needed.

**Tradeoff:** Forked skills cannot surface blockers interactively. If orc-discover encounters something unexpected, it must write it to STATE.md and rely on orc-clarify to surface it.

***

## Run the pipeline

### Invoke the pipeline

```bash
/orc:spec "build a real-time task dashboard with drag-and-drop" task-dashboard
```

Arguments:
- `$1` — Feature prompt (what to build)
- `$2` — Plan slug (directory name, single word or kebab-case)

### What to expect

| Step | Duration | Interaction |
| :--- | :------- | :---------- |
| zed (vision) | 5-10 min | Heavy — conversational dialogue, 4 visual reviews, gap clarification |
| orc-discover | 1-3 min | None — runs forked in background |
| orc-research | 3-5 min | Light — may ask about existing research |
| orc-clarify (×3) | 5-15 min | Heavy — decision points, interview-style questions |
| orc-generate | 5-20 min | Medium — validate breakdown, monitor convergence, handle escalations |

### Optional enrichment before planning

After orc-clarify but before orc-generate, you can optionally run per-phase enrichment:

```bash
/orc:orc-discuss my-dashboard 1    # Discuss gray areas for phase 1
/orc:phase-research my-dashboard 1  # Research how to implement phase 1
```

Both produce phase-level artifacts (CONTEXT.md, RESEARCH.md) that orc-planner reads during plan generation.

***

## Troubleshoot common issues

| Issue | Cause | Solution |
| :---- | :---- | :------- |
| Pipeline stops after one skill | LLM didn't follow `<invariants>` | Re-invoke `/orc:spec` — it will resume from existing artifacts |
| Planner/checker stuck after 3 rounds | Phase is too complex or ambiguous | Choose "Provide guidance" at escalation prompt, give specific direction |
| Orphaned team directories | Previous run crashed mid-generation | orc-generate pre-flight cleanup handles this automatically (`ls ~/.claude/teams/plan-*`) |
| STATE.md has no findings | Greenfield project, no existing codebase | Expected — orc-clarify's skip conditions will abbreviate |
| Research agents produce stale data | LLM training data cutoff | Researchers use WebSearch/WebFetch for current data; check `<quality_gate>` for version verification |
| CONTEXT.md not picked up by planner | orc-discuss run after plan already generated | Re-plan the phase: delete existing PLAN.md, re-run orc-generate for that phase |

### Planner/checker convergence fails

If the planner/checker loop doesn't converge after 3 rounds:

1. Review the FINDINGS.md in the phase directory to see what dimensions are failing.
2. At the escalation prompt, choose "Provide guidance" and tell the planner specifically what the checker wants.
3. If the plan is acceptable despite checker issues, choose "Force proceed" — the plan will be marked with known issues.
4. If the phase scope is wrong, choose "Abandon phase" and revise the ROADMAP.md breakdown.

***

## See also

- [orc Skill Reference](./001-orc-skill-reference.md) — Quick-reference for all skills with flow diagrams
- [Implementation Skills](./003-implementation.md) — How swarm, orc-scout, and phase-research execute the plans this pipeline produces
- [Code Analysis & Quality](./004-code-analysis.md) — Review and stress-test skills for validating plans and code
