# Pashov Skills

**Repo**: https://github.com/pashov/skills
**Install**: `/plugin install github.com/pashov/skills`
**Domain**: Solidity Audit
**License**: MIT

## Skills

| Skill | Description | Triggers on |
|-------|-------------|-------------|
| `solidity-auditor` | Security audit of Solidity code with parallel scanning agents. Modes: default (full repo scan), DEEP (+ adversarial reasoning), or specific file(s). | "audit", "check this contract", "review for security" |

## Agents

| Agent | Model | Description |
|-------|-------|-------------|
| `vector-scan-agent` (×4) | Sonnet | Scans Solidity contracts against partitioned attack vector sets. Triages vectors, deep pass on survivors, FP gates, formats confirmed findings. 4 parallel instances, each with a different vector partition. |
| `adversarial-reasoning-agent` (×1) | Opus | DEEP mode only. Free-form adversarial reasoning — no reference vector files. Seeks every way to steal, lock, grief, or manipulate. Constructs concrete attack paths for logic errors, access control gaps, economic exploits. |

## Workflow

1. **Default mode**: 4 parallel `vector-scan-agent` instances scan the codebase, each covering a different partition of the attack vector space
2. **DEEP mode**: Same as default + 1 `adversarial-reasoning-agent` (Opus) that reasons from first principles without vector files
3. **Merge**: Findings from all agents are deduplicated and merged into a single report
4. **Triage**: 3-tier severity system — findings ranked by confidence and impact

## When to use

Fast (<5 min) security feedback during Solidity development. The parallel vector-scan approach covers breadth quickly, while DEEP mode adds adversarial reasoning for thoroughness. Based on methodology from a prominent independent auditor with a strong track record. Best for iterative "audit while you code" workflows rather than full formal audits.

## Pairs with

- **sc-auditor** — sc-auditor's hunt-lane methodology is complementary to Pashov's vector-scan approach; run both for maximum coverage
- **trailofbits-skills** — Trail of Bits provides broader security tooling (fuzzing, static analysis) that feeds into the audit
- **slither-mcp** — real-time Slither results during development, feeding into Pashov's vector scanning
