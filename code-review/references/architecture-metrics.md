# Architecture, Readability, Cohesion, Coupling & Connascence

Review lens for the **Clean Code** axis. Treat every finding as a **judgement call**: a documented repo standard always overrides this baseline. Check callers and surrounding context before flagging anything.

## 0. Measure first (graphify-native)

Never estimate coupling, cycles, or fan-in by eye. Pick one path:

**With graphify** (`command -v graphify` succeeds), use graphify as the only source of structural facts:

1. `python3 <skill-dir>/scripts/arch_metrics.py --base <fixed-point> --repo <repo> --refresh`
   - `--refresh` runs `graphify update <repo>` first: a local AST rebuild with no LLM and no API key. It writes `graphify-out/`. Leave the flag off if the graph is current, or if the user doesn't want the artifact written.
   - Exit `4` = no graphify or no graph → use the *Without graphify* path. Exit `3` = no changed file is in the graph.
2. Drill into each signal with graphify's own queries instead of grepping:
   - `graphify affected "<symbol>"`: blast radius (Shotgun Surgery, CoA/CoV spread)
   - `graphify callers <NAME>` / `graphify callees <NAME>`: Feature Envy, Middle Man, Message Chains
   - `graphify importers <FILE>`: who depends on a changed module
   - `graphify outline <FILE>`: symbols in a file (Divergent Change, god files)
   - `graphify path "A" "B"`: why two modules are coupled
   - `graphify tests <NAME>`: tests that cover a changed symbol
3. Cite the script's numbers or the query output verbatim. The script's signals are *candidates*: confirm or dismiss each one against the code.

**Without graphify**: don't run a script and don't hand-roll a parser. Review manually against sections 1–4: read the diff plus the direct importers and callers (`git grep`). Label every structural claim *estimated (no graphify)*, and never present a number you didn't measure.

What the script measures: Ca/Ce/instability, external deps, cross-directory edges, graphify cycles, callable clusters per file, god-node hubs, and CoM literal candidates. Always judged by the agent: CoP, CoA, CoE, CoTi, CoV, CoI, and function length/nesting/complexity.

## 1. Cohesion (prefer high)

Ask: do the elements in this unit change together for one reason?
- **Good**: functional or informational/sequential cohesion.
- **Flag**: coincidental or logical cohesion (unrelated helpers, mode flags), temporal or procedural cohesion (giant `init`/`handler` mixing parsing, rules, I/O, and formatting), or one module serving unrelated actors. Script hint: `cohesion/clusters`.
- → Split along domain responsibility.

## 2. Coupling (prefer low)

Ask: how much must a caller know about the internals?
- **Good**: data coupling, narrow contracts or DTOs.
- **Flag**: control flags, oversized parameter objects (stamp coupling), shared mutable globals, reaching into private fields or schema, cycles, and layer violations. Script hints: `coupling/cycle`, `fan-out`, `cross-module`, `hub`. Low I with high Ca means a stable core, so changes there ripple widely.
- → Narrow the interface, invert dependencies behind small abstractions, pass explicit data.

## 3. Connascence (weaker and closer is better)

Evaluate **Strength × Locality × Degree**. Strong connascence inside one function is fine; flag it when it **crosses files or modules**.
- Static, weakest to strongest: Name → Type → **Meaning** (magic values; script `connascence/CoM`) → **Position** (long positional parameter lists, tuple order) → **Algorithm** (duplicated encode/hash/validation/formula; check spread with `graphify affected`).
- Dynamic: **Execution order** (hidden call sequences) → **Timing** (races, sleeps) → **Value** (fields that must stay in sync) → **Identity** (shared instances).
- → Refactor toward weaker forms: constants or enums (CoM→CoN), named options (CoP→CoN), one shared function (CoA), builders or state types (CoE).

## 4. Readability & flow

Intent-revealing names; guard clauses over deep nesting; right-sized abstractions (no god-functions, no hollow wrappers); no hidden side effects. These are agent-judged: give the line and the reason.
