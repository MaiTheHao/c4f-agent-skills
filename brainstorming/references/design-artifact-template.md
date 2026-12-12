# Design Artifact and Template

Only **Architectural** designs are saved, and only after approval. The design file is the only artifact kept; spike probes are ephemeral. Trivial, Spike, and Bounded stay in chat.

## File rules

- Design: `local/agents/work/<work-id>/designs/design.md`
- Spike scratch: `local/agents/scratch/`, not kept after the spike is reported
- Create the directory if missing. Repo-relative paths only.
- Never overwrite an existing design: if the path exists, ask: revision or replacement.
- No secrets or credentials; reference env var names only.
- Never put implementation code (function bodies, internal logic, assertions, SQL, JSON) in the design; interfaces, one-line signatures, and `Verify` commands are allowed.

## Template

Keep section names exactly.

```markdown
# [Feature Name] Design

**Approved:** YYYY-MM-DD

## Goal

[One sentence: the outcome.]

## Non-goals / Constraints

- [Non-goals and constraints]

## Success Criteria

- SC1: [verifiable criterion]

## Assumptions

- [user | assumed | verified: path:line] [assumption]

## Baseline

- `command` -> [result before any change, including known failures]

## Design

[Components + interfaces (exact names and signatures), data model / main flow, failure handling / rollback.]

## Decisions

| Decision | Chosen | Rejected | Why |
| :------- | :----- | :------- | :-- |

## Verify Plan

1. [Step] -> verify: `command` -> [expected]

## Risks

- [Risk and mitigation, rollback for irreversible steps]
```
