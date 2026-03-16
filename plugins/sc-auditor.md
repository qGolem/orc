# SC-Auditor

**Repo**: https://github.com/Archethect/sc-auditor
**Install**: `/plugin install github.com/Archethect/sc-auditor`
**Domain**: Solidity Audit
**License**: None (all rights reserved)

## Skills

| Skill | Description | Triggers on |
|-------|-------------|-------------|
| `security-auditor` | 9-phase state-machine smart contract audit (Map-Hunt-Attack methodology) | `/security-auditor`, "audit this contract" |

## Pipeline Phases

Strict state-machine — each phase must complete before the next:

```
RESUME CHECK → RESOLVE INPUT → SETUP → MAP → [user gate] → HUNT → [user gate] → ATTACK → VERIFY → JUDGE → REPORT
```

1. **RESUME CHECK** — detect prior audit state, resume if possible
2. **RESOLVE INPUT** — identify target contracts and scope
3. **SETUP** — run static analysis (Slither, Aderyn), discover Solidity files
4. **MAP** — build SystemMapArtifact (architecture, attack surfaces, invariants)
5. **[user gate]** — user reviews map before proceeding
6. **HUNT** — 6 parallel hunt lanes, each targeting a vulnerability class
7. **[user gate]** — user reviews hunt findings before attack phase
8. **ATTACK** — trace call paths, Devil's Advocate protocol, exploit sketches, PoC generation
9. **VERIFY** — independent challenge with inversion mandate (skeptic agent)
10. **JUDGE** — proof-based conflict resolution ("prove it or lose it")
11. **REPORT** — consolidated findings with severity, confidence, and PoCs

## Hunt Lanes

| Lane | Focus |
|------|-------|
| Callback Liveness | Reentrancy, griefing, honeypots, withdrawal blockage |
| Accounting Entitlement | Stale balances, entitlement drift, reward attribution |
| Semantic Consistency | Unit mismatches, formula drift, magic numbers, decimal errors |
| Token Oracle Statefulness | Approval abuse, fee-on-transfer, oracle staleness/manipulation |
| Economic Differential | Deposit/withdraw asymmetry, boundary behavior, fee compounding |
| Adversarial Deep | Cross-contract chaining, flash loan, governance/sandwich attacks |

## MCP Tools

8 integrated tools available during audit:

| Tool | Underlying | Purpose |
|------|-----------|---------|
| `mcp__sc-auditor__run-slither` | Slither | Python static analysis |
| `mcp__sc-auditor__run-aderyn` | Aderyn | Rust static analysis |
| `mcp__sc-auditor__run-echidna` | Echidna | Property-based fuzzing |
| `mcp__sc-auditor__run-medusa` | Medusa | Fuzzing |
| `mcp__sc-auditor__run-halmos` | Halmos | Symbolic execution |
| `mcp__sc-auditor__search_findings` | Solodit | Vulnerability intelligence API |
| `mcp__sc-auditor__get_checklist` | Cyfrin | Audit checklist |
| `mcp__sc-auditor__generate-foundry-poc` | Foundry | PoC generation |

## Sub-Agent Prompts

| Prompt | Role |
|--------|------|
| `setup.md` | SETUP — run static analysis, discover files |
| `map.md` | MAP — build system architecture artifact |
| `hunt-callback-liveness.md` | HUNT lane: reentrancy, griefing |
| `hunt-accounting-entitlement.md` | HUNT lane: balance/reward drift |
| `hunt-semantic-consistency.md` | HUNT lane: unit/formula errors |
| `hunt-token-oracle-statefulness.md` | HUNT lane: token/oracle abuse |
| `hunt-economic-differential.md` | HUNT lane: deposit/withdraw asymmetry |
| `hunt-adversarial-deep.md` | HUNT lane: flash loans, sandwich, governance |
| `attack.md` | ATTACK — call path tracing, exploit sketches |
| `da-protocol.md` | Devil's Advocate (6-dimension evaluation) |
| `skeptic.md` | VERIFY — independent challenge, inversion mandate |
| `judge.md` | JUDGE — proof-based conflict resolution |

Also ships a Codex CLI config at `skills/security-auditor/agents/openai.yaml`.

## When to use

Deep Solidity security audits requiring integrated tool support. The 9-phase state-machine ensures systematic coverage — no hunt lane is skipped. The Devil's Advocate protocol and skeptic verification reduce false positives. Best for audits where you want automated Slither+Aderyn+Echidna+Medusa+Halmos integration in a single workflow.

## Pairs with

- **slither-mcp** — sc-auditor integrates Slither via its own MCP tools, but standalone slither-mcp gives you ad-hoc access outside the audit pipeline
- **trailofbits-skills** — broader security skills (fuzzing handbook, supply chain, multi-chain) that complement sc-auditor's Solidity focus
- **pashov-skills** — different methodology (vector-scan vs. hunt-lane); run both for coverage
