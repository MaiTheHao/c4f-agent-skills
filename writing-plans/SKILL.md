---
name: writing-plans
description: Use when turning an approved design, spec, or agreed requirement into an executable implementation plan before coding—including when the user asks to plan or break down tasks. Produces a concise, decision-only, verifiable plan with no implementation code.
---

# Writing Plans

A plan locks down what cannot be guessed from the repo: files, cross-unit contracts, business rules, and the checks that prove each unit. It is not the code. Reply and write the plan in the user's language; keep headings, keys, and field names in English.

## Rules

Priority: **No code / no secrets > Verifiability > Scope discipline > Flow.**

- **Never edit implementation files** while planning.
- **Decisions only, no code.** Put names, business values, and public behavior in `Spec`—never _how_.
  - Allowed: repo-relative paths, symbol names (`Class.method`), one-line signatures in `Produces`/`Consumes`, plain-language `Spec` & `Tests`, shell commands in `Verify`/`Baseline`, Mermaid diagrams.
  - Forbidden: code blocks (except Mermaid and commands), function bodies, pseudocode, assertions, SQL/JSON/config snippets, line ranges, copied code.
- **Carry the design as-is.** Do not silently re-decide an approved design; carry over its `Decisions`, `Assumptions`, `Baseline`, and `Non-goals`. If required inputs are missing or contradict each other, stop and ask. If starting from a raw requirement, derive `Goal`, `Out of Scope`, `Assumptions`, and `Baseline` first.
- **Real entities only.** Every path and symbol written in the plan must come from the repo/context already inspected—never guess or invent names.
- **Minimal & surgical.** Use the fewest units and files that satisfy the goal. Note unrelated issues in `Risks`, never as units.
- **No placeholders, no secrets.** No `TODO`, `TBD`, "handle edge cases", or "add validation later". Reference env var names only.

## Output Contract (Units & Verification)

- **Unit boundary:** the smallest piece with its own test cycle that can be rejected independently. Fold setup/config/docs into the unit that needs them.
- **Disjoint files:** every file in `AffectedFiles` belongs to exactly one unit and matches that unit's `Files` 1-to-1.
- **Dependencies:** `DependsOn` is `none` or acyclic unit IDs, only for real ordering. Never split purely for parallelism.
- **Contracts:** declare each cross-unit signature once in the producer's `Produces` (`none | Type Class.method(ParamType p)`); consumers copy it verbatim into `Consumes`.
- **Spec:** short decision bullets per unit (e.g., _`OrderForm` saves only when status is `Draft`; otherwise show a read-only warning_).
- **Tests:** 1 line each (`testName`: input -> expected). Tag edge cases from `Review Focus` with `(RF<n>)`. For non-behavioral changes (docs, config, rename), write `(no-test: reason)`.
- **Verify:** non-interactive, deterministic `command -> expected` (exit code or matched output). Unit `Verify` is targeted; full regression from `Baseline` belongs in `Acceptance`. Note rollback in `Risks` for irreversible or data-touching steps.

## Workflow

1. **Take approved inputs** from `design.md` (reuse its `work-id`) or the agreed requirement. Stop and ask if required inputs are missing or contradictory.
2. **Draft plan** at `local/agents/work/<work-id>/plan.md` (or `fix<N>.md` for a follow-up fix plan, listing only changed files) using `references/plan-template.md`, with `Status: DRAFT`.
3. **Approve:** report the plan path, unit list, `Acceptance` mapping, and any `Open Questions` (must be `None` before approval).
4. **Handoff:** on an explicit yes from the user, flip `Status: DRAFT` to `Status: APPROVED` and hand off to `executing-plans`.
