# STATE.md Template

```markdown
# State: <Feature Name>

## Current Phase
Phase 1: Planning (Discovery complete)

## Codebase Context

### Relevant Patterns (with examples)
**Pattern 1: <name>**
- Found in: `path/to/example.ts:42`
- How it works: <brief explanation>
- We should: <follow/adapt/avoid>

### Conventions
| Aspect | Convention | Example |
|--------|------------|---------|
| Naming | camelCase for functions | `getUserById()` |
| Files | kebab-case | `user-service.ts` |
| Tests | co-located `.test.ts` | `user-service.test.ts` |

### Files to Modify
| File | Current Purpose | Change Needed | Risk |
|------|-----------------|---------------|------|
| `path/to/file1.ts` | <what it does> | <what changes> | M |

### Integration Points
| System | Connection | Impact |
|--------|------------|--------|
| <System 1> | <how it connects> | <what could break> |

## Risks Identified
| Risk | Impact | Likelihood | Mitigation |
|------|--------|------------|------------|
| <risk 1> | H/M/L | H/M/L | <strategy> |

## Constraints
- **Performance:** <requirements>
- **Compatibility:** <must work with>
- **Security:** <needs>

## Decisions Made
| Decision | Reasoning | Alternatives Considered |
|----------|-----------|------------------------|
| (populated during discovery) | | |

## Blockers
- (none identified yet)

## Discovery Checklist
- [ ] Found 2-3 examples of similar patterns
- [ ] Documented all files to modify with risk levels
- [ ] Identified integration points with impact assessment
- [ ] Surfaced risks with mitigation strategies
```
