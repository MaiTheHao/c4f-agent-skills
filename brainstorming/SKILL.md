---
name: brainstorming
description: Use before implementing non-trivial changes to behavior, interfaces, data, or architecture—even if the user does not say "brainstorm". Classifies scope, inspects context, aligns on intent, explores real trade-offs, and gets explicit approval before coding. Skip trivial exact edits.
---

# Brainstorming

Turn a request into a **validated design before implementation**. Reply and write artifacts in the user's language; keep headings, keys, and field names in English.

## Principles

- **Think first:** state assumptions and cite `path:line` or command output for facts about the repo. Tag assumptions as `[user]`, `[assumed]`, or `[verified: path:line]`.
- **Minimal & surgical:** propose the smallest change that solves the root problem (treat a user-proposed solution as a hypothesis). Follow existing patterns; report unrelated issues instead of fixing them.
- **Verifiable:** express success criteria as concrete, checkable outcomes.

## Approval Gate

No implementation before approval. Before the gate opens, only read, search, run read-only commands, research, and diagram—no edits to implementation files, scaffolding, or dependency installs.

- **Opens** only on an unambiguous yes (e.g., "approved", "proceed"). Questions, silence, or "looks good, but..." keep it closed.
- **Trivial** exact requests authorize themselves.
- **Waivers:** if the user says "skip design", name any major risk, keep the design brief, and still ask once before editing.
- Approval covers only what was presented. Material changes (new file, interface, data shape, dependency, or dropped criterion) require re-approval.

## Paths

State the chosen path in your first line so the user can override it. Size follows **impact** (behavior, interface, data, risk), not line count. When unsure, pick the heavier path; paths only upgrade if hidden complexity appears.

| Path | When | Output | Approve |
| :--- | :--- | :--- | :--- |
| **Trivial** | No change to caller-visible behavior, interface, or data; obvious and locally checkable (incl. verified bug fixes, docs/config) | 1-line plan + 1 verify check (chat) | The exact request |
| **Spike** | Feasibility question ("can we / how would we"); result is an answer, not kept code | Question + throwaway probe plan (chat) | The probe |
| **Bounded** | Scoped change to an existing flow; no new shared interface or data shape | Short design (chat only) | The design |
| **Architectural** | New module/service, shared interface change, schema/migration, auth/security, concurrency, or cross-cutting concern | Full design; saved after approval | The design |

If the request spans independent subsystems, split it and handle one at a time.

## Workflow

1. **Classify** into a path above.
2. **Inspect** relevant code, patterns, contracts, tests, and config before asking anything. For Bounded/Architectural, run the relevant existing checks and record **Baseline**. For bugs, reproduce and confirm the root cause first—do not design a fix for an unverified cause.
3. **Align** with a brief summary of `Goal / Non-goals / Constraints / Success criteria / Assumptions`. Ask only when the answer changes the design and the repo cannot answer it—one focused question at a time, with your recommendation. Assume and tag non-critical gaps.
4. **Design** one clear recommendation. Compare 2–3 alternatives only when materially different options exist; explain key risks, failure modes, and rollback for irreversible changes.
   - **Bounded:** Approach (≤3 bullets), Files, Verify (`command -> expected`).
   - **Architectural:** Components, exact cross-unit interfaces/signatures, data model/main flow, failure handling/rollback, key decisions, Verify plan.
5. **Check & Approve:** resolve contradictions and TBDs, confirm every success criterion maps to a `command -> expected` check, then ask: *"Approve this design, or what should change?"*

## After Approval

- **Spike:** run the probe in `local/agents/scratch/` (or `/tmp`), report findings, and delete the probe.
- **Bounded:** implement test-first within the listed files, run the verify checks, and report evidence.
- **Architectural:** choose a kebab-case `work-id` (no date), save `local/agents/work/<work-id>/design.md` using `references/design-template.md` (ask before overwriting an existing file), reply with the path, and hand off to `writing-plans`. Never jump straight from design approval to implementation.

If implementation reveals a material new constraint or contradiction, stop, explain it, propose the update, and re-approve before continuing.
