---
name: writing-plans
description: Use when the user requests an implementation plan or needs agreed requirements/design converted into executable work units. Produce a decision-only, verifiable plan. Never code.
---

# Writing Plans

A plan fixes what cannot be guessed from the repo: files, cross-unit names, business values, and the tests that prove each unit. It is not the code. Write the plan in the user's language; keep keys and field names in English.

## Hard rules

Priority: Hard rules > template fields > Flow > size guidance. When rules clash, higher tier wins.

- **No code, decisions only.** Decisions, names, and business values go in `Spec`; cross-unit interfaces and one-line signatures go in `Produces`/`Consumes`.
- **Minimal and surgical.** Use the fewest units that each pass their own Verify; list only files the work touches. Unrelated issues go to `Risks`.
- **Verifiable.** Every Acceptance item has an observable `command -> expected` check.
- **Carry the design as-is.** Do not re-decide it. If Goal, Success Criteria, Assumptions, or Baseline is missing, or the design contradicts itself, stop and ask. If the input has only a requirement, derive `Goal / Success Criteria / Assumptions` first, then write the plan.
- **No placeholders, no secrets.** No `TODO`, `TBD`, "handle edge cases", or "add validation later"; reference env var names only.

Full rules, allowed/forbidden content, and size budgets: `references/plan-authoring-rules.md`.

## Flow

1. Start from an approved design or a requirement; derive `Goal`, Success Criteria, Assumptions, and Baseline first if missing.
2. Map files: one responsibility per file, follow existing patterns.
3. Anchor check: every `MODIFY`/`DELETE` path exists; every named symbol occurs (grep only names the plan contains). Fix mismatches before writing. If grep/read fails or an anchor cannot be reconciled, stop and report the missing paths — do not guess.
4. Fix cross-unit names, then group files into units.
5. Write each unit's `Tests` from Acceptance items and Review Focus.
6. Run the self-review checklist; fix inline.

Partitioning, `Spec`, `Tests`, and contracts: `references/partitioning-and-contracts.md`.
Verify commands, Review Focus, and self-review: `references/verification-and-review.md`.

## Location

Artifacts live in one folder per work: `local/agents/work/<work-id>/` (except project-owned folders listed in `references/artifact-layout.md`). The tree, the path-derivation table and the naming invariants are normative in `references/artifact-layout.md`; write every artifact there and nowhere else.

- Plan: `local/agents/work/<work-id>/plans/plan.md`
- Fix plan: `local/agents/work/<work-id>/plans/fix<N>.md` — same template; `AffectedFiles` lists only changed files
- Repo-relative paths only.

Template: `references/plan-template.md`. Keep section and field names exactly; never put implementation code (function bodies, internal logic, assertions, SQL, JSON) in any field; interface pseudocode, one-line signatures in `Produces`/`Consumes`, and `Verify` commands are allowed.

## Output

Report the plan path, the number of units, and each Acceptance item mapped to its check. If you had to stop, report the missing paths or anchors instead.

Final check: no implementation code, every AC has `command -> expected`, anchors confirmed.
