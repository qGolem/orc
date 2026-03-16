# orc — Claude Code Plugin

## Project Structure

This is a skills/agents plugin repo, not a conventional TypeScript project.

| Location | Contents |
|----------|----------|
| `skills/` | Plugin skills (namespaced `orc:`) |
| `.claude/skills/` | Local skills (no namespace) |
| `.claude/agents/` | Agent definitions |
| `.claude/hooks/` | Hook scripts (TypeScript, runs via Bun) |
| `.claude/context/` | Generated codebase maps |

No `src/` directory. Use `tree -L 3 -P '*.md' skills/` or `tree -L 2 .claude/` for structure.

Agents target multiple languages. When developing or testing agents, use the appropriate analysis tools:

| Purpose | TS/JS | Rust | Solidity |
|---------|-------|------|----------|
| Dependencies | `madge --circular src/` | `cargo modules dependencies --acyclic` | `slither . --print inheritance-graph` |
| Call chains | `/dive symbol depth` | Grep-based tracing | `slither . --print call-graph` |
| Structure | file analysis | `cargo modules structure --lib` | `slither . --print contract-summary` |
| Dep tree | `madge --orphans src/` | `cargo tree --depth 2` | `forge inspect <C> storageLayout` |

## Runtime

Bun is the runtime. Use `bun run`, not `npm run` or `pnpm run`.

## Hooks

### Wiring

Hook registration requires BOTH:
1. A script file under `.claude/hooks/` (e.g., `index.ts`)
2. An entry in `.claude/settings.json` under `"hooks"`

Always check both when debugging "hook didn't trigger."

### Testing

Test hooks directly before claiming they work or don't:

```bash
echo '{"session_id":"test","transcript_path":"/tmp/t"}' | bun .claude/hooks/index.ts
```

### Safety

- `.claude/hooks/index.ts` is **live** — changes take immediate effect on the current session
- Read the full file before editing; never infer content from memory or truncated reads
- Do not modify hook behavior without explicit request; hook logic is intentionally experimental

### Deadlock

When a stop hook blocks and no user action resolves it within 2 turns:
1. State the situation once with the exact user action required
2. Stop repeating — no further substantive responses on that topic until user acts
3. Never offer to commit as an escape hatch from a blocked state

## Skills

When a skill instructs spawning multiple background agents in parallel, issue all Agent() tool calls in a single assistant turn. One call per turn is sequential, not parallel.

## Teams

Use `TeamCreate` + named teammates for multi-agent work. Never use standalone `Agent()` for tasks that need skills — standalone agents cannot call skills. See [ADR6.013](docs/adr/ADR6.013-team-workflow-patterns.md) for research behind these patterns.

### Tools

| Tool | Purpose | Notes |
|------|---------|-------|
| `TeamCreate` | Create team + shared task directory | One team per session, no nesting |
| `TeamDelete` | Remove team resources | Fails if teammates still active |
| `TaskCreate` | Add task to shared list | Include `subject`, `description`, optional `activeForm` |
| `TaskUpdate` | Claim, complete, block, or delete tasks | `owner`, `status`, `addBlockedBy`, `addBlocks` |
| `TaskList` | View all tasks + status | Check after each wave completes |
| `TaskGet` | Full details for one task | Use before updating stale tasks |
| `SendMessage` | DM or broadcast to teammates | Broadcast is expensive (N messages); prefer DM |
| `Agent` | Spawn teammate with `team_name` + `name` | Teammates inherit lead's permission mode |

### Wave Execution

For N tasks across priority tiers (fan-out/fan-in pattern):

1. **Setup**: `TeamCreate` → `TaskCreate` all tasks upfront → `TaskUpdate` with `addBlockedBy` for wave dependencies
2. **Per wave**: Spawn all teammates in a **single message** (`run_in_background: true`), each with `team_name` and descriptive `name` (e.g., `w1-build`, `w2-silent`)
3. **Teammate workflow**: `TaskUpdate` claim → do work (use `Skill` tool for skill-backed steps) → `TaskUpdate` complete → `SendMessage` to team-lead
4. **Between waves**: Shutdown completed teammates → `TaskList` to verify → launch next wave
5. **Cross-wave learning**: Later-wave teammates read earlier-wave output as reference examples

### Teammate Prompt Checklist

| Do | Don't |
|----|-------|
| Descriptive names (`w1-build`, `w3-perf`) | Generic names (`teammate-a`, `agent-1`) |
| Tell teammates to use `Skill` tool for skill work | Let teammates inline skill work via Write (SkillFlattening) |
| Include `TaskUpdate` claim + completion in prompt | Assume teammates will figure out task coordination |
| Tell teammates to read reference files from prior waves | Assume teammates have context from other waves |
| Give full context in spawn prompt | Assume inherited conversation history (there is none) |
| Tell teammates to find external examples during research | Limit research to internal codebase only |
| 3-5 teammates per wave, 1-2 tasks each | >6 teammates (diminishing returns, token cost) |

### Recovery

If a teammate crashes (killed terminal, timeout):
1. `TaskList` to find unclaimed/stale in_progress tasks
2. Respawn with same prompt, new name suffix (`w2-test-2`)
3. Teammate picks up from task state, not conversation state

### Anti-Patterns

| Anti-Pattern | Description |
|-------------|-------------|
| Standalone for skills | `Agent()` without `team_name` cannot call skills — use teammates |
| Over-coordination | Making agents coordinate when they could work independently wastes tokens |
| Lazy agent collapse | One agent does all work, system degrades to single-agent |
| Premature multi-agent | Most tasks don't need teams; use for genuinely parallel or specialized work |
| Synchronous everything | Blocking on agent responses when async is possible kills throughput |
| No shared contract | Unclear CLAUDE.md leads to divergent teammate behavior |
