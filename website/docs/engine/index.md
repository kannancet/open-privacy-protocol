---
title: OPP Engine
---

# OPP Engine

OPP Engine is the reference generator and query engine of the Open Privacy Protocol. It connects to an
organization's sources, scans them, writes a draft privacy model out of the scan, and answers agents' checks with a decision before
they share content. In the specification's terms it is a *decision point*: it says what is allowed and
under which conditions. It does not send, encrypt or block anything itself.

```
 databases, files,      opp-engine scan      acme.scan.yaml   opp-engine generate     acme.opp.yaml      opp-engine serve     agents
 documents, web pages  ─────────────────►  (all that was   ───────────────────►  (review, certify)  ────────────────►  (MCP / HTTP)
                                              read)
```

**No data value is ever written into the model, the review report or the logs.** Sampled values stay
in memory, and the engine needs no network access of its own.

## Capabilities

| | |
|---|---|
| **Connectors** | Any SQLAlchemy database URL (PostgreSQL, MySQL, SQL Server, Oracle, SQLite, Snowflake, BigQuery and others with their drivers); MongoDB and MongoDB Atlas, nested fields included; CSV, TSV, JSON, JSON Lines and Parquet files; text, Markdown, HTML, PDF and Word documents; folders and web pages |
| **Scan** | Classifies every column from its name and sampled values, finds topics in text and documents, and infers identifier formats. Everything read goes into a scan file |
| **Generator** | Writes the privacy model out of the scan: only the fields and documents with private or confidential data, each entry with evidence and `proposed`, and on top an overview: industry, frameworks, and per kind of data its handling, destinations, risk score and clauses |
| **Viewer** | `opp-engine view` opens the model in the browser, on this machine only, to read, edit and certify |
| **Industry presets** | `--industry 622110` or `--industry healthcare` sets the industry in the overview, and the report lists the classes that industry usually holds and were not found |
| **Hygiene** | Removes cues, terms and patterns that would match ordinary text, and reports them |
| **Review report** | A Markdown report of what to check; certified entries survive the next `generate` |
| **Query engine** | `overview`, `check`, `explain`, `list_classes` and `list_destinations`, served over MCP or a REST API. Every `check` returns a verdict, the findings with the rule behind each, safe content and a decision record |
| **Protection-aware checks** | With a destination registry (`--destinations`), a check names a registered service and its mode, and a rule can require a mechanism, an assurance level or a purpose (`--allow-purpose`) |
| **Decision log** | `--decision-log` appends one JSON line per decision: metadata and counts per class, never content, values or offsets |
| **OPP Model** | A small model for names, addresses and topics in free text, downloaded from Hugging Face on first use and applied by `generate`; see [OPP Model](../model/index.md) |

## Install

```bash
pip install "open-privacy-protocol-engine[server,mcp]"
```

This installs the engine from PyPI, which implements specification 0.2, with the OPP Model runtime.
The first `opp-engine scan` downloads OPP Model (about 40 MB) from Hugging Face; `opp-engine model pull`
does it ahead of time and `OPP_MODEL=off` skips it.

## Scan, review, serve

```bash
opp-engine scan postgres://reader@db/crm ./exports https://intranet/handbook --org "Acme"
opp-engine generate                 # writes acme.opp.yaml out of everything scanned
opp-engine view                     # review it in the browser, mark entries certified, then
opp-engine check acme.opp.yaml --dest external_ai "Email jane@example.com about CU-123456"
opp-engine serve acme.opp.yaml --mcp
```

Use a read-only database account. The engine asks for the password and does not store it; only the
host and database name are kept. Each later `opp-engine scan SOURCE` adds to the scan, `opp-engine sources`
lists what it covers and `opp-engine remove ID` takes a source out; `opp-engine generate` then writes the model again. See [Data sources](data-sources.md).

## Protection-aware checks (specification 0.2)

Give the engine a destination registry and it resolves the service and its mode itself. A caller names a
registry id and a mode. It cannot describe a mode or grant itself a purpose.

```bash
opp-engine serve acme.opp.yaml --http 127.0.0.1:8765 \
    --destinations acme.destinations.yaml --allow-purpose medical_analysis --decision-log decisions.jsonl
```

- **Obligations are part of the answer.** `allow` with `enforce_mode` means "only through this mode". A
  caller that does not send `obligations_supported: true` gets `review` instead of a conditional `allow`.
- **Check the output too.** An answer that came back over an encrypted route is plaintext again. Check it
  against where it goes next (`"stage": "output"`, or `"tool_call"` for an agent's next call).
- **Evidence expires.** A mode whose approval or attestation has expired no longer satisfies a rule.
- **A purpose must be declared and authorised.** `--allow-purpose` accepts only purposes listed in the
  model's `purposes`. A purpose a caller states without that authorisation is reported as `asserted` and
  grants nothing.

See [Connecting agents](agents.md) for the request and response fields.

## What the engine does not do

- **It does not enforce.** The engine decides. A gateway, a proxy or the application that sends the content
  has to act on the decision. A check that an agent may skip is advice.
- **No per-caller identity.** A purpose is authorised per engine instance, for all of its callers. Run one
  instance per trust domain.
- **No cryptographic verification of evidence.** The engine records the evidence a mode lists and checks
  its expiry dates. It does not verify an attestation or a client build. The assurance level is the one
  the registry's author declared, lowered when its evidence has expired.
- **Decisions are not signed.** A decision is a record with digests of the content, the model and the
  registry. Protecting the log against changes is up to whoever keeps it.
- **Pseudonyms are not stored.** Substitutes are consistent within one check. The mapping is neither kept
  nor returned, so restoring original values is the caller's job.
- **Generalization is simple.** A date of birth is reduced to its year; other generalized values are
  replaced by a typed placeholder such as `[ADDRESS]`.
- **No hosted service.** You run the engine yourself, next to the agent.
- **A clean result is not proof.** It means the detectors found nothing.

## Docker

From a checkout of the engine repository:

```bash
docker build -t opp-engine .
docker run --rm -p 8765:8765 -v "$PWD/acme.opp.yaml:/model.opp.yaml" -e OPP_TOKEN=change-me opp-engine
```

Source and issues: [open-privacy-protocol-engine](https://github.com/kannancet/open-privacy-protocol-engine).
