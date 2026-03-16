# Expected Call Flow

Reference trace for `/orc "add user auth" auth-feature`

## Architecture

```
/orc (user-invocable, context: inherit)
    │
    ├── zed (inherit, interactive)
    ├── orc-discover (fork, non-interactive)
    ├── orc-research (inherit, parallel fan-out)
    ├── orc-clarify x3 (inherit, interactive)
    └── orc-generate (inherit, sub-orchestrator)
            │
            └── TeamCreate per phase
                    ├── orc-planner (teammate)
                    ├── orc-plan-checker (teammate)
                    └── orc-adr-sentinel (teammate, async)
```

## Complete Execution Trace

### 1. Entry
```
User: /orc "add user auth" auth-feature
→ Skill: orc (context: inherit)
→ orc orchestrator starts
```

### 2. Setup
```
orc: mkdir -p .claude/plans/auth-feature/phases
```

### 3. Phase 1: Vision Extraction
```
orc: Skill(zed, "auth-feature", "add user auth")
→ zed (context: inherit)
→ zed-conversation: free-form dialogue with user
→ AskUserQuestion (batch 1):
   - Flow, Actors, Core, Boundaries
→ AskUserQuestion (batch 2):
   - Priority, Success, Expand
→ AskUserQuestion (batch 3):
   - Test, Clarify, Concrete
→ AskUserQuestion (verify):
   - "Let me verify: Vision is X, must work is Y... accurate?"
→ Write .claude/plans/auth-feature/PROJECT.md
→ AskUserQuestion: Continue / Pause / Stop
→ Return to orc
```

### 4. Phase 2: Codebase Discovery
```
orc: Skill(orc-discover, "auth-feature")
→ orc-discover (context: fork) ← fresh context
→ Read PROJECT.md for search targets
→ Glob **/*.ts, **/auth/*, **/middleware/*
→ Grep "function.*auth", "class.*User"
→ Read discovered files for patterns
→ Write .claude/plans/auth-feature/STATE.md
→ Return to orc
```

### 5. Phase 3: Domain Research
```
orc: Skill(orc-research, "auth-feature")
→ orc-research (context: inherit)
→ AskUserQuestion: Existing research? Refresh / Skip
→ Spawn 4 parallel orc-project-researcher agents (background):
   - [stack]    → research/STACK.md
   - [features] → research/FEATURES.md
   - [arch]     → research/ARCHITECTURE.md
   - [pitfalls] → research/PITFALLS.md
→ Wait for all 4 agents
→ Spawn orc-research-synthesizer (sequential)
   → research/SUMMARY.md
→ Report line counts
→ Return to orc
```

### 6. Phase 4: Clarification (x3)
```
orc: Skill(orc-clarify, "auth-feature") — round 1
→ orc-clarify (context: inherit)
→ Read PROJECT.md + STATE.md
→ AskUserQuestion: Decision points per finding
→ Edit PROJECT.md & STATE.md

orc: Skill(orc-clarify, "auth-feature") — round 2
→ Re-read updated artifacts
→ AskUserQuestion: Remaining gaps
→ Edit PROJECT.md & STATE.md

orc: Skill(orc-clarify, "auth-feature") — round 3
→ Final pass, verify completeness
→ AskUserQuestion: Final decisions
→ Edit PROJECT.md & STATE.md
→ Return to orc
```

### 7. Phase 5: Plan Generation
```
orc: Skill(orc-generate, "auth-feature")
→ orc-generate (context: inherit)
```

#### 7a. Phase Design
```
orc-generate: Read PROJECT.md, STATE.md, research/SUMMARY.md
→ Design phase breakdown:
   Phase 1: Database schema (2 tasks)
   Phase 2: Auth service (3 tasks)
   Phase 3: API routes (2 tasks)
→ AskUserQuestion:
   - "Proposed phases: 1) Schema, 2) Service, 3) Routes. Order OK?"
   - "Any to combine/split?"
   - "Before planning, discuss or research any phase? Run standalone."
→ Write .claude/plans/auth-feature/ROADMAP.md
```

#### 7b. Per-Phase Team Convergence (for each phase)
```
orc-generate: mkdir -p phases/01-database-schema

TeamCreate("plan-auth-feature-phase-1")
  ├── Spawn orc-planner (teammate, opus)
  │   → Read PROJECT.md, STATE.md, ROADMAP.md
  │   → Write phases/01-database-schema/PLAN.md
  │   → SendMessage → checker: "Plan ready for review"
  │
  ├── Spawn orc-plan-checker (teammate, opus)
  │   → Wait for planner notification
  │   → Read PLAN.md, ROADMAP.md
  │   → Verify quality gates
  │   → SendMessage → planner: PASSED or ISSUES
  │   → Append to phases/01-database-schema/FINDINGS.md
  │
  └── Spawn orc-adr-sentinel (teammate, opus, async)
      → Wait for planner notification
      → Read docs/adr/*.md, PLAN.md, ROADMAP.md
      → Check: contradiction, coverage gap, scope drift
      → If deviations: SendMessage → lead (deviation report)
      → Append to phases/01-database-schema/DEVIATIONS.md

Convergence loop (max 3 rounds):
  Round 1: planner creates → checker verifies → ISSUES
  Round 2: planner revises → checker re-verifies → ISSUES
  Round 3: planner revises → checker re-verifies → PASSED

On PASSED:
  SendMessage(shutdown_request) → planner, checker, sentinel
  Wait for 3 shutdown confirmations
  TeamDelete()
  Continue to next phase

On 3x FAIL:
  AskUserQuestion: Force proceed / Provide guidance / Abandon phase

(Repeat for phase 2, phase 3...)
```

### 8. Completion
```
orc-generate: Return to orc
orc: Report completion

Plan created: .claude/plans/auth-feature/

├── PROJECT.md   — Vision and success criteria
├── STATE.md     — Codebase context
├── research/
│   ├── STACK.md
│   ├── FEATURES.md
│   ├── ARCHITECTURE.md
│   ├── PITFALLS.md
│   └── SUMMARY.md
├── ROADMAP.md   — 3 phases with verification
└── phases/
    ├── 01-database-schema/
    │   ├── PLAN.md (verified)
    │   └── FINDINGS.md
    ├── 02-auth-service/
    │   ├── PLAN.md (verified)
    │   └── FINDINGS.md
    └── 03-api-routes/
        ├── PLAN.md (verified)
        └── FINDINGS.md

Total: 7 tasks across 3 phases

Next: /orc-swarm [phase 1 description]
```

## Context Boundaries

| Component | Context | Can Use AskUserQuestion | Why |
|-----------|---------|------------------------|-----|
| orc | inherit | Yes | Entry point in main thread |
| zed | inherit | Yes | Needs user dialogue |
| orc-discover | fork | No | Pure exploration, no interaction |
| orc-research | inherit | Yes | Needs user input for skip/refresh |
| orc-clarify | inherit | Yes | Bridges discovery with user decisions |
| orc-generate | inherit | Yes | Needs phase validation, escalation |
| orc-planner | teammate | No | Peer-to-peer with checker only |
| orc-plan-checker | teammate | No | Peer-to-peer with planner only |
| orc-adr-sentinel | teammate | No | Async deviation reports to lead |

## Key Design Decisions

1. **Interactive skills use `context: inherit`** — Stays in main thread where AskUserQuestion works

2. **Non-interactive skills use `context: fork`** — Fresh context, no user interaction, prevents bloat

3. **orc-generate spawns planner↔checker teams** — Each phase gets a TeamCreate with 3 teammates: planner, checker, and sentinel converging via SendMessage

4. **Each planner gets scoped bootstrap prompt** — Planner receives phase-specific context (ROADMAP phase section, CONTEXT.md, RESEARCH.md if available) rather than accumulating stale cross-phase state

5. **Plan mode for write-only planning** — Enter plan mode, gather info, exit, THEN write files

6. **Sentinel is async and non-blocking** — ADR deviation checks run in parallel with planner↔checker convergence; reports go to lead, not planner
