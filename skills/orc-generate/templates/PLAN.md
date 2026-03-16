---
phase: 0N-phase-name
type: execute
depends_on: []
files_modified:
  - path/to/file.ext
autonomous: true
requirements: [REQ-01, REQ-02]
must_haves:
  truths:
    - "User-observable fact that is true after implementation"
    - "Another verified fact about the completed phase"
  artifacts:
    - "path/to/output/file.ext"
  key_links:
    - from: "source/file.ts:45"
      to: "target/function or import"
      type: "function_call|import|modification"
---

<objective>
One paragraph describing what this phase accomplishes, why it exists, and what it produces. Link to the success criteria from ROADMAP.md.
</objective>

<context>
@.claude/plans/{slug}/PROJECT.md
@.claude/plans/{slug}/STATE.md
@.claude/plans/{slug}/ROADMAP.md
@path/to/primary/file.ext
@path/to/secondary/file.ext
</context>

<tasks>

<task type="auto" id="1.1" depends_on="">
  <name>Verb phrase describing what this task accomplishes</name>
  <files>
    path/to/file1.ext
    path/to/file2.ext
  </files>
  <context>
    Why: REQ-01 — One-line rationale explaining which requirement this satisfies
    Pattern: path/to/existing/example.ts:12-28 — Brief explanation of what pattern this task follows
  </context>
  <action>
    1. First specific instruction with file:line references (e.g., "Edit file.ts:45, change X to Y")
    2. Second instruction if multi-step
    3. Third instruction if needed
    **Avoid:** What NOT to do and why (e.g., "Don't add premature abstraction")
  </action>
  <verify>grep 'expected_string' path/to/file.ext || bash command to confirm change</verify>
  <done>
    - [ ] Observable outcome 1 (e.g., "Function X returns expected value")
    - [ ] Observable outcome 2 (e.g., "No console errors when running test Y")
  </done>
  <rollback>git checkout -- path/to/file.ext</rollback>
</task>

<task type="auto" id="1.2" depends_on="1.1">
  <name>Second task in this phase</name>
  <files>
    path/to/file3.ext
  </files>
  <context>
    Why: REQ-02 — Rationale
    Pattern: path/to/pattern.ts:60 — What pattern to follow
  </context>
  <action>
    1. Specific instruction
    **Avoid:** Pitfall to avoid
  </action>
  <verify>Read or grep command</verify>
  <done>
    - [ ] Outcome
  </done>
  <rollback>git checkout -- path/to/file3.ext</rollback>
</task>

</tasks>

<verification>
- [ ] `grep 'string' path/to/file.ext` — confirms expected text exists
- [ ] `npm test -- --testPathPattern=pattern` — all tests pass
- [ ] `npm run build` — compiles without errors
</verification>

<success_criteria>
The phase is complete when: [Prose description of the complete, working state. What does "done" look like end-to-end? How would a user know this phase worked?]
</success_criteria>

<output>
Create `.claude/plans/{slug}/phases/0N-phase-name/SUMMARY.md` after completion, documenting task results and any deviations from the plan.
</output>
