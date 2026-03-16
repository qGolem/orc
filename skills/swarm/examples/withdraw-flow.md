# Example: `/orc-swarm build phase 4 of user-vaults`

This is a real team plan produced by the skill for implementing the withdraw flow (phase 4) of a React/Vite dApp. It demonstrates all required sections, proper agent selection, absolute paths in prompts, mirror patterns, and fail branches.

---

# Team Plan: Build Phase 4 — Withdraw Flow

## Context

The user-vaults app (`frontend/apps/user-vaults/`) has phases 1-3 complete (scaffold, wallet + reads, deposit flow). Phase 4 adds the **withdraw flow**: redeem hooks, WithdrawForm with maxLoss slider, and VaultCard wiring. All new code mirrors existing deposit patterns.

Scope: 3 new files, 2 modified files. No routing or App.tsx changes.

## Team Structure

**Team name**: `user-vaults-p4`

| Role | Agent Type | Model | Purpose |
|------|-----------|-------|---------|
| Lead (me) | — | — | Create tasks, assign work, coordinate, fix loop |
| `builder` | `orc-executor` | opus | Implements tasks sequentially with per-task commits |
| `verifier` | `orc-impl-verifier` | opus | Phase gate: tsc, build, code review against must_haves + phase spec |
| `ui-tester` | `frontend-verifier` | opus | Browser testing with Agent Browser, UI cleanup, visual polish |

4 agents total (all opus). `orc-executor` implements task-by-task with commits. `orc-impl-verifier` verifies via 3-level artifact checks, code quality review, and validation against the phase spec. `frontend-verifier` does headed browser testing after verification passes, catches visual bugs, and fixes UI issues.

## Task Breakdown

### Task 1 — Add redeem ABI entries + redeem hooks

**Creates**: `src/hooks/useRedeemPreview.ts`, `src/hooks/useRedeemFlow.ts`
**Modifies**: `src/abis/tokenizedStrategy.ts`

ABI additions (append before closing `] as const`):
- `previewRedeem(uint256 shares) → uint256` (view)
- `maxRedeem(address owner) → uint256` (view)
- `redeem(uint256 shares, address receiver, address owner, uint256 maxLoss) → uint256` (nonpayable)

`useRedeemPreview` — mirror `useDepositPreview`:
- Props: `vaultAddress, decimals, shares: bigint` (no `assetAddress` — redeem doesn't need it)
- Inline `useDebounce` (copy from deposit preview, no shared util exists)
- `useReadContracts` batch: `previewRedeem(debouncedShares)` + `maxRedeem(userAddress)` (2 reads, not 4)
- `enabled: !!address && debouncedShares > 0n`
- Returns `{ previewAssets, maxRedeemShares, canRedeem, isLoading }`
- `canRedeem = previewAssets > 0n && shares <= maxRedeemShares`

`useRedeemFlow` — mirror `useDepositFlow`:
- Simpler state machine: `idle | redeeming | waitingReceipt | success | error` (no approve step)
- Single `useWriteContract()` + single `useWaitForTransactionReceipt()`
- `execute(shares, maxLossBps)` calls 4-arg `redeem(shares, address, address, maxLossBps)`
- Error code 4001 → reset to idle (user rejection)
- Parse revert "TooMuchLoss" → human-readable message
- `queryClient.invalidateQueries()` on success
- Returns `{ error, execute, reset, state, stepLabel }`

### Task 2 — Add WithdrawForm + wire into VaultCard

**Creates**: `src/components/organisms/WithdrawForm.tsx`
**Modifies**: `src/components/organisms/VaultCard.tsx`

`WithdrawForm` — mirror `DepositForm`:
- Props: `{ vaultAddress, assetSymbol, decimals, shareBalance: bigint, onClose }`
- Shares input + Max button (max = `shareBalance`, formatted via `formatUnits`)
- maxLoss slider: `<input type="range" min={0} max={10000} step={1} />`, default `100` (1%)
- Label: "Max loss tolerance: {sliderValue/100}%"
- `BigInt(sliderValue)` passed to `execute(shares, maxLossBps)`
- Preview: "Estimated assets: ~{formatted} {assetSymbol}" (when `previewAssets > 0n`)
- Button states: "Withdraw" | "Withdrawing..." | "Withdrawn!"
- Success/error rendering matches DepositForm pattern
- Cancel button: `reset()` + `onClose()`

`VaultCard` changes:
- Add `showWithdraw` state (`useState(false)`)
- Withdraw button: visible when `isConnected && (balance?.shares ?? 0n) > 0n && !isShutdown`
- Toggle closes deposit form when opening withdraw (and vice versa)
- Render `WithdrawForm` below deposit form slot, passing `shareBalance={balance?.shares ?? 0n}`

### Task 3 — Verify phase 4 (orc-impl-verifier)

**Runs**: `tsc --noEmit`, `yarn build:user-vaults`, code review against spec
**Checks**:
- All 3 new files exist with correct exports
- 4-arg `redeem(shares, receiver, owner, maxLoss)` — never 3-arg
- maxLoss slider default is `100` bps
- No `as any`, `@ts-ignore`, `Number()` on bigint amounts
- `useRedeemPreview` uses `useReadContracts` (not separate `useReadContract` calls)
- `WithdrawForm` uses `formatUnits`/`parseUnits` from viem
- VaultCard toggles are mutually exclusive (opening withdraw closes deposit)
- Build produces `dist/index.html`

### Task 4 — Browser UAT + UI polish (frontend-verifier)

**Runs**: dev server + Agent Browser headed walkthrough
**Checks**:
- Vault card grid renders (4 cards visible)
- Deposit button present on each card, expands DepositForm on click
- Withdraw button visible on cards (when applicable)
- Click Withdraw → WithdrawForm expands with: shares input, Max button, maxLoss slider (default ~1%), estimated assets preview, Withdraw button
- Opening Withdraw closes Deposit (and vice versa)
- Cancel/close buttons work on both forms
- No console errors
- Layout responsive at narrower viewports
- Button disabled/enabled states correct

**Fixes**: Any visual/layout issues found — CSS/Tailwind adjustments, spacing, alignment, responsive breakpoints. Commits fixes directly.

## Workflow

```
1. Create team `user-vaults-p4` + 4 tasks (2 impl + 1 verify + 1 UAT)
2. Spawn `builder` (orc-executor) and `verifier` (orc-impl-verifier) as persistent teammates
3. Assign task 1 → builder
4. builder completes task 1, commits → lead assigns task 2
5. builder completes task 2, commits → lead assigns verify task → verifier
6. verifier runs 3-level checks (artifact existence, code quality, must_haves + spec)
   - FAIL → lead sends findings to builder for fix, re-verify
   - PASS → continue to step 7
7. Spawn `ui-tester` (frontend-verifier), assign UAT task
8. ui-tester launches dev server + Agent Browser, walks through withdraw flow
   - Catches visual bugs, layout issues, interaction problems
   - Fixes UI issues directly (CSS/Tailwind adjustments)
   - Reports findings to lead
9. Lead reviews → shutdown team
```

Notes:
- `orc-executor` expects tasks in the shared task list and commits per task
- `orc-impl-verifier` checks artifacts against must_haves from the phase spec, runs tsc + build, and reviews code quality
- `frontend-verifier` spawns late (after static verification passes) to avoid wasting cycles on broken code

## Agent Prompts

### builder prompt (sent with each task assignment)

```
You are implementing Phase 4 (withdraw flow) of the user-vaults app.

Working directory: <project-root>

READ FIRST (in order):
1. .claude/plans/user-vaults-app/phases/04-withdraw/PLAN.md
2. .claude/plans/user-vaults-app/CONTRACTS.md
3. .claude/plans/user-vaults-app/research/PITFALLS.md

MIRROR existing code — read these before writing anything:
- apps/user-vaults/src/hooks/useDepositPreview.ts → useRedeemPreview.ts
- apps/user-vaults/src/hooks/useDepositFlow.ts → useRedeemFlow.ts
- apps/user-vaults/src/components/organisms/DepositForm.tsx → WithdrawForm.tsx
- apps/user-vaults/src/components/organisms/VaultCard.tsx (modify)

HARD RULES:
- 4-arg redeem(shares, receiver, owner, maxLoss) — NEVER 3-arg
- maxLoss slider: 0-10000 bps, default 100 (1%), store as bigint
- No Number()/parseFloat() on token amounts — use viem formatUnits/parseUnits
- No `as any` or @ts-ignore
- Commit after each task with descriptive conventional commit message
- useDebounce: copy inline from useDepositPreview (no shared util exists)

{task-specific instructions}
```

### verifier prompt

```
Verify Phase 4 (withdraw flow) of the user-vaults app.

Working directory: <project-root>

RUN (in order):
1. cd frontend/apps/user-vaults && npx tsc --noEmit
   - Must produce zero type errors
2. cd <project-root> && yarn build:user-vaults
   - Must succeed with dist/index.html produced

CODE REVIEW — read and check:
- apps/user-vaults/src/abis/tokenizedStrategy.ts — has previewRedeem, maxRedeem, 4-arg redeem
- apps/user-vaults/src/hooks/useRedeemPreview.ts — useReadContracts batch, canRedeem logic, no assetAddress
- apps/user-vaults/src/hooks/useRedeemFlow.ts — single write, 4-arg redeem call, TooMuchLoss handling
- apps/user-vaults/src/components/organisms/WithdrawForm.tsx — slider 0-10000 default 100, "estimated" label, formatUnits
- apps/user-vaults/src/components/organisms/VaultCard.tsx — mutual exclusive toggle, withdraw visible when shares > 0

ALSO CHECK against must_haves from:
  .claude/plans/user-vaults-app/phases/04-withdraw/PLAN.md

FAIL conditions:
- Any type error
- Build failure
- 3-arg redeem anywhere
- `as any`, @ts-ignore, Number() on bigint
- maxLoss default != 100
- Missing mutual-exclusive form toggle

Report: PASS/FAIL per check with file:line references.
```

### ui-tester prompt (frontend-verifier — spawned after verification passes)

```
You are running a headed-browser UAT walkthrough + UI polish pass on the user-vaults app.

Working directory: <project-root>

SETUP:
1. Run `yarn dev:user-vaults` to start the dev server
2. Launch headed browser (visible to user) and navigate to the app URL

WALKTHROUGH CHECKLIST:
- Navigate to root → vault card grid renders with 4 cards
- Each vault card shows project name, logo, description, category tags
- Each vault card shows Deposit button → click → DepositForm expands
- Close deposit form → open Withdraw on same card → WithdrawForm expands with:
  - Shares input field + Max button
  - maxLoss slider (labeled, default ~1%)
  - Estimated assets preview (labeled "estimated")
  - Withdraw button
- Verify mutual exclusion: opening Withdraw closes Deposit
- Cancel buttons work, forms collapse cleanly
- No console errors visible
- Layout is responsive (try narrower viewport)
- All buttons have appropriate disabled/enabled states

UI POLISH:
- If you find visual issues (spacing, alignment, overflow, color contrast, responsive breakpoints), fix them directly with CSS/Tailwind changes
- Commit any UI fixes with descriptive messages
- Take screenshots at each major step

Report findings to the team lead.
```

## Key References

| File | Path | Role |
|------|------|------|
| Phase 4 spec | `.claude/plans/user-vaults-app/phases/04-withdraw/PLAN.md` | Authoritative spec |
| Contract ABI ref | `.claude/plans/user-vaults-app/CONTRACTS.md` | Exact ABI signatures |
| Pitfalls | `.claude/plans/user-vaults-app/research/PITFALLS.md` | Critical gotchas |
| Deposit preview (mirror) | `apps/user-vaults/src/hooks/useDepositPreview.ts` | Pattern for useRedeemPreview |
| Deposit flow (mirror) | `apps/user-vaults/src/hooks/useDepositFlow.ts` | Pattern for useRedeemFlow |
| Deposit form (mirror) | `apps/user-vaults/src/components/organisms/DepositForm.tsx` | Pattern for WithdrawForm |
| VaultCard (modify) | `apps/user-vaults/src/components/organisms/VaultCard.tsx` | Add withdraw button + form |
| Current ABI (modify) | `apps/user-vaults/src/abis/tokenizedStrategy.ts` | Append 3 entries |

## Critical Constraints

- **4-arg redeem only**: `redeem(shares, receiver, owner, maxLoss)` — 3-arg defaults `maxLoss=MAX_BPS` (accepts any loss)
- **maxLoss slider**: 0-10000 bps, default 100 (1%), `BigInt(sliderValue)` to contract
- **No float math on tokens**: viem `formatUnits`/`parseUnits` exclusively
- **useDebounce**: inline copy from deposit preview (no shared util)
- **Mutual exclusive forms**: opening withdraw closes deposit, opening deposit closes withdraw
