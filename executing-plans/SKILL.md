---
name: executing-plans
description: Use to execute, resume, or continue an implementation plan created by writing-plans (plan.md or fix<N>.md). Validates prerequisites, implements each unit test-first, verifies with real command output, and writes a walkthrough.
---

# Executing Plans

The plan is the execution contract. Reply and write the walkthrough in the user's language; keep headings and keys in English.

Only edit the plan file to tick unit checkboxes (`[ ]` → `[x]` done, `[!]` blocked) and append `## Deviations` when a blocker or deviation occurs. Everything else goes in the walkthrough.

## Constraints

Priority: **Safety & secrets > Evidence & tests > Plan rules > Workflow.**

- **Evidence:** never claim completion without real command output or observed runtime behavior.
- **Tests:** write failing tests for `Spec` behavior first (keep `RF<n>` tags). Never weaken assertions, skip tests, swallow errors, or add dummy fallbacks to force a pass.
- **Scope:** touch only the current unit's `Files` and nothing in `Out of Scope`. Stop if extra files are needed.
- **Side effects:** unless the plan or user explicitly asks, do not install dependencies, commit, push, reset, delete out-of-scope files, or run destructive commands on non-local environments.
- **Irreversible steps:** run only with a rollback in `Risks` or explicit user approval.
- **Secrets:** reference env var names only; never paste values into logs or artifacts.

## Workflow

### 1. Preflight

1. Locate `local/agents/work/<work-id>/plan.md` (or `fix<N>.md`). If multiple match, ask which one.
2. Validate contract: reject the plan back to `writing-plans` if it has placeholders (`TODO`/`TBD`), unresolved `Open Questions`, cyclic `DependsOn`, mismatched `Consumes`/`Produces`, overlapping `Files`, or mismatch between `AffectedFiles` and unit `Files`.
3. Check status: if `Status: DRAFT`, an explicit user request to execute this named plan authorizes flipping it to `Status: APPROVED` (otherwise ask first).
4. Verify prerequisites, record unrelated working-tree changes (preserve them), and run the `Baseline` command from `Assumptions & Baseline`. Pre-existing failures are recorded, not fixed.
5. **Anchor check:** confirm every `MODIFY`/`DELETE` path exists and named symbols occur. Minor line shifts are fine; missing, renamed, or semantically changed symbols mean stop.

### 2. Execute Units

- Follow `DependsOn` order, then ID order. Independent units (no `DependsOn`, disjoint `Files`, non-conflicting `Verify`/build outputs) may run in parallel.
- For each unit:
  1. Read relevant repo code to follow existing style and patterns.
  2. **Testable unit:** write each `Tests` item as a failing test, confirm it fails for the expected reason, implement the minimum change, and confirm it passes.
  3. **`(no-test: reason)` unit:** apply the change and run `Verify`.
  4. Match `Produces` and `Consumes` signatures exactly.
  5. Run the unit's `Verify` and compare with the expected output. On failure, inspect the full log, fix the root cause, and rerun.
  6. Tick `### [x] U<n>` in the plan only after `Verify` passes.

### 3. Stop & Recovery

Mark a unit `### [!] U<n>` and stop on:

- Ambiguity or conflict with the codebase.
- Material anchor drift or a needed file outside the unit's `Files`.
- An invalid or unrunnable `Verify` command (never silently substitute a weaker check).
- The same failure after **3 fix attempts**.
- Baseline failures overlapping modified files so results cannot be attributed.
- An irreversible action lacking rollback and approval.

Record the blocker, evidence, and proposed fix under `## Deviations` in the plan. Skip dependent downstream units (mark `[!]`). Finish remaining independent units if they remain safe and unaffected—or stop immediately if the blocker invalidates the overall plan/design. Return to `brainstorming` if the design itself must change.

### 4. Resume

When resuming, inspect ticked `[x]` units in the plan, rerun the last completed unit's `Verify`, and continue from the next unfinished unit.

### 5. Complete

1. Run the full regression command from `Acceptance` and compare against `Baseline`.
2. Verify every `Acceptance` item with concrete evidence and confirm every `Review Focus` test passes (if not `None`).
3. Write the walkthrough using `references/walkthrough-template.md` at `local/agents/work/<work-id>/walkthrough.md` (for `fix<N>.md`, use `fix<N>-walkthrough.md`).
4. Report in chat: units done, units blocked (with evidence), `Acceptance` results, and the walkthrough path.
