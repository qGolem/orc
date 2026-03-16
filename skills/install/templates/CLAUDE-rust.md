# Project

## Commands

```bash
cargo build
cargo test
cargo fmt --all -- --check
cargo clippy --workspace --all-features -- -D warnings
```

## Style

- `#[must_use]` on fallible functions
- `thiserror` for library errors, `anyhow` for binaries
- No `unwrap()` in library code — propagate with `?`
- Document all `unsafe` blocks with `// SAFETY:` comment
- Type aliases for complex generics
- Prefer `&str` over `String` in function parameters
- Functions ≤100 lines, complexity ≤8, ≤5 params

## Analysis Tools

| Purpose | Tool | Command |
|---------|------|---------|
| Structure | `tree` | `tree -L 2 -I 'target\|.git'` |
| Dependencies | `cargo tree` | `cargo tree --depth 2` |
| Circular deps | `cargo-modules` | `cargo modules dependencies --acyclic` |
| Module structure | `cargo-modules` | `cargo modules structure --lib` |
| Audit | `cargo-deny` | `cargo deny check` |

## Testing

```bash
cargo test                              # all tests
cargo test -p <crate>                   # single crate
cargo test --release -p <crate>         # release mode (required for perf-sensitive)
cargo test -- --nocapture               # show stdout
cargo test -- <test_name>               # single test
```

## Agents

Agents are selected automatically based on context. All at `~/.claude/agents/`.

| Agent | Focus |
|-------|-------|
| `rust-expert` | Ownership, borrowing, safety, concurrency, performance |
| `actix-expert` | Actix Web framework, actor model, middleware |
| `grpc-expert` | gRPC services, protobuf, streaming, transport |
| `docker-expert` | Containerization, Dockerfiles, multi-stage builds |
| `kubernetes-expert` | Container orchestration, pod management |
| `github-actions-expert` | CI/CD workflows, GitHub Actions automation |
| `postgres-expert` | PostgreSQL queries, indexing, optimization |
| `redis-expert` | In-memory caching, real-time data |

## Available Skills

All at `~/.claude/skills/`. Invoke with `/skill-name` or via `Skill` tool.

### Rust-Specific

| Skill | Trigger |
|-------|---------|
| `rust-architect` | Designing Rust apps, workspace layout, async patterns, domain modeling |
| `rust-skills` | `/rust-skills` — 179 rules for writing idiomatic Rust |
| `cargo-fuzz` | Fuzzing Rust code with libFuzzer via cargo-fuzz |

### Security & Crypto

| Skill | Trigger |
|-------|---------|
| `zeroize-audit` | Audit secrets handling for missing zeroization (Rust-aware) |
| `constant-time-analysis` | Detect timing side-channels in crypto code |
| `constant-time-testing` | Test crypto for timing vulnerabilities |
| `sharp-edges` | Find footgun APIs and dangerous defaults |
| `fp-check` | Verify/triage suspected security bugs |

### Quality & Analysis

| Skill | Trigger |
|-------|---------|
| `property-based-testing` | Property-based tests (proptest, quickcheck) |
| `supply-chain-risk-auditor` | Dependency health and supply chain risk |
| `code-maturity-assessor` | Trail of Bits maturity scorecard |
| `differential-review` | Security-focused PR/diff review |
| `coverage-analysis` | Fuzzing coverage and blocker identification |
| `semgrep` | `run semgrep` — static analysis scan |
| `codeql` | `run codeql` — interprocedural taint tracking |

