---
name: executing-plans
description: Use to execute, resume, or continue a plan created with `writing-plans`. Implement each unit test-first, run its Verify command, and record a walkthrough.
---

# Executing Plans

The plan is the execution contract. The user's request to execute a named plan is the authorization. The plan file is never edited except ticking `Done` and appending `## Deviation Log`; everything else goes in the walkthrough. Reply and write the walkthrough in the user's language; keep keys in English.

## Modes

The mode is determined by the payload structure; never infer it from the conversation.

- **`dispatched`**: the payload starts with a `UNIT <id>` header and the plan says `Status: APPROVED`. You are one unit of a larger run and no user is present; the dispatch is your authorization. Load `references/walkthrough-template.md` and write the per-unit path.
- **`interactive`**: no `UNIT <id>` header in the payload.

### Dispatched deltas

- **Preflight** (`references/preflight-and-resume.md`): require `Status: APPROVED` and `## Open Questions` = `None`; skip the global `Baseline`; on an ambiguous plan name, return the error to the orchestrator instead of asking.
- **Execution** (`references/unit-execution.md`): run only the assigned `<id>`; never loop over `DependsOn`; tick `Done` on that unit in the plan file.
- **Completion** (`references/stop-recovery-and-completion.md`): run only the unit's `Verify`, never the full `Acceptance` regression (the `EXEC` lane owns it); when blocked, record the evidence and blocker in the walkthrough `<UNIT>.md` and report why you stopped instead of waiting for the user.

## Core flow (interactive; `dispatched` follows the deltas above)

1. **Preflight.** Locate the plan, validate it, verify prerequisites, record **Baseline**, run the anchor check, and create the walkthrough. Details: `references/preflight-and-resume.md`.
2. **Execute** units by default in `DependsOn` order, then ID order. Run independent units in parallel when they have no cross-`DependsOn`, their `Files` are disjoint, and their `Verify` commands do not share resources or build output. Test-first per unit, minimum change, then the unit's `Verify`. Details: `references/unit-execution.md`.
3. **Stop** on ambiguity, anchor drift, scope escape, an unrunnable check, or the same failure after 3 fix attempts. When a unit is blocked, record its partial evidence and blocker, mark dependent downstream units as `BLOCKED`, and continue executing remaining independent feasible units before reporting. Details: `references/stop-recovery-and-completion.md`.
4. **Complete.** Run the full regression from `Acceptance`, verify every Acceptance item and Review Focus test, finish the walkthrough. Details: `references/stop-recovery-and-completion.md`.

## Hard constraints

Priority: Secrets/safety > Evidence/Tests > plan Rules > core flow.

- **Evidence:** never claim completion without real command output or observed runtime behavior.
- **Tests:** write a failing test for the `Spec` behavior first and keep its `RF<n>` tag; never weaken assertions, skip tests, suppress errors, add dummy fallbacks, or edit a test to force a pass.
- **Scope:** touch only the current unit's `Files` and nothing in `Out of Scope`. Stop if more files are needed.
- **Rules:** obey the plan's `Rules` section (version floors, no new deps, naming).
- **Side effects:** unless the plan or user says so, do not install dependencies, commit, push, reset, delete out-of-scope files, or run migrations or destructive commands against non-local environments.
- **Irreversible steps:** run only with the rollback noted in `Risks` or an explicit user go-ahead.
- **Secrets:** name them only by their env-var/key name in logs and the walkthrough; never paste values.

## Resume

Read the plan's ticked `Done` units, re-run the last completed unit's `Verify`, then continue from the next unit. If the walkthrough is missing, restart at preflight.

## Walkthrough

Plan walkthrough (human readers): `local/agents/work/<work-id>/walkthroughs/<plan-stem>/_plan.md`, written by interactive mode or the EXEC lane at wave close. Unit evidence note: `local/agents/work/<work-id>/walkthroughs/<plan-stem>/<UNIT>.md`, written by a dispatched worker only. Paths follow `writing-plans/references/artifact-layout.md`. Templates: `references/walkthrough-template.md`.

## Output

Report in chat: units `Done`, units `Blocked` with evidence and the affected branch, the `Acceptance` results, and the walkthrough path.

Before you report done: Verify output recorded, completed units ticked Done, walkthrough written.
