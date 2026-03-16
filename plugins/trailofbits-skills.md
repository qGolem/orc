# Trail of Bits Skills

**Repo**: https://github.com/trailofbits/skills
**Install**: `/plugin install github.com/trailofbits/skills`
**Domain**: Security (General), Smart Contract Security, Reverse Engineering, Testing
**License**: CC-BY-SA-4.0

## Skills

58 skills across 30 plugins:

### Smart Contract Security (building-secure-contracts — 11 skills)

| Skill | Description | Triggers on |
|-------|-------------|-------------|
| `algorand-vulnerability-scanner` | Algorand-specific vulnerability detection | Algorand/TEAL contracts |
| `audit-prep-assistant` | Pre-audit preparation and checklist | "audit prep", pre-engagement |
| `cairo-vulnerability-scanner` | Cairo/StarkNet vulnerability detection | `.cairo` files |
| `code-maturity-assessor` | Codebase maturity and risk scoring | "maturity", "code quality" |
| `cosmos-vulnerability-scanner` | Cosmos SDK vulnerability detection | Cosmos/CosmWasm contracts |
| `guidelines-advisor` | Secure development guidelines | "guidelines", "best practices" |
| `secure-workflow-guide` | Secure development workflow | CI/CD security |
| `solana-vulnerability-scanner` | Solana program vulnerability detection | Solana/Anchor programs |
| `substrate-vulnerability-scanner` | Substrate pallet vulnerability detection | Substrate pallets |
| `token-integration-analyzer` | ERC-20/721 integration risks, 24 "weird token" patterns | Token integrations |
| `ton-vulnerability-scanner` | TON smart contract vulnerability detection | TON/FunC contracts |

### Code Auditing (11 skills)

| Skill | Description | Triggers on |
|-------|-------------|-------------|
| `agentic-actions-auditor` | Audit AI agent tool-use actions for safety | Agentic workflows |
| `audit-context-building` | Build audit context with function analyzer agent | Pre-audit analysis |
| `burpsuite-project-parser` | Parse Burp Suite project files | `.burp` files |
| `differential-review` | Diff-based security review | PR reviews, code diffs |
| `entry-point-analyzer` | State-changing entry point analysis (Solidity, Vyper, Solana, Move, TON, CosmWasm) | Contract entry points |
| `fp-check` | False positive verification with data-flow + exploitability + PoC agents | Audit finding triage |
| `insecure-defaults` | Detect insecure default configurations | Config files |
| `semgrep-rule-creator` | Author custom Semgrep rules | "semgrep rule" |
| `semgrep-rule-variant-creator` | Create variants of existing Semgrep rules | Semgrep tuning |
| `sharp-edges` | Identify footgun patterns and design risks | Code review |
| `supply-chain-risk-auditor` | Dependency and supply chain risk assessment | `package.json`, `Cargo.toml` |

### Static Analysis (3 skills)

| Skill | Description | Triggers on |
|-------|-------------|-------------|
| `codeql` | CodeQL query authoring and analysis | "codeql" |
| `sarif-parsing` | Parse SARIF static analysis results | `.sarif` files |
| `semgrep` | Semgrep rule execution and tuning | "semgrep" |

### Testing Handbook (15 skills)

| Skill | Description | Triggers on |
|-------|-------------|-------------|
| `address-sanitizer` | ASan configuration and analysis | Memory bugs, C/C++ |
| `aflpp` | AFL++ fuzzing setup and campaigns | "afl", "fuzzing" |
| `atheris` | Python fuzzing with Atheris | Python fuzzing |
| `cargo-fuzz` | Rust fuzzing with cargo-fuzz | `cargo fuzz` |
| `constant-time-testing` | Timing side-channel verification | Crypto code |
| `coverage-analysis` | Code coverage analysis and gaps | Coverage reports |
| `fuzzing-dictionary` | Fuzzing dictionary generation | Fuzzer setup |
| `fuzzing-obstacles` | Diagnose fuzzing blockers | Stuck fuzzers |
| `harness-writing` | Fuzz harness authoring | Harness creation |
| `libafl` | LibAFL fuzzer development | "libafl" |
| `libfuzzer` | libFuzzer setup and usage | "libfuzzer" |
| `ossfuzz` | OSS-Fuzz integration | "ossfuzz" |
| `ruzzy` | Ruby fuzzing with Ruzzy | Ruby fuzzing |
| `testing-handbook-generator` | Generate testing handbooks | Test documentation |
| `wycheproof` | Wycheproof test vector integration | Crypto testing |

### Verification (4 skills)

| Skill | Description | Triggers on |
|-------|-------------|-------------|
| `constant-time-analysis` | Verify constant-time execution | Crypto implementations |
| `property-based-testing` | Property-based test generation | "property test", invariants |
| `spec-to-code-compliance` | Verify code matches specification | Spec documents |
| `zeroize-audit` | Memory zeroization audit (11-agent pipeline with MCP tooling) | Sensitive data in memory |

### Other (14 skills)

| Skill | Description | Triggers on |
|-------|-------------|-------------|
| `ask-questions-if-underspecified` | Prompt for missing requirements | Vague requests |
| `claude-in-chrome-troubleshooting` | Debug Chrome extension issues | Chrome extension |
| `debug-buttercup` | Infrastructure debugging | "buttercup" |
| `designing-workflow-skills` | Skill authoring guide | "design skill" |
| `devcontainer-setup` | Dev container configuration | `.devcontainer` |
| `dwarf-expert` | DWARF debug format analysis | Binary analysis |
| `firebase-apk-scanner` | Firebase config extraction from APKs | `.apk` files |
| `git-cleanup` | Git repository maintenance | "git cleanup" |
| `interpreting-culture-index` | Culture index interpretation | Team dynamics |
| `let-fate-decide` | Random decision maker | Indecision |
| `modern-python` | Modern Python patterns | Python modernization |
| `seatbelt-sandboxer` | macOS sandbox profile authoring | Sandbox profiles |
| `second-opinion` | Cross-LLM review via MCP (Codex, Gemini) | Second opinions |
| `skill-improver` | Improve existing skill definitions | Skill maintenance |
| `variant-analysis` | Find code variants of known bugs | "variant", pattern matching |
| `yara-rule-authoring` | YARA rule creation for malware | Malware analysis |

## Agents

17 agents across 6 plugins:

| Agent | Plugin | Description |
|-------|--------|-------------|
| `function-analyzer` | audit-context-building | Analyze function-level security properties |
| `data-flow-analyzer` | fp-check | Trace data flow for false positive verification |
| `exploitability-verifier` | fp-check | Verify exploitability of findings |
| `poc-builder` | fp-check | Build proof-of-concept exploits |
| `spec-compliance-checker` | spec-to-code-compliance | Check code against spec |
| `semgrep-scanner` | static-analysis | Run Semgrep scans |
| `workflow-skill-reviewer` | designing-workflow-skills | Review skill definitions |
| `0-preflight` | zeroize-audit | Preflight checks |
| `1-mcp-resolver` | zeroize-audit | MCP tool resolution |
| `2-source-analyzer` | zeroize-audit | Source code analysis |
| `2b-rust-source-analyzer` | zeroize-audit | Rust-specific source analysis |
| `3-tu-compiler-analyzer` | zeroize-audit | Translation unit analysis |
| `3b-rust-compiler-analyzer` | zeroize-audit | Rust compiler analysis |
| `4-report-assembler` | zeroize-audit | Assemble audit report |
| `5-poc-generator` | zeroize-audit | Generate PoC |
| `5b-poc-validator` | zeroize-audit | Validate PoC |
| `5c-poc-verifier` | zeroize-audit | Verify PoC |
| `6-test-generator` | zeroize-audit | Generate tests |

## When to use

Security audits across any language or chain. The breadth is unmatched — 11 blockchain-specific vulnerability scanners, a full fuzzing toolkit (AFL++, libFuzzer, LibAFL, cargo-fuzz), static analysis integration (Semgrep, CodeQL, SARIF), and a production false-positive verification pipeline with data-flow + exploitability + PoC agents. The `zeroize-audit` skill alone runs an 11-agent pipeline with MCP tooling for memory safety verification.

## Pairs with

- **sc-auditor** — Trail of Bits provides the broad security skills; sc-auditor provides deep Solidity-specific state-machine auditing
- **slither-mcp** — Trail of Bits maintains Slither; use slither-mcp for real-time static analysis alongside these skills
- **pashov-skills** — Pashov's vector-scan approach complements Trail of Bits' methodology-driven approach
