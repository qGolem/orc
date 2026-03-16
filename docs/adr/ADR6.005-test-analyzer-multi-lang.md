# ADR6.005: Test Analyzer Multi-Language Support

## Status
Proposed

## Context
The `test-analyzer` agent (70 lines) is language-agnostic, focusing on behavioral coverage principles. It has no language-specific guidance for Rust or Solidity testing patterns. We need to add Rust (cargo test, proptest, `#[should_panic]`, `mod tests`) and Solidity (forge test, fuzz testing, invariant testing, `vm.expectRevert`) test quality patterns without exceeding 40% line growth (~98 lines max).

The agent's core philosophy — behavioral coverage over line coverage, pragmatic over pedantic — must be preserved. New sections should add language-specific *quality heuristics*, not testing tutorials.

## Research Findings

### Web Sources
- Rust's `#[should_panic]` without `expected` string passes on *any* panic — same anti-pattern as Solidity's `vm.expectRevert()` without selector. Unscoped negative tests are the single highest-value cross-language heuristic — [Rust Testing Patterns](https://dasroot.net/posts/2026/03/rust-testing-patterns-reliable-releases/)
- Proptest strategies with `any::<T>()` without domain constraints waste test budget on invalid inputs; `prop_assert!` over `assert!` preserves minimal-case reporting — [Proptest vs QuickCheck](https://proptest-rs.github.io/proptest/proptest/vs-quickcheck.html)
- Foundry invariant tests with default `depth = 15` miss bugs requiring 20+ transaction sequences; handler-based invariants with ghost variables catch accounting drift that unit tests miss — [RareSkills Invariant Testing](https://rareskills.io/post/invariant-testing-solidity)

### Expert Opinions (Twitter/X)
- @DevDacian: Hard-coded test amounts are "amateur-style"; fuzzed amounts are "pro-style". Echidna produces optimized txn sets making PoCs easier than Foundry's invariant fuzzer
- @gakonst (Foundry creator): Differential fuzzing Solidity vs Python via FFI is "underused pattern"; advocates writing invariant specs and letting the fuzzer hunt bugs
- @agfviggiano: Invariants drift as protocols evolve; relying on old fuzz sequences without re-validating is a silent failure mode
- @arpit_bhayani: Saw FAANG codebase with 100% coverage that was still broken — coverage obsession leads to trivial test cases (aligns with agent's existing anti-coverage philosophy)

### Production Examples (GitHub)
- [Recon-Fuzz/recon-extension](https://github.com/Recon-Fuzz/recon-extension): VS Code extension that scaffolds, runs, and debugs invariant tests. Shows handler/property/target contract structure that a quality analyzer should look for
- [facebookincubator/propfuzz](https://github.com/facebookincubator/propfuzz) (archived): Bridges proptest strategies with coverage-guided fuzzing — proptest `Strategy` as fuzz corpus generators
- [VulnPlanet/l3x](https://github.com/VulnPlanet/l3x): Multi-language (Rust + Solidity) AI-driven analysis with multi-LLM validation. Pattern detection + LLM validator architecture

### Official Guidance
- Rust Book: Integration tests in `tests/` only work with library crates; binary crates must keep `main.rs` thin. Types compared with `assert_eq!` must derive `PartialEq` and `Debug`. `#[should_panic]` incompatible with `Result<T,E>` tests
- Proptest: Use `prop_assert_eq!` not `assert_eq!` inside `proptest!` blocks. Convert discovered failures into explicit unit tests. Commit `proptest-regressions/` to source control
- Foundry Book: Prefer `bound()` over `vm.assume()` — assume rejects/regenerates (wasteful), bound clamps (efficient). Set `fail_on_revert = false` for invariant tests. Monitor call counts — if fuzzer never calls certain functions, coverage is incomplete
- Foundry: Ghost variables track cumulative state (e.g., `ghost_depositSum`) for conservation invariants; their absence in stateful contracts is a quality gap

### Reference Examples

**From ADR6.001 (build-error-resolver):** Detection preamble + flat command table pattern. Language detection via marker files, then language-labeled sections for specifics:
```markdown
## Language Detection
| Marker file | Language | Toolchain |
|-------------|----------|-----------|
| `Cargo.toml` | Rust | cargo |
| `foundry.toml` | Solidity | Foundry |
```

**From ADR6.004 (code-reviewer):** Inline per-language sections with severity labels and one code example each:
```markdown
### Rust Patterns (HIGH)
- **Bare `unwrap()`/`expect()`** — Hidden panics in non-test code
- **`unsafe` without `// SAFETY:` comment** — Every unsafe block must document invariant

### Solidity/Smart Contract Patterns (CRITICAL)
- **Missing access control** — All state-changing functions need explicit modifiers
```

**From PatrickAlphaC/solskill (Claude Code plugin):** Solidity-specific Claude Code skill with testing and style guides, including security reminders — demonstrates the pattern of language-specific agent guidance for Solidity testing.

## Options Considered

### Option A: Inline per-language quality heuristics (like code-reviewer)
Add "Rust Test Quality Signals" and "Solidity Test Quality Signals" sections alongside the existing language-agnostic checklist. Each section gets 5-7 bullet-point heuristics.
**Evidence for:** Matches ADR6.004 pattern. Agent stays self-contained. Heuristics are quality-focused (not tutorials).
**Evidence against:** Grows the file. But the agent is only 70 lines — plenty of budget.

### Option B: Separate agent files per language
Create test-analyzer-rust.md and test-analyzer-solidity.md.
**Evidence for:** Zero growth on original file.
**Evidence against:** Duplicates the rating system, output format, and core philosophy 3x. No existing agents use this pattern.

### Option C: Cross-language anti-pattern table only
Add only the shared unscoped-negative-test heuristic as a table, no language sections.
**Evidence for:** Minimal growth (~10 lines). Highest ROI single heuristic.
**Evidence against:** Misses language-specific signals (proptest absence, invariant test depth). Inconsistent with ADR6.001/ADR6.004 approach.

## Decision

**Option A: Inline per-language quality heuristics.**

Rust section (~12 lines) covers:
- Unscoped `#[should_panic]` without `expected` string (passes on wrong panic)
- `assert!(result.is_err())` without matching specific error variant
- Absence of `tests/` integration tests for library crates (only `mod tests` = only private-API testing)
- Property tests (`proptest`) using only `any::<T>()` without domain constraints
- `assert_eq!` inside `proptest!` blocks instead of `prop_assert_eq!`
- Tests of private functions via `use super::*` when public API tests would be more durable

Solidity section (~12 lines) covers:
- `vm.expectRevert()` without specific error selector (passes on wrong revert)
- Absence of invariant tests for stateful contracts (only unit tests = no sequence bugs)
- Default invariant `depth` on complex protocols (depth=15 misses 20+ txn bugs)
- `vm.assume()` instead of `bound()` (wasteful input rejection vs clamping)
- Missing ghost variables for accounting/conservation invariants
- No handler contracts constraining invariant test inputs (unconstrained = mostly invalid)

Cross-language addition (~3 lines):
- Add "unscoped negative assertions" to the existing gap identification list as a universal heuristic

Total growth: ~27 lines (39%), within 40% budget.

## Consequences

### Positive
- Agent identifies Rust and Solidity test quality gaps with evidence-backed heuristics
- Cross-language unscoped-negative-test heuristic catches the highest-impact shared anti-pattern
- Consistent with ADR6.001/ADR6.004 inline-section approach
- Preserves behavioral-coverage philosophy — no line coverage metrics added

### Negative
- File grows from 70 to ~97 lines
- No proptest strategy composition guidance (too tutorial-like for a quality analyzer)
- No formal verification patterns for Solidity (out of scope)

### Trade-offs
- Quality heuristics only (not testing tutorials) — accepted to stay within budget and maintain agent focus
- No code examples (unlike code-reviewer sections) — the test-analyzer doesn't use code examples in its existing format, so adding them would be inconsistent

## References
- [Rust Book: Testing (ch11)](https://doc.rust-lang.org/book/ch11-00-testing.html)
- [Proptest Book](https://proptest-rs.github.io/proptest/proptest/getting-started.html)
- [Foundry Book: Invariant Testing](https://book.getfoundry.sh/forge/invariant-testing)
- [Foundry Book: Fuzz Testing](https://book.getfoundry.sh/forge/fuzz-testing)
- [Recon-Fuzz](https://github.com/Recon-Fuzz/recon-extension)
- [RareSkills: Invariant Testing](https://rareskills.io/post/invariant-testing-solidity)
- [Proptest vs QuickCheck](https://proptest-rs.github.io/proptest/proptest/vs-quickcheck.html)
- ADR6.001-build-error-resolver-multi-lang (detection preamble pattern)
- ADR6.004-code-reviewer-multi-lang (inline per-language sections pattern)

---
*Generated by orc-adr on 2026-03-15*
