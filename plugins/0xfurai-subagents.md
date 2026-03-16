# 0xfurai Claude Code Subagents

**Repo**: https://github.com/0xfurai/claude-code-subagents
**Install**: `/plugin install github.com/0xfurai/claude-code-subagents`
**Domain**: Multi-language Development (131 agents)
**License**: MIT

## Agents

131 specialized subagents organized by technology domain. All agents use `claude-sonnet-4-20250514` (Sonnet 4) uniformly.

### Programming Languages (23 agents)

| Agent | Description |
|-------|-------------|
| `bash` | Shell scripting expert |
| `c` | C systems programming |
| `clojure` | Clojure functional programming |
| `cpp` | C++ systems programming |
| `csharp` | C# / .NET development |
| `dart` | Dart language |
| `elixir` | Elixir / OTP |
| `erlang` | Erlang / BEAM |
| `go` | Go development |
| `haskell` | Haskell functional programming |
| `java` | Java development |
| `javascript` | JavaScript development |
| `kotlin` | Kotlin / JVM |
| `lua` | Lua scripting |
| `ocaml` | OCaml development |
| `perl` | Perl scripting |
| `php` | PHP development |
| `python` | Python development |
| `ruby` | Ruby development |
| `rust` | Rust — memory safety, concurrency, FFI, MIRI |
| `scala` | Scala / JVM |
| `swift` | Swift development |
| `typescript` | TypeScript development |

### Web Frameworks (25+ agents)

| Agent | Description |
|-------|-------------|
| `actix` | Actix actor model, HTTP server |
| `angular` | Angular framework |
| `aspnet-core` | ASP.NET Core |
| `astro` | Astro framework |
| `django` | Django framework |
| `express` | Express.js |
| `fastapi` | FastAPI |
| `fastify` | Fastify |
| `fiber` | Go Fiber |
| `flask` | Flask |
| `gin` | Go Gin |
| `laravel` | Laravel PHP |
| `nestjs` | NestJS |
| `nextjs` | Next.js |
| `phoenix` | Phoenix / Elixir |
| `rails` | Ruby on Rails |
| `react` | React |
| `remix` | Remix |
| `solidjs` | SolidJS |
| `spring-boot` | Spring Boot |
| `svelte` | Svelte |
| `tailwind` | Tailwind CSS |
| `vue` | Vue.js |

### Mobile / Desktop (8 agents)

| Agent | Description |
|-------|-------------|
| `android` | Android development |
| `electron` | Electron desktop apps |
| `flutter` | Flutter cross-platform |
| `ios` | iOS development |
| `react-native` | React Native |
| `swiftui` | SwiftUI |
| `tauri` | Tauri desktop apps |
| `wails` | Wails (Go + web) |

### Databases (15 agents)

| Agent | Description |
|-------|-------------|
| `cassandra` | Apache Cassandra |
| `clickhouse` | ClickHouse analytics |
| `cockroachdb` | CockroachDB |
| `dynamodb` | AWS DynamoDB |
| `elasticsearch` | Elasticsearch |
| `firebase` | Firebase |
| `mongodb` | MongoDB |
| `mysql` | MySQL |
| `neo4j` | Neo4j graph DB |
| `postgres` | PostgreSQL |
| `prisma` | Prisma ORM |
| `redis` | Redis |
| `sqlite` | SQLite |
| `supabase` | Supabase |
| `typeorm` | TypeORM |

### DevOps / Infrastructure (9 agents)

| Agent | Description |
|-------|-------------|
| `ansible` | Ansible automation |
| `aws` | AWS cloud services |
| `docker` | Docker containers |
| `gcp` | Google Cloud |
| `github-actions` | GitHub Actions CI/CD |
| `kubernetes` | Kubernetes orchestration |
| `nginx` | Nginx configuration |
| `pulumi` | Pulumi IaC |
| `terraform` | Terraform IaC |

### Messaging / API (10 agents)

| Agent | Description |
|-------|-------------|
| `apollo-graphql` | Apollo GraphQL |
| `grpc` | gRPC — Protocol Buffers, 4 streaming patterns, load balancing |
| `kafka` | Apache Kafka |
| `nats` | NATS messaging |
| `rabbitmq` | RabbitMQ |
| `rest-api` | REST API design |
| `socketio` | Socket.IO real-time |
| `trpc` | tRPC |
| `twirp` | Twirp RPC |
| `websocket` | WebSocket |

### Testing (10+ agents)

| Agent | Description |
|-------|-------------|
| `cypress` | Cypress E2E testing |
| `jest` | Jest testing |
| `playwright` | Playwright browser testing |
| `pytest` | Python pytest |
| `storybook` | Storybook component testing |
| `vitest` | Vitest |

### Blockchain / Web3 (10+ agents)

| Agent | Description |
|-------|-------------|
| `ethers` | Ethers.js |
| `foundry` | Foundry Solidity |
| `hardhat` | Hardhat Solidity |
| `solidity` | Solidity language |
| `subgraph` | The Graph subgraphs |
| `viem` | Viem |
| `wagmi` | Wagmi React hooks |

## Skills

None — agents only, no skill definitions.

## When to use

When you need deep expertise in a specific technology for implementation tasks. The 131 agents cover virtually every mainstream technology. The model-per-agent cost optimization means you can use cheaper models for routine tasks and reserve Opus for complex reasoning. Particularly valuable for polyglot projects spanning multiple languages and frameworks.

## Pairs with

- **rust-skills** — 0xfurai's `rust` agent for implementation; rust-skills for coding standards
- **rust-architect** — architecture generation + 0xfurai's `rust`/`actix` agents for implementation
- **anthropics-official** — LSP plugins (rust-analyzer, pyright, etc.) complement the language-specific agents
