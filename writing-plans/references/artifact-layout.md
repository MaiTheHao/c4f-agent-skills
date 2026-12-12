# Artifact Layout

Normative. Every artifact a team agent writes goes under `local/agents/work/<work-id>/`. In a project that follows this standard there is no artifact directly in `local/agents/designs/`, `local/agents/critiques/`, `local/agents/plans/` or `local/agents/walkthroughs/`.

## Tree

```
local/agents/work/<work-id>/
├── designs/
│   ├── design.md            approved design; exists only after the gate
│   ├── rev<N>.md            revision of that design
│   ├── draft.md             disposable attack target; deleted when design.md is written
│   └── rival.md             rejected alternative kept for the record
├── critiques/
│   ├── critique.md          claim ledger: FACT | INFERENCE | ASSUMPTION
│   ├── plan-audit.md
│   └── premortem.md
├── plans/
│   ├── plan.md
│   └── fix<N>.md
└── walkthroughs/
    ├── plan/
    │   ├── _plan.md
    │   ├── U1.md
    │   └── <UNIT>.md
    └── fix<N>/
        └── <UNIT>.md
```

All four artifact kinds are folders, never loose files.

## work-id

- kebab-case, chosen when the design starts, never dated.
- One work, one id, shared by its design, critiques, plans and walkthroughs.
- Immutable once a plan exists. A re-scoped effort is a revision of the same work; a genuinely separate effort is a new id.
- No artifact may use a slug that differs from its work-id.

## Path derivation

| Artifact | Path |
| -------- | ---- |
| Design | `local/agents/work/<work-id>/designs/design.md` |
| Design revision | `local/agents/work/<work-id>/designs/rev<N>.md` |
| Claim ledger | `local/agents/work/<work-id>/critiques/critique.md` |
| Plan audit | `local/agents/work/<work-id>/critiques/plan-audit.md` |
| Premortem | `local/agents/work/<work-id>/critiques/premortem.md` |
| Plan | `local/agents/work/<work-id>/plans/plan.md` |
| Fix plan | `local/agents/work/<work-id>/plans/fix<N>.md` |
| Plan walkthrough | `local/agents/work/<work-id>/walkthroughs/<plan-stem>/_plan.md` |
| Unit evidence | `local/agents/work/<work-id>/walkthroughs/<plan-stem>/<UNIT>.md` |

`<plan-stem>` is the plan filename without `.md`: `plan`, `fix1`, `fix2`. `<UNIT>` is exactly the unit id in the plan: `U1`, `U5a`. A `.md` never appears inside a stem.

## Invariants

- No date, slug or version in an artifact filename. The folder carries the work; the filename carries only the role.
- One artifact per file. A `fix<N>` plan lists only the files that change.
- `designs/draft.md` is the only transient artifact: it is unapproved, it is never referenced after the gate, and it is deleted the moment `designs/design.md` is written.
- A follow-up plan for the same work is `fix<N>.md` with `N` increasing. Never `-v<N>`, never a new work-id.
- Superseded artifacts follow the project's own archive policy. This standard defines the active layout, not archival.
- Project-owned folders such as `bus/`, `issues/` or `retrieval/` are outside this standard.

## Enforcement

The orchestrating agent writes designs, critiques and plans. A dispatched worker writes only its own `<UNIT>.md`. Interactive execution and the EXEC lane write `_plan.md`. A path that does not match the table above is a dispatch error, not a naming preference.
