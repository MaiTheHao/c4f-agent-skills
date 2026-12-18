# Design Template

Save only for **Architectural** work, and only after approval, at `local/agents/work/<work-id>/design.md`. Use repo-relative paths only. Never include secrets (reference env var names) or implementation code (interfaces, one-line signatures, and `Verify` commands are allowed).

```markdown
# [Feature Name] Design

Approved: YYYY-MM-DD

## Goal

[One sentence: the intended outcome.]

## Non-goals / Constraints

- [Item]

## Success Criteria

- SC1: [Verifiable criterion]

## Assumptions

- [user | assumed | verified: path:line] [Assumption]

## Baseline

- `command` -> [result before any change, including known failures]

## Design

[Components, exact cross-unit interfaces/signatures, data model / main flow, failure handling / rollback.]

## Decisions

| Decision | Chosen | Rejected | Why |
| :--- | :--- | :--- | :--- |

## Verify Plan

1. [Step] -> `command` -> [expected]

## Risks

- [Risk, mitigation, and rollback for irreversible steps]
```
