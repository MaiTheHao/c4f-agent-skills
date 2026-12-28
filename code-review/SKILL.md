---
name: code-review
description: "Review the changes since a fixed point (commit, branch, tag, or merge-base) as two parallel, independent passes: clean-code (architecture, readability, cohesion, coupling, connascence, repo conventions, and Fowler code smells) and secure-code (hardened web/backend/frontend security checklist and threat-model triage). Use when the user wants to review a branch, PR, work-in-progress changes, or asks to \"review since X\"."
---

Two-part parallel review of the changes since a fixed point the user supplies:

1. **Clean Code (`clean-code`)**: architecture, readability, cohesion, coupling, connascence, documented repo standards, and Fowler code smells.
2. **Secure Code (`secure-code`)**: untrusted inputs, auth, storage, headers, file handling, DB, and frontend rendering, triaged by threat-model reachability.

Both parts run as **parallel sub-agents** with fresh context windows so design critique and security triage never pollute each other's context. Do not merge or rerank findings across the two parts.

Scope note: this skill performs static code and security review; it does not replace running tests or dynamic/runtime audits.

## References

Read the reference files and paste their contents into the matching sub-agent prompt (sub-agents have no other access to them):

- **clean-code**:
  - `references/architecture-metrics.md` — cohesion, coupling, connascence, and readability guide.
  - `references/code-smells.md` — Fowler code smell baseline.
- **secure-code**:
  - `references/security-checklist.md` — self-contained security rules.
  - `references/threat-model-triage.md` — prioritization and True/False Positive triage guide.

## Process

### 1. Pin the fixed point

Whatever the user said is the fixed point (a commit SHA, branch name, tag, `main`, `HEAD~5`, etc.). If they didn't specify one, ask for it.

The change set is `git diff --merge-base <fixed-point>` plus the contents of untracked files (`git ls-files --others --exclude-standard`, which `git diff` omits). List the commits with `git log "$(git merge-base <fixed-point> HEAD)"..HEAD --oneline`.

Before going further, confirm the fixed point resolves (`git rev-parse <fixed-point>`) and that either the diff or the untracked file list is non-empty. A bad ref or empty change set should fail here, not inside parallel sub-agents.

### 2. Gather repo standards and measure (for `clean-code`)

Search the repo for documented coding/architecture standards (e.g., `CODING_STANDARDS.md`, `CONTRIBUTING.md`, architecture docs). If the user explicitly supplied a spec/issue, pass it along as optional context to avoid misreading intentional design trade-offs.

Then measure, graphify-native (details in `references/architecture-metrics.md`, section 0):

- If `graphify` is on PATH: run `python3 scripts/arch_metrics.py --base <fixed-point> --repo <repo> --refresh` (path relative to this skill's directory) and keep its markdown output.
- If graphify is missing (or the script exits 4): skip the script; the `clean-code` pass reviews manually and labels structural claims *estimated (no graphify)*.

### 3. Run `clean-code` and `secure-code` in parallel

Spawn both sub-agents in parallel with fresh context windows, wait for both to finish, and aggregate their reports. If sub-agents are unavailable in the current environment, run the two passes sequentially and keep each section strictly separate.

**`clean-code` sub-agent prompt** should include:

- The diff command, the untracked file list (instructing it to read their contents directly), and the commit list.
- Any documented standards files found in step 2 (plus optional user-supplied spec context).
- The full contents of `references/architecture-metrics.md` and `references/code-smells.md`.
- The `arch_metrics.py` output from step 2, or the note that graphify is unavailable.
- The brief: "Start from the measured signals: confirm or dismiss each against the code, drilling in with graphify queries (`affected`, `callers`, `importers`, `outline`, `path`) when available. Never invent metrics; if graphify is unavailable, label structural claims as estimated. Check surrounding context and callers before flagging issues to avoid false positives. Review per file/hunk across: (a) documented repo standard violations (cite file + rule; hard vs judgement call); (b) architecture & maintainability — **cohesion**, **coupling**, **connascence** (note strength, locality, and degree — e.g. cross-module CoM/CoP/CoA), and **readability**; (c) baseline Fowler smells. A documented repo standard overrides baseline heuristics. Skip anything automated tooling enforces. Give concrete refactor direction for each finding. Target under 500 words for small diffs; stay concise but complete for large diffs."

**`secure-code` sub-agent prompt** should include:

- The diff command, the untracked file list (instructing it to read their contents directly), and the commit list.
- The full contents of `references/security-checklist.md` and `references/threat-model-triage.md`.
- The brief: "Prioritize untrusted inputs, privileged actions, trust-boundary crossings, and sensitive data paths. Check reachability and auth context before flagging an issue. Report only **True Positive** and **Needs Manual Review** findings (briefly list dismissed false positives only if non-obvious). For each finding give: severity (High/Medium/Low), file/line, checklist section + rule, disposition + one-line rationale, and concrete fix direction. Target under 500 words for small diffs; stay concise but complete for large diffs."

### 4. Aggregate

Present the two reports side by side under `## Clean Code` and `## Secure Code` headings, verbatim or lightly cleaned. Do **not** merge or rerank findings across the two parts:

- Clean architecture with XSS, SQLi, or a hardcoded secret → **Clean Code pass, Secure Code fail.**
- Properly secured code with tangled coupling, low cohesion, or cross-module connascence → **Secure Code pass, Clean Code fail.**

End with a one-line summary: total findings per part, and the worst issue _within each part_ (if any). Never pick a single winner across parts.
