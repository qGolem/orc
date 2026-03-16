# ADR-6.002: Multi-Language Security Scanning for security-reviewer Agent

## Status
Proposed

## Context

The `security-reviewer` agent currently hardcodes Node.js/Rails-specific tooling (`npm audit`, `npx eslint`, `brakeman`, `bundle audit`) and patterns (`.js`/`.ts`/`.rb` grep filters, `process.env`, `bcrypt.compare()`). To support Rust and Solidity codebases, the agent needs language-specific scanning sections without exceeding 40% line growth (129 → max 181 lines).

## Research Findings

### Web Sources
| Source | Insight | Link |
|--------|---------|------|
| Markaicode | Rust security: cargo audit + clippy + cargo-geiger layered approach; release builds silently wrap on integer overflow | markaicode.com |
| Vultbase | Slither has 100% reentrancy detection rate; Mythril catches deeper path-dependent bugs | vultbase.com |
| Semgrep architecture | Multi-lang scanners use language dispatch by file extension with per-language rule modules sharing a common output format | github.com/semgrep |

### Expert Opinions (Twitter/X)
| Expert | Position | Evidence |
|--------|----------|----------|
| @rustsecurecode (Rust Secure Code WG) | cargo-audit is minimum bar; cargo-deny + cargo-vet for supply chain depth | Maintains RustSec Advisory DB |
| Ralf Jung (Miri creator) | unsafe blocks are soundness proof obligations, not "turn off borrow checker" | Academic research, HN |
| @samczsun | Gold standard for Solidity responsible disclosure; Slither + Mythril together, never just one | Discovered bugs in Yearn, Gnosis Safe |
| @PatrickAlphaC (Cyfrin) | Access control is #1 loss vector ($1.6B+ in H1 2025); reentrancy now #5 but still dangerous | Cyfrin audit data |

### Production Examples (GitHub)
| Repository | How They Solved It |
|------------|-------------------|
| rustsec/rustsec | CI runs cargo audit on push + schedule; `audit.toml` for advisory ignores |
| crytic/slither | 100 built-in detectors; SARIF output for GitHub Code Scanning integration |
| ShiftLeftSecurity/sast-scan | Language dispatch via file-extension-to-scanner mapping; auto-detect or `--type rust,java` |

### Official Guidance
| Source | Recommendation |
|--------|----------------|
| RustSec / Rust Secure Code WG | cargo-audit against RustSec DB; enable overflow-checks in release; minimize unsafe; use vetted crypto crates |
| Clippy docs | 800+ lints; security-relevant: `unwrap_used`, `expect_used`, `integer_arithmetic`, `multiple_unsafe_ops_per_block` |
| OpenZeppelin | ReentrancyGuard, PullPayment, Pausable contracts; "not a substitute for audit" |
| ConsenSys Diligence | Checks-Effects-Interactions mandatory; msg.sender over tx.origin; bound loop iterations |
| SWC Registry | 37 classified weaknesses (SWC-100–136); Slither's 100 detectors are more current reference |
| OWASP SC Top 10 2025 | #1 Access Control, #2 Price Oracle, #3 Logic Errors, #4 Lack of Input Validation, #5 Reentrancy |

## Options Considered

### Option A: Separate per-language agent files
**Approach:** Create `security-reviewer-rust.md` and `security-reviewer-solidity.md` as standalone agents.
**Evidence for:** Zero bloat on existing agent; complete separation of concerns.
**Evidence against:** Duplicates shared content (OWASP checks, emergency protocol, key principles); users must know which agent to invoke; no unified review workflow.

### Option B: Language-labeled sections in single agent file
**Approach:** Add clearly labeled `### Rust` and `### Solidity` subsections within existing structure (Analysis Commands, Input Point Scanning, Code Pattern Review). Generalize language-neutral patterns.
**Evidence for:** Follows Semgrep/sast-scan dispatch model; single agent handles auto-detection; shared OWASP/principles apply universally. Stays within line budget.
**Evidence against:** File grows; risk of confusion if sections not clearly labeled.

### Option C: Plugin/module architecture
**Approach:** Agent file references external per-language rule files loaded at runtime.
**Evidence for:** Maximum extensibility; unlimited language support.
**Evidence against:** Over-engineering for an agent prompt file; no runtime module loading in agent definitions; adds indirection.

## Decision

**Option B: Language-labeled sections in single agent file.**

Rationale:
1. Agent files are prompts, not code — plugin architecture (Option C) doesn't apply
2. OWASP checks, key principles, emergency protocol, and success metrics are language-agnostic — duplication across separate files (Option A) is wasteful
3. The 40% line budget (52 additional lines) is sufficient for Rust and Solidity sections when patterns are expressed concisely
4. Language dispatch via project detection (Cargo.toml → Rust, .sol files → Solidity) mirrors production multi-lang scanner patterns

### Implementation approach:
- Restructure Analysis Commands with `### Node.js/Ruby`, `### Rust`, `### Solidity` subsections
- Restructure Input Point Scanning similarly
- Add Rust and Solidity rows to Code Pattern Review table
- Generalize hardcoded JS references in OWASP section (e.g., "npm audit clean" → "dependency audit clean")
- Keep shared sections (Key Principles, Emergency Response, etc.) language-neutral

## Consequences

### Positive
- Single agent handles all three ecosystems with auto-detection
- Shared security principles apply universally without duplication
- Stays within 40% line growth constraint
- Clearly labeled sections prevent cross-language confusion

### Negative
- File is larger; maintainers must update the right language section
- Adding more languages eventually hits a size ceiling

### Trade-offs
- Conciseness over completeness — only the highest-impact tools and patterns per language, not exhaustive lists. Accepted because agent prompts should be actionable, not encyclopedic.

## References

1. [RustSec Advisory Database](https://rustsec.org/) — canonical Rust vulnerability database
2. [Slither](https://github.com/crytic/slither) — primary Solidity static analyzer
3. [Mythril](https://github.com/ConsenSysDiligence/mythril) — Solidity symbolic execution
4. [SWC Registry](https://swcregistry.io/) — Smart Contract Weakness Classification
5. [OWASP SC Top 10 2025](https://scs.owasp.org/) — current smart contract risk ranking
6. [Clippy Lints](https://rust-lang.github.io/rust-clippy/master/index.html) — Rust lint reference
7. [ConsenSys Best Practices](https://consensysdiligence.github.io/smart-contract-best-practices/) — Solidity security patterns
8. [ShiftLeftSecurity/sast-scan](https://github.com/ShiftLeftSecurity/sast-scan) — multi-lang scanner architecture reference

---
*Generated by orc-adr on 2026-03-15*
