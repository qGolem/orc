# ADR6.009: Performance Engineer Multi-Language Support

## Status
Proposed

## Context
The `performance-engineer` agent (172 lines) is language-generic — it lists broad profiling concepts (CPU profiling, memory profiling, load testing) but lacks concrete per-language tool commands. To be actionable for Rust and Solidity projects, it needs language-specific profiling sections with real commands, while keeping the existing generic sections (observability, caching, distributed systems) intact. Max 40% line growth = 240 lines.

Three options considered:
1. **Per-language profiling sections** — detect language, add Rust + Solidity tool tables alongside existing content
2. **Replace generic profiling with language-specific** — remove abstract lists, replace entirely with concrete tool tables
3. **Separate agents** — one performance-engineer per language

## Research Findings

### Web Sources
| Source | Insight | Link |
|--------|---------|------|
| Rust Performance Book (nnethercote) | Tiered profiling: flamegraph → criterion → DHAT is the consensus workflow | nnethercote.github.io |
| RareSkills Gas Optimization | Storage packing is highest-ROI Solidity optimization; SSTORE zero→nonzero costs 22,100 gas | rareskills.io |
| OneUptime Rust Profiling | cargo flamegraph is the de facto entry point; wraps perf/dtrace transparently | oneuptime.com |
| Hacken/Alchemy Gas Guides | forge snapshot + diff is the standard before/after gas comparison workflow | hacken.io, alchemy.com |

### Expert Opinions (Twitter/X)
| Expert | Position |
|--------|----------|
| @charliermarsh (Ruff) | Never profile debug builds — results can show inverted hotspots vs release |
| @gakonst (Foundry) | Use `lto="fat"`, `codegen-units=1`, jemalloc for Rust perf; created Solar (Rust Solidity compiler) |
| @transmissions11 | Solmate assembly SafeTransferLib saves ~1300 gas vs OpenZeppelin SafeERC20 |
| @0xCygaar | Bitmaps vs mapping(uint256⇒bool) yield ~95% write cost reduction |
| @nnethercote | DHAT excels at finding allocation hotspots and unused allocations |
| Trail of Bits | hevm cost centers per-opcode; Slither upgraded for AI-enabled development (2026) |

### Production Examples (GitHub)
| Repository | How They Solved It |
|------------|-------------------|
| [trailofbits/skills](https://github.com/trailofbits/skills) | Plugin-per-concern with language detection; graceful degradation when tools unavailable |
| [Rubilmax/foundry-gas-diff](https://github.com/Rubilmax/foundry-gas-diff) | GitHub Action: forge gas-report on PRs, sticky diff comment, regression detection |
| [criterion-rs/criterion.rs](https://github.com/criterion-rs/criterion.rs) | --save-baseline / --baseline for statistical before/after comparison |
| [marktoda/forge-gas-snapshot](https://github.com/marktoda/forge-gas-snapshot) | In-test snapStart()/snapEnd() for per-operation gas granularity |

### Reference Examples

**Trail of Bits Skills** — multi-language dispatch in AI agent plugins:
```markdown
# From trailofbits/skills — plugin detects language from project files
# Each plugin declares supported languages and gracefully degrades
# Pattern: detect → dispatch → per-language tool chain
```

**Foundry Gas Diff CI** — production gas regression workflow:
```yaml
# From Rubilmax/foundry-gas-diff GitHub Action
- name: Run gas report
  run: forge test --gas-report > gasreport.ansi
- name: Compare gas
  uses: Rubilmax/foundry-gas-diff@v3
```

**Criterion.rs Baseline Comparison** — statistical before/after:
```bash
# From criterion-rs documentation
cargo bench --save-baseline before
# ... make changes ...
cargo bench --baseline before   # compares against saved baseline
```

### Official Guidance
| Source | Recommendation |
|--------|----------------|
| cargo-flamegraph docs | Requires `debug = true` in release profile; `--no-rosegment` needed with lld/mold linkers |
| criterion.rs docs | `black_box()` mandatory to prevent constant-folding; `harness = false` required |
| Foundry gas-reports | `forge test --gas-report` for per-function costs; `forge snapshot --diff` for regression |
| forge snapshot docs | `--check` exits non-zero on mismatch; `--tolerance` for acceptable deviation |
| EIP-2929 (Berlin) | Cold SLOAD 2,100 gas; cold SSTORE zero→nonzero 22,100 gas; warm access 100 gas |
| dhat-rs docs | Experimental; cross-platform heap profiling; JSON output for DHAT viewer |
| jemalloc profiling | `_RJEM_MALLOC_CONF=prof:true`; ~2% overhead; not on MSVC |

## Options Considered

### Option A: Add Language Detection + Per-Language Profiling Sections
**Approach:** Add a language detection table at the top. Add compact "Rust Profiling" and "Solidity Gas Optimization" sections with tool-command tables. Keep all existing generic sections (observability, caching, distributed systems, etc.) unchanged.
**Evidence for:** Matches the detection-dispatch pattern from ADR6.001/ADR6.003. Trail of Bits skills use the same plugin-per-concern model. Adding a language costs a table row + section. Estimated ~55 lines added (32% growth).
**Evidence against:** Agent file grows denser. Generic sections remain untouched (no deduplication with new language-specific content).

### Option B: Replace Generic Profiling Section with Per-Language Tables
**Approach:** Remove the abstract "Advanced Application Profiling" section and replace with concrete per-language tool tables.
**Evidence for:** Eliminates vague content. More actionable.
**Evidence against:** Loses the language-agnostic profiling concepts that apply to all languages. Breaks the pattern used by other multi-lang agents in this repo.

### Option C: Separate Agent Per Language
**Approach:** Create performance-engineer-rust.md and performance-engineer-solidity.md.
**Evidence for:** Zero bloat on original.
**Evidence against:** Duplicates shared sections (observability, caching, distributed systems — 80% of content). No production example uses this pattern.

## Decision
**Option A: Language detection + per-language profiling sections.** The performance-engineer is 80% language-agnostic content (observability, caching, load testing, distributed systems) that applies universally. Only the profiling and optimization sections need language-specific tooling. Adding detection + two compact tool sections (~55 lines, 32% growth) stays within budget and follows the established pattern from ADR6.001/ADR6.003.

Implementation:
1. Add **language detection table** (5 lines) — check Cargo.toml / foundry.toml / package.json
2. Add **Rust Profiling** section (~20 lines) — flamegraph, criterion, DHAT, allocator profiling, perf
3. Add **Solidity Gas Optimization** section (~20 lines) — forge gas-report, forge snapshot, storage layout, calldata vs memory, SSTORE/SLOAD costs
4. Add **profiling dispatch table** (~10 lines) — symptom → tool → command per language
5. Keep all existing generic sections unchanged

## Consequences

### Positive
- Single agent handles TS/JS, Rust, and Solidity performance work
- Concrete commands (not abstract concepts) for Rust and Solidity profiling
- 80% of agent content remains language-agnostic and universally applicable
- Adding future languages costs ~20 lines per language

### Negative
- Agent grows from 172 to ~227 lines (32% increase)
- Profiling sections are language-specific while rest is generic — slight structural inconsistency

### Trade-offs
- Keeping generic sections intact over rewriting everything per-language — accepted because observability/caching/distributed-systems content is genuinely language-agnostic
- Compact tool tables over verbose documentation — accepted per ADR6.001 precedent

## References
1. [The Rust Performance Book](https://nnethercote.github.io/perf-book/profiling.html) — canonical Rust profiling guide
2. [cargo-flamegraph](https://github.com/flamegraph-rs/flamegraph) — CPU profiling entry point
3. [criterion.rs](https://bheisler.github.io/criterion.rs/book/) — statistical benchmarking
4. [dhat-rs](https://github.com/nnethercote/dhat-rs) — heap allocation profiling
5. [Foundry Gas Reports](https://getfoundry.sh/forge/gas-reports) — per-function gas costs
6. [forge snapshot](https://getfoundry.sh/forge/reference/snapshot/) — gas regression detection
7. [RareSkills Gas Optimization](https://rareskills.io/post/gas-optimization) — comprehensive Solidity gas guide
8. [EIP-2929](https://eips.ethereum.org/EIPS/eip-2929) — cold/warm storage access costs
9. [trailofbits/skills](https://github.com/trailofbits/skills) — multi-language AI agent plugin pattern
10. [foundry-gas-diff](https://github.com/Rubilmax/foundry-gas-diff) — CI gas regression GitHub Action
11. [rust-jemalloc-pprof](https://github.com/polarsignals/rust-jemalloc-pprof) — jemalloc heap profiling for Rust

---
*Generated by orc-adr on 2026-03-15*
