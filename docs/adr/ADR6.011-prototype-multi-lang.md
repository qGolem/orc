# ADR6.011: Prototype Skill Multi-Language Support

## Status
Proposed

## Context
The `prototype` skill (SKILL.md, 629 lines) orchestrates multi-step feature prototyping from requirements through deployment. It currently assumes a web full-stack (TS/JS) context: `--stack react/fastapi/postgres` examples, "frontend framework? backend framework?" questions, React-oriented agent prompts (component hierarchy, routing, state management), and web-specific deployment patterns (Vercel/Docker). We need to support Rust and Solidity stacks without bloating the skill (max 40% growth = ~880 lines).

Unlike agents (which detect language from marker files), the prototype skill already uses an explicit `--stack` argument — the right approach per scaffolding tool consensus.

## Research Findings

### Web Sources
- All mature scaffolding tools (Cookiecutter, Copier, Yeoman, cargo-generate) use **explicit stack selection**, not auto-detection — [Copier docs](https://copier.readthedocs.io/en/stable/configuring/)
- Architectural differences between web apps, Rust projects, and Solidity contracts are too fundamental for a shared template with conditionals — separate template trees per stack is the standard — [OpsLevel: Cookiecutter vs Yeoman](https://www.opslevel.com/resources/cookiecutter-vs-yeoman-choosing-the-right-scaffolder-for-your-service)
- Each stack has canonical init tools: `create-t3-app`/`npm init` for TS, `cargo init`/`cargo-generate` for Rust, `forge init` for Solidity — orchestrators should mirror these conventions

### Expert Opinions (Twitter/X)
- @matklad: Recommends flat workspace layout for Rust projects >10k LOC; `cargo xtask` pattern for automation scripts
- @gakonst (Foundry creator): `forge init` is the standard scaffolding command; Chisel REPL for rapid prototyping; `forge script` for deployment
- @davidtolnay: Warns against AI-maintained Rust libraries — scaffolding should favor known-good templates over generative code
- @samczsun: Smart contract immutability demands security-first thinking from prototype stage — "move fast and break things" is antithetical
- AI-generated Solidity has high-impact vulnerabilities across all generated contracts (Trail of Bits); AI-generated Rust frequently fails borrow checker

### Production Examples (GitHub)
- [cookiecutter/cookiecutter](https://github.com/cookiecutter/cookiecutter) (~22k stars): Language-agnostic templating via Jinja2; user picks template, language is implicit
- [cargo-generate/cargo-generate](https://github.com/cargo-generate/cargo-generate) (~2.4k stars): Rust template system with Liquid templates + conditional file inclusion
- [PaulRBerg/foundry-template](https://github.com/PaulRBerg/foundry-template) (~1.5k stars): Opinionated Foundry template using npm instead of git submodules
- [foundry-rs/forge-template](https://github.com/foundry-rs/forge-template): Official minimal Foundry template (default for `forge init`)
- [Wulf/create-rust-app](https://github.com/Wulf/create-rust-app) (~1.5k stars): Rust+React full-stack scaffold

### Official Guidance
- **Rust**: `cargo init --bin` for binaries, `--lib` for libraries; standard dirs: `src/`, `tests/`, `benches/`, `examples/`; always split lib+bin for testability — [Cargo Book](https://doc.rust-lang.org/cargo/guide/project-layout.html)
- **Foundry**: `forge init` creates `src/`, `test/`, `script/`, `lib/`; test functions prefixed `test`; fuzz tests get parameters automatically; `forge script` for deployment — [Foundry Book](https://book.getfoundry.sh/projects/creating-a-new-project)
- **Rust testing**: `#[cfg(test)]` for unit tests, `tests/` dir for integration, `cargo test`; integration tests can't test private functions — [Rust Book ch11](https://doc.rust-lang.org/book/ch11-03-test-organization.html)
- **Solidity testing**: inherit `forge-std/Test.sol`, `setUp()` per test, `vm.expectRevert()` for failure tests, `testFuzz_` prefix for fuzz tests — [Foundry Book](https://book.getfoundry.sh/forge/writing-tests)
- **Solidity gotcha**: 24KB contract size limit (EIP-170); `forge build --sizes` to check; optimizer runs tradeoff (deployment vs runtime gas)

### Reference Examples

| Tool | Language | Stars | What it does |
|------|----------|-------|-------------|
| [cookiecutter](https://github.com/cookiecutter/cookiecutter) | Python (any output) | ~22k | Language-agnostic project templating from git repos |
| [cargo-generate](https://github.com/cargo-generate/cargo-generate) | Rust | ~2.4k | Rust project scaffolding from templates with Liquid + Rhai hooks |
| [forge init](https://book.getfoundry.sh/reference/forge/forge-init) | Solidity | (Foundry) | Standard Solidity project initialization |
| [Copier](https://github.com/copier-org/copier) | Python (any output) | ~2k | Template rendering with `when` conditions and update support |
| [Yeoman](https://github.com/yeoman/generator) | JS (any output) | ~10k | Programmatic generators with filesystem detection |
| [create-rust-app](https://github.com/Wulf/create-rust-app) | Rust+React | ~1.5k | Full-stack Rust scaffold |
| [foundry-template](https://github.com/PaulRBerg/foundry-template) | Solidity | ~1.5k | Opinionated Foundry template with npm deps |

## Decision

**Expand `--stack` examples and add per-stack guidance blocks to agent prompts.**

The prototype skill's workflow (9 steps, 3 phases) is already stack-agnostic in structure — requirements, architecture, implementation, testing, deployment all apply regardless of language. The changes are:

1. **`--stack` argument** (line 3): Expand examples to include Rust and Solidity stacks alongside existing web examples
2. **Step 1 Q5 (Stack Confirmation)**: Add Rust (`Cargo.toml`) and Solidity (`foundry.toml`) marker file detection alongside existing web detection
3. **Steps 2-3 (Architecture agents)**: Add a note that database/frontend steps should be skipped or adapted when the stack doesn't include them (Rust CLI has no database; Solidity has no frontend). The skip logic already exists in Step 6 — extend the pattern.
4. **Step 7 agent prompts (Testing)**: Add stack-aware testing guidance — `cargo test` patterns for Rust, `forge test` patterns for Solidity alongside existing web test patterns
5. **Step 8 (Deployment)**: Add stack-aware deployment guidance — `cargo build --release` for Rust, `forge script --broadcast` for Solidity

Rejected alternatives:
- **Separate SKILL.md per language**: Duplicates the 9-step workflow 3x; maintenance nightmare; the workflow is language-agnostic
- **Inline if/else blocks per step**: Creates spaghetti conditionals throughout; hard to read and maintain
- **Auto-detection instead of --stack**: Fragile; existing explicit approach is correct per scaffolding tool consensus

## Consequences

### Positive
- Prototype skill handles TS/JS, Rust, and Solidity projects
- Workflow structure unchanged — minimal cognitive overhead for users familiar with the skill
- Agent prompts give stack-specific guidance without losing generality
- Skip logic (already in Step 6) extended to Steps 2/4 for stacks that don't need database/frontend

### Negative
- Agent prompts are slightly longer with per-stack notes
- File grows by ~60-80 lines (~10-13%), well within 40% budget

### Trade-offs
- Brief per-stack notes in agent prompts (not full separate prompts) — accepts slightly less detailed per-language guidance for significantly less duplication
- Security warnings for Solidity prototyping are important context but add lines — accepted because immutability makes this a safety concern

## References
- [Cargo Book - Project Layout](https://doc.rust-lang.org/cargo/guide/project-layout.html)
- [Foundry Book - Creating a New Project](https://book.getfoundry.sh/projects/creating-a-new-project)
- [Foundry Book - Writing Tests](https://book.getfoundry.sh/forge/writing-tests)
- [Rust Book - Test Organization](https://doc.rust-lang.org/book/ch11-03-test-organization.html)
- [Foundry Book - Deploying](https://book.getfoundry.sh/forge/deploying)
- [cookiecutter/cookiecutter](https://github.com/cookiecutter/cookiecutter)
- [cargo-generate/cargo-generate](https://github.com/cargo-generate/cargo-generate)
- [PaulRBerg/foundry-template](https://github.com/PaulRBerg/foundry-template)
- [Copier docs](https://copier.readthedocs.io/en/stable/configuring/)

---
*Generated by orc-adr on 2026-03-15*
