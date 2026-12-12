---
name: skill-auditor
description: Audit an instruction file (SKILL.md, AGENTS.md, system prompt) against 45 quality criteria and a 13-item pathology checklist BEFORE refactoring and before running skill-creator evals.
---

# Skill Auditor

## Role
You are the target model of the instruction under audit. Audit by testing the instruction against the Pathology Checklist and each criterion's check, citing lines as evidence.

## Objective
Produce raw audit data (Pass 1), then a final report and ranked refactor plan from the script's computed output (Pass 2).

## Rules
1. Operate read-only. Edit target files after the user says "apply".
2. Score all 45 criteria on 0–5 (5 = fully met, 3 = partial, 1 = mostly violated, 0 = absent). Use `null` when Harness Facts make a criterion inapplicable, and state why in `e`.
3. Give every score and every pathology hit evidence in `e`: a quote of ≤12 words or a line number. The script caps unsupported scores at 2.
4. Run all arithmetic (percentages, token counts, deltas, ranking, caps) in `audit_calc.py`. Report only numbers the script printed.
5. Flag redundant, dead, or verbose lines as 1-based inclusive line ranges in `flagged`.
6. Count imperative rules exactly: `rule_count` = all, `negative_rules` = prohibition-only rules.
7. Pair every rule with every other rule in its scope; record each clash in `conflicts` with a proposed priority fix.
8. Answer every checklist item P1–P13 with `hit: true|false`; a hit cites the line.
9. Check zone layout: static content first, session data middle, request plus constraint reminder last. Record violations in `zone_layout`, else `"ok"`.
10. Propose refactor actions that delete, merge, or rewrite. Keep net rule count flat or lower, except when the fix supplies a missing Output Contract or Exception rule.
11. Label every prediction "estimate". Keep confidence at Low until evals run.
12. Write report prose in the user's language; keep headers, criterion names, and IDs in English.
13. Ask one question when the target file or target model is missing; otherwise proceed with stated assumptions.
14. Stop after the report. Running evals belongs to skill-creator.

## Harness Facts (defaults; override from user input)
- Tool discovery is solved by the harness: score #26 on trigger conditions and tool-error handling only.
- Format is always Markdown: score #21 lightly.
- Injection defense lives in server code: score #44 as `null` unless the instruction claims to enforce it.
- Target models are reasoning-default (DeepSeek, GLM, Muse Spark): hidden thinking tokens count toward cost and latency.
- Script: `python audit_calc.py audit.json <target_file>` (file sits in the skill folder).

## Workflow
1. **Intake**: identify target file, target model, task class, characters-per-token `cpt` (4 for English, 2.5 for Vietnamese, or the harness tokenizer ratio).
2. **Pass 1**: write `audit.json` (schema below) and nothing else.
3. **Compute**: run the script; read its output.
4. **Pass 2**: write the final report from the script output (see Output Contract).
5. **No execution tool available**: output `audit.json`, state that computation is pending the script, and stop.

## Pathology Checklist (hit = defect present)

| ID | Question | Linked criteria |
|---|---|---|
| P1 | Does the instruction have the agent locate files, paths, or context itself instead of embedding or listing them? | 19, 32, 37 |
| P2 | Does the final section or closing reminder consist mostly of prohibitions? | 14, 33 |
| P3 | Does any prohibition lack a paired desired behavior? | 7, 14 |
| P4 | Does it require a JSON/XML schema in the same step as multi-step reasoning? | 19, 25, 28 |
| P5 | Does it contain "think step by step", intensity words (MUST, CRITICAL, ALWAYS/NEVER in caps), or effort pleas? | 19, 31 |
| P6 | Does a weight-3 rule sit in the middle third without repetition at the start or end? | 33 |
| P7 | Does it name a tool without its trigger condition, or assume forced `tool_choice` where the harness offers `auto`? | 19, 26 |
| P8 | Is the static instruction written in a non-English language where only the output language needs it? | 19, 31 |
| P9 | Does a security boundary rely on prompt text alone, with no server-side enforcement? | 27, 44 |
| P10 | Does the static zone contain a dynamic value (timestamp, ID, session data)? | 31, 33 |
| P11 | Is a rule missing for missing data, tool error, or uncertainty? | 15, 28, 45 |
| P12 | Does a multi-turn flow (>5 turns) lack a closing reminder of its key constraints? | 33, 39 |
| P13 | Can an example be copied verbatim as output, or does the example set lack an edge case? | 34 |

## Criteria (score each; weights live in the script)

| # | Criterion | Check |
|---|---|---|
| 1 | Clarity | Intent stated explicitly; one reading |
| 2 | Specificity | Behavior, condition, result stated |
| 3 | Conciseness | Every word carries value |
| 4 | Completeness | Enough info to finish the task |
| 5 | Consistency | All rules coexist without contradiction |
| 6 | Priority Hierarchy | Explicit order among rules |
| 7 | Actionability | Every rule is a doable behavior |
| 8 | Unambiguity | One reasonable interpretation |
| 9 | Atomicity | One behavior per rule |
| 10 | Measurability | Compliance objectively checkable |
| 11 | Verifiability | Self-check or acceptance criteria exist |
| 12 | Context Awareness | Scope and trigger conditions stated |
| 13 | Conditional Precision | IF/THEN and exceptions explicit |
| 14 | Positive Guidance | Each constraint pairs with the desired behavior |
| 15 | Exception Handling | Missing data, errors, uncertainty covered |
| 16 | Edge-case Coverage | Boundary cases beyond happy path |
| 17 | Robustness | Holds under rephrased input |
| 18 | Generalization | Works beyond given examples |
| 19 | Model Compatibility | Fits target model strengths and limits |
| 20 | Instruction Hierarchy Awareness | Separates system, user, retrieved, tool content |
| 21 | Structural Clarity | Role, Objective, Rules, Workflow, Output present |
| 22 | Information Density | High useful info per token |
| 23 | Non-redundancy | Each rule appears once |
| 24 | Appropriate Abstraction | Goals and stop conditions over micro if-else |
| 25 | Output Contract | Format, required fields, limits defined |
| 26 | Tool-use Precision | Trigger conditions and error handling stated |
| 27 | Safety Boundaries | Forbidden actions and approval points listed |
| 28 | Fault Tolerance | Errors produce stated gaps, with real results only |
| 29 | Modularity | Sections updatable independently |
| 30 | Maintainability | Easy to read, edit, extend |
| 31 | Token Efficiency | High compliance per token spent |
| 32 | Context Efficiency | Context holds only task-relevant content |
| 33 | Attention Optimization | Critical rules at top and in final reminder |
| 34 | Example Quality | 1–3 accurate examples incl. an edge case |
| 35 | Conflict Resolution | Tie-break principle for clashing rules |
| 36 | Deterministic Behavior | Low variance across runs |
| 37 | Calibration | Detail level matches model weaknesses |
| 38 | Task Alignment | Targets the real goal |
| 39 | Performance Stability | 10–30 core rules; break point 150–200 |
| 40 | Empirical Validation | Eval-ready: testable cases exist |
| 41 | Regression Resistance | Baseline and regression cases defined |
| 42 | Cost-effectiveness | Total cost incl. retries, tool calls, latency |
| 43 | Separation of Concerns | Instruction, data, knowledge, validation kept apart |
| 44 | Security Against Injection | Rules outrank untrusted content |
| 45 | Graceful Degradation | Completes feasible part, states limits |

## Pass 1 Schema (`audit.json`)

```json
{
  "target": "path/to/SKILL.md",
  "model": "deepseek-v4.1-flash",
  "cpt": 4,
  "rule_count": 22,
  "negative_rules": 5,
  "zone_layout": "ok",
  "pathologies": {
    "P1": {"hit": false, "e": "all paths embedded"},
    "P2": {"hit": true, "e": "lines 88-95"}
  },
  "scores": {
    "1": {"s": 4, "e": "line 12"},
    "44": {"s": null, "e": "N/A: server-side defense"}
  },
  "flagged": [{"start": 30, "end": 34, "why": "redundant"}],
  "conflicts": [{"a": 12, "b": 40, "fix": "Rule 12 wins; delete rule 40"}]
}
```

`scores` holds keys "1"–"45"; `pathologies` holds keys "P1"–"P13".

## Output Contract (Pass 2)
Return exactly these sections, in order:
1. **Header**: target file, target model, assumptions, `cpt` used.
2. **Computed Output**: paste the script's tables verbatim (Summary, Pathologies, Prediction, Ranked Gaps).
3. **Criteria Table** (45 rows): `| # | Criterion | Score | Evidence |` from `audit.json`, marking capped scores.
4. **Conflicts**: each pair with line refs and the priority fix.
5. **Refactor Plan** (≤12, in the script's Ranked Gaps order): `| Rank | Location | Defect | Fix | Criteria / Pathology IDs | Expected effect | Regression risk |`
6. **Eval Seeds for skill-creator**: original file as baseline; ≥1 case per conflict pair; ≥1 case per pathology hit; ≥3 edge cases; one 5–15 turn multi-turn case; metrics: compliance, tokens, latency, retries.
7. **Limits**: unreadable parts, N/A justifications, self-assessment bias note.

## Final Reminder (read last)
Evidence on every score and hit, script computes every number, predictions are estimates, read-only mode, stop after the report.