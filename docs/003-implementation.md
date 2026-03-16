# Implementation Skills

> Execute phased plans with multi-agent teams — swarm designs the team from PLAN.md's dependency graph, executor-verifier pairs implement and verify in waves, and sentinel files gate cross-wave coordination.

The implementation pipeline picks up where [planning](./002-planning-pipeline-deep-dive.md) leaves off. You have a verified `PLAN.md` with tasks, dependencies, and must-haves. Now you need agents to implement it. The swarm skill reads the dependency graph, provisions executor+verifier teams in waves, and coordinates them through file-based sentinel gates. This page covers:

- [Understand the implementation flow](#understand-the-implementation-flow) — from PLAN.md to verified code
- [Follow the artifact chain](#follow-the-artifact-chain) — how documents flow between stages
- [Walk through each implementation stage](#walk-through-each-implementation-stage) — research, team design, scouting, execution, verification
- [Recognize the orchestration patterns](#recognize-the-orchestration-patterns) — wave model, plan-first execution, sentinel protocol, gap-fix loop
- [Run the implementation](#run-the-implementation) — invocation, what to expect
- [Troubleshoot common issues](#troubleshoot-common-issues)

**Tip:** For the planning skills that produce the PLAN.md consumed here, see [Planning Pipeline](./002-planning-pipeline-deep-dive.md). For a quick-reference of all skills, see [orc Skill Reference](./001-orc-skill-reference.md).

***

## Understand the implementation flow

The pipeline runs through five stages. Two are user-invoked (`/orc:phase-research`, `/orc:swarm`), three happen inside the team (scouting, execution, verification).

![swarm skill flow](./diagrams/skill-swarm.png)

```
PLAN.md (from planning pipeline)
  │
  ├── /orc:phase-research ─── Domain investigation → RESEARCH.md (optional, pre-planning)
  │
  ├── /orc:swarm ─── Read PLAN.md → parse dependency DAG → design team → TEAM-PLAN.md
  │     │
  │     ├── EnterPlanMode → Explore codebase → design executor/verifier pairs → ExitPlanMode
  │     └── User approves team plan
  │
  └── Team execution (waves)
        ├── Wave 1: executor-1 + verifier-1 (no dependencies)
        │     ├── executor: SCOUT.md → implement tasks → PROGRESS.md → SUMMARY.md → notify verifier
        │     └── verifier: verify must-haves → IMPL-VERIFICATION.md → write VERIFIED-executor-1.md
        │
        └── Wave 2: executor-2 + verifier-2 (polls for VERIFIED-executor-1.md)
              ├── executor: wait for sentinel → implement → notify verifier
              └── verifier: verify → write VERIFIED-executor-2.md
```

|                      | Skills (orchestration)     | Agents (execution)           |
| :------------------- | :------------------------- | :--------------------------- |
| **Who**              | swarm, orc-scout, phase-research | orc-executor, orc-impl-verifier |
| **Context**          | swarm: inherit; scout: fork | Persistent teammates in teams |
| **Interaction**      | User approval gates        | SendMessage between agents   |
| **Output**           | TEAM-PLAN.md, SCOUT.md, RESEARCH.md | Source code, PROGRESS.md, VERIFIED.md |

### Component reference

| Component | Location | Purpose |
| :-------- | :------- | :------ |
| **swarm** | `skills/swarm/SKILL.md` | Design multi-agent teams from PLAN.md dependency graphs |
| **orc-scout** | `skills/orc-scout/SKILL.md` | Phase-scoped codebase discovery (forked, non-interactive) |
| **phase-research** | `skills/phase-research/SKILL.md` | Spawn researcher agent to investigate domain before planning |
| **orc-executor** | `agents/orc-executor.md` | Plan-first task implementation with per-task commits |
| **orc-impl-verifier** | `agents/orc-impl-verifier.md` | Outcome-based verification with 9 capabilities |
| **build-error-resolver** | `agents/build-error-resolver.md` | Surgical TypeScript/build error fixing |
| **TEAM-PLAN.md** | `skills/swarm/templates/TEAM-PLAN.md` | Team design template |
| **SCOUT.md** | `skills/orc-scout/templates/SCOUT.md` | Codebase discovery output template |

***

## Follow the artifact chain

Stages communicate through markdown files in the phase directory. Each stage reads prior artifacts and writes new ones — documents are the API contract.

```
PLAN.md (input from planning)
  ↓
RESEARCH.md ← phase-research (optional, domain knowledge)
  ↓
TEAM-PLAN.md ← swarm (team design, user-approved)
  ↓
SCOUT.md ← orc-scout (codebase discovery, automatic)
  ↓
Source code changes ← orc-executor (per-task commits)
PROGRESS-{name}.md ← executor (task status tracking)
SUMMARY-{name}.md ← executor (what was built)
  ↓
IMPL-VERIFICATION.md ← orc-impl-verifier (append-only per round)
VERIFIED-{name}.md ← verifier (sentinel: phase gate passed)
```

### Artifact dependency map

| Artifact | Created by | Consumed by | Mutated by |
| :------- | :--------- | :---------- | :--------- |
| `PLAN.md` | Planning pipeline | All stages | Planner on checker ISSUES |
| `RESEARCH.md` | phase-research | orc-planner | None (write-once) |
| `TEAM-PLAN.md` | swarm | Lead (spawns team from it) | None (write-once) |
| `SCOUT.md` | orc-scout | orc-executor | None (write-once) |
| `PROGRESS-{name}.md` | orc-executor | verifier, lead | Executor per task (`[ ]`→`[~]`→`[x]`) |
| `SUMMARY-{name}.md` | orc-executor | verifier | None (write-once) |
| `IMPL-VERIFICATION.md` | orc-impl-verifier | Lead | Append-only per round |
| `VERIFIED-{name}.md` | orc-impl-verifier | Downstream executor (polls) | None (write-once sentinel) |

### Directory structure

After a complete implementation cycle, the phase directory contains:

```
.claude/plans/my-dashboard/phases/01-foundation/
├── PLAN.md                     ← From planning pipeline
├── SCOUT.md                    ← Codebase discovery (orc-scout)
├── RESEARCH.md                 ← Domain research (phase-research, optional)
├── CONTEXT.md                  ← User decisions (orc-discuss, optional)
├── PROGRESS-executor-1.md      ← Per-task status tracking
├── SUMMARY-executor-1.md       ← What was built, files modified
├── IMPL-VERIFICATION.md        ← Append-only verification rounds
└── VERIFIED-executor-1.md      ← Sentinel: verification passed
```

***

## Walk through each implementation stage

### Stage 1: Domain research → `RESEARCH.md` (optional)

![phase-research skill flow](./diagrams/skill-phase-research.png)

Run `/orc:phase-research` before planning when you need domain knowledge. It spawns an `orc-phase-researcher` agent in a fresh 200k context to investigate the technology ecosystem via WebSearch and WebFetch.

```bash
/orc:phase-research my-dashboard 1
```

The researcher produces `RESEARCH.md` with sections the planner consumes directly:

| Section | Planner use |
| :------ | :---------- |
| **Standard Stack** | Lock in library choices — don't explore alternatives |
| **Architecture Patterns** | Structure tasks to follow these patterns |
| **Don't Hand-Roll** | Tasks never build custom solutions for listed problems |
| **Common Pitfalls** | Verification steps check for these |
| **Code Examples** | Task actions reference these patterns |
| **State of the Art** | Distinguish current best practices from outdated approaches |

Each finding has a confidence level: HIGH (official docs verified), MEDIUM (WebSearch + source verification), LOW (single source, unverified).

| Scenario | Action |
| :------- | :----- |
| Unfamiliar technology domain | Run before planning — RESEARCH.md feeds the planner |
| Phase seems risky | Run to identify pitfalls before committing to an approach |
| Re-research after planning | Run to validate plan choices against current ecosystem |
| Phase is straightforward | Skip — the planner can work from PROJECT.md and STATE.md alone |

### Stage 2: Team design → `TEAM-PLAN.md`

Swarm reads PLAN.md, parses the task dependency graph, and designs executor+verifier teams provisioned in waves.

```bash
/orc:swarm implement phase 1 of my-dashboard
```

Swarm enters plan mode (read-only), explores the codebase with 1-3 Explore agents, designs the team, writes TEAM-PLAN.md, and exits plan mode for user approval.

**Parse the dependency DAG.** Every task in PLAN.md has a `depends_on` attribute listing prerequisite task IDs. Swarm builds a directed acyclic graph:

```xml
<task type="auto" id="1.1" depends_on="">      <!-- no deps → Wave 1 -->
<task type="auto" id="1.2" depends_on="1.1">   <!-- deps on 1.1 → Wave 2 -->
<task type="auto" id="1.3" depends_on="">       <!-- no deps → Wave 1 -->
<task type="auto" id="1.4" depends_on="1.2,1.3"> <!-- deps on both → Wave 3 -->
```

**Apply the wave model:**

| Wave | Rule | Execution |
| :--- | :--- | :-------- |
| Wave 1 | Tasks with no `depends_on` | Spawn all in parallel (one executor per independent chain) |
| Wave 2 | Tasks whose all deps completed in Wave 1 | Spawn after Wave 1 verifiers pass |
| Wave N | Tasks whose all deps completed in prior waves | Spawn after prior wave verifiers pass |

**Size the team:**

| Constraint | Limit | Rationale |
| :--------- | :---- | :-------- |
| Max tasks per executor | 3 | Longer chains split into sequential executor pairs |
| Max executor+verifier pairs | 4 | Beyond 4, group small independent tasks together |
| Frontend work | Add 1 `orc:frontend-verifier` | Only if UI changes involved, spawns after static verification |
| Model | `opus` for all teammates | Planning and verification need strongest reasoning |

**Agent roster:**

| Agent type | Tools | Best for |
| :--------- | :---- | :------- |
| `orc:orc-executor` | Read, Write, Edit, Bash, Glob, Grep, Task, Skill, SendMessage | Sequential task implementation with per-task commits |
| `orc:orc-impl-verifier` | Read, Write, Glob, Grep, Bash, Task, Skill, SendMessage, AskUserQuestion | Verifying must-haves, running builds, code review |
| `orc:frontend-verifier` | All tools | Browser testing, visual QA, CSS fixes |
| `orc:build-error-resolver` | Read, Write, Edit, Bash, Grep, Glob | Fixing tsc/build errors with minimal diffs |

**TEAM-PLAN.md structure** — the output plan includes these required sections:

1. **Context** — Why, what, current state, scope
2. **Team Structure** — Table: role, agent type, model, purpose, wave
3. **Task Breakdown** — Per executor: assigned task_ids, wave, dependencies, detailed spec
4. **Workflow** — Numbered steps with PASS/FAIL branches and wave gates
5. **Agent Prompts** — Complete copy-pasteable prompts with absolute paths
6. **Key References** — File table with absolute paths
7. **Critical Constraints** — Non-negotiable rules with rationale

Each executor prompt embeds: `task_ids`, `executor_name`, `verifier_name`, `wave`, and `depends_on_executors`.

### Stage 3: Codebase scouting → `SCOUT.md` (automatic)

Before implementing, the executor checks for a `SCOUT.md` in the phase directory. If missing, it auto-invokes the `orc-scout` skill (forked, non-interactive) to analyze all files referenced in PLAN.md:

![orc-scout skill flow](./diagrams/skill-orc-scout.png)

| Analysis | Method | Output |
| :------- | :----- | :----- |
| Existence and size | `Glob` + `wc -l` | File inventory |
| Imports (dependencies) | `Grep: import.*from` | What each file depends on |
| Importers (dependents) | `Grep: import.*{filename}` | What depends on each file |
| Related tests | `Glob: **/{basename}.test.*` | Test file mapping |
| Dependency graph | `madge --depends` | Module-level dependency tree |
| Directory structure | `tree -L 2 -P '*.ts'` | Surrounding file layout |

For phases > 1, scout also reads prior `PROGRESS-*.md`, `SUMMARY-*.md`, and `IMPL-VERIFICATION.md` to understand cross-phase context — what changed, which files overlap, what patterns were established.

### Stage 4: Task execution → source code + `PROGRESS.md`

The executor is a persistent teammate that implements assigned tasks from PLAN.md. It uses a **plan-first pattern**: spawn a Plan subagent to decompose each task, then execute steps via specialist subagents.

**Execution flow:**

1. **Wait for dependencies** — Poll for upstream `VERIFIED-{executor}.md` sentinel files (30s intervals, 10 retries, then escalate)
2. **Parse PLAN.md** — Extract frontmatter (`must_haves`, `files_modified`, `autonomous`) and task list
3. **Create PROGRESS.md** — Initialize task tracking: `[ ]` pending, `[~]` in progress, `[x]` complete
4. **Execute each assigned task:**
   - Read task `<files>` and `<context>`
   - Plan: spawn Plan subagent (opus) for tasks with 3+ files, or use Escape Hatch for smaller tasks
   - Execute: subagent for file edits, inline for coordination
   - Verify: run `<verify>` command — on failure, try build-error-resolver (max 3 attempts)
   - Commit: `git commit -m "feat({phase-name}): {task name}"`
5. **Write SUMMARY.md** — What was built, files modified, deviations
6. **Notify verifier** — SendMessage with SUMMARY and PLAN paths

**Plan-first vs Escape Hatch:**

|                    | Plan-first (3+ files)            | Escape Hatch (<3 files)       |
| :----------------- | :------------------------------- | :---------------------------- |
| **Planner**        | Spawn Plan subagent (opus)       | Skip — read `<action>` directly |
| **Execution**      | Subagents per step               | Executor implements inline    |
| **Context cost**   | Higher (extra agent spawn)       | Lower (direct execution)      |
| **Use when**       | Complex multi-file changes       | Simple edits, configuration   |

**On planner failure:** Log to PROGRESS.md, fall back to Escape Hatch. Forward progress over quality decomposition.

**Deviation rules** — when unexpected situations arise:

| Rule | Trigger | Action | Escalate? |
| :--- | :------ | :----- | :-------- |
| **Rule 1** | Bug found during implementation | Fix inline, document in PROGRESS.md | No |
| **Rule 2** | Missing critical functionality | Add minimal code to unblock, document | No |
| **Rule 3** | Blocking issue from prior phase | Apply minimal fix, document | No |
| **Rule 4** | Architectural change needed | **Stop.** SendMessage to orchestrator, wait for guidance | Yes |

All deviations are documented with: which rule applied, what changed, why it was necessary.

**Checkpoint handling** — tasks can declare checkpoints that pause execution for human input:

- `checkpoint:human-verify` — Executor sends what was built + how to verify, waits for orchestrator response
- `checkpoint:decision` — Executor presents decision + options, waits for orchestrator to choose

### Stage 5: Verification → `VERIFIED.md`

The verifier is the executor's paired agent. It verifies **outcomes, not effort** — a plan with all tasks "done" but stub components is a FAIL.

**3-level artifact check** — for each `must_haves.artifact` in PLAN.md:

| Level | Check | Tool | Catches |
| :---- | :---- | :--- | :------ |
| **Level 1 — Exists** | File physically present | `Glob` | Files never created |
| **Level 2 — Substantive** | Not a stub or placeholder | Stub pattern scan | `return <div>Placeholder</div>`, `TODO`, empty handlers |
| **Level 3 — Wired** | Imported and used by other files | `Grep` for imports | Orphaned code that exists but is dead |

**Artifact status matrix:**

| Exists | Substantive | Wired | Status |
| :----- | :---------- | :---- | :----- |
| yes | yes | yes | **VERIFIED** |
| yes | yes | no | **ORPHANED** (blocker) |
| yes | no | — | **STUB** (blocker) |
| no | — | — | **MISSING** (blocker) |

**Verification capabilities catalog** — the verifier spawns a Plan subagent to select which capabilities to run:

| # | Capability | Execution | Mandatory? |
| :- | :--------- | :-------- | :--------- |
| 1 | Must-Haves Verification | Inline | Yes (always first) |
| 2 | Stub Detection | Inline | Yes (always second) |
| 3 | Critical Path Test Coverage | Subagent (`orc:test-analyzer`) | Conditional |
| 4 | E2E / Runtime Verification | Subagent (`general-purpose`) | Conditional |
| 5 | Data Flow Tracing | Subagent (`general-purpose`) | Conditional |
| 6 | Execution Flow Tracing | Subagent (`general-purpose`) | Conditional |
| 7 | User Checkpoint with Diagrams | Inline (`AskUserQuestion`) | Yes (second-to-last) |
| 8 | Code Quality Review | Subagent (`orc:code-reviewer`) | Yes (always last) |
| 9 | Silent Failure Hunting | Subagent (`orc:silent-failure-hunter`) | Conditional |

**Conditional selection heuristics:**

| Include this capability | When the phase... |
| :---------------------- | :---------------- |
| Critical Path Test Coverage | Implements business logic (not just config) |
| E2E / Runtime Verification | Creates or modifies API endpoints or UI components |
| Data Flow Tracing | Introduces or modifies data persistence |
| Execution Flow Tracing | Refactors core control flow or module wiring |
| Silent Failure Hunting | Modifies error handling, async code, or external API calls |

**Gap report structure** — when verification fails, the verifier sends a structured report:

```
Round 1: GAPS FOUND. 3 gaps.

Gaps:
1. [artifact_verification] (blocker): src/Chat.tsx is STUB — returns placeholder div
   Fix: Implement actual message list rendering per PLAN.md task 1.1

2. [key_link] (blocker): Chat.tsx does not fetch from /api/chat
   Fix: Add useEffect with fetch call per PLAN.md task 1.1 action step 3

3. [code_quality] (warning): Missing error boundary around Chat component
   Fix: Wrap in ErrorBoundary per project convention
```

**10 gap categories:** `[artifact_verification]`, `[truth_verification]`, `[key_link]`, `[stub_detection]`, `[test_coverage]`, `[e2e_verification]`, `[data_flow]`, `[execution_flow]`, `[user_review]`, `[code_quality]`

**2 severity levels:** `(blocker)` — must fix; `(warning)` — should fix, phase can pass without

**Re-verification flow** — after the executor applies fixes:

1. Verifier re-checks **only previously failed gaps** (not full re-run)
2. Quick regression spot-check on passed items
3. If all resolved → write VERIFIED sentinel, notify executor + orchestrator
4. If gaps remain → send updated gap report
5. **Round >= 3 still failing → ESCALATE** to orchestrator with remaining gaps and recommendation

***

## Recognize the orchestration patterns

### Pattern 1: Wave-parallel execution

Swarm partitions tasks into waves based on `depends_on` edges. Within each wave, executor+verifier pairs run in parallel. Between waves, VERIFIED sentinel files gate advancement. This gives maximum parallelism while respecting task dependencies.

**Tradeoff:** Wall-clock time is bounded by the longest executor in each wave, not the sum. A slow executor in Wave 1 blocks all of Wave 2.

### Pattern 2: Plan-first delegation

The executor never edits files directly for complex tasks. It spawns a Plan subagent to decompose each task, then specialist subagents to implement each step. This keeps the executor's context lean across a multi-task sequence.

**Tradeoff:** Extra latency per task (one more agent spawn). The Escape Hatch (<3 files) bypasses this for simple work.

### Pattern 3: Sentinel file protocol

The `VERIFIED-{executor}.md` file is the cross-executor coordination gate. The verifier writes it **before** sending the PASSED message, so downstream executors can start polling immediately. Downstream executors poll every ~30 seconds, escalate after 10 retries (~5 min).

**Tradeoff:** Crude coordination primitive. If the upstream verifier escalates without writing the file, the downstream executor blocks for ~5 minutes before escalating.

### Pattern 4: Gap-fix convergence loop

Verifier sends structured gaps → executor applies targeted fixes ("surgeon, not architect") → verifier re-checks only failed items. Max 3 rounds, then escalate. This is a bounded self-correcting loop that separates "doing" from "checking" so neither role rubber-stamps its own output.

**Tradeoff:** Each round consumes agent context. The 3-round cap is not adaptive — some complex gaps need 4 rounds, some simple gaps resolve in 1.

### Pattern 5: Executor-verifier separation

Every executor has a paired verifier. The executor is biased toward "getting things done" — the verifier provides independent outcome verification. The verifier mandate: "Task completion ≠ goal achievement."

**Tradeoff:** Doubles agent count per work stream. No incremental verification during implementation — verifier waits until the executor finishes everything.

***

## Run the implementation

### Invoke the pipeline

```bash
# Optional: research the domain first
/orc:phase-research my-dashboard 1

# Design and approve the team
/orc:swarm implement phase 1 of my-dashboard

# Team executes automatically after approval
```

### What to expect

| Stage | Duration | Interaction |
| :---- | :------- | :---------- |
| Phase research (optional) | 3-5 min | Light — may ask about existing research |
| Swarm team design | 2-5 min | Plan mode — approve TEAM-PLAN.md |
| Codebase scouting | 1-2 min | None — automatic, forked |
| Task execution | 5-30 min | Checkpoints only — executor works autonomously |
| Verification | 3-10 min | User checkpoint with diagrams — must approve |
| Gap-fix rounds (if needed) | 2-10 min per round | None — executor and verifier iterate autonomously |

### SendMessage patterns

| Message | Sender | Recipient | Content prefix |
| :------ | :----- | :-------- | :------------- |
| Implementation complete | executor | verifier | `"Implementation complete. SUMMARY at..."` |
| Verification passed | verifier | executor + lead | `"Round N: VERIFICATION PASSED..."` |
| Gaps found | verifier | executor | `"Round N: GAPS FOUND. {count} gaps..."` |
| Fixes applied | executor | verifier | `"Fixes applied for gaps: {summary}..."` |
| Blocked | executor | lead | `"BLOCKED: Task {id} requires..."` |
| Checkpoint | executor | lead | `"CHECKPOINT: {type} for task {id}..."` |
| Escalation | verifier | executor + lead | `"Round N: ESCALATE — {count} gaps remain..."` |
| Shutdown | lead | all | `type: "shutdown_request"` → agents respond with `"shutdown_response"` |

***

## Troubleshoot common issues

| Issue | Cause | Solution |
| :---- | :---- | :------- |
| Executor blocked waiting for VERIFIED file | Upstream verifier escalated or stuck | Check IMPL-VERIFICATION.md for the upstream phase; verifier may need guidance |
| Build-error-resolver can't fix errors | Architectural issue, not a simple type error | Executor applies Rule 4 — escalates to orchestrator |
| Verifier finds stubs after executor says "done" | Executor used placeholder code | Verifier sends gap report with `[stub_detection]` category; executor applies targeted fixes |
| 3 rounds of executor-verifier without convergence | Gaps are structural, not cosmetic | Verifier escalates with recommendation: force/guidance/abandon |
| SCOUT.md missing at execution time | Scout wasn't run before swarm | Executor auto-invokes `/orc:orc-scout` if missing |
| Phase-research produces stale recommendations | Researcher used training data instead of WebSearch | Check confidence levels in RESEARCH.md; LOW confidence items need manual verification |

### Executor-verifier loop doesn't converge

If the executor and verifier are stuck in a gap-fix cycle:

1. Check `IMPL-VERIFICATION.md` — look at gap categories across rounds. Are the same gaps recurring?
2. If `[stub_detection]` persists, the executor may be generating placeholder code. Check PROGRESS.md for deviation notes.
3. If `[e2e_verification]` persists, the application may not start correctly. Check build output.
4. At round 3, the verifier escalates automatically. Choose:
   - **Force proceed** — Accept with known issues (add to tech debt)
   - **Provide guidance** — Tell the executor specifically what the verifier wants
   - **Abandon phase** — Revisit the PLAN.md breakdown

***

## See also

- [Planning Pipeline](./002-planning-pipeline-deep-dive.md) — The skills that produce the PLAN.md this pipeline consumes
- [orc Skill Reference](./001-orc-skill-reference.md) — Quick-reference for all skills with flow diagrams
- [Code Analysis & Quality](./004-code-analysis.md) — Review and stress-test skills
