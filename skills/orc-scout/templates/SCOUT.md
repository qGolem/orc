# Scout: Phase {N} — {name}

## Target Files
| File | Exists | Lines | Imports | Imported By | Tests |
|------|--------|-------|---------|-------------|-------|

## Conventions Around Targets
| Aspect | Convention | Example (`file:line`) |
|--------|-----------|----------------------|

## Import Graph
[Dependency paths — `madge --depends {file}` for key files]

## Structure
[`tree -L 2 -P '*.ts' {target-dir}` for directories being modified]

## Test Patterns
- Framework: | Location: | Mocking: | Example: `path:line`

## Prior Phases
(omitted if phase 1)

| Phase | Deliverable | Key Files |
|-------|------------|-----------|

### Overlapping Files
[Files modified by prior phases that this phase also touches]

### Patterns Established
[Follow these for consistency]

## User Stories
[Arrow diagrams showing how users interact with functionality touched by this phase]
```
User → action → component → service → result
User → error path → component → fallback → feedback
```

## E2E Flow
[Mermaid sequence diagram of the end-to-end implemented flow for this phase's scope]
```mermaid
sequenceDiagram
    participant U as User
    participant C as Component
    participant S as Service
    ...
```

## Context
[Most relevant findings for this phase's implementation or verification — key patterns to match, critical dependencies, existing test coverage, integration points that must be preserved]
