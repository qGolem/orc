# Project

## Commands

```bash
forge build
forge test -vvv
forge coverage
forge fmt
```

## Style

- NatSpec on all public/external functions
- Custom errors over `require()` strings
- Events for all state changes
- CEI pattern (Checks-Effects-Interactions)
- Functions ≤100 lines, complexity ≤8, ≤5 params

## Analysis Tools

| Purpose | Tool | Command |
|---------|------|---------|
| Structure | `tree` | `tree -L 2 -I 'node_modules\|out\|cache\|lib\|.git'` |
| Contract summary | Slither | `slither . --print contract-summary` |
| Call graph | Slither | `slither . --print call-graph` |
| Inheritance | Slither | `slither . --print inheritance-graph` |
| Storage layout | Forge | `forge inspect <Contract> storageLayout` |

## Testing

```bash
forge test                                    # all tests
forge test --match-test <name>                # single test
forge test --match-contract <name>            # single contract
forge test -vvvvv                             # full trace
forge test --fork-url $RPC_URL                # fork tests
forge coverage                                # coverage report
```

### Test Patterns

- Integration: `test/` mirrors `src/` structure
- Fuzz: `testFuzz_` prefix, use `bound()` over `vm.assume()`
- Fork: `vm.createSelectFork()`, `deal()` for token balances
- Invariant: handler contracts under `test/invariant/handlers/`

## Security

```bash
slither .                                     # full analysis
slither . --print human-summary               # quick overview
forge test --fuzz-runs 10000                  # deeper fuzzing
```

## Deployment

- EIP-1967 proxy pattern where upgradeable
- CREATE2 for deterministic addresses
- `forge verify-contract` for Etherscan verification
- Input/output JSON pattern for deployment configs

## Available Skills

All at `~/.claude/skills/`. Invoke with `/skill-name` or via `Skill` tool.

### Solidity Audit

| Skill | Trigger |
|-------|---------|
| `/sc-auditor-security` | Full Map-Hunt-Attack audit with slither, aderyn, echidna, medusa, halmos |
| `/pashov-solidity-auditor` | "audit", "check this contract", "review for security" |
| `/audit-reentrancy` | Reentrancy, ERC777, callback, CEI pattern, nonReentrant |
| `/audit-math-precision` | Math/precision loss patterns |
| `/audit-oracle` | Oracle manipulation/staleness |
| `/audit-liquidation` | Liquidation mechanism vulnerabilities |
| `/audit-liquidation-calculation` | Liquidation calculation accuracy |
| `/audit-liquidation-dos` | Liquidation DoS vectors |
| `/audit-unfair-liquidation` | Unfair liquidation detection |
| `/audit-lending` | Lending protocol vulnerabilities |
| `/audit-auction` | Auction vulnerability patterns |
| `/audit-clm` | Concentrated liquidity manager audit |
| `/audit-signature` | Signature-related vulnerabilities |
| `/audit-slippage` | Slippage protection audit |
| `/audit-staking` | Staking mechanism audit |
| `/audit-state-validation` | State validation patterns |
| `/audit-prep-assistant` | Audit preparation workflow |

### Security Analysis

| Skill | Trigger |
|-------|---------|
| `/token-integration-analyzer` | ERC20/ERC721 conformity, weird token patterns (Trail of Bits checklist) |
| `/entry-point-analyzer` | Map state-changing entry points and access control |
| `/audit-context-building` | Build audit context from codebase |
| `/code-maturity-assessor` | Trail of Bits maturity scorecard |
| `/guidelines-advisor` | Security guidelines advisor |
| `/secure-workflow-guide` | Secure development workflow |
| `/sharp-edges` | Find footgun APIs and dangerous defaults |
| `/fp-check` | Verify/triage suspected security bugs |
| `/spec-to-code-compliance` | Verify code matches specification |
| `/variant-analysis` | Find variants of known bugs |
| `/insecure-defaults` | Detect fail-open defaults |

### Testing & Verification

| Skill | Trigger |
|-------|---------|
| `/property-based-testing` | Property-based test generation |
| `/differential-review` | Security-focused PR/diff review |
| `/supply-chain-risk-auditor` | Dependency health and supply chain risk |

### Static Analysis

| Skill | Trigger |
|-------|---------|
| `/semgrep` | `run semgrep` — static analysis scan |
| `/semgrep-rule-creator` | Create custom Semgrep rules |
| `/semgrep-rule-variant-creator` | Create Semgrep rule variants for other languages |
| `/codeql` | `run codeql` — interprocedural taint tracking |
| `/sarif-parsing` | Parse SARIF output from static analyzers |

### Multi-Chain Scanners

| Skill | Chain |
|-------|-------|
| `/solana-vulnerability-scanner` | Solana / Anchor |
| `/cairo-vulnerability-scanner` | Cairo / StarkNet |
| `/cosmos-vulnerability-scanner` | CosmWasm / Cosmos SDK |
| `/substrate-vulnerability-scanner` | Substrate / Polkadot |
| `/ton-vulnerability-scanner` | TON / FunC |
| `/algorand-vulnerability-scanner` | Algorand / TEAL |

