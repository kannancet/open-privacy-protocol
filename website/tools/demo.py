"""Regenerate website/docs/assets/demo.json: real OPP Engine checks, replayed by the home page.

The checks run against the example privacy model with one conditional rule added (below) and the example
destination registry. Needs open-privacy-protocol-engine installed.
    python website/tools/demo.py"""
import json
import pathlib

import opp
import opp_engine.engine as E

ROOT = pathlib.Path(__file__).resolve().parents[2]
MODEL = ROOT / "examples" / "northwind-coaching.opp.yaml"
REGISTRY = ROOT / "examples" / "northwind.destinations.yaml"
TODAY = "2026-12-03"            # the example registry's evidence is valid on this day
PURPOSE = "session_summary"
# The rule the demo adds: session notes may go to an outside model only for summaries, and only inside a
# verified enclave. The sender must use that mode, check the answer and keep the decision.
RULE = {"id": "notes-on-verified-enclave", "target": "org.coachee_notes", "destination": "external_ai",
        "purpose": PURPOSE, "requires": {"mechanism": "tee", "assurance": "verified"}, "action": "allow",
        "obligations": ["enforce_mode", "check_output", "record_decision"],
        "reason": "Approved for session summaries on confidential compute."}
NOTES = "Summarise the coaching session notes for CE-204817."
CASES = [
    # (title, text, destination, mode, purpose, stage)
    ("An ordinary request", "Write a welcome email to jane.doe@example.com about client CE-204817's plan upgrade.",
     "external_ai", None, None, "input"),
    ("Restricted notes, ordinary API", NOTES, "hosted-llm", "api", PURPOSE, "input"),
    ("Same notes, verified enclave", NOTES, "hosted-llm", "confidential", PURPOSE, "input"),
    ("The answer, about to be published", "Session summary: the coaching session notes show CE-204817 is ready for the next module.",
     "public", None, None, "output"),
    ("Nothing private", "Translate our public pricing page into German.", "external_ai", None, None, "input"),
]


def demo_model():
    doc = opp.read(MODEL)
    doc["opp"] = opp.SPEC_VERSION
    doc["purposes"] = [{"id": PURPOSE, "label": "Summarising coaching sessions"}]
    doc.setdefault("rules", {}).setdefault("overrides", []).append(RULE)
    return opp.Model(doc)


def main():
    eng = E.Engine(demo_model(), destinations=REGISTRY, purposes=[PURPOSE])
    out = []
    for title, text, dest, mode, purpose, stage in CASES:
        r = eng.check(text, dest, mode=mode, purpose=purpose, stage=stage, obligations_supported=True, today=TODAY)
        d = r["decision"]
        out.append({
            "title": title, "text": text, "stage": stage,
            "destination": d["destination"], "purpose": d.get("purpose"),
            "verdict": r["verdict"], "summary": r["summary"], "safe_content": r.get("safe_content"),
            "rules": d["rules"], "obligations": d["obligations"],
            "findings": [{k: f.get(k) for k in ("class", "sensitivity", "action", "rule", "reason", "start", "end")}
                         for f in r["findings"]],
        })
    p = ROOT / "website" / "docs" / "assets" / "demo.json"
    p.write_text(json.dumps(out, indent=1) + "\n")
    for c in out:
        print(f"{c['verdict']:13} {c['destination'].get('id', c['destination']['category']):12} "
              f"{c['destination']['mechanism']:9} obligations={c['obligations']} rules={c['rules']}")


if __name__ == "__main__":
    main()
