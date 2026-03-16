# ADR1.001: Skill Creation Standard

## Status
Proposed

## Context

This project is a Claude Code plugin repo (`skills/`, `agents/`, `hooks/`). We need a clear, evidence-based standard for creating new skills — covering file structure, frontmatter schema, content guidelines, and distribution patterns. The ecosystem has matured rapidly (2025-2026) with competing approaches, so grounding this in research avoids ad-hoc conventions.

## Research Findings

### Web Sources
| Source | Insight | Link |
|--------|---------|------|
| Anthropic Engineering | Agent Skills spec uses progressive disclosure — only `name`+`description` loaded at startup; full body on invocation | [anthropic.com/engineering](https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills) |
| Cursor Docs | `.mdc` files with `globs` for auto-activation by file pattern — useful for convention-type rules, not task skills | [docs.cursor.com](https://docs.cursor.com/context/rules) |
| AGENTS.md (Linux Foundation) | Plain markdown, no schema, filesystem-proximity discovery. Adopted by Codex, Gemini CLI, Jules | [agents.md](https://agents.md/) |
| The New Stack | Agent Skills adopted by Microsoft, OpenAI, Atlassian, Figma, Cursor, GitHub as an open standard | [thenewstack.io](https://thenewstack.io/agent-skills-anthropics-next-bid-to-define-ai-standards/) |

### Expert Opinions (Twitter/X)
| Expert | Position | Evidence |
|--------|----------|----------|
| @bcherny (Boris Cherny) | Creator of Claude Code. Slash commands merged into skills (CLI 2.1.0+). Setup is "surprisingly vanilla" — don't over-engineer | [x.com](https://x.com/bcherny/status/2009072293826453669) |
| @housecor (Cory House) | "Create a slash command when you want to invoke it yourself. Create a skill when you want Claude to automatically lazy load and call it." | [x.com](https://x.com/housecor/status/2007591718196261300) |
| @sethlazar (Seth Lazar) | Orchestrator tends to "helicopter" over subagents burning context. Avoid compaction in multi-agent setups | [x.com](https://x.com/sethlazar/status/2006214936603844668) |
| @Baconbrix (Evan Bacon) | Expo ships skills via `bunx add-skill` — demonstrates the plugin distribution pattern | [x.com](https://x.com/Baconbrix/status/2011862532320084329) |

### Production Examples (GitHub)
| Repository | Pattern | How They Solved It |
|------------|---------|-------------------|
| [anthropics/skills](https://github.com/anthropics/skills) | Canonical spec | `SKILL.md` + YAML frontmatter. Only `name` and `description` required. Strict validation via `quick_validate.py`. `references/` for detailed docs. < 500 lines enforced |
| [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official) | Plugin wrapper | Wraps skills in plugin namespace (`plugin:skill`). Adds `marketplace.json` registry. `skill-creator` and `plugin-dev` meta-skills for scaffolding |
| [obra/superpowers](https://github.com/obra/superpowers) | Workflow chains | Skills chained into methodology phases (brainstorm → plan → TDD → implement). Companion `.md` files as references. Less formal frontmatter |

### Official Guidance
| Source | Recommendation |
|--------|----------------|
| [Claude Code Skills Docs](https://code.claude.com/docs/en/skills) | Each skill = directory with `SKILL.md`. Frontmatter fields: `name`, `description`, `argument-hint`, `allowed-tools`, `model`, `context`, `agent`, `hooks`, `user-invocable`, `disable-model-invocation`. All optional except `description` (recommended) |
| Skills Docs | String substitutions: `$ARGUMENTS`, `$N`, `${CLAUDE_SKILL_DIR}`, `${CLAUDE_SESSION_ID}`. Dynamic context via `` !`command` `` preprocessing |
| Skills Docs | `context: fork` runs skill in isolated subagent — no conversation history access. Only for skills with explicit task instructions |
| [Skill Authoring Guide](https://github.com/anthropics/skills/blob/main/spec/skill-authoring.md) | SKILL.md < 500 lines. Files > 300 lines need TOC. Move detailed references to `references/` directory |

## Options Considered

### Option A: Strict Agent Skills Spec
**Approach:** Follow the official `anthropics/skills` spec exactly — strict frontmatter validation, kebab-case naming, `quick_validate.py` integration, `references/` for overflow content.
**Evidence for:** Open standard adopted by 6+ major vendors. Has validation tooling. Progressive disclosure proven at scale.
**Evidence against:** Restrictive — rejects any non-spec frontmatter keys (no `context`, `hooks`, `allowed-tools` which this repo already uses as Claude Code extensions).

### Option B: Claude Code Extended Spec (Recommended)
**Approach:** Use the Agent Skills base spec plus Claude Code-specific frontmatter extensions (`allowed-tools`, `model`, `context`, `agent`, `hooks`, `user-invocable`, `disable-model-invocation`, `argument-hint`). This matches what the official Claude Code docs describe and what this repo already uses.
**Evidence for:** Documented at code.claude.com. Already in use across all 20+ skills in this repo. Supports the full feature set (forked context, tool permissions, invocation control).
**Evidence against:** Not portable to non-Claude-Code agents without stripping extensions.

### Option C: Minimal Convention (AGENTS.md style)
**Approach:** Plain markdown, no frontmatter, filesystem-proximity discovery.
**Evidence for:** Maximum simplicity. Adopted by Codex, Gemini CLI.
**Evidence against:** No tool routing, no invocation control, no progressive disclosure. Insufficient for this repo's orchestration patterns.

## Decision

**Option B: Claude Code Extended Spec.** This repo is a Claude Code plugin — portability to other agents is not a goal. The extended frontmatter fields (`allowed-tools`, `context: fork`, `hooks`, `model`) are load-bearing for orchestration skills like `orc-swarm` and `orc-adr`. The official docs at code.claude.com document these extensions, making them the de facto standard for Claude Code skill authors.

## Skill Creation Checklist

1. **Create directory:** `skills/<skill-name>/SKILL.md`
2. **Frontmatter** (recommended fields):
   - `description` — what it does and when to use it (Claude uses this for auto-loading)
   - `argument-hint` — autocomplete hint (e.g., `[topic]`)
   - `allowed-tools` — tools permitted without user confirmation
   - `user-invocable: true` — appears in `/` menu
   - `model: inherit` — use caller's model (or specify `sonnet`, `opus`, `haiku`)
   - `context: inherit` or `fork` — inherit for conversational, fork for isolated tasks
3. **Content structure:**
   - Purpose/constraints block
   - Progress checklist (`<progress>` tag)
   - Step-by-step process with tool call examples
   - File ownership table
   - Completion criteria
4. **Size:** Keep SKILL.md under 500 lines. Use `references/`, `templates/`, `examples/` for overflow
5. **Naming:** kebab-case, max 64 chars, lowercase + numbers + hyphens only
6. **Testing:** Invoke with `/skill-name` and verify each step executes correctly

## Consequences

### Positive
- Consistent with all existing skills in this repo
- Full access to Claude Code's orchestration features (forked subagents, tool permissions, hooks)
- Progressive disclosure keeps context lean — description loaded at startup, full body on invocation
- Validation possible via `quick_validate.py` for base spec fields

### Negative
- Skills are not portable to non-Claude-Code agents without stripping extended frontmatter
- Description budget is limited (2% of context window / ~16K chars) — too many skills can exhaust it

### Trade-offs
- **Richness over portability** — accepted because this is a Claude Code-specific plugin repo. Cross-agent portability would require a separate abstraction layer that isn't justified by current needs.
- **Convention over validation** — extended fields aren't validated by `quick_validate.py`. Accepted because Claude Code itself validates at runtime, and the overhead of maintaining a custom validator exceeds the benefit.

## References

1. [Agent Skills Spec](https://github.com/anthropics/skills/blob/main/spec/agent-skills-spec.md) — canonical frontmatter schema
2. [Skill Authoring Guide](https://github.com/anthropics/skills/blob/main/spec/skill-authoring.md) — size limits, reference patterns
3. [Claude Code Skills Docs](https://code.claude.com/docs/en/skills) — full frontmatter reference with CC extensions
4. [Anthropic Engineering: Agent Skills](https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills) — progressive disclosure architecture
5. [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official) — plugin structure and namespacing
6. [obra/superpowers](https://github.com/obra/superpowers) — workflow-chained skill patterns
7. [Boris Cherny on skills merge](https://x.com/bcherny/status/2009072293826453669) — slash commands → skills unification
8. [Cory House on skills vs commands](https://x.com/housecor/status/2007591718196261300) — invocation mental model

---
*Generated by orc-adr on 2026-03-15*
