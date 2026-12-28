# Security Review Checklist

Self-contained security rules for reviewing diffs across web backends, frontends, file handling, authentication, databases, and runtime config.

Rules:
- Cite the **section + rule** and the exact file/hunk for every finding.
- Skip rules clearly irrelevant to the changed files.
- Always pair each finding with a reachability/context check (see `threat-model-triage.md`) so you distinguish real risks from theoretical noise.

---

## 1. Input Validation, SQL & Deserialization

- **Untrusted data everywhere**: Treat external requests, uploaded files, config files, and strings read back from databases as untrusted; validate against an allow-list of expected types, lengths, and formats.
- **No string-concatenated SQL**: Queries must use parameterized queries, prepared statements, or ORM bindings — never string concatenation or interpolation.
- **No insecure deserialization**: Flag unsafe deserialization formats or dynamic code loading from unverified remote origins.
- **Database least privilege**: Flag app DB configs using root/admin accounts, excessive grants (e.g., write/DROP on read-only paths), missing mTLS where applicable, or dangerous DB functions left enabled (e.g., `xp_cmdshell`).
- **No SQL error leakage**: Database error details must not be returned to clients.

## 2. Path Traversal, File System & Uploads

- **Sanitize file paths**: Never pass user input (including uploaded filenames or extracted metadata like ID3 tags) directly to `fs.readFile`, `fs.writeFile`, `path.join`, etc. Use `path.basename()` or equivalent (avoid custom `split('/')` which misses Windows `\\`).
- **Strict directory boundaries**: Resolve paths fully and verify a trailing path separator on prefix checks (e.g., `resolved.startsWith(sandboxDir + path.sep)`) so `/sandbox-malicious` cannot bypass `/sandbox`.
- **Upload allow-list & content inspection**: Enforce an allow-list of extensions **and** verify content (magic bytes/structure) server-side; enforce a strict size limit (e.g., 1–10 MB).
- **Safe upload storage & serving**: Rename uploads to random IDs (UUID/hash), store outside the web root in a non-executable directory, and serve with `Content-Disposition: attachment`, `X-Content-Type-Options: nosniff`, and accurate `Content-Type`.
- **Archive & XML hardening**: Validate zip entry paths against traversal (`../`). For XML-based formats (SVG, DOCX, XLSX, PPTX, XML), disable external entities, DTD loading/processing, XInclude, and network requests.

## 3. Command Execution & Code Loading

- **No raw input in execution sinks**: Never pass unvalidated input directly to `exec`, `spawn`, or shell wrappers. Validate binary paths and arguments against a strict hardcoded allow-list.
- **Verify working directories**: Apply strict trailing-separator prefix checks to execution directories to prevent partial-match bypasses.
- **No unverified remote code loading**: Never fetch and execute scripts/code from remote origins without integrity/origin verification.

## 4. Secrets, Cryptography & Passwords

- **No hardcoded secrets or literal fallbacks**: API keys, JWT secrets, and credentials must never appear in source code or as fallback defaults (e.g., `os.environ.get('JWT_SECRET', 'default')`). In production, fail closed if missing and use KMS/secret management (never secrets on disk).
- **Strong crypto & fail-closed**: Use established libraries, authenticated encryption, secure cryptographic hashes, and OS CSPRNG. On error or missing guard, fail closed (deny access).
- **Password hashing & policy**: Hash passwords with memory-hard algorithms (Argon2, scrypt, or bcrypt with unique per-user salts). Enforce min length (8+, 12+ recommended), high/no max, allow all characters, and don't force brittle character-class rules.
- **No credentials in URLs or logs**: Never send secrets, tokens, or passwords in URL query parameters or log them (even on failed login).

## 5. Authentication, JWT & Session Management

- **Server-side auth on all APIs**: Authenticate server-side before trusting credentials/ACLs; rate-limit APIs; use framework built-in auth where available.
- **Hardened JWT verification**: Reject `alg: "none"`, hardcode the expected algorithm (never derive from unverified token header), use CSPRNG secrets for symmetric algs, and set + validate `exp`.
- **Authorization & ownership checks**: Verify resource ownership/role permissions on every request and data access — as close to the data layer as possible.
- **Session lifecycle**: Set finite session expiration. Invalidate active sessions/tokens on logout, account deletion/deactivation, or removal from an organization. On frontend logout, clear client state and trigger a full reload/redirect.
- **Hardened cookies**: Use `HttpOnly`, `Secure`, and `SameSite=Lax` (or `Strict`). Prefer `__Host-` (or `__Secure-`) prefix with no default `Domain`.
- **No tokens in browser storage**: Never store session IDs or bearer tokens in `localStorage` or `sessionStorage`.

## 6. CSRF, HTTP Headers & CORS

- **CSRF protection**: Cookie-authenticated state-changing endpoints (`POST`, `PUT`, `PATCH`, `DELETE`, uploads, auth endpoints) must enforce CSRF tokens (Synchronizer Token or Double Submit Cookie). Never rely on `SameSite` alone.
- **Never disable built-in CSRF**: Flag annotations/flags like `@csrf_exempt` unless strictly justified.
- **HTTP security headers**: Allow-list only needed HTTP methods (disable `TRACE`, unused `PUT`/`DELETE`). Set `X-Content-Type-Options: nosniff`, anti-clickjacking (`X-Frame-Options: DENY`/`SAMEORIGIN` and CSP `frame-ancestors`), disable unused browser features (`Permissions-Policy`), and restrict CORS (avoid `*`).

## 7. Frontend XSS, DOM Manipulation & Asset Security

- **Framework-native escaping**: Rely on auto-escaping (e.g., React JSX, Angular interpolation). Always quote HTML attributes around template variables (`<div class="{{ var }}">`, not `<div class={{ var }}>`).
- **Unsafe HTML sinks**: Flag `dangerouslySetInnerHTML`, `bypassSecurityTrustHtml`, `innerHTML`, `outerHTML`, `document.write`, `insertAdjacentHTML`. Require `DOMPurify` when raw HTML is unavoidable; otherwise use `textContent`, `createElement()`, `replaceChildren()`, or `DOMParser` (even for static SVGs).
- **Strict CSP**: Avoid `'unsafe-inline'` and `'unsafe-eval'` in `Content-Security-Policy`; prefer nonces or explicit trusted origins and `object-src 'none'`.
- **Subresource Integrity (SRI)**: Non-first-party CDN assets must pin an exact patch version and include an SRI hash (prefer package manager over CDN).

## 8. Error Handling, PII, Logging & Network Exposure

- **Generic user errors**: Return generic error messages to users while logging diagnostic details safely server-side without secrets or tokens.
- **PII masking & clean console logs**: Mask PII in UI renders (e.g., `***-***-1234`). Do not log structured user objects, tokens, or raw stack traces via `console.log`/`console.warn`.
- **Transport & caching**: Verify API calls use HTTPS and sensitive responses respect `Cache-Control: no-store`.
- **Local binding in tests/dev**: Test servers and local database listeners must bind to `localhost` or `127.0.0.1`, never `0.0.0.0`.
