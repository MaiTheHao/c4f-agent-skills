# Walkthrough Template

Save at `local/agents/work/<work-id>/walkthrough.md` (for `fix<N>.md`, save `fix<N>-walkthrough.md`). Write as a concise technical summary for a human reader; omit `Deviations` and `Follow-up Notes` if none occurred. Use repo-relative paths only; never paste secrets.

````markdown
# [Feature Name] — Walkthrough

Plan: `local/agents/work/<work-id>/plan.md`
Status: Completed ([X/X] units verified)

## Overview

[1–2 short paragraphs: the problem solved, approach taken, and observable outcome.]

## What Changed

[Brief explanation of how the changes connect and any non-obvious behavior.]

| File | Change | Role |
| :--- | :--- | :--- |
| `path/to/file` | Created / Modified / Deleted | [What this file does] |

## Verification

[Summary of baseline comparison, unit checks, and full acceptance regression.]

```bash
# command
# short passing output
```

## Deviations

[Omit if none. What blocked the plan, what changed, and why it is safe.]

## Follow-up Notes

[Omit if none. Out-of-scope observations or discovered tech debt.]
````
