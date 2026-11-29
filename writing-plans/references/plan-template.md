# Plan Template

Keep section and field names exactly. Never put code in any field.

````markdown
# [Feature Name] Plan

**Status:** DRAFT

## Goal

[One sentence: the outcome.]

## Out of Scope

- [Non-goals from the design, or "None"]

## Open Questions

- None

## Flow

```mermaid
graph TD
    U1[U1: Name] --> U2[U2: Name]
```

## Assumptions & Baseline

- [Assumptions carried from the design]
- Baseline: `command` -> [result before any change, including known failures]

## AffectedFiles

| File           | Action                | Unit | Why                                   |
| :------------- | :-------------------- | :--- | :------------------------------------ |
| `path/to/file` | NEW / MODIFY / DELETE | U1   | [one short reason tied to Goal or AC] |

## Rules

- [Max 5 one-liners: version floors, no new deps, naming or copy rules]

## Review Focus

- RF1: [input] -> [expected] (U<n>)

## Units

### U1: [Name] - [one-line purpose]

- **Files:** `path/a`, `path/b`
- **DependsOn:** none
- **Consumes:** none
- **Produces:** none | `Type Class.method(ParamType p)`
- **Spec:** (decisions only, 2-5 bullets)
  - [Name / business value / public behavior the design fixed]
- **Tests:** (test-first, max 5)
  - `testName`: [input] -> [expected] (RF1)
- **Verify:** `command` -> [expected]
- **Verify class:** build | doc-only (`build` for any unit whose Verify command runs a build tool (mvn/gradle/npm/go build/compile); `doc-only` for units whose verify does not invoke one. Plan author assigns it per unit.)

## Acceptance

- AC1: [observable criterion] (verified by U1)
- ACn: full regression `baseline command` -> matches Baseline except intended changes (verified by U<last>)

## Risks

- [Real risk and mitigation. Unrelated issues noticed, as notes only.]
````

## Status and approval

`writing-plans` always emits `**Status:** DRAFT`. Only the orchestrator flips it to `APPROVED`, and only after the user approves the approval card at Gate 3, immediately before the first worker dispatch. A plan whose `## Open Questions` is not `None` never reaches Gate 3. A worker that reads any other `Status` value returns `NEEDS_PLAN_UPDATE`.
