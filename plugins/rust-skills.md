# Rust Skills

**Repo**: https://github.com/leonardomso/rust-skills
**Install**: `/plugin install github.com/leonardomso/rust-skills`
**Domain**: Rust Development
**License**: MIT

## Skills

| Skill | Description | Triggers on |
|-------|-------------|-------------|
| `rust-skills` | 179 Rust coding rules across 14 categories. Each rule includes rationale, bad/good code examples, and links to official documentation. | Rust code review, Rust development |

## Rules by Category

| Category | Prefix | Count | Examples |
|----------|--------|-------|---------|
| Ownership & Borrowing | `own-*` | 12 | Borrow checker patterns, lifetime elision, move semantics |
| Error Handling | `err-*` | 12 | `thiserror` vs `anyhow`, error propagation, custom errors |
| Memory | `mem-*` | 15 | Stack vs heap, `Box`/`Rc`/`Arc`, allocation patterns |
| API Design | `api-*` | 15 | Builder pattern, type state, newtype, sealed traits |
| Async / Tokio | `async-*` | 15 | Spawn vs join, cancellation safety, structured concurrency |
| Optimization | `opt-*` | 12 | SIMD, zero-copy, arena allocation |
| Naming | `name-*` | 16 | Rust naming conventions, module organization |
| Type Safety | `type-*` | 10 | Phantom types, newtype wrappers, type-level programming |
| Testing | `test-*` | 13 | Property testing, `#[should_panic]`, test organization |
| Documentation | `doc-*` | 11 | Rustdoc, examples in docs, doc tests |
| Performance | `perf-*` | 11 | Benchmarking, profiling, cache-friendly data structures |
| Project Structure | `proj-*` | 11 | Workspace layout, feature flags, conditional compilation |
| Linting | `lint-*` | 11 | Clippy configuration, custom lints |
| Anti-patterns | `anti-*` | 15 | Common Rust mistakes, `unwrap` abuse, over-abstraction |

## Multi-Agent Compatibility

Ships with three definition files for different agent runtimes:

| File | Runtime |
|------|---------|
| `SKILL.md` | Claude Code skills |
| `AGENTS.md` | Agent frameworks (Cursor, Windsurf, etc.) |
| `CLAUDE.md` | Claude Code project instructions |

Also supports install via `npx add-skill` for Claude Code, Cursor, Windsurf, Copilot, Codex, Aider, Zed, Amp, Cline.

## Sources

Rules sourced from: Rust API Guidelines, Rust Performance Book, Rust Design Patterns, and production code from ripgrep, tokio, serde, polars, axum.

## When to use

Establishing Rust coding standards for a project or team. The 179 rules act as a comprehensive style guide that AI agents can reference during code generation and review. Particularly valuable for teams transitioning to Rust — the rules codify idioms that experienced Rustaceans take for granted.

## Pairs with

- **rust-architect** — rust-architect generates the architecture docs; rust-skills provides the implementation standards
- **0xfurai-subagents** — rust-expert agent for deep language questions; rust-skills for day-to-day conventions
- **anthropics-official** — `rust-analyzer-lsp` plugin for LSP integration alongside these rules
