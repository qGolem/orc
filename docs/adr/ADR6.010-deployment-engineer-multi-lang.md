# ADR-6.010: Multi-Language Deployment Support for deployment-engineer Agent

## Status
Proposed

## Context

The `deployment-engineer` agent (162 lines) is entirely container/Kubernetes/GitOps-focused with no language-specific deployment sections. To support Rust binary deployment (cross-compilation, optimization, static linking) and Solidity contract deployment (forge script, verification, proxy patterns, CREATE2), the agent needs per-ecosystem deployment sections without exceeding 40% line growth (162 → max 227 lines).

No existing agent prompt (wshobson/agents, 0xfurai/claude-code-subagents, VoltAgent/awesome-claude-code-subagents) combines deployment engineering with Rust cross-compilation or Solidity contract deployment. This is a novel addition.

## Research Findings

### Web Sources
| Source | Insight | Link |
|--------|---------|------|
| drmhse.com | cargo-zigbuild achieves 5-10x faster cross-compilation vs Docker-based builds | drmhse.com/posts/fast-rust-docker-builds-with-zigbuild |
| actually.fyi | Zig-as-linker eliminates QEMU/Docker-in-Docker for musl cross-builds | actually.fyi/posts/zig-makes-rust-cross-compilation-just-work |
| Foundry docs | `forge script` replaced `forge create` as primary deployment method — simulation before broadcast | getfoundry.sh/guides/scripting-with-solidity |
| Foundry docs | CREATE2 address = `keccak256(0xff ++ deployer ++ salt ++ bytecode_hash)` — deterministic across chains | getfoundry.sh/guides/deterministic-deployments-using-create2 |
| Rust CLI Book | `cargo install` compiles from source; pre-built binaries via CI/CD are production practice | rust-cli.github.io/book/tutorial/packaging.html |

### Expert Opinions (Twitter/X)
| Expert | Position | Evidence |
|--------|----------|----------|
| @messense (cargo-zigbuild maintainer) | Zig-as-linker is the dominant approach for Linux cross-builds; eliminates Docker overhead | Maintains rust-cross org |
| @axodotdev (cargo-dist) | End-to-end binary packaging + release CI; integrates zigbuild, generates CycloneDX SBOMs | cargo-dist GitHub |
| @gakonst (Foundry creator) | `forge script` is the canonical deployment method; Foundry v1.0+ (Feb 2025) | Foundry 2025 roadmap tweets |
| @pcaversaccio (CreateX author) | CreateX is the universal CREATE2/CREATE3 factory on 56+ EVM chains; slated as Foundry default | CreateX deployment tweets |
| @samczsun (SEAL founder) | Next billion-dollar exploit will be operational security, not smart contract bugs — deployment pipeline integrity matters | Trail of Bits DeFi Summit |
| @PatrickAlphaC (Cyfrin) | Released `solskill` Claude Code skill with private key safety prompts for deployment | solskill announcement |
| @josh_triplett (Rust team) | `RUSTFLAGS='-C target-feature=+crt-static'` for glibc static linking since Rust 1.48+ | PSA tweet |

### Production Examples (GitHub)
| Repository | How They Solved It |
|------------|-------------------|
| [houseabsolute/actions-rust-cross](https://github.com/houseabsolute/actions-rust-cross) | Most adopted GitHub Action for Rust cross-compilation; matrix strategy across musl/gnu/darwin/windows targets |
| [dirien/rust-cross-compile](https://github.com/dirien/rust-cross-compile) | Complete reference: cross-compile → binary rename → SHA-256 checksum → `softprops/action-gh-release` |
| [johnthagen/min-sized-rust](https://github.com/johnthagen/min-sized-rust) | Canonical binary optimization reference: `opt-level="z"`, `lto="fat"`, `codegen-units=1`, `strip="symbols"` (18MB→7MB) |
| [OpenZeppelin/openzeppelin-foundry-upgrades](https://github.com/OpenZeppelin/openzeppelin-foundry-upgrades) | `deployUUPSProxy()`, `deployTransparentProxy()`, `upgradeProxy()` with storage layout validation |
| [emo-eth/foundry-create2-deployer](https://github.com/emo-eth/foundry-create2-deployer) | CREATE2 via ImmutableCreate2Factory; salt encodes `msg.sender` in first 160 bits |
| [wighawag/forge-deploy](https://github.com/wighawag/forge-deploy) | Saves deployments as JSON (hardhat-deploy schema); modular template system |

### Reference Examples
| Repository | Description |
|------------|-------------|
| [wshobson/agents](https://github.com/wshobson/agents) | Original source repo for deployment-engineer; 112 agents, purely container/K8s/GitOps — no language-specific deployment |
| [PatrickAlphaC/solskill](https://x.com/PatrickAlphaC/status/2024225364550275194) | Claude Code Solidity skill with deployment safety prompts — closest to an AI deployment agent for Solidity |
| [Trail of Bits Claude Code skills](https://x.com/AISecHub/status/2011560139749527811) | 17 security-focused Claude Code skills — signals AI-assisted deployment review is mainstream |

### Official Guidance
| Source | Recommendation |
|--------|----------------|
| Cargo Profiles Reference | Release: `lto = true/thin`, `strip = "symbols"`, `codegen-units = 1`, `panic = "abort"`. Profile settings only read from workspace root Cargo.toml |
| Rustup Cross-Compilation | `rustup target add <triple>` installs stdlib only; linker must be configured separately in `.cargo/config.toml` |
| cross-rs docs | Docker/Podman-based; `Cross.toml` for per-target config; supports Zig backend via `[build.zig]` |
| cargo-zigbuild docs | Linux/macOS targets only; glibc version targeting via `--target x86_64-unknown-linux-gnu.2.17`; macOS universal2 supported |
| Foundry Scripting Guide | `forge script`: local simulation → on-chain simulation → broadcast → verify. NOT async — collects all txs first |
| forge verify-contract | Supports etherscan, sourcify, blockscout, oklink; `--constructor-args` for ABI-encoded args; default 5 retries |
| OpenZeppelin Foundry Upgrades | Requires `ffi = true`, `ast = true`, `build_info = true`, `extra_output = ["storageLayout"]` in foundry.toml |
| EIP-1014 (CREATE2) | `address = keccak256(0xff ++ deployer ++ salt ++ keccak256(init_code))[12:]`; creation fails if address occupied |

## Options Considered

### Option A: Separate per-language agent files
**Approach:** Create `deployment-engineer-rust.md` and `deployment-engineer-solidity.md` as standalone agents.
**Evidence for:** Zero bloat on existing agent; complete separation of concerns.
**Evidence against:** Duplicates shared content (CI/CD platforms, GitOps, security, observability — 80%+ of agent); users must know which agent to invoke; no unified deployment review. wshobson/agents has no precedent for language-split deployment agents.

### Option B: Language-labeled sections in single agent file
**Approach:** Add `### Rust Binary Deployment` and `### Solidity Contract Deployment` sections within existing Capabilities structure. Keep all shared infrastructure sections language-neutral.
**Evidence for:** Follows the pattern established by ADR6.001 (build-error-resolver) and ADR6.002 (security-reviewer). The deployment workflow (build → test → deploy → verify → monitor) is language-agnostic; only the build artifact and deploy mechanism differ. Stays within line budget.
**Evidence against:** File grows; language sections must be clearly labeled.

### Option C: Plugin/module architecture
**Approach:** Agent references external per-language deployment rule files.
**Evidence for:** Maximum extensibility.
**Evidence against:** Over-engineering for agent prompt files; no runtime module loading. Rejected in ADR6.001 and ADR6.002 for same reason.

## Decision

**Option B: Language-labeled sections in single agent file.**

Rationale:
1. Consistent with ADR6.001 and ADR6.002 decisions — the pattern is proven
2. 80%+ of agent content (CI/CD platforms, GitOps, K8s, security, observability, platform engineering) is language-agnostic
3. Rust and Solidity deployment sections are concise — cross-compilation tooling, binary optimization profile, forge script workflow, proxy patterns, CREATE2
4. The 40% line budget (~65 additional lines) is sufficient when deployment patterns are expressed as command tables

### Implementation approach:
- Add `### Rust Binary Deployment` under Capabilities with: cross-compilation (`cross` vs `cargo-zigbuild`), binary optimization profile, musl static linking, distribution patterns
- Add `### Solidity Contract Deployment` under Capabilities with: `forge script` workflow, `forge create`, verification, proxy patterns (UUPS/Transparent), CREATE2 deterministic deploys
- Add per-language rows to Example Interactions
- Keep all existing sections (CI/CD Platforms, GitOps, Container Technologies, K8s, Security, etc.) unchanged — they apply to all ecosystems

## Consequences

### Positive
- Single agent handles infrastructure + Rust binary + Solidity contract deployment
- Shared deployment principles (security, observability, progressive delivery) apply universally
- Stays within 40% line growth constraint
- Consistent with established multi-lang pattern from ADR6.001/ADR6.002

### Negative
- File is larger; maintainers must navigate to correct language section
- Adding more language ecosystems eventually hits a size ceiling

### Trade-offs
- Conciseness over completeness — only highest-impact tools and patterns per language (cargo-zigbuild over exhaustive cross-rs config, forge script over hardhat-deploy). Accepted because agent prompts should be actionable, not encyclopedic.
- Deployment-specific only — Rust/Solidity sections cover deployment mechanics (build artifacts, deploy commands, verification), not general development. Build errors are handled by build-error-resolver, security by security-reviewer.

## References

1. [cargo-zigbuild](https://github.com/rust-cross/cargo-zigbuild) — Zig-based cross-compilation for Rust
2. [cross-rs](https://github.com/cross-rs/cross) — Docker-based cross-compilation
3. [houseabsolute/actions-rust-cross](https://github.com/houseabsolute/actions-rust-cross) — GitHub Actions for Rust cross-compilation
4. [johnthagen/min-sized-rust](https://github.com/johnthagen/min-sized-rust) — Rust binary optimization reference
5. [Cargo Profiles Reference](https://doc.rust-lang.org/cargo/reference/profiles.html) — LTO, strip, codegen-units, panic
6. [Foundry Scripting Guide](https://getfoundry.sh/guides/scripting-with-solidity/) — forge script deployment workflow
7. [forge verify-contract](https://book.getfoundry.sh/reference/forge/forge-verify-contract) — contract verification
8. [OpenZeppelin Foundry Upgrades](https://github.com/OpenZeppelin/openzeppelin-foundry-upgrades) — proxy deployment helpers
9. [Foundry CREATE2 Guide](https://getfoundry.sh/guides/deterministic-deployments-using-create2) — deterministic deployments
10. [CreateX](https://github.com/pcaversaccio/createx) — universal CREATE2/CREATE3 factory (56+ chains)
11. [EIP-1014](https://eips.ethereum.org/EIPS/eip-1014) — CREATE2 specification
12. [ADR6.001](docs/adr/ADR6.001-build-error-resolver-multi-lang.md) — build-error-resolver multi-lang pattern
13. [ADR6.002](docs/adr/ADR6.002-security-reviewer-multi-lang.md) — security-reviewer multi-lang pattern

---
*Generated by orc-adr on 2026-03-15*
