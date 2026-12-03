<p align="center">
  <a href="https://openprivacyprotocol.com/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="assets/brand/logo-transparent-white.png">
      <img src="assets/brand/logo-transparent-dark.png" alt="Open Privacy Protocol" width="440">
    </picture>
  </a>
</p>

<p align="center"><b>The privacy context layer for AI</b></p>

<p align="center">
  <a href="LICENSE"><img alt="License: Apache-2.0" src="https://img.shields.io/badge/license-Apache--2.0-5689F5?style=flat-square"></a>
  <a href="spec/spec.md"><img alt="Spec: 0.2.0.dev0 draft" src="https://img.shields.io/badge/spec-0.2.0.dev0%20draft-8964F4?style=flat-square"></a>
  <a href="schema/"><img alt="JSON Schema 2020-12" src="https://img.shields.io/badge/JSON%20Schema-2020--12-4C5FD7?style=flat-square"></a>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-0B1025?style=flat-square&logo=python&logoColor=white">
</p>

<p align="center">
  <a href="https://openprivacyprotocol.com/"><b>Website</b></a> ·
  <a href="spec/spec.md"><b>Specification</b></a> ·
  <a href="https://openprivacyprotocol.com/catalog/"><b>Catalog</b></a> ·
  <a href="https://github.com/kannancet/open-privacy-protocol-engine"><b>Engine</b></a> ·
  <a href="https://github.com/kannancet/open-privacy-protocol-model"><b>Model</b></a> ·
  <a href="CONTRIBUTING.md"><b>Contributing</b></a>
</p>


<!-- opp-nav:start -->
<p align="center">
  <a href="https://openprivacyprotocol.com/">openprivacyprotocol.com</a> &nbsp;·&nbsp; <a href="https://openprivacyprotocol.com/guide/"><b>Step-by-step guide</b></a> &nbsp;|&nbsp; <b>OPP Spec</b> &nbsp;·&nbsp; <a href="https://github.com/kannancet/open-privacy-protocol-engine">OPP Engine</a> &nbsp;·&nbsp; <a href="https://github.com/kannancet/open-privacy-protocol-model">OPP Model</a> &nbsp;·&nbsp; <a href="https://github.com/kannancet/opp-python">OPP for Python</a> &nbsp;·&nbsp; <a href="https://github.com/kannancet/opp-js">OPP for JavaScript</a>
</p>
<!-- opp-nav:end -->

---

**Open Privacy Protocol (OPP)** is the privacy context layer for AI: an open, vendor-neutral standard
that tells agents and tools what is private, where it may go, how it must be protected there and for
which purpose, whatever technology protects it. A YAML or JSON document, the
**privacy model**, describes what an organization treats as private or confidential, where that data
lives, and how it may be shared. Every agent, AI tool and data platform can read it *before* it
shares, instead of each tool guessing on its own.

OPP says what is allowed and under which conditions. It does not provide the protection itself:
redaction, pseudonymization, encryption, confidential hardware and local models are ways to meet a
condition, and a rule can name any of them.

> TLS gave every connection one shared protocol, so applications stopped inventing their own.
> OPP aims to be that kind of shared layer for privacy in the AI era: one representation that any
> tool can read, enforce and explain. The analogy stops there. OPP does not encrypt anything; it
> decides what may be used where.

## Start here

This repository holds the specification. To use OPP with your own data, you install OPP Engine, point it at your data, and serve the resulting privacy model to your agents. Follow the **[step-by-step guide](https://openprivacyprotocol.com/guide/)**; each step ends with a check that it worked.

| Step | |
|---|---|
| 1 | [Install](https://openprivacyprotocol.com/guide/install/) |
| 2 | [Connect your data](https://openprivacyprotocol.com/guide/connect/) |
| 3 | [Generate the privacy model](https://openprivacyprotocol.com/guide/generate/) |
| 4 | [Review and customize](https://openprivacyprotocol.com/guide/customize/) |
| 5 | [Test decisions](https://openprivacyprotocol.com/guide/test/) |
| 6 | [Serve to agents over MCP](https://openprivacyprotocol.com/guide/mcp/) |
| 7 | [Deploy as a service](https://openprivacyprotocol.com/guide/deploy/) |

New to the ideas? Read [Core concepts](https://openprivacyprotocol.com/get-started/concepts/). Want a five-minute try on example data first? See [Get started](https://openprivacyprotocol.com/get-started/).

## Why OPP

Agents now query databases, read documents and send text to cloud models on our behalf. None of
them knows what *this* organization considers confidential. That knowledge lives in people's
heads, in policies written in prose, and in scattered catalog tags, and every vendor encodes it
differently. Semantic standards describe what
data *means*; they carry at most a yes/no PII flag.

OPP fills that gap:

| Without a standard | With OPP |
|---|---|
| Each tool ships its own PII regexes and guesses | One catalog of 179 classes shared by every tool |
| "Confidential" is a word in a policy PDF | Sensitivity, handling and sharing rules are machine-readable |
| An organization's own secrets (project names, client IDs) are invisible | Concepts, identifier formats and terms are part of the model |
| Decisions are opaque | Every classification carries its evidence and review status |
| Encryption or an enclave is treated as the answer | A rule says whether the use is permitted, and can require either as a condition |
| Switching vendors means re-describing everything | Write once, enforce anywhere |

## How it works

```
   any source                       privacy model                       any agent
 ┌──────────────┐   generate    ┌───────────────────┐     serve     ┌──────────────┐
 │ databases    │ ────────────► │  acme.opp.yaml    │ ────────────► │ MCP / HTTP   │
 │ files, docs  │   (locally)   │  + baseline       │   (locally)   │ check,       │
 │ web pages    │               │    catalog        │               │ explain      │
 └──────────────┘               └───────────────────┘               └──────────────┘
    OPP Engine                       OPP Spec                           OPP Engine
       ▲ uses OPP Model                                                    ▲ uses OPP Model
```

1. **Describe.** A privacy model maps an organization's sources, datasets and fields to catalog
   classes, adds its own confidential concepts, identifier formats and terms, and sets sharing
   rules per destination.
2. **Generate.** [OPP Engine](https://github.com/kannancet/open-privacy-protocol-engine) builds a
   draft model from real sources on the organization's own machines. People review and certify it.
3. **Decide.** Before content is shared, the sender asks: *"I am about to send this to an external
   AI. May I?"* It gets a decision: a verdict (`allow`, `generalize`, `pseudonymize`, `redact`,
   `review` or `block`), the findings with their reasons, a version that is safe to send, and any
   obligations it must meet.
4. **Enforce.** Whatever sends the content acts on the decision and fulfills its obligations first.
   The reference engine decides; it does not enforce.

## Documents

People or generators write four kinds of document. A query engine answers with a fifth.

| Kind | Contents |
|---|---|
| **Catalog** | The shared vocabulary of classes, each with a default sensitivity and handling |
| **Privacy model** | One organization's sources, its own concepts, identifiers and terms, and its sharing rules |
| **Presets** | Starting points by industry |
| **Destination registry** | The actual services behind the destination categories, how each one processes content (`plaintext`, `tee`, `fhe`, `mpc` or `local`) and the evidence for each claim |
| **Decision** | A query engine's answer to one check: verdict, findings, rules, obligations and evidence, with no data value |

## Decision point and enforcement point

The specification names two roles ([section 8](spec/spec.md#8-conformance)):

- A **decision point** is a query engine. It applies the rules and returns a decision. A decision
  holds no data value, so it can be kept as a record.
- An **enforcement point** is whatever sends the content: a gateway, a proxy, an application or an
  agent runtime. It sends content only as the decision allows, applies the transformation the action
  names, and fulfills every obligation before sending.

A check that an agent may skip is advice, not enforcement. Where a rule must hold, the check belongs
in a component the agent cannot bypass.

The fixtures in [`conformance/`](conformance/) fix the expected answers. A query engine conforms when
it returns the expected action, rule and obligations for every case in `cases.json` and rejects every
document in `invalid/`.

## A privacy model at a glance

```yaml
opp: "0.2.0.dev0"
name: acme-coaching
organization: Acme Coaching (fictional)
catalog: {name: baseline, version: "0.1.0"}

sources:
  - id: crm
    type: database
    locator: postgresql://crm.internal/crm
    datasets:
      - name: public.coachees
        type: table
        fields:
          - name: email
            classes:
              - {class: personal.email, confidence: 0.99, status: certified}

concepts:                                   # the organization's own confidential topics
  - id: org.coachee_notes
    label: Coachee session notes
    description: Notes a coach writes about a named coachee's sessions and progress.
    extends: confidential.people
    sensitivity: restricted
    cues: [coaching session, next session]
    status: certified

identifiers:                                # its own ID formats
  - {id: coachee_id, label: Coachee ID, class: personal.record_identifier, pattern: "CE-[0-9]{6}", status: certified}

rules:                                      # who may see what
  overrides:
    - {target: org.coachee_notes, destination: internal, action: pseudonymize}
```

A complete, annotated example is in [`examples/`](examples/northwind-coaching.opp.yaml).

### Rules that depend on how content is processed

Since 0.2 an override can apply only for a named purpose, or only when the destination processes the
content in a required way, and it can carry obligations for the sender. From
[`conformance/model.opp.yaml`](conformance/model.opp.yaml):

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

Health data may go to an external AI service for clinical analysis, but only through encrypted
computation with client-held keys or through a verified enclave in the EU. Through an ordinary API,
for another purpose, or once the evidence has expired, the answer stays `block`. The services and how
they process content are described in a separate document, the destination registry; see
[`examples/northwind.destinations.yaml`](examples/northwind.destinations.yaml).

## What is in this repository

| Path | Contents |
|---|---|
| [`spec/spec.md`](spec/spec.md) | The specification (RFC 2119 language) |
| [`schema/`](schema/) | JSON Schemas for the four authored document kinds (catalog, privacy model, presets, destination registry) and the decision |
| [`catalog/baseline.catalog.yaml`](catalog/baseline.catalog.yaml) | 179 classes in 6 groups (personal, personal financial, special-category, credentials, business-confidential, national identifiers), with references to 30 privacy laws and security standards |
| [`presets/industries.preset.yaml`](presets/industries.preset.yaml) | Starting points for 15 industries, matched by NAICS 2022 code |
| [`examples/`](examples/) | An annotated example privacy model and destination registry |
| [`conformance/`](conformance/) | Fixtures for query engines: one model, one registry, the expected answer for each case, and documents that must be rejected |
| [`src/opp/`](src/opp/) | Reference implementation: loader, validator, rule resolution, `opp` CLI |
| [`docs/architecture.md`](docs/architecture.md) | Architecture and design rules |
| [`website/`](website/) | Source of [openprivacyprotocol.com](https://openprivacyprotocol.com/) |

## Quick start

```bash
pip install open-privacy-protocol          # or: npm install open-privacy-protocol

opp validate examples/northwind-coaching.opp.yaml     # validate any OPP document
opp classes --group special                          # browse the baseline catalog
```

```python
import opp

model = opp.Model("examples/northwind-coaching.opp.yaml")
model.action("personal.email", "external_ai")        # 'pseudonymize'
opp.strictest_action(["allow", "redact", "review"])  # 'review'
opp.preset_for_naics("622110")["id"]                 # 'healthcare'
```

## Design principles

- **OPP decides; it does not protect.** Redaction, encryption, confidential hardware and local
  processing are ways to meet a condition. A rule can name any of them.
- **Nothing leaves the organization.** Generators read sample values only to classify them and
  never write a value into a model, report or log.
- **The standard does not depend on the tools.** Any vendor can produce or consume a privacy model.
- **Explainable.** Every classification carries its evidence and a status, `proposed` or `certified`.
- **Stricter wins.** When several entries apply, the strictest sensitivity and action apply. A
  model can tighten the baseline catalog, never loosen it.
- **Interoperable.** A privacy model can point at the fields of an Ossie semantic model, or
  travel inside an Ossie document as an extension.

## Relation to Ossie

Ossie standardizes what data *means* (datasets, fields, metrics). OPP standardizes what in it is
*private*. The two are complementary: organizations that already maintain Ossie models add privacy
on top instead of describing their data twice ([spec section 6](spec/spec.md#6-ossie-interoperability)).

## Status and roadmap

OPP is a **draft** (`0.2.0.dev0`); documents and schemas may change before `0.2.0`.

- [x] Specification, schemas, baseline catalog and industry presets
- [x] Reference validator and rule resolution (Python)
- [x] Python and JavaScript SDKs, alpha releases on PyPI and npm ([opp-python](https://github.com/kannancet/opp-python), [opp-js](https://github.com/kannancet/opp-js))
- [x] Generator and query engine with MCP and HTTP servers; the 0.2 engine is on its main branch and not yet released on PyPI ([OPP Engine](https://github.com/kannancet/open-privacy-protocol-engine))
- [ ] OPP Model v1 release ([OPP Model](https://github.com/kannancet/open-privacy-protocol-model))
- [x] Conformance fixtures for query engines ([`conformance/`](conformance/))
- [ ] Conformance test suite for third-party generators and engines
- [ ] Per-caller identity, verification of attestation evidence and signed decisions in the reference engine
- [ ] `0.2.0`, after a public comment period on the draft


<!-- opp-project:start -->
## One project, five repositories

Open Privacy Protocol is developed as a set of repositories that version together. This repository is the standard. The engine reads and writes the documents it defines, and the model's labels are its catalog classes.

| Part | Repository | What it is | Docs |
|---|---|---|---|
| **OPP Spec** | [`open-privacy-protocol`](https://github.com/kannancet/open-privacy-protocol) **(this repository)** | The standard: specification, JSON Schemas, baseline catalog, industry presets, reference validator | [Docs](https://openprivacyprotocol.com/spec/) |
| **OPP Engine** | [`open-privacy-protocol-engine`](https://github.com/kannancet/open-privacy-protocol-engine) | Generates a privacy model from your sources and serves it to agents over MCP and HTTP | [Docs](https://openprivacyprotocol.com/engine/) |
| **OPP Model** | [`open-privacy-protocol-model`](https://github.com/kannancet/open-privacy-protocol-model) | Open-weight model that finds private values and confidential topics in text, on CPU | [Docs](https://openprivacyprotocol.com/model/) |
| **OPP for Python** | [`opp-python`](https://github.com/kannancet/opp-python) | `pip install open-privacy-protocol`: validate models, resolve rules, call the engine | [Docs](https://openprivacyprotocol.com/get-started/) |
| **OPP for JavaScript** | [`opp-js`](https://github.com/kannancet/opp-js) | `npm install open-privacy-protocol`: the same API for Node.js, Bun and Deno | [Docs](https://openprivacyprotocol.com/get-started/) |

```
  your sources ──► OPP Engine ──► acme.opp.yaml ──► OPP Engine ──► any agent
                   generate       (OPP Spec)        serve          MCP / HTTP
                       ▲                               ▲
                       └────────── OPP Model ──────────┘
```

Website and documentation: **[openprivacyprotocol.com](https://openprivacyprotocol.com/)**
<!-- opp-project:end -->

## Community

OPP is developed in the open and welcomes contributions to the specification, catalog, presets and
tooling. Read [CONTRIBUTING.md](CONTRIBUTING.md) to get started, propose spec changes through an
issue first, and report security problems privately as described in [SECURITY.md](SECURITY.md).
This project follows the [Contributor Covenant](CODE_OF_CONDUCT.md).

## License

Licensed under the [Apache License, Version 2.0](LICENSE). See [NOTICE](NOTICE) for attributions.
