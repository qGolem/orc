# ADR6.001: Build Error Resolver Multi-Language Support

## Status
Proposed

## Context
The `build-error-resolver` agent (115 lines) hardcodes TypeScript/JS tooling: `npx tsc`, `npm run build`, `npx eslint`, `.next` cache paths, and TS-specific error tables. We need to add Rust (cargo check, cargo clippy, cargo build) and Solidity (forge build, hardhat compile) support without bloating the agent definition (max 40% line growth = 161 lines max).

Three options considered:
1. **Conditional sections** — if/else blocks per language inline
2. **Detection preamble + command table** — detect once at top, flat lookup table, language-labeled sections
3. **Separate files** — one agent file per language

## Research Findings

### Web Sources
- Monorail, Foundry, Cargo all use marker-file walk-up detection — deterministic, cheap, zero ambiguity — [monorail](https://github.com/pnordahl/monorail)
- `cargo clippy` is a superset of `cargo check` (includes all type errors + 550 lints), so running both is redundant — [Rust Forum](https://users.rust-lang.org/t/clippy-vs-cargo-check/52579)
- Foundry (`forge build`) and Hardhat (`npx hardhat compile`) are not interchangeable; detection must distinguish them — [Hardhat docs](https://v2.hardhat.org/hardhat-runner/docs/guides/compile-contracts)

### Expert Opinions (Twitter/X)
- @gakonst (Foundry creator): Foundry handles ~30% of new Solidity projects, Hardhat ~60%; many teams use both
- @jonhoo (Rust, AWS): Iterative compiler-LLM loop is the winning pattern for auto-fixing
- Trail of Bits: AI tools struggle with Solidity — localized error context is critical for accuracy
- Microsoft Research (RustAssistant): 74% accuracy fixing Rust errors with compile->LLM->fix loop; sending localized snippets outperforms whole files

### Production Examples (GitHub)
- [RustCoder](https://github.com/cardea-mcp/RustCoder): compile-diagnose-fix loop with max-iteration cap
- [rust-analyzer](https://github.com/rust-lang/rust-analyzer) flycheck: uses `cargo check --message-format=json --keep-going` as gold standard
- [OpenAgentsControl](https://github.com/darrenhinde/OpenAgentsControl): detects project type from config files, dispatches to appropriate build command

### Official Guidance
- Rust: `cargo check` for speed (skips codegen), `cargo clippy --all-targets` for comprehensive linting; `--message-format=short` for compact output
- Foundry: `forge build` primary command; `forge build --force` for clean rebuild; `-D warnings` treats warnings as errors
- Hardhat: `npx hardhat compile --force` for clean rebuild; `npx hardhat clean` for cache clearing
- Solidity gotcha: contracts >24KB fail to deploy (EIP-170); `forge build --sizes` to check

## Decision
**Option 2: Detection preamble + command table.** This is the consensus pattern across every polyglot tool studied.

Implementation:
1. Add a **language detection preamble** (5-8 lines) at the top of the workflow: check for `Cargo.toml` / `foundry.toml` / `hardhat.config.*` / `tsconfig.json` / `package.json`
2. Replace hardcoded commands with a **flat command table** mapping language -> check/build/lint/clean commands
3. Add **language-specific error tables** for Rust and Solidity alongside the existing TS table, clearly labeled
4. Generalize the "Quick Recovery" section with per-language cache-clearing commands
5. Keep the resolution workflow unchanged — detect-once, dispatch commands, same fix loop

Rejected alternatives:
- **Option 1 (conditional sections)**: Inline branching bloats every section; grows O(n) per language per section
- **Option 3 (separate files)**: Duplicates the resolution workflow 3x; maintenance burden; the workflow is language-agnostic

## Consequences

### Positive
- Single agent handles TS/JS, Rust, and Solidity builds
- Adding a new language costs ~4-6 lines (table entry + error rows)
- Resolution workflow stays language-agnostic
- Estimated growth: ~40 lines (35% increase), within budget

### Negative
- Agent file is denser; scanning for language-specific info requires finding the right section
- Detection heuristic may need extension for edge cases (dual Foundry+Hardhat projects)

### Trade-offs
- Compact command table over verbose per-language sections — accepts slightly less readable structure for significantly less duplication

## References
- [Cargo check docs](https://doc.rust-lang.org/cargo/commands/cargo-check.html)
- [Clippy vs cargo check](https://users.rust-lang.org/t/clippy-vs-cargo-check/52579)
- [Foundry Book](https://www.getfoundry.sh/config/reference/solidity-compiler)
- [Hardhat compile docs](https://v2.hardhat.org/hardhat-runner/docs/guides/compile-contracts)
- [RustAssistant (Microsoft Research)](https://www.microsoft.com/en-us/research/publication/rustassistant-using-llms-to-fix-compilation-errors-in-rust-code/)
- [Trail of Bits: AI Solidity evaluation](https://blog.trailofbits.com/2024/11/19/evaluating-solidity-support-in-ai-coding-assistants/)
- [RustCoder](https://github.com/cardea-mcp/RustCoder)
- [rust-analyzer flycheck](https://github.com/rust-lang/rust-analyzer)
