# Third-Party Notices

This file documents all third-party content bundled in, derived from, or
inspired by open-source projects. orc's own code is MIT-licensed (see LICENSE).

---

## 1. Bundled Content

These ship inside the zip archives distributed with the install skill.
Redistribution carries a legal obligation to provide attribution.

### CC-BY-SA-4.0 — Trail of Bits

Source: <https://github.com/trailofbits/skills>

In `skills/install/templates/deps/arch-deps.zip`:
- `cargo-fuzz`
- `property-based-testing`
- `zeroize-audit`

In `skills/install/templates/deps/audit-deps.zip`:
- `entry-point-analyzer`
- `audit-prep-assistant`
- `audit-context-building`
- `token-integration-analyzer`
- `guidelines-advisor`

```
Creative Commons Attribution-ShareAlike 4.0 International

Copyright (c) Trail of Bits, Inc.

You are free to:

  Share — copy and redistribute the material in any medium or format for
  any purpose, even commercially.

  Adapt — remix, transform, and build upon the material for any purpose,
  even commercially.

Under the following terms:

  Attribution — You must give appropriate credit, provide a link to the
  license, and indicate if changes were made. You may do so in any
  reasonable manner, but not in any way that suggests the licensor
  endorses you or your use.

  ShareAlike — If you remix, transform, or build upon the material, you
  must distribute your contributions under the same license as the
  original.

  No additional restrictions — You may not apply legal terms or
  technological measures that legally restrict others from doing
  anything the license permits.

Full text: https://creativecommons.org/licenses/by-sa/4.0/legalcode
```

### MIT — leonardomso

Source: <https://github.com/leonardomso/rust-skills>

In `skills/install/templates/deps/arch-deps.zip`:
- `rust-skills` (179 rules)

### MIT — nanlong

Source: <https://github.com/nanlong/rust-architect>

In `skills/install/templates/deps/arch-deps.zip`:
- `rust-architect`

### MIT — Auditmos

Source: <https://github.com/auditmos/skills>

In `skills/install/templates/deps/audit-deps.zip`:
- `audit-auction`
- `audit-clm`
- `audit-lending`
- `audit-liquidation`
- `audit-liquidation-calculation`
- `audit-liquidation-dos`
- `audit-math-precision`
- `audit-oracle`
- `audit-reentrancy`
- `audit-signature`
- `audit-slippage`
- `audit-staking`
- `audit-state-validation`
- `audit-unfair-liquidation`

### MIT — Pashov

Source: <https://github.com/pashov/skills>

In `skills/install/templates/deps/audit-deps.zip`:
- `pashov-solidity-auditor`

```
MIT License

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

The MIT license above applies to all components listed under the MIT sections
(leonardomso/rust-skills, nanlong/rust-architect, auditmos/skills, pashov/skills).

---

## 2. Derived Work

These files adapt code or content from other projects.
Original licenses apply to the derived portions.

### MIT — wshobson

Source: <https://github.com/wshobson/agents>

- `skills/prototype/SKILL.md` — adapted from full-stack-feature
- `agents/deployment-engineer.md`
- `agents/performance-engineer.md`

### MIT — Supabase Community

Source: <https://github.com/supabase-community/supabase-agent-skills>

- `.claude/skills/beta/ecc-postgres-patterns/SKILL.md`

### ykdojo

Source: <https://github.com/ykdojo/claude-code-tips>

- `skills/half-clone/scripts/half-clone-conversation.sh` — adapted from scripts/

### Anthropic

Source: <https://github.com/anthropics/claude-plugins-official>

- pr-review-toolkit agents: code-reviewer, silent-failure-hunter, comment-analyzer,
  type-design-analyzer, pr-test-analyzer, code-simplifier

---

## 3. Inspiration

No code was copied from these projects. Credit is given for ideas and patterns
that influenced orc's design.

| Project | URL | What we learned |
|---------|-----|-----------------|
| BMAD Method | <https://github.com/bmad-code-org/BMAD-METHOD> | Structured agent collaboration (Analyst, PM, Architect roles) |
| GitHub Spec Kit | <https://github.com/github/spec-kit> | Spec-driven development: Specify, Plan, Tasks |
| Geoffrey Huntley / Ralph Wiggum | <https://github.com/ghuntley/how-to-ralph-wiggum> | Iterative loop pattern (inspired /loop skill) |
| Compound Engineering | <https://github.com/EveryInc/compound-engineering-plugin> | Compound skill patterns, exhaustive multi-agent review |
| obra/superpowers | <https://github.com/obra/superpowers> | Workflow-chained skill patterns and progressive disclosure |
| GSD | <https://github.com/gsd-build/get-shit-done> | Claude Code plugin ecosystem patterns |
| Claude Code | Anthropic | Runtime, Agent Skills spec, plugin architecture |
| Charm | <https://charm.sh> | Dark theme design inspiration |
| Evil Martians | <https://evilmartians.com> | Landing page template research |
