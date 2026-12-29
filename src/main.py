"""E000066: projecting fields of JSON tool outputs: tokens and answer accuracy of a local model."""
import argparse, json, time
from pathlib import Path

import yaml

from . import runlog
from .rules import correct, probes, prompt, tool_output

ROOT = Path(__file__).resolve().parents[1]
CFG = yaml.safe_load(open(ROOT / "configs" / "protocol.yaml"))


def run(stage):
    from .llm import load, chat_msgs
    info = runlog.start_info(); t0 = time.time()
    P = probes(CFG["probe_seed"], CFG["n_in_schema"], CFG["n_off_schema"])
    if stage == "smoke":
        P = [p for p in P if p["id"] % 6 == 0]
    llm = load(max_len=CFG["max_len"]); tk = llm.get_tokenizer()
    items, msgs = [], []
    for arm in CFG["arms"]:
        for p in P:
            m = prompt(arm, p); ntok = len(tk.encode(tool_output(arm, p["records"])))
            items.append({"id": p["id"], "type": p["type"], "arm": arm, "tool_tokens": ntok}); msgs.append(m)
    answers = []
    for i in range(0, len(msgs), 64):
        answers += chat_msgs(llm, msgs[i:i + 64], CFG["max_new_tokens"])
        print(i + 64, "/", len(msgs), round(time.time() - t0), "s", flush=True)
    byid = {p["id"]: p for p in P}
    for it, a in zip(items, answers):
        it["answer"] = a; it["ok"] = bool(correct(byid[it["id"]], a))
    out = ROOT / "results" / ("smoke.json" if stage == "smoke" else "raw.json")
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps({"probes": [{k: v for k, v in p.items() if k != "records"} for p in P], "items": items}), encoding="utf-8")
    runlog.write({**info, "stage": stage, "prompts": len(items), "duration_s": round(time.time() - t0, 1), "model": "Qwen/Qwen2.5-7B-Instruct-AWQ"})
    for arm in CFG["arms"]:
        s = [i for i in items if i["arm"] == arm]
        print(arm, "accuracy", round(100 * sum(i["ok"] for i in s) / len(s), 1), "tool tokens", round(sum(i["tool_tokens"] for i in s) / len(s)))
    print("done", stage, len(items), round(time.time() - t0), "s")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--stage", choices=["smoke", "final"], required=True)
    run(ap.parse_args().stage)
