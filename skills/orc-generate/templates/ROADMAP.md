# ROADMAP.md Template

```markdown
# Roadmap: <Feature Name>

## Progress Markers
- [ ] Not started | [~] In progress | [x] Complete | [!] Blocked

## Phase Dependencies

```
Phase 1 (no deps) → Phase 2 → Phase 3
                  ↘ Phase 4 (can run parallel with 3)
```

## Phases

### Phase 1: <Name> [ ]
**Goal:** <One sentence — what this accomplishes>
**Tasks:** <count> atomic tasks
**Depends on:** None (bootstrap phase)
**Requirements:** [REQ-01, REQ-02]
**Verification:** <specific command or check>
**Rollback:** <How to undo this entire phase if needed>

### Phase 2: <Name> [ ]
**Goal:** <One sentence>
**Tasks:** <count> atomic tasks
**Depends on:** Phase 1 complete
**Requirements:** [REQ-03]
**Verification:** <specific command or check>
**Rollback:** <How to undo if needed>

### Phase 3: <Name> [ ]
**Goal:** <One sentence>
**Tasks:** <count> atomic tasks
**Depends on:** Phase 2 complete
**Requirements:** [REQ-04, REQ-05]
**Verification:** <specific command or check>
**Rollback:** <How to undo if needed>

## Success Criteria (from PROJECT.md)
- [ ] <Criterion 1>
- [ ] <Criterion 2>
- [ ] <Criterion 3>

## Risks & Mitigations (from STATE.md)
| Risk | Mitigation | Phase Affected |
|------|------------|----------------|
| <risk> | <strategy> | Phase N |
```

## Document Limits
- **ROADMAP.md:** Max 100 lines total
