# Threat-Model Triage & Prioritization

Use this guide during **Security** review to focus effort on real risk and avoid false-positive noise.

## 1. Prioritize Review Areas

Review changed code in this order:

1. **Untrusted input → insufficient validation** (HTTP/gRPC handlers, CLI args/stdin, file uploads/configs, env vars, DB/queue reads, IPC).
2. **Privileged actions** (shell/command execution, file I/O, network calls, DB mutations, permission grants).
3. **Trust boundary crossings** (frontend → backend, service → DB, user → admin) missing auth or ownership checks.
4. **Sensitive data paths** (secrets, tokens, credentials, PII — source, storage, transmission, logging).

## 2. Check Reachability & Context Before Reporting

For each candidate security finding, verify:

- Is the flagged code reachable from an **untrusted entry point**?
- Does the component's **authentication / authorization / trust boundary** already mitigate it?
- Is the issue actually **exploitable** in the repo's deployment context (public internet vs internal service vs local CLI)?

## 3. Finding Dispositions

Classify every security finding explicitly:

| Disposition | When to use |
| --- | --- |
| **True Positive** | Real, exploitable vulnerability given entry points, trust boundaries, and deployment context. |
| **False Positive** | Not exploitable because of existing auth, trust boundaries, sanitization upstream, or intended behavior. Omit or note briefly why dismissed. |
| **Needs Manual Review** | Insufficient context in the diff/repo to decide; flag what needs human verification. |

Include a one-line rationale for each disposition and prioritize **High** → **Medium** → **Low** severity inside the Security section only (never rerank across axes).
