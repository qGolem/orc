# ADR-6.007: Multi-Language Support for orc-codebase-mapper (Rust + Solidity)

## Status
Proposed

## Context
The orc-codebase-mapper agent hardcodes TypeScript/JavaScript assumptions in its `explore_codebase` step: `--include="*.ts" --include="*.tsx"` globs on 5 grep commands, JS-specific linting tools (eslint, prettier, biome), JS-specific test frameworks (jest, vitest), and `src/**/*.ts` file listings. The templates also use `typescript` code fences. To support Rust and Solidity codebases, these must be replaced with language-detected equivalents while keeping total line growth under 40% (766 lines baseline → max ~1072).

## Research Findings

Research from ADR6.003 (codemap-generator multi-lang) applies directly — same "detect → dispatch → shared output" pattern, same target languages, same tooling.

### Proven Pattern (from Wave 1 agents)

All Wave 1 multi-lang agents (build-error-resolver, codemap-generator, security-reviewer, code-reviewer) converged on the same structure:

| Component | Pattern |
|-----------|---------|
| Detection | Marker-file table checked in priority order |
| Dispatch | Per-language command tables replacing inline commands |
| Shared | Workflow sections stay language-agnostic |

### Specific TS-Hardcoded References in orc-codebase-mapper

| Line(s) | Reference | Fix |
|----------|-----------|-----|
| 98, 110, 130, 136 | `--include="*.ts" --include="*.tsx"` on grep | Per-language `$EXT` glob table |
| 124 | `src/**/*.ts` glob | Per-language source glob |
| 133 | `find -name "*.ts" -o -name "*.tsx"` | Per-language find pattern |
| 116-117 | `.eslintrc* .prettierrc* eslint.config.* biome.json` | Per-language linting tools table |
| 120 | `jest.config.* vitest.config.*` | Per-language test framework table |
| 94 | `tsconfig.json` only in config check | Already partially multi-lang (has .nvmrc, .python-version) |
| 90-91 | `package.json` in manifest check | Already multi-lang (has Cargo.toml, go.mod) |
| 568 | `typescript` code fences in templates | Language-adaptive fences |

### Per-Language Exploration Commands

**Tech focus — SDK/API import detection:**

| Language | Command |
|----------|---------|
| TypeScript | `grep -r "import.*stripe\|import.*supabase" src/ --include="*.ts" --include="*.tsx"` |
| Rust | `grep -r "use \|extern crate " src/ --include="*.rs"` + `cat Cargo.toml` (deps section) |
| Solidity | `grep -r "import " contracts/ src/ --include="*.sol"` + `cat foundry.toml` |

**Quality focus — linting/formatting tools:**

| Language | Lint Config | Test Config |
|----------|-------------|-------------|
| TypeScript | `.eslintrc* .prettierrc* eslint.config.* biome.json` | `jest.config.* vitest.config.*` |
| Rust | `rustfmt.toml .rustfmt.toml clippy.toml` | Built-in (`cargo test`) |
| Solidity | `solhint.json .solhint.json` | `forge test` config in `foundry.toml` |

**Concerns focus — code smell detection:**

| Language | Source Glob | Include Flag |
|----------|-------------|--------------|
| TypeScript | `*.ts *.tsx` | `--include="*.ts" --include="*.tsx"` |
| Rust | `*.rs` | `--include="*.rs"` |
| Solidity | `*.sol` | `--include="*.sol"` |

### Official Guidance (from ADR6.003 research)

| Source | Recommendation |
|--------|----------------|
| cargo-modules docs | `cargo modules structure --lib` for module tree, `dependencies --lib` for dep graph |
| Slither wiki | Printers: `call-graph`, `inheritance-graph`, `contract-summary`, `function-summary` |
| cargo tree docs | `--depth N` for limiting, `-i <pkg>` for reverse deps, `-d` for duplicates |

### Reference Examples (External Projects)

| Project | Pattern | What They Do Well |
|---------|---------|-------------------|
| [Aider `grep-ast/parsers.py`](https://github.com/Aider-AI/grep-ast/blob/main/grep_ast/parsers.py) | Static `PARSERS` dict maps 100+ extensions to tree-sitter language names. Single source of truth shared by repo mapper, linter, and context generator. | Extension map is the canonical lookup — never duplicated. Linter dispatch uses a three-tier fallback: language-specific handler → user-configured CLI command → universal tree-sitter `basic_lint`. |
| [Aider `linter.py`](https://github.com/Aider-AI/aider/blob/main/aider/linter.py) | `callable` vs `string` dual-path dispatch: built-in Python handlers (e.g. `py_lint`) for rich support, or plain CLI command strings for simple cases. `set_linter("go", "golangci-lint run")` adds a language without code changes. | Adding a new language can be as simple as registering a CLI command string — no new handler code needed. |
| [ultimate_bug_scanner `ubs`](https://github.com/Dicklesworthstone/ultimate_bug_scanner) | Bash `detect_lang()` probes both file extensions AND manifest files (`Cargo.toml`, `package.json`, `pyproject.toml`) per language. Modules run concurrently, merged via jq. | Extension+manifest dual check avoids false positives from vendor dirs or stray config files. Supports `--only`/`--exclude` filters and alias normalization (`c` → `cpp`). |
| [OpenHands microagents](https://github.com/OpenHands/OpenHands) | Language-agnostic base prompt with keyword-triggered microagent injection via Jinja2 templates. Domain knowledge (including language-specific guidance) injected only when relevant keywords appear. | Keeps base prompt tokens low. Scales to unlimited languages via microagent definitions rather than growing the main prompt. |
| [SWE-agent/mini-swe-agent](https://github.com/SWE-agent/mini-swe-agent/blob/main/src/minisweagent/config/default.yaml) | Deliberately language-agnostic. Uses bash as universal interface; relies on LLM's inherent multilingual code understanding. No per-language tool dispatch. | Proves that for LLM-based agents, providing good codebase navigation (find, grep, read) can outperform language-specific routing. Scored 74%+ on SWE-bench without any per-language dispatch. |

**Key takeaways for our agents:**
1. Extension + manifest detection (UBS pattern) is more robust than extension-only — we already do this.
2. A single source of truth for the detection table prevents drift between detection and dispatch.
3. Context injection (OpenHands) scales better than giant per-language prompts — our table-based approach is a good middle ground: compact yet explicit.

## Options Considered

### Option A: Language Detection Table + Per-Language Exploration Blocks
**Approach:** Add a language detection table at the top of `<process>`. Replace the 4 focus-area exploration blocks with per-language command tables. Templates get a note about adapting code fences to detected language.
**Evidence for:** Matches the proven pattern from all 4 Wave 1 agents. The explore_codebase step is already structured by focus area — adding a language dimension within each focus is natural. Estimated ~60 lines added (~8% growth on 766 lines).
**Evidence against:** Exploration blocks become more complex with 3 language variants each.

### Option B: Separate Exploration Step Per Language
**Approach:** Create `explore_codebase_ts`, `explore_codebase_rust`, `explore_codebase_sol` as separate steps.
**Evidence for:** Each block is self-contained and easy to read.
**Evidence against:** Massive duplication of shared patterns (find dirs, find entry points, read files). Would exceed 40% growth easily. No Wave 1 agent uses this pattern.

## Decision
**Option A: Language detection table + per-language exploration commands within existing focus blocks.** This follows the proven Wave 1 pattern, stays well within the line budget, and keeps the existing focus-area structure intact.

## Consequences

### Positive
- Single agent handles TS, Rust, and Solidity codebases automatically
- Shared workflow (templates, philosophy, rules) maintained in one place
- ~8% growth, well within 40% budget
- Consistent with all other multi-lang agents in the repo

### Negative
- Exploration blocks are slightly more complex to read
- Future languages add rows to each per-language table

### Trade-offs
- Compact command tables over verbose per-language sections — accepted because the agent is an LLM prompt that can interpolate from tables

## References
1. ADR6.003 — codemap-generator multi-lang (same pattern, same research base)
2. ADR6.001 — build-error-resolver multi-lang (detection table pattern)
3. cargo-modules (github.com/regexident/cargo-modules)
4. Slither Printer Docs (github.com/crytic/slither/wiki/Printer-documentation)
5. Aider grep-ast PARSERS (github.com/Aider-AI/grep-ast) — canonical extension→language map
6. Aider linter.py (github.com/Aider-AI/aider) — three-tier dispatch with callable/string dual path
7. ultimate_bug_scanner (github.com/Dicklesworthstone/ultimate_bug_scanner) — extension+manifest detection
8. OpenHands microagents (github.com/OpenHands/OpenHands) — keyword-triggered context injection
9. mini-swe-agent (github.com/SWE-agent/mini-swe-agent) — language-agnostic bash ACI approach

---
*Generated by orc-adr on 2026-03-15*
