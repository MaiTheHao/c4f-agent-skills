# Walkthrough Templates

Create `local/agents/work/<work-id>/walkthroughs/<plan-stem>/` if it does not exist. Write the prose in the user's language; keep headings and structural keys in English.

---

## 1. Plan Walkthrough (For Human Readers)

**Path:** `local/agents/work/<work-id>/walkthroughs/<plan-stem>/_plan.md`
**Owner:** Executing agent in interactive mode. In dispatched mode the orchestrator writes it at wave close, from the unit evidence notes and the EXEC verdict—`EXEC` itself is read-only.
**Style rule:** Write as a cohesive technical narrative for a human developer. Explain what changed and how the new flow works in clear paragraphs—do not output raw checklists or fill-in-the-blank fragments. Omit Deviations and Follow-up Notes completely if nothing occurred.

````markdown
# [Feature / Task Name] — Walkthrough

> **Plan:** `local/agents/work/<work-id>/plans/<plan-stem>.md`
> **Status:** Completed ([X/X] units verified)

## Overview

[One or two short paragraphs: the problem that was solved, the approach chosen, and the end result from the user's or system's point of view.]

## What Changed & How It Works

[Narrative walkthrough grouped by component or logical flow, not a raw file dump. Explain how the pieces connect, the key implementation decisions, and any non-obvious behavior.]

| File | Change | Role |
| --- | --- | --- |
| `path/to/file` | Created / Modified / Deleted | [What this file does in the change] |

## Verification

[Explain how the work was checked: baseline comparison, unit checks, and the full acceptance regression. Then show the commands that ran.]

```bash
# command
# short passing output
```

## Deviations

[Omit this section if none. Otherwise: what blocked the original plan, what was adjusted, and why the adjustment is safe.]

## Follow-up Notes

[Omit this section if none. Otherwise: out-of-scope observations, discovered tech debt, or next steps worth watching.]
````

---

## 2. Unit Evidence Note (Dispatched Worker Only)

**Path:** `local/agents/work/<work-id>/walkthroughs/<plan-stem>/<UNIT>.md`
**Owner:** worker in dispatched mode. Keep factual and compact for EXEC consumption.

````markdown
# Unit <id> Evidence — <plan filename>

- **Summary:** [One or two sentences on what this unit implemented.]
- **Files:** [Each path, marked created or modified.]
- **Unit Verify:** [Command, exit code, and a short output snippet.]
- **Unit Acceptance:** [Criterion and the evidence that it passes or fails.]
- **Deviations / Notes:** [Only when something deviated; omit this line entirely otherwise.]
````
