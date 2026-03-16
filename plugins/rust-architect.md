# Rust Architect

**Repo**: https://github.com/nanlong/rust-architect
**Install**: `/plugin install github.com/nanlong/rust-architect`
**Domain**: Rust Development
**License**: MIT

## Skills

| Skill | Description | Triggers on |
|-------|-------------|-------------|
| `rust-architect` | Expert system architect for Rust projects. Generates 20+ architecture documents including CLAUDE.md, ADRs, guardrails, and Director/Implementor handoff materials. | New Rust projects, architecture documentation |

## Generated Documents

The skill produces a comprehensive documentation set:

| Document | Purpose |
|----------|---------|
| `CLAUDE.md` | Project-specific AI agent instructions |
| `NEVER_DO.md` | Guardrails — patterns and practices to avoid |
| `ALWAYS_DO.md` | Guardrails — required patterns and practices |
| ADRs | Architectural Decision Records for key choices |
| Director docs | High-level architecture and design decisions |
| Implementor docs | Detailed implementation guides and handoff materials |
| Domain-specific docs | Adapted per project type (Web Services, CLI Tools, Backend Systems) |

## Target Stack

- Rust 1.83+
- Tokio 1.48+
- Axum 0.8+
- SQLx 0.8+

## Architecture

Uses a "Task agent" pattern — the skill internally launches sub-agents to research domain-specific patterns before generating documents. Adapted from `maxim-ist/elixir-architect`.

## When to use

Starting a new Rust project and want comprehensive architecture documentation generated from best practices. Also useful for documenting existing Rust codebases that lack architecture docs. The generated CLAUDE.md is particularly valuable for making the codebase AI-agent-friendly.

## Pairs with

- **rust-skills** — rust-architect generates the architecture; rust-skills provides the 179 coding rules to follow during implementation
- **0xfurai-subagents** — rust-architect designs the system; 0xfurai's rust-expert agent helps with implementation details (memory safety, concurrency, FFI)
