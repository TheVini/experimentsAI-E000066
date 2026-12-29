"""Pre-registered analysis: results/raw.json -> results/summary.{json,md}.
Each probe is a synthetic JSON tool output (15 records, 13 fields) and one question. Arms: full (indented JSON), compact (same fields, minified), projected (static projection to 6 fields: id, owner, status, size, updated, tags; minified).
In-schema probes (5 question types x 24) can be answered from the projected fields; off-schema probes (url_of, region_of, 12 each) need a dropped field. Accuracy = answer equals the expected value (string checker).
Primary population: the 120 in-schema probes; clusters = the 5 question types.
Validity gate: accuracy of the full arm on in-schema probes in [20%, 95%].
C1: mean token reduction of the tool output, projected against full, at least 40% (lower end of the 95% bootstrap interval over probes). C2: accuracy projected - full > -2.0 pp (non-inferiority), one-sided cluster bootstrap over the 5 types (10 000 resamples). Holm over the 2. H1 = gate, C1 and C2 confirmed (Holm p < 0.05).
Exploratory: compact against full, projected against compact, off-schema accuracy by arm, per-type table, tokens."""
import json
from collections import defaultdict
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
CFG = yaml.safe_load(open(ROOT / "configs" / "protocol.yaml"))
ARMS = CFG["arms"]
IN = ["max_size", "count_failed", "owner_of", "latest_updated", "tag_urgent"]
OFF = ["url_of", "region_of"]


def holm(ps):
    order = np.argsort(ps); adj = np.empty(len(ps)); run = 0.0
    for k, i in enumerate(order):
        run = max(run, (len(ps) - k) * ps[i]); adj[i] = min(1.0, run)
    return adj


def main():
    raw = json.loads((RES / "raw.json").read_text(encoding="utf-8"))
    items = raw["items"]; P = raw["probes"]
    ok = {a: {} for a in ARMS}; tok = {a: {} for a in ARMS}
    for it in items: ok[it["arm"]][it["id"]] = float(it["ok"]); tok[it["arm"]][it["id"]] = it["tool_tokens"]
    ids_in = [p["id"] for p in P if p["type"] in IN]; ids_off = [p["id"] for p in P if p["type"] in OFF]
    typ = {p["id"]: p["type"] for p in P}
    rng = np.random.default_rng(CFG["bootstrap_seed"])
    acc = lambda a, ids: np.array([ok[a][i] for i in ids])
    def per_type(a, b, ids):
        d = acc(a, ids) - acc(b, ids); t = np.array([typ[i] for i in ids]); return np.array([d[t == k].mean() for k in IN])
    draws = rng.integers(0, 5, size=(CFG["bootstrap"], 5))
    out = {"arms": {}, "confirmatory": {}, "exploratory": {}}
    gate_lo, gate_hi = CFG["gate"]; gate = bool(gate_lo <= acc("full", ids_in).mean() <= gate_hi); out["gate"] = gate
    L = ["| Arm | Accuracy in-schema (%) | Accuracy off-schema (%) | Tool-output tokens (mean) |", "|---|---|---|---|"]
    for a in ARMS:
        out["arms"][a] = {"in": float(acc(a, ids_in).mean()), "off": float(acc(a, ids_off).mean()), "tokens": float(np.mean(list(tok[a].values())))}
        L.append(f"| {a} | {100 * acc(a, ids_in).mean():.1f} | {100 * acc(a, ids_off).mean():.1f} | {np.mean(list(tok[a].values())):.0f} |")
    red = np.array([1 - tok["projected"][i] / tok["full"][i] for i in ids_in]); bs_red = np.array([red[rng.integers(0, len(red), len(red))].mean() for _ in range(CFG["bootstrap"])])
    pe = per_type("projected", "full", ids_in); m = CFG["margin_pp"] / 100; b2 = np.array([pe[x].mean() for x in draws])
    p1 = float((bs_red <= CFG["token_reduction_min"]).mean()); p2 = float((b2 <= -m).mean()); ph = holm(np.array([p1, p2]))
    specs = [("C1 token reduction projected vs full (>= 40%)", float(red.mean()), bs_red, p1), ("C2 accuracy projected - full (> -2.0 pp)", float(pe.mean()), b2, p2)]
    L += ["", f"Validity gate: the full arm answers {100 * acc('full', ids_in).mean():.1f}% of in-schema probes (required {100 * gate_lo:.0f}% to {100 * gate_hi:.0f}%): " + ("**passed**" if gate else "**failed**"),
          "", "Confirmatory (in-schema probes; Holm over 2)", "", "| Contrast | Estimate | 95% CI | p | p (Holm) | Confirmed? |", "|---|---|---|---|---|---|"]
    for (name, d, b, p), phh in zip(specs, ph):
        out["confirmatory"][name] = {"estimate": d, "ci95": [float(np.quantile(b, .025)), float(np.quantile(b, .975))], "p": p, "p_holm": float(phh), "confirmed": bool(phh < 0.05)}
        L.append(f"| {name} | {100 * d:.1f} pp | [{100 * np.quantile(b, .025):.1f}, {100 * np.quantile(b, .975):.1f}] | {p:.4g} | {phh:.4g} | {'yes' if phh < 0.05 else 'no'} |")
    h1 = bool(gate and all(v["confirmed"] for v in out["confirmatory"].values())); out["h1"] = h1
    L += ["", "H1 (gate, C1 and C2): " + ("**supported**" if h1 else "**not supported**"), "", "Exploratory (uncorrected)", "", "| Contrast | Difference (pp) | 95% CI (pp) |", "|---|---|---|"]
    for a, b in (("compact", "full"), ("projected", "compact")):
        e = per_type(a, b, ids_in); bt = np.array([e[x].mean() for x in draws]); out["exploratory"][f"in {a}-{b}"] = float(e.mean())
        L.append(f"| in-schema {a} - {b} | {100 * e.mean():+.1f} | [{100 * np.quantile(bt, .025):+.1f}, {100 * np.quantile(bt, .975):+.1f}] |")
    for a, b in (("projected", "full"), ("compact", "full")):
        d = acc(a, ids_off) - acc(b, ids_off); out["exploratory"][f"off {a}-{b}"] = float(d.mean()); L.append(f"| off-schema {a} - {b} (probe level) | {100 * d.mean():+.1f} | n/a |")
    L += ["", "By question type, accuracy (%)", "", "| Type | " + " | ".join(ARMS) + " |", "|---|" + "---|" * len(ARMS)]
    for k in IN + OFF:
        ids = [i for i in typ if typ[i] == k]; out["exploratory"][k] = {a: float(acc(a, ids).mean()) for a in ARMS}
        L.append(f"| {k} | " + " | ".join(f"{100 * acc(a, ids).mean():.0f}" for a in ARMS) + " |")
    (RES / "summary.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    (RES / "summary.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
