"""Source of the hand-written website pages. Run once to (re)write website/docs/*.md:
    python website/pages.py
Kept as one file so the pages share wording and links."""
from pathlib import Path

DOCS = Path(__file__).resolve().parent / "docs"
GH = "https://github.com/kannancet/open-privacy-protocol"
ENGINE = "https://github.com/kannancet/open-privacy-protocol-engine"
MODEL = "https://github.com/kannancet/open-privacy-protocol-model"
PYTHON = GH.rsplit("/", 1)[0] + "/opp-python"
JS = GH.rsplit("/", 1)[0] + "/opp-js"
REPO = Path(__file__).resolve().parent.parent


def _count(path, key):
    """Entries of a root list in a YAML file of this repository, counted without a YAML parser."""
    import re as _re
    text = (REPO / path).read_text()
    block = text.split(f"\n{key}:\n", 1)[1]
    block = _re.split(r"\n(?=[a-z_]+:)", block, maxsplit=1)[0]
    return len(_re.findall(r"^(?:  )?- (?:\{ ?)?id: ", block, flags=_re.M))


def _catalog_count():
    import re as _re
    text = (Path(__file__).resolve().parent.parent / "catalog" / "baseline.catalog.yaml").read_text()
    return len(_re.findall(r"^  - id: ", text.split("\nclasses:\n", 1)[1], flags=_re.M))


CATALOG_COUNT = _catalog_count()
GROUP_COUNT = _count("catalog/baseline.catalog.yaml", "groups")
LAW_COUNT = _count("catalog/baseline.catalog.yaml", "references")
PRESET_COUNT = _count("presets/industries.preset.yaml", "presets")

PAGES = {}

PAGES["index.md"] = """---
template: home.html
title: Open Privacy Protocol
hide: [navigation, toc, footer]
---
"""

PAGES["get-started/index.md"] = f"""---
title: Get started
description: "Install OPP Engine, generate a privacy model from your own data, and let AI agents check content before they share it, in about ten minutes."
---

# Get started

In about ten minutes you will install OPP Engine, generate a privacy model from your own data, and see an agent
get a verdict before it shares something. Everything runs on your machine; no data leaves it.

**You need:** Python 3.10 or newer, and a database, a folder of files or a few documents to point at.
No data of your own yet? Step 2 shows how to try it on sample data.

## 1. Install the engine

```bash
pip install "open-privacy-protocol-engine[server,mcp] @ git+{ENGINE}"
opp-engine --version
```

This installs the engine's main branch (`0.2.0a1`), which implements specification 0.2. PyPI currently
carries engine `0.1.0a1`, which predates the destination registry, purposes, obligations and the decision
record. It also installs the `opp` package and its command-line validator. For other data sources add extras:
`[postgres]`, `[mysql]`, `[mongodb]`, `[documents]` (PDF, Word), `[parquet]`. See
[Connecting data sources](../engine/data-sources.md).

## 2. Generate your privacy model

Point the engine at one or more sources. It samples values in memory, classifies every field and document
against the {CATALOG_COUNT}-class catalog, and writes two files:

```bash
opp-engine generate postgresql://readonly@localhost/crm ./exports \\
    --name acme --org "Acme" -o acme.opp.yaml --report review.md
```

- `acme.opp.yaml` is your privacy model. No data value is ever written into it.
- `review.md` lists what was found, with evidence, for a person to check.

No data at hand? Download the [example model]({GH}/blob/main/examples/northwind-coaching.opp.yaml) and use it in the next steps.

## 3. Review and validate

Open `review.md`, correct anything wrong in `acme.opp.yaml`, and mark entries you agree with `certified`.
Then add what only your company knows, for example that revenue is restricted or what your client IDs look like
([Customize for your company](customize.md)). Check the file:

```bash
opp validate acme.opp.yaml
```

## 4. Check content before it is shared

```bash
opp-engine check acme.opp.yaml --dest external_ai "Email jane@example.com about CU-123456"
```

You get a verdict (`allow`, `generalize`, `pseudonymize`, `redact`, `review` or `block`), every finding with
its reason and the rule that produced it, a safe version of the text to send instead, and a decision
record: an id and an expiry time, the destination and how it processes content, digests of the content and
the model, the rules that applied and any obligations. There is no safe version when the verdict is `block`
or `review`. The verdict is a decision, not an action: your code or gateway has to act on it.

## 5. Connect your agents

```bash
opp-engine serve acme.opp.yaml --mcp                         # Claude, Cursor and any MCP client
opp-engine serve acme.opp.yaml --http 127.0.0.1:8765         # REST API for your own code
```

Call it from your code with the SDKs:

=== "Python"

    ```python
    # pip install open-privacy-protocol
    from opp.client import EngineClient

    r = EngineClient("http://127.0.0.1:8765").check(text, destination="external_ai")
    if r["verdict"] not in ("block", "review"):
        send(r["safe_content"])
    ```

=== "TypeScript"

    ```ts
    // npm install open-privacy-protocol
    import {{ EngineClient }} from "open-privacy-protocol";

    const r = await new EngineClient("http://127.0.0.1:8765").check(text, "external_ai");
    if (r.verdict !== "block" && r.verdict !== "review") await send(r.safe_content);
    ```

Both clients tell the engine that the caller handles obligations. When `decision.obligations` is not
empty, fulfil each one before sending, or do not send. Read them with `opp.client.obligations(r)` in Python
or `mustEnforce(r)` in TypeScript.

## 6. Add how each destination processes content

A rule can depend on how a destination processes content: an ordinary API, a confidential enclave,
encrypted computation or a local model. Describe your services in a destination registry, declare the
purposes your rules name in the model's `purposes`, and start the engine with both:

```bash
opp-engine serve acme.opp.yaml --http 127.0.0.1:8765 \\
    --destinations acme.destinations.yaml --allow-purpose medical_analysis --decision-log decisions.jsonl
```

The [example registry]({GH}/blob/main/examples/northwind.destinations.yaml) is a starting point. See
[Core concepts](concepts.md#destination-registry-and-mechanisms) for the registry, conditional rules,
obligations and the decision record.

## Next steps

<div class="grid cards" markdown>

- **[Core concepts](concepts.md)**: classes, sensitivity, handling, destinations, rules, the destination registry and decisions.
- **[Customize for your company](customize.md)**: your own confidential data, field names and ID formats.
- **[Connecting agents](../engine/agents.md)**: MCP tools, the REST API and agent instructions.
- **[Specification](../spec/index.md)**: the normative text, for tool builders.

</div>
"""

PAGES["get-started/concepts.md"] = """---
title: Core concepts
---

# Core concepts

OPP is small on purpose. It is the privacy context layer for AI: it says what is private, where it may
go, how it must be protected there and for which purpose, whatever technology protects it. A handful of
ideas cover the whole standard.

## Four documents and a decision

| Document | What it holds | Typical file |
|---|---|---|
| **Catalog** | The shared vocabulary of classes: personal data, personal financial data, special-category data, credentials, business-confidential information and national identifiers | `baseline.catalog.yaml` |
| **Privacy model** | One organization's representation: where its private data lives, its own concepts, identifier formats and terms, and its sharing rules | `acme.opp.yaml` |
| **Presets** | Starting points by industry, matched by NAICS 2022 code | `industries.preset.yaml` |
| **Destination registry** | The actual services behind the destination categories, how each one processes content, and the evidence for each claim | `acme.destinations.yaml` |

Every document is a single YAML or JSON object with an `opp` field holding the specification version.
People or generators write these four. The privacy model describes an organization; the registry describes
one deployment, so the two are kept apart. A query engine answers with a fifth kind, the **decision**
(below).

## Classes and concepts

A **class** is a kind of private or confidential content defined in a catalog, such as
`personal.email`, `special.health` or `confidential.financial`. Each class has a default
sensitivity, a default handling and, where a law or standard names it, references to those provisions.

Organizations can also make any catalog class stricter company-wide, and give it their own field names and\nphrases, with a **classification setting**; see [Customize for your company](customize.md).\n\nA **concept** is an organization's own confidential topic, such as *coachee session notes* or *pricing
exceptions*. A concept extends a class, can only make it stricter, and carries cue phrases and a
description that detectors use to recognize it.

## Sensitivity

Four ordered levels: `public` < `internal` < `confidential` < `restricted`.

## Handling and actions

Handling says how content is made safe when it may be shared at all: `allow`, `generalize`,
`pseudonymize`, `redact` or `block`. The result of a check is one **action**, ordered from least to
most protective:

`allow` < `generalize` < `pseudonymize` < `redact` < `review` < `block`

## Destinations and rules

Content goes to one of four **destinations**: `internal`, `partner`, `external_ai` or `public`. A
**rules** matrix maps sensitivity × destination to an action, and overrides make exceptions for one
class, concept or dataset. When several entries apply to the same content, the strictest action wins.

| Sensitivity | internal | partner | external_ai | public |
|---|---|---|---|---|
| `public` | allow | allow | allow | allow |
| `internal` | allow | allow | allow | review |
| `confidential` | allow | handling | handling | block |
| `restricted` | handling | block | block | block |

## Destination registry and mechanisms

A destination category says what kind of party receives content. It does not say how that party
processes it. A **destination registry** is a separate document that lists the actual services behind
the categories and the **modes** each one offers. Every mode states a **mechanism**:

| Mechanism | Who can read the content while it is processed |
|---|---|
| `plaintext` | The operator of the service |
| `tee` | Only code inside attested hardware (a trusted execution environment) |
| `fhe` | Not the service: it computes on ciphertext and holds no decryption key (fully homomorphic encryption) |
| `mpc` | No single party (multi-party computation) |
| `local` | The organization itself, on a model or system it runs |

A mode also records who holds the keys, who has plaintext access, how long content is retained, an
optional region, and an **assurance** level: `asserted` (the provider says so), `approved` (the
organization reviewed the claim and recorded an approval, a contract or an audit report) or `verified`
(the claim was checked technically, for example with an attestation). An `asserted` claim never
satisfies a rule, and evidence that has expired no longer counts.

A request names either a category or a registry id. A category alone means an ordinary `plaintext`
service with `asserted` assurance. A query engine resolves the destination and its mode from its own
registry and does not accept a description of the mode from the caller. A model run by a third party is
`external_ai` whatever its mode: an enclave or a contract gives the registry entry a better mode, not
another category.

The assurance level is a recorded claim with its evidence. The standard does not check an attestation
itself; whoever writes the registry does, and an implementation may. The reference engine checks that
evidence is listed and has not expired.

The mechanism says who can read content while it is processed. It does not say whether the processing
is permitted. That is what rules are for.

## Conditional overrides

Since 0.2 an override can carry conditions:

- `purpose`: the override applies only to requests made for this named use.
- `requires`: the override applies only when the mode used meets a requirement.
- `obligations`: what the sender must do when the override applies.
- `on_unmet`: the action when the requirement is not met: `block` (the default), `review` or `fall_through`.

```yaml
purposes:
  - {id: medical_analysis, label: Clinical analysis of patient records}

rules:
  overrides:
    - id: health-private-compute
      target: special.health
      destination: external_ai
      purpose: medical_analysis
      requires:
        any_of:
          - {mechanism: fhe, key_custody: client, plaintext_access: none}
          - {mechanism: tee, assurance: verified, regions: [eu]}
      action: allow
      obligations: [enforce_mode, no_plaintext_fallback, check_output, record_decision]
      reason: Approved by the data protection officer for clinical analysis on protected compute.
```

Read it as: health data may go to an external AI service for clinical analysis, but only through
encrypted computation with client-held keys or through a verified enclave in the EU. Through an
ordinary API, for another purpose, or once the evidence has expired, the answer is `block`.

Three things hold for every model. The first applicable override wins. A conditional override never
lifts an unconditional `block`. A requirement that is not met never results in the override's action.
A caller may state a purpose, but the override applies only when the engine's own configuration
authorizes that caller for it. A model that uses these fields declares `opp: "0.2"` or later.

## Decisions and obligations

A query engine answers a check with a **decision**. Besides the verdict and the findings, it records
the destination and mode that were used, the purpose and whether it was authorized or only asserted,
the rules that applied, the evidence the mode's assurance rests on, digests of the content, the model
and the registry, and the time window in which it may be acted on. A decision holds no data value, so
it can be kept as an audit record. It applies only to that content, that destination and that mode,
until it expires. The specification does not define a signature for decisions.

A decision also states the `stage` of the check: `input`, `output` or `tool_call`. Checking a model's
answer, or a tool call an agent is about to make, is the same operation as checking a prompt: a check of
that content against the destination it is about to go to.

A decision can carry **obligations** for the party that sends the content:

| Obligation | The sender must |
|---|---|
| `enforce_mode` | Send the content only through the destination and mode named in the decision |
| `no_plaintext_fallback` | Not send if that mode is unavailable, and ask for a new decision |
| `check_output` | Ask for a decision on the result before it goes to any further destination |
| `record_decision` | Keep the decision, without data values, where it can be audited |
| `human_approval` | Have a person approve this request before it is sent |

When a decision carries obligations and the caller has not declared that it handles them, the engine
answers `review` in place of a less strict verdict.

## Decision point and enforcement point

The specification names two roles. A **decision point** is the query engine: it applies the rules and
returns a decision. An **enforcement point** is whatever sends the content: a gateway, a proxy, an
application or an agent runtime. It sends content only as the decision allows, applies the
transformation the action names, and fulfills every obligation before sending. A check that an agent
may skip is advice, not enforcement.

## Conformance

The repository's `conformance/` directory fixes the expected answers: one privacy model, one destination
registry, a list of cases with the expected action, rule and obligations, and documents that must be
rejected. A query engine conforms when it returns the expected answer for every case and rejects every
invalid document. A clean result means the engine's detectors found nothing. It is not proof that the
content holds nothing sensitive.

## Evidence and status

Every classification records its **evidence** (a column-name hint, the share of sampled values that
matched a pattern, a detector) and a **status**: `proposed` by a generator or `certified` by a person.
Generators keep certified entries on every later run.
"""

PAGES["get-started/first-model.md"] = f"""---
title: Your first privacy model
---

# Your first privacy model

This walkthrough builds a small privacy model by hand. A generator such as
[OPP Engine](../engine/index.md) writes the same document automatically; knowing its parts makes the
generated draft easy to review.

## Header

```yaml
opp: "0.1.0.dev0"
name: acme
organization: Acme Ltd
catalog: {{name: baseline, version: "0.1.0"}}
```

## Sources, datasets and fields

Describe where private data lives. Locators identify a source without credentials.

```yaml
sources:
  - id: crm
    type: database
    locator: postgresql://crm.internal/crm
    datasets:
      - name: public.customers
        type: table
        fields:
          - name: email
            classes:
              - {{class: personal.email, confidence: 0.99, status: certified}}
          - name: notes
            classes:
              - {{class: org.account_notes, confidence: 0.8, status: proposed}}
```

## Concepts

Add the organization's own confidential topics. A concept extends a catalog class.

```yaml
concepts:
  - id: org.account_notes
    label: Account notes
    description: Notes account managers write about a named customer's plans and problems.
    extends: confidential.people
    sensitivity: restricted
    cues: [renewal risk, escalation, churn]
    status: certified
```

## Identifiers and terms

```yaml
identifiers:
  - {{id: customer_id, label: Customer ID, class: personal.record_identifier, pattern: "CU-[0-9]{{6}}", status: certified}}

terms:
  - {{term: Project Juniper, class: confidential.product, status: certified}}
```

## Rules

Start from the default matrix and add only the exceptions you need. The concept above is restricted
and extends a class whose handling is `block`, so by default it is blocked for every destination. This
override lets it be shared inside the organization in pseudonymized form.

```yaml
rules:
  overrides:
    - target: org.account_notes
      destination: internal
      action: pseudonymize
      reason: Notes are shared internally with the customer's name replaced.
```

An override can also carry conditions: a purpose, a requirement on how the destination processes the
content, and obligations for the sender. See [Conditional overrides](concepts.md#conditional-overrides).
A model that uses them declares `opp: "0.2.0.dev0"`. This walkthrough uses none of the newer fields, so it
is valid as written.

## Validate

```bash
opp validate acme.opp.yaml
```

The complete annotated example is
[`examples/northwind-coaching.opp.yaml`]({GH}/blob/main/examples/northwind-coaching.opp.yaml).
"""

PAGES["get-started/customize.md"] = '---\ntitle: Customize for your company\ndescription: "Define your company\'s own confidential data in an Open Privacy Protocol privacy model: make catalog classes stricter, add your own field names and phrases, and define custom concepts, identifiers and terms."\n---\n\n# Customize for your company\n\nThe baseline catalog covers the data most organizations hold. Every company also has data that matters more to\nit than to others, under names only it uses. A listed company treats revenue as inside information before results\nday; a law firm\'s matter numbers look like nothing to a generic filter; a codename means nothing outside the\nbuilding. OPP gives you five ways to say so in your privacy model.\n\n| You want to | Use | Example |\n|---|---|---|\n| Make a catalog class stricter, or give it your own field names and phrases | `classifications` | Revenue is restricted, and lives in `net_sales` |\n| Define a confidential topic the catalog does not have | `concepts` | Pricing exceptions agreed with key accounts |\n| Teach tools your identifier formats | `identifiers` | Matter numbers like `M-2026-0042` |\n| Mark a word as confidential in itself | `terms` | `Project Juniper` |\n| Say what one field holds, or set its level | `sources` → `fields` | `crm.accounts.arr` is revenue, restricted |\n\nNothing here can lower the protection the catalog gives a class. To share something more freely with one\ndestination, add a [rule override](../spec/index.md#5-rules) with a reason. Since 0.2 an override can also be conditional: it applies only for a named purpose, or only when the destination processes the content in a required way, such as inside a verified enclave. See [Conditional overrides](concepts.md#conditional-overrides).\n\n## 1. Reclassify a catalog class: revenue as restricted\n\nBy default `confidential.revenue` is *confidential*: shared inside the company, handled (blocked) for external AI.\nIf revenue is inside information for you, raise it company-wide and tell tools what your people call it:\n\n```yaml\nclassifications:\n  - class: confidential.revenue\n    sensitivity: restricted        # was: confidential\n    handling: block\n    name_hints: [net_sales, gross_bookings, monthly_bookings]   # your column names\n    cues: [bookings number, quarterly sales]                    # your phrases\n    reason: Revenue is inside information until results are published.\n    status: certified\n```\n\nWhat changes:\n\n- Every field, concept and finding of class `confidential.revenue` is now restricted. With the default rules,\n  restricted content is blocked for partners, external AI and the public, and handled (here: blocked) internally.\n- OPP Engine tags columns named `net_sales` or `gross_bookings` as revenue when it generates or refreshes the model.\n- A prompt that says "the bookings number for Q3" is caught at check time.\n\nThe same works for any class: `personal.gender` as restricted in an HR context, `confidential.source_code` with\nyour repository names, `personal.travel` for an executive-protection team.\n\n## 2. Add a concept the catalog does not have\n\nA concept is a confidential topic in your own words. It extends the closest catalog class and can only be stricter.\n\n```yaml\nconcepts:\n  - id: org.pricing_exceptions\n    label: Pricing exceptions\n    description: Discounts and custom prices agreed with individual enterprise clients outside the price list.\n    extends: confidential.pricing\n    sensitivity: restricted\n    name_hints: [special_discount_pct, custom_price]   # fields that hold it\n    cues: [special discount, custom price]             # phrases that reveal it\n    status: certified\n```\n\nWith an [OPP Model](../model/index.md) release loaded, the engine can also match the concept by meaning, using its description. The model is pre-release, and this matching is used only when a release marks it ready.\n\n## 3. Identifiers and terms\n\n```yaml\nidentifiers:\n  - {id: matter, label: Matter number, class: personal.record_identifier, pattern: "M-[0-9]{4}-[0-9]{4}", status: certified}\n\nterms:\n  - {term: Project Juniper, class: confidential.deals, status: certified}\n```\n\n## 4. A single field\n\n```yaml\nsources:\n  - id: crm\n    type: database\n    locator: postgresql://db.internal/crm\n    datasets:\n      - name: accounts\n        type: table\n        fields:\n          - name: arr\n            classes: [{class: confidential.revenue, confidence: 1.0, status: certified}]\n            sensitivity: restricted\n```\n\n## Workflow\n\n1. Run `opp-engine generate` on your sources to get a draft.\n2. Add `classifications`, `concepts`, `identifiers` and `terms` for what only your company knows.\n3. Run `opp-engine generate ... --merge acme.opp.yaml` again: your additions are kept and used to classify new\n   fields, and certified entries are never overwritten.\n4. Validate with `opp validate acme.opp.yaml` and commit the file.\n\nFull definitions: [specification, sections 4.5 to 4.10](../spec/index.md#49-classification-setting).\n'

PAGES["schemas.md"] = f"""---
title: JSON Schemas
---

# JSON Schemas

Each document kind has a JSON Schema (draft 2020-12): the four kinds that people or generators write, and
the decision a query engine returns. The schemas are published at stable URLs, so editors and validators
can fetch them directly.

| Document | Schema URL |
|---|---|
| Privacy model | [`/schema/0.2/model.schema.json`](/schema/0.2/model.schema.json) |
| Catalog | [`/schema/0.2/catalog.schema.json`](/schema/0.2/catalog.schema.json) |
| Presets | [`/schema/0.2/presets.schema.json`](/schema/0.2/presets.schema.json) |
| Destination registry | [`/schema/0.2/destinations.schema.json`](/schema/0.2/destinations.schema.json) |
| Decision | [`/schema/0.2/decision.schema.json`](/schema/0.2/decision.schema.json) |

The same files are also served under `/schema/0.1/`, so existing links keep working. A document written
for 0.1 is valid against the 0.2 schemas unchanged.

## Editor support

Add a modeline to the top of a YAML document to get completion and validation in editors that use
the YAML language server:

```yaml
# yaml-language-server: $schema=https://openprivacyprotocol.com/schema/0.2/model.schema.json
opp: "0.2.0.dev0"
```

## Validate from code

```python
import opp
errors = opp.validate("acme.opp.yaml")     # [] when the document conforms
```

The schemas are sources of truth for structure; the [specification](spec/index.md) adds the rules a
schema cannot express, such as class resolution, the strictest-action order and the order in which
overrides are applied.
Source: [`schema/`]({GH}/tree/main/schema).
"""

PAGES["engine/index.md"] = f"""---
title: OPP Engine
---

# OPP Engine

OPP Engine is the reference generator and query engine of the Open Privacy Protocol. It connects to an
organization's sources, writes a draft privacy model, and answers agents' checks with a decision before
they share content. In the specification's terms it is a *decision point*: it says what is allowed and
under which conditions. It does not send, encrypt or block anything itself.

```
 databases, files,       opp-engine generate       acme.opp.yaml       opp-engine serve       agents
 documents, web pages  ───────────────────────►   (review, certify)  ──────────────────────►  (MCP / HTTP)
```

**No data value is ever written into the model, the review report or the logs.** Sampled values stay
in memory, and the engine needs no network access of its own.

## Capabilities

| | |
|---|---|
| **Connectors** | Any SQLAlchemy database URL (PostgreSQL, MySQL, SQL Server, Oracle, SQLite, Snowflake, BigQuery and others with their drivers); MongoDB and MongoDB Atlas, nested fields included; CSV, TSV, JSON, JSON Lines and Parquet files; text, Markdown, HTML, PDF and Word documents; folders and web pages |
| **Generator** | Classifies every column from its name and sampled values, finds topics in text and documents, and infers identifier formats. Each entry carries evidence and starts `proposed` |
| **Industry presets** | `--industry 622110` or `--industry healthcare` lists the classes that industry usually holds and were not found |
| **Hygiene** | Removes cues, terms and patterns that would match ordinary text, and reports them |
| **Review report** | A Markdown report of what to check; certified entries survive the next run (`--merge`) |
| **Query engine** | `check`, `explain`, `list_classes` and `list_destinations`, served over MCP or a REST API. Every `check` returns a verdict, the findings with the rule behind each, safe content and a decision record |
| **Protection-aware checks** | With a destination registry (`--destinations`), a check names a registered service and its mode, and a rule can require a mechanism, an assurance level or a purpose (`--allow-purpose`) |
| **Decision log** | `--decision-log` appends one JSON line per decision: metadata and counts per class, never content, values or offsets |
| **OPP Model** | Optional and pre-release: a small model for names, addresses and topics in free text. No release is published yet; see [OPP Model](../model/index.md) |

## Install

```bash
pip install "open-privacy-protocol-engine[server,mcp,documents] @ git+{ENGINE}"
```

This installs the main branch (`0.2.0a1`), which implements specification 0.2. PyPI currently carries
`0.1.0a1`, which predates the destination registry, purposes, obligations and the decision record. The
`[model]` extra adds the runtime that loads an OPP Model release; no release is published yet.

## Generate, review, serve

```bash
opp-engine generate postgresql://readonly@db/crm ./exports https://intranet/handbook \\
    --name acme --org "Acme" --industry 541511 -o acme.opp.yaml --report review.md
# review review.md, mark entries certified, then
opp-engine check acme.opp.yaml --dest external_ai "Email jane@example.com about CU-123456"
opp-engine serve acme.opp.yaml --mcp
```

Use a read-only database account. Connection strings are never written into the model; only the
host and database name are kept.

## Protection-aware checks (specification 0.2)

Give the engine a destination registry and it resolves the service and its mode itself. A caller names a
registry id and a mode. It cannot describe a mode or grant itself a purpose.

```bash
opp-engine serve acme.opp.yaml --http 127.0.0.1:8765 \\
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

Source and issues: [open-privacy-protocol-engine]({ENGINE}).
"""

PAGES["engine/agents.md"] = """---
title: Connecting agents
---

# Connecting agents

The query engine answers one question before an agent shares data: *may this go there, under which
conditions, and what in it is confidential?*

## MCP

```json
{
  "mcpServers": {
    "opp": {
      "command": "opp-engine",
      "args": ["serve", "/path/to/acme.opp.yaml", "--mcp"]
    }
  }
}
```

| Tool | Arguments | Returns |
|---|---|---|
| `check` | `content` (text, a record or a list of records), `destination` (`internal`, `partner`, `external_ai`, `public`, or an id listed by `list_destinations`), optional `dataset`, `mode`, `purpose`, `stage` (`input`, `output`, `tool_call`), `obligations_supported` | `verdict`, `summary`, `findings` (class, sensitivity, action, rule, reason, offsets or field), `safe_content`, `decision` (id, time and expiry, stage, destination with mode, mechanism and assurance, purpose and whether it was authorised, digests of the model, the registry and the content, rules, obligations, evidence references, detectors) |
| `list_destinations` | none | the registered services, their modes (`plaintext`, `tee`, `fhe`, `mpc`, `local`) and the assurance of each |
| `explain` | `query`: a field, table, identifier value, term, class or concept | what the model records about it, with the action for each destination |
| `list_classes` | optional `group` | the classes and concepts the organization tracks |

`safe_content` is empty when the verdict is `block` or `review`. Findings carry offsets or field names,
never the values themselves.

Add to the agent's instructions:

> Before sending data outside the system it came from, call `check`. Send `safe_content` instead of
> the original. If the verdict is `block` or `review`, do not send, and say why. If
> `decision.obligations` is not empty, fulfil each one or do not send. Before passing an answer or a
> tool result on, call `check` on it with the destination it is going to.

## REST API

```bash
OPP_TOKEN=change-me opp-engine serve acme.opp.yaml --http 127.0.0.1:8765
curl -s -H "Authorization: Bearer change-me" -H 'content-type: application/json' \\
  -d '{"content": "Email jane@example.com about CU-123456", "destination": "external_ai"}' \\
  http://127.0.0.1:8765/v1/check
```

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/v1/check` | Verdict, findings, safe content and the decision for text or records |
| `POST` | `/v1/explain` | what the model records about a field, value, class or concept (`{"query": ...}`). `GET /v1/explain?q=` still works, but puts the value you ask about in the URL |
| `GET` | `/v1/destinations` | The destination registry, when one is loaded |
| `GET` | `/v1/classes` | Classes and concepts in use (`?group=` to filter) |
| `GET` | `/v1/model` | The loaded privacy model |
| `GET` | `/healthz` | Liveness |

## Registry destinations, purposes and obligations

Specification 0.2 adds destination registries, purposes and decisions with obligations; see
[Core concepts](../get-started/concepts.md#destination-registry-and-mechanisms). Start the engine with
a registry and the purposes its callers are authorised for:

```bash
opp-engine serve acme.opp.yaml --http 127.0.0.1:8765 \\
    --destinations acme.destinations.yaml --allow-purpose medical_analysis --decision-log decisions.jsonl
```

A request then names a registry id and one of its modes:

```bash
curl -s -H "Authorization: Bearer $OPP_TOKEN" -H 'content-type: application/json' \\
  -d '{"content": "Summarise the oncology file.", "destination": "hosted-llm", "mode": "confidential",
       "purpose": "medical_analysis", "obligations_supported": true}' \\
  http://127.0.0.1:8765/v1/check
```

- The engine resolves the mode from its own registry. A caller cannot describe a mode. A bare category
  means an ordinary plaintext service with `asserted` assurance.
- A stated purpose counts only when the engine was started with `--allow-purpose` for it. The decision
  reports the purpose as `authorised` or `asserted`.
- Send `obligations_supported: true` only if the caller really fulfils obligations. Without it, a
  conditional `allow` is answered as `review`. The Python and JavaScript clients always send it, so code
  that uses them must read `decision.obligations` and fulfil each one before sending.
- To check a model's answer or a tool call, send it with `"stage": "output"` or `"stage": "tool_call"`
  and the destination it is about to go to.
- `--decision-log` appends one JSON line per decision, with counts per class and no content.

## Security defaults

- `serve --http` refuses an address other than loopback without a bearer token (`OPP_TOKEN`) unless you
  pass `--insecure`.
- `serve --mcp streamable-http` and `--mcp sse` have no caller authentication. They need `--insecure` and
  belong behind an authenticating proxy. `--mcp` over stdio is unaffected.
- The HTTP access log is off, so request lines are not written to disk.
- Purposes are authorised per engine instance. Per-caller identities are not implemented; run one
  instance per trust domain.

## Where to run it

Next to the agent: on the same machine or inside the organization's network. The content sent to
`check` is the data being checked, so the engine must never be a third-party cloud service. There is no
hosted OPP service.

## What checking does not do

An agent that asks gets a decision; an agent that does not ask gets nothing. An agent can skip the call,
and injected text can tell it to. The specification calls the engine a *decision point* and whatever
actually sends the content an *enforcement point*: a gateway, a proxy, an application or an agent
runtime. A check that an agent may skip is advice, not enforcement. Where a rule must hold, put the check
in a component the agent cannot bypass, such as a proxy that inspects AI traffic. It can use the same
privacy model. OPP Engine is a decision point only; it does not ship an enforcement point.

The engine also does not verify evidence cryptographically and does not sign decisions; see
[What the engine does not do](index.md#what-the-engine-does-not-do).
"""

PAGES["engine/detectors.md"] = f"""---
title: Detectors
---

# Detectors

Detectors find what is in the content. They do not decide what may happen to it; the privacy model's
rules do. Built-in rules find values with a fixed shape: emails, phone numbers, IBANs (mod-97 checked),
payment cards (Luhn checked), IP and MAC addresses, US social security numbers, API keys with known
prefixes, private keys, JSON web tokens and `key=value` secrets. Topic classes are found from the
catalog's cue phrases and the model's concept cues. The organization's own identifiers and terms are
matched from the privacy model.

Every decision lists the detectors that looked at the content and what each covers. A clean result means
those detectors found nothing. It is not proof that the content holds nothing sensitive.

## Custom detectors

Names, addresses, organizations and free-text meaning need a machine-learning model. Any object with
a `name` and a `find(text)` method that yields spans is a detector:

```python
from opp_engine.detect import RuleDetector, Span
from opp_engine.engine import Engine

class MyNer:
    name = "my-ner"
    def find(self, text):
        for start, end, label in my_model(text):          # label: PERSON, ADDRESS, ORG, ...
            yield Span(label, start, end, score=0.9, detector=self.name)

engine = Engine(model, detectors=[RuleDetector(), MyNer()])
```

Span types map to classes through the catalog's `hints.value_types`. The generator uses the same
detectors, so a model that finds names in prompts also finds name columns whose headers say nothing.
A detector that is unsure about a class can say so, and the engine then answers `review` for that class
where the rules would not simply allow it.

## OPP Model

[OPP Model](../model/index.md) is the project's reference detector. It is pre-release: no release is
published yet, and its scores have not been validated on human-reviewed text. Once a release exists, one
folder (`model.onnx`, `tokenizer.json`, `labels.json`) adds values in free text and topic probabilities
without cue words. Meaning-based matching of an organization's own concepts is used only when the
release marks it `ready`.

```bash
opp-engine serve acme.opp.yaml --mcp --opp-model ./opp-model-v1      # or OPP_MODEL=./opp-model-v1
```

Source: [`src/opp_engine/detect.py`]({ENGINE}/blob/main/src/opp_engine/detect.py).
"""

PAGES["model/index.md"] = """---
title: OPP Model
---

# OPP Model

OPP Model is the reference detector of the Open Privacy Protocol, in development. It is one small model,
meant to be used the same way by every organization: it finds private values in text, scores the OPP
topic classes, and produces a text vector for matching an organization's own concepts by meaning. It is
designed to run on an ordinary laptop CPU, so that text does not have to leave the machine to be
classified. The model detects. It does not decide: the rules of a privacy model turn its findings into
an action.

!!! warning "Pre-release: not published and not yet validated"
    No release of OPP Model can be downloaded. `opp-model-v1` has not been released, and the model
    repository is not public yet. The scores measured so far rest on labels made by generators and
    teacher models; no test text has been reviewed by a person yet. Human review of the test set is in
    progress. Until it is done, no accuracy figure for this model should be read as validated.
    [OPP Engine](../engine/index.md) works without the model, using its built-in rules.

## Outputs

One int8 ONNX file (opset 17). Inputs are only `input_ids` and `attention_mask`.

| Output | Shape | Meaning |
|---|---|---|
| `logits` | `[batch, seq, 17]` | BIO tags for 8 value types, each mapped to an OPP class |
| `category_logits` | `[batch, 15]` | 15 OPP topic classes: seven `confidential.*` classes and eight GDPR special categories `special.*` |
| `text_vec` | `[batch, 256]` | A text vector used to match an organization's own concepts by their description |

The 8 value types are names, organizations, addresses, locations, dates of birth, ID numbers, usernames
and secrets. Values with a fixed shape, such as emails, phone numbers, IBANs and card numbers, are left
to rule detectors. Concept matching through `text_vec` is used only when a release marks it `ready`;
otherwise its status is `experimental` and runtimes must not use it.

Nothing is trained per organization, and no organization's data is used for training.

## How it is built

- **Distilled from permissively licensed teachers**, all Apache 2.0, with a rule-based CPU teacher.
  Teachers whose training-data licences do not allow an Apache-licensed release stay off.
- **Synthetic data at the core**: generated text stratified over all 1,012 NAICS 2022 industry codes,
  the 15 OPP topic classes with look-alike negatives, and about 20,000 company-specific categories
  with near misses, in 7 languages.
- **Public datasets on top**, only where the licence allows commercial use.
- **Meant to be verifiable**: a release is to ship `verify.py`, a held-out test set with at least 200
  human-reviewed texts, and checksums, so that anyone can reproduce the reported scores on a CPU. That
  review has not been completed.

## Acceptance criteria

These are the targets a release has to meet before it is accepted. They are not measured results.

| Check | Target |
|---|---|
| Overall overlap recall | within 3 points of the best single teacher |
| Precision | ≥ 0.60 |
| Hard-negative texts with a false positive | ≤ 5% |
| `model.onnx` size | ≤ 60 MB |
| 512-token median latency, 4 CPU threads | ≤ 60 ms |
| Peak memory | < 500 MB |
| int8 / fp32 token agreement | ≥ 98% |

A release carries a manifest that states what the model covers and whether its scores rest on at least
200 human-reviewed texts. OPP Engine cites the model's id, version and digest in every decision. When
the model is unsure about a topic class, the engine answers `review` where the rules would not simply
allow that class.

The model design and the training pipeline are in the `open-privacy-protocol-model` repository, which is
not public yet. The code and weights are to be released under the Apache License 2.0.
"""

PAGES["ecosystem.md"] = f"""---
title: Ecosystem
---

# Ecosystem

OPP is useful in proportion to the number of tools that read it. This page lists implementations and
related standards. To add yours, open a pull request against
[`website/pages.py`]({GH}/blob/main/website/pages.py), which generates this page.

## Project implementations

| Project | Role | Status |
|---|---|---|
| [`opp` reference package]({GH}/tree/main/src/opp) | Reference loader, validator and rule resolution (`Model.decide`, `Destinations`), with the `opp` command line | Tracks the specification draft |
| [OPP for Python]({PYTHON}) | `pip install open-privacy-protocol`: the reference package plus a client for OPP Engine | Alpha on PyPI (`0.2.0a2`) |
| [OPP for JavaScript]({JS}) | `npm install open-privacy-protocol`: the same API for Node.js, Bun and Deno | Alpha on npm (`0.2.0-alpha.2`) |
| [OPP Engine]({ENGINE}) | Reference generator and query engine, a decision point served over MCP and HTTP | 0.2 on the main branch; PyPI carries `0.1.0a1` |
| [OPP Model](model/index.md) | Reference detector (ONNX) for private values and confidential topics | Pre-release; not published |

The project does not ship an enforcement point (a gateway or proxy that sends content only as a decision
allows) and does not run a hosted service. Both are open for others to build.

## Conformance

The [`conformance/`]({GH}/tree/main/conformance) directory holds the fixtures for query engines: one
privacy model, one destination registry, the expected action, rule and obligations for each case, and
documents that must be rejected. An engine that returns the expected answer for every case and rejects
every invalid document conforms to section 5 of the specification.

## Related standards

| Standard | Relation |
|---|---|
| Ossie semantic models | Ossie describes what data means; OPP describes what in it is private. A privacy model can point at Ossie fields or travel inside an Ossie document as an extension. |
| [Model Context Protocol](https://modelcontextprotocol.io/) | OPP Engine serves privacy models to agents as an MCP server. |
| [JSON Schema](https://json-schema.org/) | All OPP documents are defined by JSON Schemas (draft 2020-12). |
"""

PAGES["community.md"] = f"""---
title: Community
---

# Community

Open Privacy Protocol is developed in the open, under the Apache License 2.0. Everyone is welcome to
take part: privacy and legal specialists, data engineers, agent builders and tool vendors.

## Ways to contribute

- **Review the draft.** Read the [specification](spec/index.md) and open an issue for anything unclear,
  missing or wrong.
- **Extend the catalog.** Propose classes for your industry or jurisdiction, with their legal references.
- **Build an implementation.** Write a generator, a query engine, an enforcement point or a detector in
  your language of choice, and run it against the [conformance fixtures]({GH}/tree/main/conformance).
- **Share a privacy model.** Fictional but realistic examples help everyone test their tools.

## Repositories

One project, five repositories:

| Repository | Contents |
|---|---|
| [open-privacy-protocol]({GH}) | Specification, schemas, catalog, presets, conformance fixtures, reference validator and this website |
| [open-privacy-protocol-engine]({ENGINE}) | Generator and query engine |
| [opp-python]({PYTHON}) | Python SDK, published on PyPI as `open-privacy-protocol` |
| [opp-js]({JS}) | JavaScript and TypeScript SDK, published on npm as `open-privacy-protocol` |
| open-privacy-protocol-model | Reference detector model and its training pipeline. Pre-release; the repository is not public yet |

## How decisions are made

Changes to the standard start as an issue, are discussed until there is rough consensus, and land as
a pull request that updates the specification, schemas, catalog and examples together. While the
specification is below `1.0`, breaking changes are batched into the next minor version.


## Code of conduct and security

Participation follows the [Contributor Covenant]({GH}/blob/main/CODE_OF_CONDUCT.md). Report security
problems privately as described in [SECURITY.md]({GH}/blob/main/SECURITY.md).
"""

PAGES["faq.md"] = f"""---
title: FAQ
---

# Frequently asked questions

??? question "Is OPP a product?"
    No. OPP is an open specification under the Apache License 2.0. OPP Engine and the Python and
    JavaScript SDKs are reference tools under the same licence, and any vendor can build their own. OPP
    Model, the reference detector, is in development and not released yet. There is no hosted service:
    you run the tools yourself.

??? question "How is OPP different from a data catalog's PII tags?"
    Catalog tags usually say *whether* a column is personal data. OPP adds how sensitive it is, how it
    may be handled, where it may go, under which conditions and for which purpose, the organization's
    own confidential concepts and identifiers, the evidence behind each classification, and whether a
    person has certified it.

??? question "Does OPP replace data-loss prevention?"
    No. OPP is the shared description that DLP tools, proxies, agents and catalogs can all read, and the
    format of the decision they act on. Enforcement remains the job of those tools.

??? question "Does a check enforce anything?"
    No. A query engine is a decision point: it returns a verdict, the findings, a safe version of the
    content and any obligations. Whatever sends the content is the enforcement point, and it has to act
    on the decision. A check that an agent may skip is advice. Where a rule must hold, put the check in
    a gateway, a proxy or application code the agent cannot bypass.

??? question "Does any data leave my organization?"
    Not through OPP's tools. A conforming generator reads sample values only to classify them and never
    writes a value into a model, report or log. The query engine runs next to the agent, on your own
    machines, and a decision holds no data value.

??? question "How does OPP relate to Ossie semantic models?"
    Ossie standardizes what data means; OPP standardizes what in it is private. A privacy model can
    reference the fields of an Ossie semantic model, so organizations do not describe their data twice.

??? question "Which regulations does the catalog cover?"
    The baseline catalog's {CATALOG_COUNT} classes carry references to {LAW_COUNT} laws and standards,
    among them GDPR, UK GDPR, HIPAA, PCI DSS, the CCPA, GLBA, LGPD, PIPL and ISO 27001; see
    [Compliance coverage](compliance.md). A reference shows where a source names a class. It is a
    starting point, not legal advice, and using OPP does not by itself make an organization compliant.

??? question "Does OPP encrypt or protect data itself?"
    No. OPP says what may be used where, and under which conditions. Redaction, pseudonymization,
    encryption, trusted execution environments and local models are ways to meet a condition, and a rule
    can name any of them. Encryption and enclaves protect content while it is processed. They do not
    decide whether the use is permitted, for which purpose, or what happens to the result.

??? question "Does the reference engine verify attestations or sign decisions?"
    No. OPP Engine records the evidence a destination's mode lists and stops counting it once it has
    expired. It does not verify an attestation or a client build cryptographically, so whoever maintains
    the destination registry has to check the claim before recording it as `verified`. Decisions are
    not signed, and purposes are authorised per engine instance, not per caller.

??? question "Is OPP stable?"
    Not yet. The specification is a draft (`0.2.0.dev0`) and may change before `0.2.0`. The SDKs are
    alpha releases on PyPI (`0.2.0a2`) and npm (`0.2.0-alpha.2`). The engine that implements 0.2 is on
    its main branch; PyPI still carries engine `0.1.0a1`. OPP Model has not been released.
"""



def main():
    for rel, text in PAGES.items():
        p = DOCS / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
    print(f"wrote {len(PAGES)} pages")


if __name__ == "__main__":
    main()
