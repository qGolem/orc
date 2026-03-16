# Anthropic Official Plugins

**Repo**: https://github.com/anthropics/claude-plugins-official
**Install**: `/plugin install github.com/anthropics/claude-plugins-official`
**Domain**: General Development, LSP Integration, Code Quality
**License**: Per-plugin (each plugin has its own LICENSE file)

## Plugins

30 plugins organized by category:

### LSP Integrations (12 plugins)

Language Server Protocol integrations for enhanced code intelligence:

| Plugin | Language | LSP Server |
|--------|----------|------------|
| `clangd-lsp` | C/C++ | clangd |
| `csharp-lsp` | C# | OmniSharp |
| `gopls-lsp` | Go | gopls |
| `jdtls-lsp` | Java | Eclipse JDT LS |
| `kotlin-lsp` | Kotlin | kotlin-language-server |
| `lua-lsp` | Lua | lua-language-server |
| `php-lsp` | PHP | phpactor/intelephense |
| `pyright-lsp` | Python | Pyright |
| `ruby-lsp` | Ruby | ruby-lsp |
| `rust-analyzer-lsp` | Rust | rust-analyzer |
| `swift-lsp` | Swift | sourcekit-lsp |
| `typescript-lsp` | TypeScript | tsserver |

### Development Tools (7 plugins)

| Plugin | Skills | Agents | Commands | Description |
|--------|--------|--------|----------|-------------|
| `agent-sdk-dev` | — | 2 | 1 | Agent SDK development tools |
| `feature-dev` | — | 3 | 1 | Feature development workflow |
| `plugin-dev` | 7 | 3 | 1 | Plugin authoring toolkit (agent-dev, command-dev, hook-dev, mcp-integration, plugin-settings, plugin-structure, skill-dev) |
| `skill-creator` | 1 | — | — | Skill creation with eval framework |
| `claude-code-setup` | 1 | — | — | Claude automation recommender |
| `playground` | 1 (6 templates) | — | — | Interactive playground |
| `example-plugin` | 1 | — | 1 | Plugin template with MCP example |

### Code Quality (4 plugins)

| Plugin | Skills | Agents | Commands | Description |
|--------|--------|--------|----------|-------------|
| `code-review` | — | — | 1 | Code review workflow |
| `code-simplifier` | — | 1 | — | Code simplification agent |
| `pr-review-toolkit` | — | 6 | 1 | PR review agents (code-reviewer, silent-failure-hunter, comment-analyzer, type-design-analyzer, pr-test-analyzer, code-simplifier) |
| `claude-md-management` | 1 | — | 1 | CLAUDE.md improvement workflow |

### Workflow & Style (4 plugins)

| Plugin | Description |
|--------|-------------|
| `commit-commands` | 3 commit-related commands |
| `ralph-loop` | Autonomous agent loop (3 commands + hooks) |
| `explanatory-output-style` | Session-start hook for verbose explanations |
| `learning-output-style` | Session-start hook for learning-focused output |

### Security & Design (3 plugins)

| Plugin | Description |
|--------|-------------|
| `security-guidance` | Python-based security hook |
| `frontend-design` | Frontend design skill |
| `hookify` | Hook authoring toolkit (1 skill, 1 agent, 4 commands, Python hooks engine) |

### External Plugins (MCP-based, 10 plugins)

| Plugin | Integration |
|--------|------------|
| `asana` | Asana project management |
| `context7` | Context7 documentation |
| `firebase` | Firebase services |
| `github` | GitHub API |
| `gitlab` | GitLab API |
| `greptile` | Greptile code search |
| `laravel-boost` | Laravel development |
| `linear` | Linear issue tracking |
| `playwright` | Playwright browser automation |
| `serena` | Serena AI assistant |
| `slack` | Slack messaging |
| `stripe` | Stripe payments (includes `stripe-best-practices` skill + 2 commands) |
| `supabase` | Supabase backend services |

## When to use

**LSP plugins**: When you need language-specific code intelligence beyond what Claude Code provides natively. `rust-analyzer-lsp` is particularly valuable for Rust projects (type inference, completion, diagnostics). `pyright-lsp` for Python type checking.

**plugin-dev**: When creating new Claude Code plugins — the most comprehensive plugin authoring toolkit with 7 skills covering every plugin component.

**pr-review-toolkit**: For systematic PR reviews with 6 specialized agents running in parallel.

**ralph-loop**: For autonomous agent loops that run without user interaction.

## Pairs with

- **trailofbits-skills** — official code-review + security-guidance as baseline; Trail of Bits for deep security
- **rust-skills** / **rust-architect** — `rust-analyzer-lsp` for LSP integration alongside Rust-specific skills
- **0xfurai-subagents** — LSP plugins provide code intelligence; 0xfurai agents provide domain expertise
