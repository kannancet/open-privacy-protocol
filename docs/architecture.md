# OPP architecture

OPP is the privacy context layer for AI: an open standard that says what is private, where it may go,
how it must be protected there and for which purpose, whatever technology protects it, and an open toolkit that builds that description from the company's own data
and answers agents' questions about it. The standard says what is allowed and under which conditions.
It does not provide the protection itself: redaction, encryption, confidential hardware and local
processing are ways to meet a condition.

## The problem

Agents and AI tools move company data around: they query databases, read documents and send text
to cloud models. None of them knows what this particular company considers confidential. Privacy
rules live in people's heads, policies written in prose, and scattered catalog tags. Existing
semantic standards and ontology generators describe what data *means*; at most they carry a yes/no
PII flag. No shared, machine-readable way exists to say what an organization treats as private and
where that data may go.

## Three parts

```
   any source                     privacy model                    any agent
 ┌─────────────┐   generate   ┌──────────────────┐    serve     ┌─────────────┐
 │ databases   │ ───────────► │  <org>.opp.yaml  │ ───────────► │ MCP / HTTP  │
 │ files, docs │   (local)    │  + catalog       │  (local)     │ check,      │
 │ web pages   │              │  (the standard)  │              │ explain     │
 └─────────────┘              └──────────────────┘              └─────────────┘
       OPP Engine                 OPP Spec                       OPP Engine
```

1. **The standard** (`open-privacy-protocol` repository). Four document kinds that people or
   generators write, YAML or JSON, and a fifth that a query engine returns:
   - **Catalog**: the shared vocabulary of classes (personal data, personal financial data,
     special categories, credentials, business-confidential information and national identifiers),
     each with a default sensitivity and handling. Classes reference the provisions that name them
     in 30 laws and standards, among them GDPR, HIPAA, PCI DSS, the CCPA, GLBA and ISO 27001. One
     baseline catalog ships with the standard.
   - **Privacy model**: one company's representation. It says which fields of which sources hold
     which classes, the company's own confidential concepts, its identifier formats and terms,
     and its sharing rules by destination. A rule can depend on the purpose of a request and on
     how the destination processes the content.
   - **Presets**: starting points by industry, matched by NAICS 2022 code.
   - **Destination registry**: the actual services behind the destination categories. For each
     one it states how content is processed (`plaintext`, `tee`, `fhe`, `mpc` or `local`), who
     holds the keys, and the evidence for the claim. It is a separate document because the
     privacy model describes a company and the registry describes one deployment.
   - **Decision**: the query engine's answer to one check. It holds the verdict, the findings,
     the rules that applied, the obligations the sender must meet and the evidence relied on,
     and no data value.

   A privacy model can also point at the fields of an Ossie semantic model, so companies that
   already maintain Ossie add privacy on top instead of describing their data twice.
2. **The generator** (`open-privacy-protocol-engine`). Connects to a source, profiles it locally, classifies each
   field and document against the catalog, and writes a draft privacy model plus a review report.
   People review and certify the draft; certified entries are kept on the next run.
3. **The query engine** (`open-privacy-protocol-engine`). Loads a privacy model and answers, over HTTP or MCP:
   "I am about to send this content to this destination: is it safe, and what in it is
   confidential?" It returns a decision: a verdict, the findings with their reasons, any
   obligations the sender must meet, and a version that is safe to send.

## Decision point and enforcement point

The specification separates deciding from enforcing.

- A **decision point** is a query engine. It applies the rules of section 5 and returns a decision.
  It resolves the destination and its mode from its own registry and does not accept a description
  of the mode from the caller. A stated purpose counts only when the engine's own configuration
  authorizes the caller for it.
- An **enforcement point** is whatever sends the content: a gateway, a proxy, an application or an
  agent runtime. It sends content only as a decision allows, applies the transformation the action
  names, and fulfills every obligation before sending.

A check that an agent may skip is advice, not enforcement. An agent that calls `check` and then
sends something else, or through another route, has not been stopped by anything. Where a rule must
hold, the check belongs in a component the agent cannot bypass.

The reference engine is a decision point only. It authorizes purposes per engine instance, not per
caller. It records the evidence a mode lists and checks its expiry, and does not verify an attestation
cryptographically. It does not sign decisions. The project does not ship an enforcement point.

The `conformance/` directory holds the fixtures that define the expected behavior of a decision
point: one privacy model, one destination registry, a list of cases with the expected action, rule
and obligations, and documents that must be rejected.

## Design rules

- **Nothing leaves the company.** The generator reads sample values only to classify them and
  never writes a value into the model, the report or a log. The query engine runs next to the
  agent. Neither needs a network connection.
- **The standard does not depend on the tools.** Any vendor can produce or consume a privacy model;
  the toolkit is one implementation.
- **Explainable.** Every classification carries its evidence (a column-name hint, the share of
  sampled values matching a pattern, a detector) and a status (`proposed` or `certified`).
- **Stricter wins.** When several entries apply to the same content, the strictest sensitivity and
  handling apply. A company model can make a catalog class stricter, never less protected. To share
  something more freely with one destination, it adds a rule override with a reason.
- **Protection is a condition, not the policy.** Encryption and enclaves protect content while it is
  processed. They do not decide whether a use is permitted, for which purpose, or what happens to
  the result. A rule can require them; a provider's own claim never satisfies a rule.
- **Pluggable detection.** The query engine finds values with built-in rules (checksummed cards
  and IBANs, emails, phones, keys, the company's own identifier patterns and terms). A detector
  interface lets a machine-learning model add names, addresses, free-text categories and
  company-specific concepts. OPP Model is the project's reference detector, a preview on Hugging Face
  that the engine downloads and applies when generating.

## Repository layout

Five repositories, one project:

| Repository | Part | Holds | Released as |
|---|---|---|---|
| `open-privacy-protocol` | OPP Spec | specification, JSON Schemas, baseline catalog, industry presets, examples, conformance fixtures, reference validator and rule resolution (`src/opp`) | The specification draft, and the files the SDKs bundle |
| `open-privacy-protocol-engine` | OPP Engine | connectors, generator, review report, query engine with HTTP and MCP servers, Dockerfile | Python package `open-privacy-protocol-engine`. On PyPI (alpha, `0.2.0a2`) |
| `opp-python` | OPP for Python | the reference package with a client for OPP Engine | Python package `open-privacy-protocol` on PyPI (alpha) |
| `opp-js` | OPP for JavaScript | the same API for Node.js, Bun and Deno | npm package `open-privacy-protocol` (alpha) |
| `open-privacy-protocol-model` | OPP Model | the reference detector model, its training pipeline and evaluation | ONNX releases on Hugging Face (`tiny-bubble-company/opp-model`, preview `v1`) |

The kit works without the model (rules only). `opp-engine scan` (and `generate`) downloads the pinned OPP Model release
from Hugging Face on first use and applies it to find names, addresses and
organizations in free text and confidential topics without cue words, and to match the organization's
own concepts by meaning. The model is trained only on synthetic and openly licensed data, never on any
organization's data. Its scores have not yet been validated on human-reviewed text.
