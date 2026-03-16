# ADR-6.006: Multi-Language Silent Failure Patterns for silent-failure-hunter Agent

## Status
Proposed

## Context

The `silent-failure-hunter` agent (131 lines) uses language-neutral framing but includes JS/TS-specific references: `constants/errorIds.ts`, Sentry error IDs, `logForDebugging`/`logError`/`logEvent` functions, optional chaining (`?.`), and `null/undefined` defaults. To support Rust and Solidity codebases, the agent needs language-specific silent failure pattern catalogs without exceeding 40% line growth (131 → max 183 lines).

ADR6.001 (build-error-resolver) and ADR6.002 (security-reviewer) established the "language-labeled sections" pattern for multi-lang agent updates. Both used detection preambles and per-language subsections within existing structure, staying within line budgets.

## Research Findings

### Web Sources
| Source | Insight |
|--------|---------|
| Rust Book Ch09 | `unwrap()` acceptable only in tests, prototyping, and provably-safe invariants; `?` operator is the recommended propagation pattern |
| Clippy restriction lints | `unwrap_used`, `let_underscore_must_use`, `wildcard_enum_match_arm` are opt-in lints targeting silent failures — not enabled by default |
| Solidity docs | Low-level calls return `(bool, bytes)` and do NOT auto-revert; calling non-existent contracts returns `true` — a silent no-op |
| OWASP SC Top 10 | Unchecked call return values are SC10; access control failures are #1 |
| SWC Registry | SWC-104 classifies unchecked call return values as a known weakness |

### Expert Opinions (Twitter/X)
| Expert | Position |
|--------|----------|
| @rtfeldman (Elm/Rust) | `unwrap` was a design mistake — "code that can panic should stand out" |
| burntsushi (ripgrep) | `unwrap()` is fine for proven invariants; prefer `anyhow`/`?` in applications |
| @penberg | `unwrap()` is an assertion enforcing an invariant, not "trust me bro" |
| @mudit__gupta (Polygon CISO) | Force DAO exploit was unchecked ERC20 transfer return — "a well known bug" |
| @danrobinson (Paradigm) | Solidity "loves features that obfuscate control flow" — makes silent failures harder to spot |
| @summit_defi | "Many Solidity developers misunderstand how try/catch really works" |

### Production Examples (GitHub)
| Repository | How They Solved It |
|------------|-------------------|
| [rust-clippy](https://github.com/rust-lang/rust-clippy) | 700+ lints; `let_underscore_lock` was important enough to uplift into rustc itself |
| [crytic/slither](https://github.com/crytic/slither) | `unchecked-lowlevel` (Medium), `unchecked-send` (Medium), `unchecked-transfer` (High) — two-axis classification (impact × confidence) |
| [serenity-rs](https://github.com/serenity-rs/serenity) | Added `#![deny(clippy::let_underscore_must_use)]` to prevent silently discarding must-use values |
| [ultimate_bug_scanner](https://github.com/Dicklesworthstone/ultimate_bug_scanner) | Rust module detects guarded unwraps, spawn-without-join, lock-unwrap patterns via regex |
| [code-sentinel](https://github.com/salrad22/code-sentinel) | MCP server with 93 "deceptive pattern" detectors including empty catches and error-hiding fallbacks across 13+ languages |

### Reference Examples (External Agent Prompts)
| Agent/Project | Adoptable Pattern |
|---------------|-------------------|
| [wshobson/agents — error-handling-patterns](https://github.com/wshobson/agents/blob/main/plugins/developer-essentials/skills/error-handling-patterns/SKILL.md) | Per-language code blocks with bad/good examples; categorizes errors as Recoverable vs Unrecoverable |
| [matsengrp/claude-code-agents — clean-code-reviewer](https://github.com/matsengrp/claude-code-agents/blob/main/clean-code-reviewer.md) | "Fail-Fast Philosophy: prefer stopping execution over silently handling errors" as explicit directive |
| [ultimate_bug_scanner — ubs-rust.sh](https://github.com/Dicklesworthstone/ultimate_bug_scanner) | Acquisition/release pairing tables: spawn/join, lock/unlock — detects "guarded unwrap" where `if let` check exists but unwrap used elsewhere |
| [code-sentinel](https://github.com/salrad22/code-sentinel) | "Deceptive pattern" framing — code that looks correct but silently fails, distinct from missing error handling |

### Official Guidance
| Source | Recommendation |
|--------|----------------|
| Rust Book | `Result` is the default for functions that might fail; `panic!` only for invariant violations |
| Clippy docs | `unwrap_used` and `let_underscore_must_use` are restriction lints (opt-in); `unused_must_use` is warn-by-default in rustc |
| Solidity docs | "Always check the return value" of low-level calls; `assert()` is for invariants only, `require()` for input validation |
| Solidity 0.8.27+ | Custom errors in `require()` — gas-efficient alternative to string messages |

## Options Considered

### Option A: Separate per-language agent files
**Evidence for:** Zero bloat on existing agent.
**Evidence against:** Duplicates the 5 core principles, review process, output format, and tone sections (70+ lines). Users must choose which agent to invoke. ADR6.001 and ADR6.002 both rejected this approach.

### Option B: Language-labeled subsections in single agent file
**Evidence for:** Follows the proven pattern from ADR6.001 (build-error-resolver) and ADR6.002 (security-reviewer). Core principles and review process are language-agnostic. Rust's `Result` and Solidity's `bool` returns are direct analogs of JS try/catch — the silent failure concept transfers. Stays within line budget.
**Evidence against:** File grows; language-specific patterns need clear labeling.

### Option C: External pattern catalog files
**Evidence for:** Unlimited extensibility; agent stays slim.
**Evidence against:** Agent definitions are prompts, not code — no runtime module loading. Over-engineering for the scope.

## Decision

**Option B: Language-labeled subsections in single agent file.**

Rationale:
1. ADR6.001 and ADR6.002 proved this pattern works — both stayed within line budgets and maintained agent coherence
2. The 5 core principles (silent failures unacceptable, actionable feedback, explicit fallbacks, specific catches, no production mocks) are universal — Rust's `.unwrap()` and Solidity's unchecked `.call()` are language-specific manifestations of the same anti-patterns
3. The review process (identify → scrutinize → examine → check → validate) is language-agnostic; only the "what to look for" changes per language

### Implementation approach:

1. **Generalize "Special Considerations"** — Move project-specific JS/TS references (`logForDebugging`, `errorIds.ts`, Sentry) into a JS/TS-labeled subsection; add Rust and Solidity subsections alongside
2. **Add "Hidden Failures" per-language patterns** — Extend section 4 ("Check for Hidden Failures") with Rust and Solidity pattern rows, following the table format from security-reviewer (ADR6.002):

   **Rust patterns to add:**
   | Pattern | Severity | What it hides |
   |---------|----------|---------------|
   | `.unwrap()` in non-test code | HIGH | Panics instead of propagating; no recovery path |
   | `let _ = result_fn()` | HIGH | Discards `#[must_use]` Result — compiler suggests this pattern |
   | `match ... _ => {}` on error enums | MEDIUM | Swallows new error variants silently |
   | `.ok()` discarding errors | MEDIUM | Converts Result→Option, throws away error info |

   **Solidity patterns to add:**
   | Pattern | Severity | What it hides |
   |---------|----------|---------------|
   | `.call()` without checking bool return | CRITICAL | Execution continues after failed transfer (SWC-104) |
   | Empty `catch {}` in try/catch | HIGH | Swallows external call failures entirely |
   | `require(condition)` without message | MEDIUM | Reverts but debugging/monitoring is impossible |
   | `assert()` for input validation | MEDIUM | Wrong semantics — wastes gas, signals invariant violation |

3. **Keep all other sections unchanged** — Core principles, review process steps 1-3, output format, and tone are already language-neutral

Concrete prompt snippets from already-updated agents that validate this approach:

- **build-error-resolver** (ADR6.001): Uses a "Language Detection" preamble with marker-file table, then per-language error/fix tables. The workflow section is language-agnostic.
- **security-reviewer** (ADR6.002): Uses `### Node.js / Ruby`, `### Rust`, `### Solidity` subsections within "Analysis Commands" and "Input Point Scanning". Added Rust/Solidity rows to the code pattern table with `**Rust:**` and `**Solidity:**` prefixes.

## Consequences

### Positive
- Single agent handles JS/TS, Rust, and Solidity silent failure detection
- Core principles and review process remain universal — no duplication
- Adding a new language costs ~6-8 lines (pattern table rows + special considerations subsection)
- Estimated growth: ~35-45 lines (27-34%), within 40% budget

### Negative
- File is denser; reviewers must find the right language section
- Rust and Solidity pattern lists are necessarily abbreviated — cannot be exhaustive

### Trade-offs
- Conciseness over exhaustiveness — only the highest-impact silent failure patterns per language, not every possible variant. Accepted because the agent prompt should direct the LLM's attention to common patterns, not replace Clippy/Slither.

## References
1. [Rust Book — Error Handling](https://doc.rust-lang.org/book/ch09-00-error-handling.html)
2. [Clippy Lints — unwrap_used, let_underscore_must_use](https://rust-lang.github.io/rust-clippy/master/index.html)
3. [Solidity Docs — Error Handling](https://docs.soliditylang.org/en/latest/control-structures.html)
4. [SWC-104 — Unchecked Call Return Value](https://swcregistry.io/docs/SWC-104/)
5. [OWASP Smart Contract Top 10 — SC10](https://owasp.org/www-project-smart-contract-top-10/2023/en/src/SC10-unchecked-external-calls.html)
6. [Slither Detector Documentation](https://github.com/crytic/slither/wiki/Detector-Documentation)
7. [burntsushi — Using unwrap() in Rust is Okay](https://burntsushi.net/unwrap/)
8. [wshobson/agents — Error Handling Patterns Skill](https://github.com/wshobson/agents/blob/main/plugins/developer-essentials/skills/error-handling-patterns/SKILL.md)
9. [Dicklesworthstone/ultimate_bug_scanner](https://github.com/Dicklesworthstone/ultimate_bug_scanner)
10. [salrad22/code-sentinel](https://github.com/salrad22/code-sentinel)
11. [ADR6.001 — build-error-resolver multi-lang](docs/adr/ADR6.001-build-error-resolver-multi-lang.md)
12. [ADR6.002 — security-reviewer multi-lang](docs/adr/ADR6.002-security-reviewer-multi-lang.md)

---
*Generated by orc-adr on 2026-03-15*
