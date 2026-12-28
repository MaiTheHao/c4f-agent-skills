#!/usr/bin/env python3
"""arch_metrics.py - graphify-native architecture metrics for the clean-code review.

Requires graphify (https://github.com/safishamsi/graphify) on PATH and a graph
at <repo>/graphify-out/graph.json. No parser of its own: every structural fact
comes from graphify (graph.json, `graphify cycles`, `graphify god-nodes`).
If graphify is unavailable this script exits 4 and the reviewer falls back to
manual review (see references/architecture-metrics.md).

Reports, for code files changed since a fixed point:
  coupling   Ca (fan-in), Ce (fan-out), I = Ce/(Ca+Ce), external deps,
             edges crossing directory modules
  cycles     graphify import cycles touching changed files
  cohesion   disconnected callable clusters per file (LCOM4-style, graph edges)
  hubs       graphify god nodes living in changed files
  CoM        literals added in the diff and repeated across non-test files

Usage:
  python3 arch_metrics.py --base <fixed-point> [--repo .] [--graph PATH]
      [--refresh] [--format md|json]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from collections import Counter, defaultdict

DEP_RELATIONS = {"imports", "imports_from", "re_exports", "dynamic_import",
                 "calls", "indirect_call", "references", "inherits"}
INTRA_RELATIONS = {"calls", "indirect_call", "references", "method", "inherits"}
SKIP_DIRS = {"node_modules", "dist", "build", "vendor", ".venv", "venv",
             "__pycache__", "graphify-out", "coverage", ".next", ".git"}
TEST_DIRS = {"test", "tests", "__tests__", "spec", "specs", "e2e", "fixtures", "bench"}
TEST_FILE_RE = re.compile(r"(^test_.*\.py$|_test\.(py|go)$|\.(test|spec)\.[cm]?[jt]sx?$)")
STR_LIT_RE = re.compile(r"""(['"])([A-Za-z_][A-Za-z0-9_.:/\-]{2,39})\1""")
NUM_LIT_RE = re.compile(r"(?<![\w.])-?\d+(?:\.\d+)?(?![\w.])")
TRIVIAL_NUMBERS = {"0", "1", "2", "-1", "10", "100", "1000", "0.0", "1.0", "0.5"}
LITERAL_STOPLIST = {
    "string", "number", "object", "function", "boolean", "undefined", "bigint",
    "symbol", "utf8", "utf-8", "ascii", "base64", "hex", "GET", "POST", "PUT",
    "PATCH", "DELETE", "HEAD", "OPTIONS", "true", "false", "null", "None",
    "self", "default", "__main__", "__init__",
}
DEFAULTS = {"fan_out": 15, "cross_ratio": 0.5, "file_clusters": 3,
            "literal_files": 2, "hub_degree": 10, "top": 15}


class Fail(Exception):
    def __init__(self, msg: str, code: int = 2):
        super().__init__(msg)
        self.code = code


def run(cmd: list[str], cwd: str) -> str:
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if p.returncode != 0:
        raise Fail(f"{' '.join(cmd)} failed: {p.stderr.strip() or p.stdout.strip()}")
    return p.stdout


def git(repo: str, *args: str) -> str:
    return run(["git", "-c", "core.quotePath=false", *args], repo)


NON_CODE_EXT = (".json", ".md", ".txt", ".yml", ".yaml", ".toml", ".ini", ".cfg", ".lock", ".csv", ".svg", ".html")


def is_test(path: str) -> bool:
    parts = path.split("/")
    return bool(TEST_FILE_RE.search(parts[-1])) or any(p in TEST_DIRS for p in parts[:-1])


def is_literal_file(path: str) -> bool:
    return not path.lower().endswith(NON_CODE_EXT) and not is_test(path)


def module_of(path: str) -> str:
    return path.rsplit("/", 1)[0] if "/" in path else "."


def parse_added(diff: str) -> dict[str, list[tuple[int, str]]]:
    added: dict[str, list[tuple[int, str]]] = defaultdict(list)
    cur, ln, header = None, 0, False
    for line in diff.splitlines():
        if line.startswith("diff --git "):
            cur, header = None, True
        elif header and line.startswith("+++ "):
            p = line[4:].strip().strip('"')
            cur = None if p == "/dev/null" else p[2:] if p.startswith("b/") else p
        elif line.startswith("@@"):
            header = False
            m = re.match(r"@@ -\S+ \+(\d+)", line)
            ln = int(m.group(1)) if m else 0
        elif not header and cur and line.startswith("+"):
            added[cur].append((ln, line[1:]))
            ln += 1
        elif not header and line.startswith(" "):
            ln += 1
    return added


# ------------------------------------------------------------------ graphify

def load_graph(graph_path: str, repo: str):
    with open(graph_path, encoding="utf-8") as fh:
        data = json.load(fh)
    out_dir = os.path.dirname(os.path.abspath(graph_path))
    root = os.path.dirname(out_dir)
    root_file = os.path.join(out_dir, ".graphify_root")
    if os.path.isfile(root_file):
        with open(root_file, encoding="utf-8") as fh:
            rec = fh.read().strip()
        if rec:  # may be relative to the dir holding graphify-out
            root = os.path.normpath(os.path.join(os.path.dirname(out_dir), rec))
    repo_real = os.path.realpath(repo)

    def rel(sf):
        if not sf:
            return None
        r = os.path.relpath(os.path.realpath(sf if os.path.isabs(sf) else os.path.join(root, sf)),
                            repo_real).replace(os.sep, "/")
        return None if r.startswith("..") else r

    nodes = {n["id"]: n for n in data.get("nodes", [])}
    nfile = {nid: rel(n.get("source_file")) for nid, n in nodes.items()}
    edges, external = defaultdict(set), defaultdict(set)
    intra = defaultdict(list)
    for link in data.get("links", data.get("edges", [])):
        s, t, relation = link.get("source"), link.get("target"), link.get("relation")
        fs, ft = nfile.get(s), nfile.get(t)
        if relation in INTRA_RELATIONS and fs and fs == ft:
            intra[fs].append((s, t))
        if relation not in DEP_RELATIONS:
            continue
        origin = rel(link.get("source_file")) or fs
        if not origin:
            continue
        # undirected node-link JSON may swap endpoints; source_file marks the dependent
        other = t if origin == fs else s if origin == ft else t
        of = nfile.get(other)
        if of is None:
            external[origin].add(nodes.get(other, {}).get("label", other))
        elif of != origin:
            edges[origin].add(of)
    meta = {"graph_path": graph_path, "built_at_commit": data.get("built_at_commit"),
            "graphify_version": (data.get("graph") or {}).get("graphify_version")}
    return nodes, nfile, edges, external, intra, meta


def file_clusters(f, nodes, nfile, intra) -> tuple[int, int]:
    callables = [n for n, nf in nfile.items() if nf == f and nodes[n].get("_callable")]
    parent = {c: c for c in callables}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for s, t in intra.get(f, []):
        if s in parent and t in parent:
            parent[find(s)] = find(t)
    return len(callables), len({find(c) for c in callables})


def graphify_json(args: list[str], repo: str):
    out = run(["graphify", *args], repo).strip()
    return json.loads(out) if out else []


# -------------------------------------------------------------------- driver

def collect(a) -> dict:
    if not shutil.which("graphify"):
        raise Fail("graphify not installed: fall back to manual review "
                   "(references/architecture-metrics.md, 'Without graphify').", 4)
    repo = git(a.repo, "rev-parse", "--show-toplevel").strip()
    base = git(repo, "rev-parse", "--verify", f"{a.base}^{{commit}}").strip()
    head = git(repo, "rev-parse", "HEAD").strip()
    graph = a.graph or os.path.join(repo, "graphify-out", "graph.json")
    if a.refresh or not os.path.isfile(graph):
        if a.graph and not os.path.isfile(graph):
            raise Fail(f"graph not found: {graph}", 4)
        run(["graphify", "update", repo], repo)  # local AST only, no LLM / API key
    if not os.path.isfile(graph):
        raise Fail("graphify produced no graph.json: fall back to manual review.", 4)

    names = git(repo, "diff", "--merge-base", base, "--name-only", "-z", "--diff-filter=d")
    untracked = git(repo, "ls-files", "--others", "--exclude-standard", "-z")
    changed = sorted({p for p in (names + untracked).split("\0") if p
                      and not any(x in SKIP_DIRS for x in p.split("/"))
                      and os.path.isfile(os.path.join(repo, p))})
    nodes, nfile, edges, external, intra, meta = load_graph(graph, repo)
    graph_files = {f for f in nfile.values() if f}
    code = [f for f in changed if f in graph_files]
    warnings = []
    if meta["built_at_commit"] and meta["built_at_commit"] != head:
        warnings.append(f"graph built at {meta['built_at_commit'][:12]}, HEAD is {head[:12]}: "
                        "rerun with --refresh for exact numbers.")
    missing = [f for f in changed if f not in graph_files]
    if missing:
        warnings.append(f"{len(missing)} changed file(s) not in graph (non-code, unsupported "
                        f"or stale): {', '.join(missing[:8])}")
    if not code:
        raise Fail("no changed files are represented in the graphify graph.", 3)

    rev = defaultdict(set)
    for s, ds in edges.items():
        for d in ds:
            rev[d].add(s)
    th = {k: (getattr(a, k) if getattr(a, k) is not None else v) for k, v in DEFAULTS.items()}
    coupling = []
    for f in code:
        ce, ca, mod = len(edges[f]), len(rev[f]), module_of(f)
        outs = [d for d in edges[f] if module_of(d) != mod]
        coupling.append({
            "file": f, "test": is_test(f), "ca": ca, "ce": ce,
            "instability": round(ce / (ca + ce), 2) if ca + ce else None,
            "external": len(external[f]), "cross_out": len(outs),
            "cross_in": sum(1 for s in rev[f] if module_of(s) != mod),
            "target_modules": len({module_of(d) for d in outs}),
        })

    code_set = set(code)
    cycles = [c["cycle"] for c in graphify_json(["cycles", "--json", "--top", "200",
                                                 "--graph", graph], repo)
              if code_set & set(c.get("cycle", []))]
    gods = graphify_json(["god-nodes", "--json", "--top", str(th["top"]), "--graph", graph], repo)
    hubs = [{"label": g["label"], "degree": g["degree"], "file": nfile.get(g["id"]),
             "line": nodes.get(g["id"], {}).get("source_location")}
            for g in gods if nfile.get(g["id"]) in code_set and g["degree"] >= th["hub_degree"]]
    clusters = []
    for f in code:
        total, comps = file_clusters(f, nodes, nfile, intra)
        if total:
            clusters.append({"file": f, "callables": total, "clusters": comps})

    # CoM: text scan of added lines only (no parsing), counted over graph files
    added = parse_added(git(repo, "diff", "--merge-base", base, "-U0", "--no-color", "--no-ext-diff"))
    for p in untracked.split("\0"):
        if p in code_set:
            with open(os.path.join(repo, p), encoding="utf-8", errors="replace") as fh:
                added[p] = list(enumerate(fh.read().splitlines(), 1))
    corpus = {}
    for f in graph_files:
        full = os.path.join(repo, f)
        if is_literal_file(f) and os.path.isfile(full) and os.path.getsize(full) < 512 * 1024:
            with open(full, encoding="utf-8", errors="replace") as fh:
                corpus[f] = fh.read()
    cap = max(th["literal_files"], int(len(corpus) * 0.3))  # ubiquitous = vocabulary
    seen = {}
    for f, lines in added.items():
        if f not in code_set or not is_literal_file(f):
            continue
        for ln, text in lines:
            s = text.strip()
            if not s or s.startswith(("#", "//", "*", "import ", "from ")) or "require(" in s:
                continue
            for m in STR_LIT_RE.finditer(text):
                if m.group(2) not in LITERAL_STOPLIST:
                    seen.setdefault(("str", m.group(2)), f"{f}:{ln}")
            for m in NUM_LIT_RE.finditer(text):
                if m.group(0) not in TRIVIAL_NUMBERS and len(m.group(0).lstrip("-")) >= 3:
                    seen.setdefault(("num", m.group(0)), f"{f}:{ln}")
    literals = []
    for (kind, lit), where in seen.items():
        if kind == "str":
            hits = [p for p, s in corpus.items() if f"'{lit}'" in s or f'"{lit}"' in s]
        else:
            pat = re.compile(rf"(?<![\w.]){re.escape(lit)}(?![\w.])")
            hits = [p for p, s in corpus.items() if pat.search(s)]
        if th["literal_files"] <= len(hits) <= cap:
            literals.append({"literal": lit, "first_added": where, "files": len(hits),
                             "where": sorted(hits)[:6]})
    literals = sorted(literals, key=lambda r: (-r["files"], r["literal"]))[:20]

    signals = []
    for c in cycles:
        signals.append(("coupling/cycle", c[0], " -> ".join(c)))
    for r in coupling:
        if r["test"]:
            continue  # tests legitimately fan out
        if r["ce"] >= th["fan_out"]:
            signals.append(("coupling/fan-out", r["file"], f"Ce={r['ce']}"))
        if r["ce"] >= 4 and r["target_modules"] >= 3 and r["cross_out"] / r["ce"] >= th["cross_ratio"]:
            signals.append(("coupling/cross-module", r["file"],
                            f"{r['cross_out']}/{r['ce']} deps leave its dir into "
                            f"{r['target_modules']} modules"))
    for c in clusters:
        if not is_test(c["file"]) and c["clusters"] >= th["file_clusters"] \
                and c["callables"] >= 2 * th["file_clusters"]:
            signals.append(("cohesion/clusters", c["file"],
                            f"{c['clusters']} disconnected clusters among {c['callables']} callables"))
    for h in hubs:
        if not is_test(h["file"]):
            signals.append(("coupling/hub", f"{h['file']}:{h['line']}",
                            f"{h['label']} degree {h['degree']}"))
    for lit in literals:
        signals.append(("connascence/CoM", lit["first_added"],
                        f"literal {lit['literal']!r} in {lit['files']} files"))

    return {"repo": repo, "base": a.base, "base_sha": base, "head": head, "graph": meta,
            "warnings": warnings, "thresholds": th, "changed_files": code,
            "coupling": coupling, "cycles": cycles, "file_clusters": clusters, "hubs": hubs,
            "magic_literals": literals,
            "signals": [{"kind": k, "where": w, "detail": d} for k, w, d in signals]}


def table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    return out + ["| " + " | ".join("" if v is None else str(v) for v in r) + " |" for r in rows]


def render(r: dict) -> str:
    g = r["graph"]
    L = ["# Architecture metrics (graphify)", "",
         f"- Repo `{r['repo']}`, base `{r['base']}` ({r['base_sha'][:12]}), HEAD {r['head'][:12]} + working tree",
         f"- Graph `{g['graph_path']}` graphify v{g['graphify_version']}, built at "
         f"{str(g['built_at_commit'])[:12]}",
         f"- Changed files in graph: {len(r['changed_files'])}"]
    L += [f"- WARNING: {w}" for w in r["warnings"]]
    L += ["", f"## Signals to verify ({len(r['signals'])})", ""]
    L += table(["Kind", "Where", "Detail"], [[s["kind"], f"`{s['where']}`", s["detail"]]
                                             for s in r["signals"]]) if r["signals"] else ["None."]
    L += ["", "## Coupling", ""]
    L += table(["File", "Ca", "Ce", "I", "Ext", "Cross out/in (modules)"],
               [[f"`{c['file']}`" + (" (test)" if c["test"] else ""), c["ca"], c["ce"],
                 c["instability"], c["external"],
                 f"{c['cross_out']}/{c['cross_in']} ({c['target_modules']})"] for c in r["coupling"]])
    L += ["", "Ca fan-in, Ce fan-out, I = Ce/(Ca+Ce) (0 stable .. 1 unstable); module = directory.",
          "", "## Cycles (graphify)", ""]
    L += [f"- {' -> '.join(c)}" for c in r["cycles"]] or ["None."]
    L += ["", "## Cohesion (callable clusters)", ""]
    L += table(["File", "Callables", "Clusters"],
               [[f"`{c['file']}`", c["callables"], c["clusters"]] for c in r["file_clusters"]])
    L += ["", "## CoM candidates", ""]
    L += [f"- `{m['literal']}` in {m['files']} files (added `{m['first_added']}`)"
          for m in r["magic_literals"]] or ["None."]
    L += ["", "Not measured here (agent judgement + graphify queries): CoP, CoA, CoE, CoTi, "
          "CoV, CoI, function length/nesting/complexity."]
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="graphify-native architecture metrics")
    ap.add_argument("--base", required=True)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--graph")
    ap.add_argument("--refresh", action="store_true", help="run `graphify update` first")
    ap.add_argument("--format", choices=("md", "json"), default="md")
    for k, v in DEFAULTS.items():
        ap.add_argument(f"--{k.replace('_', '-')}", dest=k, type=type(v), default=None)
    a = ap.parse_args(argv)
    try:
        r = collect(a)
    except Fail as e:
        print(f"error: {e}", file=sys.stderr)
        return e.code
    sys.stdout.write(json.dumps(r, indent=2) + "\n" if a.format == "json" else render(r))
    return 0


if __name__ == "__main__":
    sys.exit(main())
