---
name: graphify
description: "Use for codebase, architecture, or file-relationship questions—especially when graphify-out/graph.json exists, querying the graph before raw file search. Turns code, docs, papers, images, and video into a persistent knowledge graph (HTML, JSON, GRAPH_REPORT.md)."
---

# /graphify

Build or query a persistent knowledge graph (`graphify-out/`) with community detection and an audit trail (`EXTRACTED` / `INFERRED` / `AMBIGUOUS`).

## Core Usage
- `/graphify [path|url] [--update|--force|--directed|--mode deep|--no-viz]` — Build/update graph (default: `.` with HTML viz).
- `/graphify query "<question>" [--dfs] [--budget N]` — Broad context or path trace.
- `/graphify path "<A>" "<B>"` — Shortest path between concepts.
- `/graphify explain "<node>"` — Plain-language node summary.
- `/graphify add <url>` — Fetch URL to `./raw` and update graph.
- Exports/flags: `--obsidian [--dir PATH]`, `--wiki`, `--svg`, `--graphml`, `--neo4j`, `--falkordb`, `--mcp`, `--watch`, `--cluster-only`.

## Fast Path (Always Check First)
If `graphify-out/graph.json` exists **and** the request is a question (not `--update`, `--cluster-only`, or a rebuild path/URL), **skip the build pipeline** and query directly:
- **Structural lookups** (`file:line`):
  - `graphify def NAME` | `graphify callers NAME [--depth 3]` | `graphify callees NAME`
  - `graphify chain FROM TO` | `graphify importers FILE_OR_MODULE` | `graphify tests NAME` | `graphify outline FILE`
- **Broad cross-file questions:** `graphify query "<question>"`

Use `rg`/direct file reads only for literal strings, config values, comments, or when no graph exists for a single targeted lookup.

## Build Pipeline (When No Graph Exists or Rebuilding)
1. **Help guard:** For `--help`/`-h` only, print Usage and stop.
2. **GitHub/Multi-path:** If URL(s) or multiple paths, clone/merge first (`references/github-and-merge.md`).
3. **Install check:** Ensure `graphifyy` is installed via `uv`, `pipx`, or `pip`. Save Python path to `graphify-out/.graphify_python` and scan root to `graphify-out/.graphify_root`.
4. **Detect:** Run `graphify.detect.detect(...)`. Warn if `total_words > 2,000,000` or `total_files > 500` (suggest narrowing to a top subfolder or `--no-cluster`). Report any `skipped_sensitive` files.
5. **Extract (parallel):**
   - **Code (AST):** Deterministic, free, no API key required.
   - **Docs/Papers/Images (Semantic):** Use Gemini if `GEMINI_API_KEY`/`GOOGLE_API_KEY` is set; otherwise dispatch parallel `general-purpose` subagents (never read-only `Explore`, never prompt for `ANTHROPIC_API_KEY`) using `references/extraction-spec.md`. Check cache first; verify file coverage to end-of-file.
   - *(Video/audio: transcribe first via `references/transcribe.md`.)*
6. **Build, Cluster & Export:**
   - Merge AST + semantic JSON (stamping `_origin: "semantic"` on semantic items).
   - Build graph (`build_from_json`), cluster (`cluster`), run read-only diagnostics (`diagnose_extraction`), label communities (2–5 words), and write `graph.json`, `GRAPH_REPORT.md`, and `graph.html` (plus requested flags like `--obsidian`).
   - Refuse to overwrite `graph.json` with a smaller graph unless `--force` is passed.
7. **Manifest & Report:** Save manifest (leaving failed/partial semantic files unstamped for retry), update `cost.json`, and clean temp files. Report output paths, paste only **God Nodes**, **Surprising Connections**, and **Suggested Questions**, and offer to trace the top suggested question.

## Honesty Rules
- Never invent an edge; mark uncertain links `AMBIGUOUS`.
- Always show token cost and raw cohesion numbers.
- Never skip the corpus size warning or run HTML viz on >5,000 nodes without warning.
- Cite `source_location` when answering from graph output.