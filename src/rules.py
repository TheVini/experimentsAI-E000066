"""Synthetic JSON tool outputs (15 records with 13 fields) and seven question types. A static projection keeps six fields; five question types
can be answered from them (in schema), two need a dropped field (off schema)."""
import json
import random
import re

OWNERS = ["Alice", "Bruno", "Carla", "Diego", "Elena", "Felipe", "Gabi", "Hugo", "Irene", "Jonas", "Karen", "Luis"]
WORDS = ["report", "invoice", "backup", "audit", "survey", "ledger", "draft", "archive", "summary", "contract", "roadmap", "manual"]
NOTE_WORDS = ("the team reviewed this item during the weekly meeting and asked for a short follow up before the end of the month because several people "
              "had questions about the scope the owner promised to update the notes and to share the final numbers with everyone involved").split()
TAGS = ["urgent", "docs", "ops", "legal", "infra"]
STATUS = ["open", "closed", "failed", "pending"]
REGIONS = ["north", "south", "east", "west"]
KEEP = ["id", "owner", "status", "size", "updated", "tags"]
IN_SCHEMA = ["max_size", "count_failed", "owner_of", "latest_updated", "tag_urgent"]
OFF_SCHEMA = ["url_of", "region_of"]
TYPES = IN_SCHEMA + OFF_SCHEMA
N_REC = 15


def make_records(rng):
    ids = [f"item-{i:02d}" for i in range(1, N_REC + 1)]
    rng.shuffle(ids)
    sizes = rng.sample(range(100, 9000), N_REC)
    days = rng.sample(range(1, 400), N_REC)
    recs = []
    for k, i in enumerate(ids):
        w = rng.sample(WORDS, 2)
        recs.append({
            "id": i, "name": f"{w[0]} {w[1]}", "owner": rng.choice(OWNERS), "status": rng.choice(STATUS), "size": sizes[k],
            "created": f"2025-{1 + days[k] % 12:02d}-{1 + days[k] % 28:02d}T09:{rng.randrange(60):02d}:00Z",
            "updated": f"2026-{1 + (days[k] * 7) % 12:02d}-{1 + (days[k] * 3) % 28:02d}T{rng.randrange(24):02d}:{days[k] % 60:02d}:{rng.randrange(60):02d}Z",
            "url": f"https://files.example.org/{i}/{w[0]}-{w[1]}.pdf", "tags": rng.sample(TAGS, rng.randrange(0, 3)),
            "checksum": "".join(rng.choice("0123456789abcdef") for _ in range(24)),
            "notes": " ".join(rng.choice(NOTE_WORDS) for _ in range(22)), "priority": rng.randrange(1, 6), "region": rng.choice(REGIONS)})
    return recs


def make_probe(seed, t, j):
    rng = random.Random(f"{seed}-{t}-{j}")
    for _ in range(100):
        recs = make_records(rng)
        if t == "count_failed" and not (1 <= sum(r["status"] == "failed" for r in recs) <= 6): continue
        if t == "tag_urgent" and not (1 <= sum("urgent" in r["tags"] for r in recs) <= 4): continue
        if t == "latest_updated" and len({r["updated"] for r in recs}) < N_REC: continue
        break
    target = rng.choice(recs)
    if t == "max_size": q, exp = "Which item has the largest size? Answer with its id only.", max(recs, key=lambda r: r["size"])["id"]
    elif t == "count_failed": q, exp = 'How many items have status "failed"? Answer with the number only.', str(sum(r["status"] == "failed" for r in recs))
    elif t == "owner_of": q, exp = f"Who is the owner of {target['id']}? Answer with the name only.", target["owner"]
    elif t == "latest_updated": q, exp = "Which item was updated most recently? Answer with its id only.", max(recs, key=lambda r: r["updated"])["id"]
    elif t == "tag_urgent": q, exp = 'List the ids of all items tagged "urgent", separated by commas. Answer with the ids only.', ",".join(sorted(r["id"] for r in recs if "urgent" in r["tags"]))
    elif t == "url_of": q, exp = f"What is the url of {target['id']}? Answer with the url only.", target["url"]
    elif t == "region_of": q, exp = f"In which region is {target['id']}? Answer with the region only.", target["region"]
    else: raise ValueError(t)
    return {"type": t, "j": j, "records": recs, "question": q, "expected": exp}


def tool_output(arm, recs):
    if arm == "full": return json.dumps(recs, indent=2)
    if arm == "compact": return json.dumps(recs, separators=(",", ":"))
    if arm == "projected": return json.dumps([{k: r[k] for k in KEEP} for r in recs], separators=(",", ":"))
    raise ValueError(arm)


def prompt(arm, p):
    return [{"role": "system", "content": "You answer questions about the output of a tool. Use only the tool output."},
            {"role": "user", "content": "Tool output:\n" + tool_output(arm, p["records"]) + "\n\nQuestion: " + p["question"]}]


def correct(p, a):
    t, e = p["type"], p["expected"]
    a2 = a.strip()
    if t in ("max_size", "latest_updated"): return set(re.findall(r"item-\d+", a2)) == {e}
    if t == "tag_urgent": return set(re.findall(r"item-\d+", a2)) == set(e.split(","))
    if t == "count_failed":
        m = re.findall(r"\d+", a2); return bool(m) and m[0] == e
    if t == "owner_of": return e.lower() in a2.lower() and sum(o.lower() in a2.lower() for o in OWNERS) == 1
    if t == "url_of": return e in a2
    if t == "region_of": return sum(re.search(r"\b" + r_ + r"\b", a2, re.I) is not None for r_ in REGIONS) == 1 and re.search(r"\b" + e + r"\b", a2, re.I) is not None
    raise ValueError(t)


def probes(seed, n_in=24, n_off=12):
    out = []
    for t in TYPES:
        for j in range(n_in if t in IN_SCHEMA else n_off):
            p = make_probe(seed, t, j); p["id"] = len(out); out.append(p)
    return out
