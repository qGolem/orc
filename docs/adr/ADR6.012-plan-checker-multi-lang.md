# ADR6.012: Plan Checker Multi-Language Support

## Status
Proposed

## Context
The `orc-plan-checker` agent (497 lines) uses JS/TS-only examples when describing what constitutes valid automated verification commands. Specifically:
- Dimension 8 (Nyquist Compliance) lists `npm test`, `npx tsc --noEmit`, `node scripts/check.js` as "automated" verify examples
- Dimension 8b lists `playwright test`, `cypress run`, `selenium` as E2E suite warnings
- The quality gates reference uses `npm test -- --grep "login"` and `curl -X POST localhost:3000/api/auth/login` as verify examples
- Fix hints reference `npm test` as the suggested verify command

These JS-only examples cause the checker to under-recognize valid Rust and Solidity verify commands (`cargo test`, `forge test -vvv`, `cargo clippy`) and to miss language-specific E2E equivalents (`cargo nextest run --tests`, `forge test --fork-url`).

Unlike other agents that run commands directly, the plan checker only *evaluates whether plans contain valid commands*. The fix is expanding examples, not adding language detection.

## Research Findings

### Web Sources
- Sentinel-file detection (`Cargo.toml`, `foundry.toml`, `package.json`) is the universal pattern for language dispatch in polyglot CI — [Code Language Detector](https://github.com/marketplace/actions/code-language-detector)
- Each language has a canonical 3-step CI sequence: compile-check → test → lint/static-analysis — [Cargo CI guide](https://doc.rust-lang.org/cargo/guide/continuous-integration.html)
- PolyVer research (arxiv.org/abs/2503.03207): strategy-table dispatch keyed by language beats conditional branching — new languages extend the table, not dispatch logic

### Expert Opinions (Twitter/X)
- @gakonst (Foundry creator): `forge test` and `slither` are complementary — static + dynamic; forge is 23-335x faster than Dapptools
- @m_ou_se (Rust lang team): `cargo clippy` is a strict superset of `cargo check`; no reason to run both in CI
- Rust Users Forum consensus: `cargo clippy -- -D warnings` is the CI standard; `cargo check` is for local dev speed
- Trail of Bits: `slither` should run as separate step; false-positive rate means some teams gate it independently

### Production Examples (GitHub)
- [foundry-rs/foundry](https://github.com/foundry-rs/foundry): Rust+Solidity CI using `cargo nextest` + `forge test`; dynamic matrix generation via Python script
- [nextest-rs/reuse-build-partition-example](https://github.com/nextest-rs/reuse-build-partition-example): Decoupled build+test — `cargo nextest archive` then `cargo nextest run --archive-file`; maps to plan/verify separation
- [foundry-rs/forge-template](https://github.com/foundry-rs/forge-template): Minimal Solidity CI: `forge fmt --check` → `forge build --sizes` → `forge test`
- [forge-std CI](https://github.com/foundry-rs/forge-std/blob/master/.github/workflows/ci.yml): Production Foundry CI pattern

### Official Guidance
- Rust: `cargo check` for fast type-check (no codegen); `cargo test --no-fail-fast` for CI; `cargo clippy -- -D warnings` promotes warnings to errors
- Foundry: `forge build --sizes` gates on EIP-170 24KB limit; `forge test -vvv` is CI standard verbosity; `forge test --fork-url` for integration tests
- Hardhat: `npx hardhat compile --force` for clean rebuild; `npx hardhat test --parallel` for parallel execution
- Watch mode anti-patterns: `forge test --watch`, `cargo watch -x test` — processes don't exit cleanly for CI

### Reference Examples

**Canonical verify command table (from research):**

| Purpose | TypeScript/JS | Rust | Solidity (Foundry) |
|---------|--------------|------|-------------------|
| Type/compile check | `npx tsc --noEmit` | `cargo check` | `forge build` |
| Unit tests | `npm test` | `cargo test` | `forge test` |
| Lint/static analysis | `npx eslint .` | `cargo clippy -- -D warnings` | `slither .` |
| Integration/E2E | `playwright test` | `cargo nextest run --tests` | `forge test --fork-url <RPC>` |
| Watch (avoid in CI) | `tsc --watch` | `cargo watch -x test` | `forge test --watch` |

**From ADR6.001 (build-error-resolver):** Detection preamble + flat command table; language detection via marker files.

**From ADR6.005 (test-analyzer):** Inline per-language quality heuristics; bullet-point format.

## Decision

**Expand examples inline with language-labeled alternatives.** The plan checker doesn't dispatch commands — it pattern-matches verify commands in plan text. The fix is making the pattern-matcher aware of Rust and Solidity equivalents.

Changes:
1. **Dimension 8a (Automated Verify Presence):** Expand the "Automated" classification examples to include Rust (`cargo test`, `cargo check`, `cargo clippy`) and Solidity (`forge test`, `forge build`, `slither .`) alongside existing JS examples
2. **Dimension 8b (Feedback Latency):** Add Rust and Solidity E2E suite equivalents (`cargo nextest run` full suite, `forge test --fork-url`) to the warning list alongside `playwright test`/`cypress run`; add language-specific watch flags (`forge test --watch`, `cargo watch`)
3. **Quality Gates Reference:** Add Rust and Solidity verify command examples alongside existing `npm test` examples
4. **Fix Hints:** Generalize `npm test` hint to include language alternatives

Rejected alternatives:
- **Language detection preamble (like ADR6.001):** Unnecessary — the checker doesn't run commands, it reads plan text. Detection would add complexity with no benefit.
- **Separate sections per language:** Would fragment the verification dimensions and break the checker's unified flow.

## Consequences

### Positive
- Checker correctly classifies Rust and Solidity verify commands as "automated"
- E2E suite warnings fire for all three language ecosystems
- Watch mode detection catches `forge test --watch` and `cargo watch`
- Fix hints suggest language-appropriate commands
- Estimated growth: ~25 lines (5%), well within 40% budget

### Negative
- Example lists are longer; scanning requires reading more text
- No exhaustive coverage of every possible verify command (Hardhat, cargo-nextest, etc.) — but the examples are representative enough for pattern matching

### Trade-offs
- Inline expansion over structural reorganization — keeps the verification dimensions readable at the cost of slightly longer example lists

## References
- [Cargo CI guide](https://doc.rust-lang.org/cargo/guide/continuous-integration.html)
- [cargo check](https://doc.rust-lang.org/cargo/commands/cargo-check.html)
- [cargo-nextest](https://nexte.st/)
- [Foundry Book: forge test](https://book.getfoundry.sh/reference/forge/forge-test)
- [Foundry Book: fork testing](https://book.getfoundry.sh/forge/fork-testing)
- [Slither](https://github.com/crytic/slither)
- [foundry-rs/foundry CI](https://github.com/foundry-rs/foundry)
- [forge-template CI](https://github.com/foundry-rs/forge-template)
- [nextest-rs/reuse-build-partition-example](https://github.com/nextest-rs/reuse-build-partition-example)
- [PolyVer: Compositional Polyglot Verification](https://arxiv.org/abs/2503.03207)
- [Code Language Detector action](https://github.com/marketplace/actions/code-language-detector)
- [High Assurance Rust tooling](https://highassurance.rs/chp3/tooling.html)
- ADR6.001-build-error-resolver-multi-lang (command table pattern)
- ADR6.005-test-analyzer-multi-lang (inline per-language heuristics pattern)

---
*Generated by orc-adr on 2026-03-15*
