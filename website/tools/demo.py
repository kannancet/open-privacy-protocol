"""Regenerate website/docs/assets/demo.json: real OPP Engine checks against the example privacy model,
replayed by the home page. Needs open-privacy-protocol-engine installed.
    python website/tools/demo.py"""
import json
import pathlib

import opp
import opp_engine.engine as E

ROOT = pathlib.Path(__file__).resolve().parents[2]
MODEL = ROOT / "examples" / "northwind-coaching.opp.yaml"
CASES = [
    ("Write a welcome email to jane.doe@example.com about client CE-204817's plan upgrade.", "external_ai"),
    ("Summarise the coaching session notes for CE-204817 before the CoachMatch AI launch.", "external_ai"),
    ("Summarise the coaching session notes for CE-204817.", "internal"),
    ("Translate our public pricing page into German.", "external_ai"),
]


def main():
    eng = E.Engine(opp.Model(MODEL))
    out = []
    for text, dest in CASES:
        r = eng.check(text, dest)
        out.append({
            "text": text, "destination": dest, "verdict": r["verdict"], "summary": r["summary"],
            "safe_content": r.get("safe_content"),
            "findings": [{k: f.get(k) for k in ("class", "sensitivity", "action", "reason", "start", "end")} for f in r["findings"]],
        })
    p = ROOT / "website" / "docs" / "assets" / "demo.json"
    p.write_text(json.dumps(out, indent=1) + "\n")
    for c in out:
        print(c["verdict"], c["destination"], c["safe_content"])


if __name__ == "__main__":
    main()
