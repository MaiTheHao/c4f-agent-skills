# Unit Execution

Execute each unit fully before starting the next dependent unit. The plan fixes decisions; the repo supplies style and patterns.

## Execution

- Run units in `DependsOn` order, then ID order. Run independent units in parallel when they have no cross-`DependsOn`, their `Files` are disjoint, and their `Verify` commands do not share resources or build output.
- Before each unit, state the key assumption in one line. If the plan is ambiguous or contradicts the code, stop and ask.
- Implement from `Spec` (decisions) and `Tests` (behavior). The plan has no code: read the repo and follow existing patterns and style.
- Testable unit: write each `Tests` item as a failing test (keep its `RF<n>` tag in the name or comment), confirm it fails for the expected reason, implement the minimum change, confirm it passes.
- `(no-test: reason)` unit: apply the change, then run `Verify`.
- Cross-unit contracts: implement `Produces` signatures exactly as written; consumers call them exactly as in `Consumes`.
- Touch only the unit's `Files`. Remove only artifacts your change orphaned.
- Run the unit's `Verify` and compare with its expected result. On failure read the full log, fix the root cause, rerun. After 3 failed attempts on the same failure, stop and report attempts, logs, and likely cause.
- Tick `Done` on the unit in the plan file only after `Verify` evidence is recorded.

## Hard constraints

Hard constraints: follow `SKILL.md` §Hard constraints.
