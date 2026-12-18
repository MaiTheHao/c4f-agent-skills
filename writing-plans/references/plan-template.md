# Plan Template

Save at `local/agents/work/<work-id>/plan.md` (follow-up: `fix<N>.md`). Keep headings and field names exact. Use repo-relative paths only; never include implementation code or secrets. `AffectedFiles` and each unit's `Files` must match 1-to-1.

````markdown
# [Feature Name] Plan

Status: DRAFT

## Goal

[One sentence: the intended outcome.]

## Out of Scope

- [Non-goals, or None]

## Open Questions

- None

## Flow

<!-- Optional: omit if single-unit or trivial -->

```mermaid
graph TD
    U1[U1: Name] --> U2[U2: Name]
```
````
