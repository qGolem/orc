# Team Plan: {title}

## Context

{Why this change is needed. What prompted it. What the intended outcome is. Current state of relevant code.}

Scope: {N new files, M modified files. Brief scope summary.}

## Team Structure

**Team name**: `{team-name}`

| Role | Agent Type | Model | Purpose |
|------|-----------|-------|---------|
| Lead (me) | — | — | Create tasks, assign work, coordinate, fix loop |
| `{name}` | `{agent-type}` | {model} | {one-line purpose} |
| `{name}` | `{agent-type}` | {model} | {one-line purpose} |

{N} agents total. {Brief explanation of why these roles, what each does.}

## Task Breakdown

### Task 1 — {title}

**Creates**: {new files}
**Modifies**: {existing files}

{Detailed implementation spec — what to build, what to mirror, key decisions.}

### Task 2 — {title}

{...same structure...}

### Task N — Verify {phase/feature}

**Runs**: {build/type-check/test commands}
**Checks**:
- {specific verification item}
- {specific verification item}

### Task N+1 — Browser UAT + UI polish (if frontend)

**Runs**: {dev server + browser walkthrough}
**Checks**: {visual/interaction checklist}
**Fixes**: {what the agent can fix directly}

## Workflow

```
1. Create team + N tasks
2. Spawn teammates
3. {step-by-step execution order with decision points}
   - FAIL → {what happens on failure}
   - PASS → {what happens on success}
N. Lead reviews → shutdown team
```

## Agent Prompts

### {role} prompt

```
{Complete prompt including:
- What they're implementing
- Working directory
- Files to read first (absolute paths)
- Files to mirror (existing patterns)
- Hard rules / constraints
- Task-specific placeholder}
```

### {role} prompt

```
{...}
```

## Key References

| File | Path | Role |
|------|------|------|
| {name} | {absolute or relative path} | {what it's used for} |

## Critical Constraints

- **{constraint}**: {why and what to do instead}
