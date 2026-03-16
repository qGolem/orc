# ADR6.008: CLAUDE.md Multi-Language Static Analysis Section

## Status
Proposed

## Context
The project CLAUDE.md (56 lines) references `madge` on line 15 as a TS/JS-specific example. The global CLAUDE.md's "Static Analysis Before Planning" section hardcodes `madge` (TS/JS only) and `/dive` (TS/JS only) with a vague "skip for non-JS stacks — use language-native tools instead" fallback. Now that agents in this repo (build-error-resolver, codemap-generator, code-reviewer, security-reviewer) support Rust and Solidity, the project CLAUDE.md should specify concrete language-conditional tool equivalents.

Critical constraint: CLAUDE.md loads into every context window. Every line added is a permanent token tax. Max 40% line growth on 56 lines = 78 lines max.

Three options considered:
1. **Compact detection table** — replace lines 15-16 with a language-conditional tool table
2. **Per-language subsections** — add separate Rust and Solidity static analysis subsections
3. **Delegate to skills** — remove tool specifics from CLAUDE.md, point to skills instead

## Research Findings

### Web Sources
| Source | Insight |
|--------|---------|
| [Anthropic best practices](https://code.claude.com/docs/en/best-practices) | "For each line, ask: 'Would removing this cause Claude to make mistakes?' If not, cut it." CLAUDE.md should contain only universally-needed instructions |
| [Foundry config](https://www.getfoundry.sh/config) | Foundry uses upward directory walk for `foundry.toml` — same marker-file detection pattern as Cargo |
| [HumanLayer blog](https://www.humanlayer.dev/blog/writing-a-good-claude-md) | Community consensus: keep CLAUDE.md under 200-300 lines; shorter is strictly better |

### Expert Opinions (Twitter/X)
| Expert | Position |
|--------|----------|
| @gakonst (Paradigm/Foundry) | Slither is the absolute minimum requirement for secure Solidity development |
| @matklad (rust-analyzer) | LSP call hierarchy is canonical for Rust; no batch CLI equivalent exists |
| Trail of Bits | Slither-MCP (Nov 2025) designed for LLM integration; slither printers cover call-graph, inheritance, contract-summary |

### Production Examples (GitHub)
| Repository | Pattern | Link |
|------------|---------|------|
| swc-project/swc | "If X touched, run Y" conditional — Rust baseline always runs, Node/WASM gated on path | [AGENTS.md](https://github.com/swc-project/swc/blob/main/AGENTS.md) |
| denoland/deno | "If Rust changed / if non-Rust changed" branching for lint commands | [CLAUDE.md](https://github.com/denoland/deno/blob/main/CLAUDE.md) |
| oxc-project/oxc | Component→tool table matrix; `ast-grep --lang` for structural search | [AGENTS.md](https://github.com/oxc-project/oxc/blob/main/AGENTS.md) |
| taikoxyz/taiko-mono | Language sections (Solidity+Foundry, Go, Rust, TS); sub-package CLAUDE.md files | [CLAUDE.md](https://github.com/taikoxyz/taiko-mono/blob/main/CLAUDE.md) |
| noir-lang/noir | `just` task runner absorbs language dispatch | [CLAUDE.md](https://github.com/noir-lang/noir/blob/main/CLAUDE.md) |
| trailofbits/claude-code-config | Sections per language + PreToolUse hooks for enforcement | [GitHub](https://github.com/trailofbits/claude-code-config) |
| astral-sh/uv | 25-line Rust-only CLAUDE.md — extreme brevity, every line is a constraint | [CLAUDE.md](https://raw.githubusercontent.com/astral-sh/uv/main/CLAUDE.md) |

### Reference Examples — AI Config File Patterns

| Pattern | Used by | When it works |
|---------|---------|---------------|
| "If X touched, run Y" | swc, deno | Clear filesystem boundaries between languages |
| Component→tool table | oxc | Many crates with distinct test approaches |
| Flat sections per language | taiko-mono, trailofbits | Each language has its own build/test commands |
| Single non-conditional ruleset | uv, .cursorrules | One dominant language or tightly integrated stack |

**Key finding:** No production CLAUDE.md uses inline marker-file detection logic. They all use either (a) explicit sections the model reads and selects from, or (b) a task runner that absorbs dispatch.

### Tool Equivalence Matrix

| Purpose | TS/JS | Rust | Solidity |
|---------|-------|------|----------|
| Dependency graph | `madge` | `cargo modules dependencies` | `slither --print call-graph` |
| Circular dep detection | `madge --circular` | `cargo modules dependencies --acyclic` | N/A (compiler enforces) |
| Orphan detection | `madge --orphans` | `cargo modules orphans` | N/A |
| External dep tree | N/A | `cargo tree --depth 2` | N/A |
| Call chain tracing | `/dive symbol depth` | Grep (no CLI equivalent) | `slither --print function-summary` |
| Structure overview | file analysis | `cargo modules structure` | `slither --print contract-summary` |

### Official Guidance
| Source | Recommendation |
|--------|----------------|
| cargo-modules docs | `cargo modules structure --lib` for tree, `dependencies --lib` for graph, `orphans` for dead modules |
| Slither wiki | 18 printers; `call-graph`, `inheritance-graph`, `contract-summary`, `function-summary` are most relevant |
| cargo tree docs | Built-in, no install; `--depth N` to limit, `-d` for duplicates, `-i <pkg>` for reverse deps |
| rust-analyzer | No batch CLI for call hierarchy; LSP-only (IDE). No `/dive` equivalent for Rust |
| cargo-call-stack | Explicitly for embedded/`no_std` only; "of very limited use" on std programs |

## Decision
**Option 1: Compact detection table.** This follows the pattern established by ADR6.001 (build-error-resolver) and ADR6.003 (codemap-generator): a detection table at the point of use, not separate sections.

Implementation for the project CLAUDE.md:
1. Replace the current lines 15-16 (hardcoded madge reference) with a compact language-conditional static analysis table
2. Keep `tree` guidance unchanged (it's language-agnostic)
3. Add tool equivalents as a single table — no per-language subsections
4. Reference the global CLAUDE.md's existing "Skip for non-JS stacks" notes rather than duplicating

Proposed replacement for lines 15-16:

```markdown
No `src/` directory — this is a skills/agents plugin repo.

### Static Analysis by Language

Agents in this repo target multiple languages. Use the appropriate tools:

| Purpose | TS/JS | Rust | Solidity |
|---------|-------|------|----------|
| Structure | `tree -L 3 -P '*.md' skills/` | `cargo modules structure --lib` | `slither . --print contract-summary` |
| Dependencies | `madge --circular src/` | `cargo modules dependencies --acyclic` | `slither . --print inheritance-graph` |
| Call chains | `/dive symbol depth` | Grep-based tracing | `slither . --print call-graph` |
| Dep tree | `madge --orphans src/` | `cargo tree --depth 2` | `forge inspect <C> storageLayout` |

For this repo specifically: use `tree -L 3 -P '*.md' skills/` or `tree -L 2 .claude/`.
```

Rejected alternatives:
- **Option 2 (per-language subsections):** Adds 15-20 lines per language. Blows the 40% budget. The table format from ADR6.001 is more compact.
- **Option 3 (delegate to skills):** Skills aren't loaded by default. When an agent is being developed, the CLAUDE.md context is the only guidance available. Removing tool specifics would leave Claude guessing.

## Consequences

### Positive
- Single table covers all three language ecosystems in ~8 lines
- Follows the detection table pattern from ADR6.001 and ADR6.003
- Matches production patterns (oxc component→tool table, taiko-mono language sections)
- Estimated growth: ~8 lines net (14% increase), well within 40% budget

### Negative
- Table is dense; each cell is a command that may need flag lookup
- Rust call chain column admits a gap ("Grep-based tracing") — no clean CLI equivalent exists

### Trade-offs
- Compact table over verbose per-language sections — accepted because CLAUDE.md token cost applies to every conversation, and the table format is proven in ADR6.001/6.003

## References
1. [Anthropic CLAUDE.md best practices](https://code.claude.com/docs/en/best-practices)
2. [cargo-modules](https://github.com/regexident/cargo-modules) — Rust module structure + dep graph
3. [Slither Printer Documentation](https://github.com/crytic/slither/wiki/Printer-documentation) — Solidity analysis
4. [cargo tree](https://doc.rust-lang.org/cargo/commands/cargo-tree.html) — built-in crate dependency tree
5. [swc AGENTS.md](https://github.com/swc-project/swc/blob/main/AGENTS.md) — "if touched" conditional pattern
6. [deno CLAUDE.md](https://github.com/denoland/deno/blob/main/CLAUDE.md) — Rust/non-Rust branching
7. [oxc AGENTS.md](https://github.com/oxc-project/oxc/blob/main/AGENTS.md) — component→tool table
8. [taiko-mono CLAUDE.md](https://github.com/taikoxyz/taiko-mono/blob/main/CLAUDE.md) — multi-lang sections
9. [trailofbits/claude-code-config](https://github.com/trailofbits/claude-code-config) — global template with per-lang sections
10. ADR6.001-build-error-resolver-multi-lang — detection preamble + command table pattern
11. ADR6.003-codemap-generator-multi-lang — per-language tool sections pattern

---
*Generated by orc-adr on 2026-03-15*
