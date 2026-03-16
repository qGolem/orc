# Auditmos Skills

**Repo**: https://github.com/auditmos/skills
**Install**: `/plugin install github.com/auditmos/skills`
**Domain**: Solidity Audit (DeFi-specific)
**License**: MIT

## Skills

14 DeFi-specific audit skills, each with checklist, examples, reference docs, and report template:

| Skill | Description | Triggers on |
|-------|-------------|-------------|
| `audit-auction` | Auction mechanism security — bid validation, economic exploits | Auction contracts |
| `audit-clm` | Concentrated Liquidity Management — position management, fee collection | CLM vaults, Uniswap V3-style |
| `audit-lending` | Lending protocol vulnerabilities — interest rate manipulation, collateral | Lending protocols |
| `audit-liquidation` | Liquidation mechanism security — economic exploits, incentive misalignment | Liquidation logic |
| `audit-liquidation-calculation` | Liquidation calculation errors — precision issues, edge cases | Liquidation math |
| `audit-liquidation-dos` | Liquidation DoS attacks — gas griefing, front-running protection | Liquidation availability |
| `audit-math-precision` | Arithmetic errors — decimal precision, rounding, overflow/underflow | Math-heavy contracts |
| `audit-oracle` | Price feed manipulation — stale data, oracle dependency risks | Oracle integrations |
| `audit-reentrancy` | Reentrancy vulnerabilities — cross-function attacks, external call patterns | External calls |
| `audit-signature` | EIP-712 vulnerabilities — ecrecover misuse, replay attacks, malleability | Signature verification |
| `audit-slippage` | Slippage/MEV protection — sandwich attacks, deadline validation | DEX swaps, AMMs |
| `audit-staking` | Staking contract security — reward distribution, slashing mechanisms | Staking contracts |
| `audit-state-validation` | Access control bypasses — input validation, state consistency | Permission logic |
| `audit-unfair-liquidation` | Unfair liquidation attacks — MEV extraction, economic manipulation | Liquidation fairness |

### Shared Resource

All 14 skills reference a shared `skills/always-checklist.md` — a cross-cutting checklist applied to every audit regardless of the specific skill invoked.

### Skill Structure

Each skill contains:
- `SKILL.md` — skill definition and triggers
- `checklist.md` — domain-specific audit checklist
- `example.md` — example findings and reports
- `reference.md` — reference documentation
- `templates/report-template.md` — standardized report format

## Agents

None — skills only, no agent definitions.

## When to use

DeFi protocol audits where you need domain-specific vulnerability detection. Each skill targets a specific DeFi primitive (lending, liquidation, oracles, staking, auctions, CLM). The granularity means you can pick the exact skills that match your protocol's components rather than running a generic audit. Particularly strong on liquidation (3 dedicated skills covering mechanics, calculations, and DoS) and MEV/slippage protection.

## Pairs with

- **sc-auditor** — sc-auditor provides the general audit pipeline; auditmos skills add DeFi-specific depth
- **pashov-skills** — Pashov's vector-scan approach can catch issues that domain-specific checklists miss
- **slither-mcp** — static analysis feeds into the audit checklist verification
- **trailofbits-skills** — `token-integration-analyzer` complements auditmos' oracle and slippage skills
