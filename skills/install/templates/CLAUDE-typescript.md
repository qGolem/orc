# Project

## Commands

```bash
bun install
bun run build
bun run test
bun run lint
```

## Style

- Strict mode enabled (`"strict": true` in tsconfig)
- No `any` — use `unknown` + type guards
- No `@ts-ignore` — fix the type error
- No `as any` type suppression
- Prefer `interface` over `type` for object shapes
- Functions ≤100 lines, complexity ≤8, ≤5 params

## Analysis Tools

| Purpose | Tool | Command |
|---------|------|---------|
| Structure | `tree` | `tree -L 2 -I 'node_modules\|dist\|.git\|coverage'` |
| Circular deps | `madge` | `madge --circular src/` |
| Orphan modules | `madge` | `madge --orphans src/` |
| Dep graph | `madge` | `madge --depends src/foo.ts` |
| Call chains | `/dive` | `/dive symbolName 3` |

## Testing

```bash
bun test                                      # all tests
bun test <path>                               # single file
bun test --watch                              # watch mode
```

## Agents

Agents are selected automatically based on context. All at `~/.claude/agents/`.

| Category | Agent | Focus |
|----------|-------|-------|
| **Language** | `typescript-expert` | Type safety, async, modern ES |
| | `javascript-expert` | JS development |
| | `nodejs-expert` | Node.js runtime |
| | `bun-expert` | Bun runtime |
| | `deno-expert` | Deno runtime |
| **Frontend** | `react-expert` | Components, hooks, state |
| | `nextjs-expert` | SSR/SSG framework |
| | `vue-expert` | Vue.js |
| | `angular-expert` | Angular |
| | `svelte-expert` | Svelte |
| | `remix-expert` | Remix |
| | `solidjs-expert` | SolidJS |
| | `astro-expert` | Astro |
| **Backend** | `nestjs-expert` | NestJS |
| | `express-expert` | Express |
| | `fastify-expert` | Fastify |
| **Testing** | `jest-expert` | Jest |
| | `vitest-expert` | Vitest |
| | `playwright-expert` | Playwright E2E |
| | `cypress-expert` | Cypress E2E |
| **DB / API** | `prisma-expert` | Prisma ORM |
| | `typeorm-expert` | TypeORM |
| | `trpc-expert` | tRPC |
| | `graphql-expert` | GraphQL |
| **Build** | `tailwind-expert` | Tailwind CSS |
| | `webpack-expert` | Webpack |
| | `rollup-expert` | Rollup |
| **Mobile / Desktop** | `electron-expert` | Electron |
| | `tauri-expert` | Tauri |
| | `react-native-expert` | React Native |
| | `expo-expert` | Expo |

## Available Skills

All at `~/.claude/skills/`. Invoke with `/skill-name` or via `Skill` tool.

| Skill | Trigger | Purpose |
|-------|---------|---------|
| `/dive` | `/dive <symbol> [depth]` | Trace TS/JS call chains via LSP |
| `/property-based-testing` | Proactive on serialization/validation/parsing | Property-based test guidance |
| `/differential-review` | PR/diff review | Security-focused code review |
| `/supply-chain-risk-auditor` | Dependency assessment | Supply chain attack surface analysis |
| `/agent-browser` | `agent-browser open <url>` | Browser automation and testing |
| `/semgrep` | "run semgrep", "scan vulnerabilities" | Static analysis (parallel, supports Pro) |
| `/codeql` | "run codeql", "codeql scan" | Interprocedural taint tracking |
| `/agentic-actions-auditor` | GitHub Actions review | CI/CD prompt injection audit |
| `/insecure-defaults` | Security/config audit | Detect fail-open defaults |

