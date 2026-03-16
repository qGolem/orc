# External Plugin Registry

This directory is a registry of external Claude Code plugins — each document is a **roster** listing skills, agents, install commands, and when to use a given plugin. We don't copy agents or modify our own skills; we catalog what's available externally.

## Installing Plugins

```bash
/plugin install github.com/{owner}/{repo}
```

Plugins are loaded as additional skill/agent sources in your Claude Code session.

## Domain Guide

| Domain | Plugins | Install |
|--------|---------|---------|
| Solidity Audit | [sc-auditor](sc-auditor.md), [pashov-skills](pashov-skills.md), [auditmos-skills](auditmos-skills.md) | `/plugin install github.com/Archethect/sc-auditor` `/plugin install github.com/pashov/skills` `/plugin install github.com/auditmos/skills` |
| Rust Development | [rust-architect](rust-architect.md), [rust-skills](rust-skills.md), [0xfurai-subagents](0xfurai-subagents.md) | `/plugin install github.com/nanlong/rust-architect` `/plugin install github.com/leonardomso/rust-skills` `/plugin install github.com/0xfurai/claude-code-subagents` |
| Security (General) | [trailofbits-skills](trailofbits-skills.md) | `/plugin install github.com/trailofbits/skills` |
| Official Anthropic | [anthropics-official](anthropics-official.md) | `/plugin install github.com/anthropics/claude-plugins-official` |
| SP1 / ZK | (reference only — SP1 has its own `.claude/`) | See [Reference Configs](#reference-configs) |

### Picking the Right Solidity Audit Plugin

| Need | Use |
|------|-----|
| Full 9-phase audit pipeline with Slither+Aderyn+Echidna+Medusa+Halmos | **sc-auditor** |
| Fast (<5 min) parallel vector-scan during development | **pashov-skills** |
| DeFi-specific audit (lending, liquidation, oracles, staking, CLM) | **auditmos-skills** |
| Multi-chain security (Solana, Cairo, Cosmos, Substrate, TON) + fuzzing | **trailofbits-skills** |
| All of the above | Install all four — they use different methodologies and complement each other |

### Picking the Right Rust Plugin

| Need | Use |
|------|-----|
| Architecture docs for a new or existing Rust project | **rust-architect** |
| 179 coding rules as a style guide / review reference | **rust-skills** |
| Deep language expertise agent (memory safety, concurrency, FFI) | **0xfurai-subagents** (`rust` agent) |
| Rust LSP integration (rust-analyzer) | **anthropics-official** (`rust-analyzer-lsp` plugin) |

## Reference Configs

Production CLAUDE.md and AGENTS.md files from major projects. Not plugins — reference material for how teams configure AI agents on real codebases.

| Project | Where to Find | What to Learn |
|---------|---------------|---------------|
| SP1 (Succinct zkVM) | `succinctlabs/sp1` `.claude/` on `dev` branch | ZK proving: CLAUDE.md + `implement-sp1-operation` command + `ci-clippy` + `update-sp1-patches` skills |
| Aztec Packages | `AztecProtocol/aztec-packages` `.claude/` | 3 agents (CI log analysis), 9 skills (merge-trains, backport), barretenberg CLAUDE.md |
| Base Contracts | `base/contracts` `CLAUDE.md` | L2 Solidity: EIP-1967 proxies, dispute games, optimizer runs=999999, `just` commands |
| Slither | `crytic/slither` `CLAUDE.md` | SlithIR development, detector authoring, version span 0.4.x–0.8.x, ≤80 line functions |
| Uniswap Flashblocks | `Uniswap/flashblocks_number_contract` `CLAUDE.md` | UUPS proxy, TEE attestation, MEV protection, CREATE3 deployment |
| SWC | `swc-project/swc` `AGENTS.md` | "If touched, run Y" conditional verification pattern |
| OXC | `oxc-project/oxc` `AGENTS.md` | Component→tool test matrix, ast-grep priority |
| Reth | `paradigmxyz/reth` `CLAUDE.md` | 9 core crates, conventional commits, 6 PR examples with diffs, `zepter` dep checking |
| PRBMath | `PaulRBerg/prb-math` `CLAUDE.md` + `AGENTS.md` | Foundry math library, user-defined value types (SD59x18, UD60x18) |
| Hardhat | `NomicFoundation/hardhat` `CLAUDE.md` + `.claude/commands/` | pnpm monorepo, lazy imports, `HardhatError` pattern, `analyze-peer-bump` agent |
| Crytic Properties | `crytic/properties` `CLAUDE.md` | Dual Foundry/Hardhat fuzzing lib, Echidna+Medusa config, 168 properties |

### Solidity Audit Methodology References

| Source | URL Pattern | Value |
|--------|-------------|-------|
| z0r0z/majeur `SECURITY.md` | `z0r0z/majeur` `SECURITY.md` | Structured 10-category audit methodology, 8 invariants, severity framework, 24 known-findings catalog. Benchmark for audit agents. |
| z0r0z/majeur `audit/` | `z0r0z/majeur` `audit/` | 32 independent audit reports (Claude, ChatGPT, Gemini, DeepSeek, Pashov, Trail of Bits, Zellic, Certora). Ground truth for comparing AI auditor quality. |
| Sablier agent-skills | `sablier-labs/agent-skills` `skills/cli-forge/` | Best-in-class Foundry testing skill — BTT naming, fuzz/fork/invariant patterns, verbosity flags |

## MCP Servers

MCP servers that complement the plugins above:

| MCP Server | Repo | Pairs with | Setup |
|------------|------|-----------|-------|
| slither-mcp | `trailofbits/slither-mcp` | sc-auditor, pashov-skills, trailofbits-skills | Add to `.claude/settings.json` under `mcpServers`: `{"command": "uvx", "args": ["slither-mcp"]}` |
| evm-mcp-tools | `0xGval/evm-mcp-tools` | Blockchain auditing, on-chain analysis | Add to MCP config — provides on-chain data fetching |
| code-sentinel | `salrad22/code-sentinel` | silent-failure-hunter (93 deceptive patterns) | Add to MCP config — detects deceptive code patterns |

### Additional MCP Servers (from anthropics-official external plugins)

| MCP Server | Purpose |
|------------|---------|
| Asana | Project management integration |
| Context7 | Documentation search |
| Firebase | Firebase services |
| GitHub | GitHub API access |
| GitLab | GitLab API access |
| Greptile | Code search |
| Linear | Issue tracking |
| Playwright | Browser automation |

## Community Indexes

For broader discovery beyond this curated registry:

| Index | URL | Scope |
|-------|-----|-------|
| awesome-claude-code | `hesreallyhim/awesome-claude-code` | De facto community index — skills, hooks, commands, agents |
| awesome-claude-code-subagents | `VoltAgent/awesome-claude-code-subagents` | 127+ subagents in 10 categories |
| awesome-claude-code-toolkit | `rohitg00/awesome-claude-code-toolkit` | 135 agents, 121 plugins, 35 skills |
| awesome-claude-plugins | `ComposioHQ/awesome-claude-plugins` | Curated plugin list |
| awesome-claude-md | `josix/awesome-claude-md` | Exemplary CLAUDE.md files |
| buildwithclaude.com | Web directory | 489+ extensions |
| skillhub.club | Web directory | 7,000+ AI-evaluated skills |
