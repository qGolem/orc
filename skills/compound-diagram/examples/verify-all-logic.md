# Example: Verify All Diagram Logic

## Prompt

```
/orc:compound-diagram check all the diagrams and verify the logic is correct
```

## What the skill understands

- **Which diagrams?** All of them (no specific file mentioned)
- **What to do?** Verify — user said "check" and "verify the logic is correct". This means: run audit + logic verification, present findings, ask before fixing anything.

## Execution

### Step 1: Discover Diagrams

```bash
ls docs/diagrams/*.drawio 2>/dev/null | wc -l
# → 8
```

Reports: "Found 8 .drawio files in docs/diagrams/"

### Step 2: Programmatic XML Audit

```bash
python3 skills/compound-diagram/scripts/audit-diagrams.py docs/diagrams/
```

The script accepts a directory, glob, or multiple file paths. Output goes to stderr (table) + stdout (JSON):

```
┌─ Diagram Audit Results ────────────────────────────────────┐
│ Diagram                        Sev        Shapes  Edges Errors  Warns │
├────────────────────────────────────────────────────────────┤
│ 🔴 data-model                   Critical      62     58      7      4 │
│ 🟡 auth-sequence                Moderate      31     28      3      2 │
│ 🟡 deploy-pipeline              Moderate      18     15      0      6 │
│ 🟢 checkout-flow                Clean         24     22      0      1 │
│ 🟢 user-signup                  Clean         19     17      0      0 │
│ 🟢 payment-flow                 Clean         28     30      0      0 │
│ 🟢 notification-system          Clean         15     12      0      0 │
│ 🟢 architecture                 Clean         35     20      0      0 │
└────────────────────────────────────────────────────────────┘

Total: 8 diagrams — 1 critical, 2 moderate, 5 clean
       10 errors, 13 warnings
```

Presented to user as-is.

### Step 2b: Logic Verification

`$INTENT` is `verify` (not `fix`), so this step runs.

Spawns 8 `orc:drawio` agents **in a single turn** (all `run_in_background=true`). The orchestrator does NOT read XML or search for sources — each agent handles that independently.

Each agent:
1. Reads the `.drawio` XML for its assigned diagram
2. Looks at the title shape, filename, and shape labels to identify what source it represents
3. Searches the codebase with Grep/Glob to find the source file(s)
4. If found, reads both source and diagram, compares steps/edges/labels
5. Reports structured findings

After all agents complete, orchestrator collects results into `$LOGIC_FINDINGS` and presents:

```
| Diagram              | Source                           | Missing | Stale | Wrong Flow |
|----------------------|----------------------------------|---------|-------|------------|
| checkout-flow        | src/checkout/handler.ts          | 1       | 0     | 0          |
| auth-sequence        | src/auth/oauth.ts                | 2       | 1     | 1          |
| deploy-pipeline      | .github/workflows/deploy.yml     | 0       | 0     | 0          |
| data-model           | prisma/schema.prisma             | 3       | 2     | 1          |
| user-signup          | src/auth/signup.ts               | 0       | 0     | 0          |
| payment-flow         | src/billing/charge.ts            | 1       | 0     | 0          |
| notification-system  | src/notifications/dispatcher.ts  | 0       | 1     | 0          |
| architecture         | (source: null)                   | —       | —     | —          |
```

Expanded detail shown for diagrams with findings:

```
checkout-flow (1 missing):
  Missing: "Apply discount" step — added in recent PR, not yet in diagram

auth-sequence (2 missing, 1 stale, 1 wrong flow):
  Missing: "Refresh token rotation" step, "Rate limit check" decision
  Stale: "Legacy session cookie" branch — removed from source 3 commits ago
  Wrong flow: Edge from "Validate token" goes to "Grant access" but source checks
              permissions first via authorizeUser()

data-model (3 missing, 2 stale, 1 wrong flow):
  Missing: "AuditLog" table, "UserPreferences" table, "team_id" FK on Project
  Stale: "LegacyAuth" table, "api_key" column on User — both dropped in migration
  Wrong flow: "Order → Invoice" shown as 1:1 but source is 1:many

notification-system (1 stale):
  Stale: "SMS provider" shape — removed, now email-only
```

### User asked to verify → present and ask

The user asked to "check" and "verify", so the skill does NOT proceed to fixes automatically. It asks:

```
AskUserQuestion: "Logic verification complete. Want to proceed to fixes?"
  - "Fix all (routing + logic)" — fix XML issues and update diagram content
  - "Fix routing only" — fix anchors/overlaps, leave content as-is
  - "Fix logic only" — update shapes/edges to match source, don't touch routing
  - "Pick diagrams" — choose which to fix
  - "Report only" ← user picks this
```

User picks "Report only" → skill stops. No files modified.

### Steps 3–6: Skipped

User asked to verify, not fix — these steps do not execute.

### Step 7: Present Results

Summary of what was found (no "before/after" since nothing was fixed):

```
8 diagrams audited
  - XML: 1 critical, 2 moderate, 5 clean (10 errors, 13 warnings)
  - Logic: 4 with drift, 3 matching, 1 source not identified
  - No fixes applied (report-only mode)
```

## How other prompts would execute differently

| Prompt | What the skill understands | Steps that run |
|--------|---------------------------|----------------|
| `/compound-diagram check logic` | Verify all, report findings | 1 → 2 → 2b → ask → 7 |
| `/compound-diagram fix the routing` | Fix routing on all diagrams | 1 → 2 → 4 → 5 → 6 → 7 |
| `/compound-diagram verify logic and fix routing` | Check logic then fix | 1 → 2 → 2b → 3 → 4 → 5 → 6 → 7 |
| `/compound-diagram` | Compound all diagrams (full pipeline) | 1 → 2 → 2b → 3 → (depends on user choice) |
| `/compound-diagram data-model.drawio` | Full pipeline, one file | Same as above but scoped to that file |

## Key behaviors

- **No fixes applied** — user asked to verify, confirmed report-only
- **Source identification delegated to agents** — orchestrator didn't read XML or grep for sources
- **All 8 agents ran in parallel** — spawned in a single turn, not sequential
- **`architecture.drawio` gracefully skipped** — agent couldn't identify a source, reported as such
- **User saw findings before any action** — always, regardless of intent
- **Audit script accepts directory path** — `docs/diagrams/` discovers all `.drawio` files inside
