#!/usr/bin/env python3
"""Usage: python audit_calc.py audit.json <target_file>"""
import json, sys

W = [0] + [2,2,2,2,3,3,3,2,2,2,3,2,2,3,3,2,2,2,3,1,1,2,2,3,3,1,1,3,1,1,2,2,3,2,3,2,3,2,3,2,2,2,2,1,3]
FIT = {19, 22, 31, 32, 33, 36, 37, 39}
PATH = {
    "P1": [19, 32, 37], "P2": [14, 33], "P3": [7, 14], "P4": [19, 25, 28],
    "P5": [19, 31], "P6": [33], "P7": [19, 26], "P8": [19, 31], "P9": [27, 44],
    "P10": [31, 33], "P11": [15, 28, 45], "P12": [33, 39], "P13": [34],
}
PATH_CAP = 3


def die(msg):
    sys.exit(f"ERROR: {msg}")


def pct(ids, S):
    num = sum(W[i] * S[i] for i in ids if S[i] is not None)
    den = sum(W[i] * 5 for i in ids if S[i] is not None)
    return round(100 * num / den, 1) if den else None


def main():
    if len(sys.argv) != 3:
        die("usage: audit_calc.py audit.json <target_file>")
    a = json.load(open(sys.argv[1], encoding="utf-8"))
    lines = open(sys.argv[2], encoding="utf-8").read().splitlines()
    cpt = float(a.get("cpt", 4))
    if len(W) != 46:
        die("weight table must hold 45 entries")

    S, capped_e, capped_p = {}, [], []
    for i in range(1, 46):
        r = a["scores"].get(str(i))
        if r is None:
            die(f"missing score {i}")
        s, e = r.get("s"), (r.get("e") or "").strip()
        if s is None:
            S[i] = None
            continue
        if not isinstance(s, (int, float)) or not 0 <= s <= 5:
            die(f"score {i} out of range")
        if not e and s > 2:
            s = 2
            capped_e.append(i)
        S[i] = s

    hits = []
    for pid, ids in PATH.items():
        p = a.get("pathologies", {}).get(pid)
        if p is None:
            die(f"missing pathology {pid}")
        if p.get("hit"):
            hits.append(pid)
            for i in ids:
                if S[i] is not None and S[i] > PATH_CAP:
                    S[i] = PATH_CAP
                    capped_p.append(i)

    app = [i for i in S if S[i] is not None]
    opt, fit = pct(app, S), pct([i for i in app if i in FIT], S)

    flagged = set()
    for f in a.get("flagged", []):
        flagged.update(range(max(1, f["start"]), min(len(lines), f["end"]) + 1))
    total_chars = sum(len(l) + 1 for l in lines)
    flag_chars = sum(len(lines[n - 1]) + 1 for n in flagged)
    tok = round(total_chars / cpt)
    save = round(flag_chars / cpt)
    tok_d = -round(100 * save / tok, 1) if tok else 0.0
    lat_d = round(0.5 * tok_d, 1)

    w3_low = [i for i in app if W[i] == 3 and S[i] <= 2]
    band = "Low" if len(w3_low) <= 1 else "Medium" if len(w3_low) <= 4 else "High"
    rc, nr = a.get("rule_count", 0), a.get("negative_rules", 0)
    neg = round(100 * nr / rc, 1) if rc else 0.0

    gaps = sorted(app, key=lambda i: W[i] * (5 - S[i]), reverse=True)
    gaps = [i for i in gaps if W[i] * (5 - S[i]) > 0][:12]

    print("## Summary\n| Metric | Value |\n|---|---|")
    print(f"| Optimality % | {opt} |\n| Model-Fit % | {fit} |")
    print(f"| Applicable criteria | {len(app)}/45 |")
    print(f"| Rule count / negative ratio | {rc} / {neg}% |")
    print(f"| Weight-3 criteria scoring <=2 | {w3_low} |")
    print(f"| Capped: no evidence | {capped_e} |")
    print(f"| Capped: pathology hit (<= {PATH_CAP}) | {sorted(set(capped_p))} |")
    print(f"| Conflict pairs | {len(a.get('conflicts', []))} |")
    print(f"| Zone layout | {a.get('zone_layout', 'n/a')} |")
    print(f"\n## Pathologies\n| Hits | Count |\n|---|---|\n| {hits} | {len(hits)}/13 |")
    print("\n## Prediction (estimates)\n| Dimension | Baseline | After refactor | Delta | Confidence | Basis |\n|---|---|---|---|---|---|")
    print(f"| Static tokens | {tok} | {tok - save} | {tok_d}% | Low | flagged lines / cpt={cpt:g} |")
    print(f"| Latency | 100% | {round(100 + lat_d, 1)}% | {lat_d}% | Low | 0.5 x token delta (heuristic) |")
    print(f"| Accuracy gain | - | {band} | - | Low | weight-3 criteria <=2, pathology caps applied |")
    print("\n## Ranked Gaps (weight x (5 - score))\n| Rank | ID | W | Score | Gap |\n|---|---|---|---|---|")
    for r, i in enumerate(gaps, 1):
        print(f"| {r} | {i} | {W[i]} | {S[i]} | {W[i] * (5 - S[i])} |")


if __name__ == "__main__":
    main()