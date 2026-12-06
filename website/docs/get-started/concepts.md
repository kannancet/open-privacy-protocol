---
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
| **Privacy model** | One organization's representation: the kinds of private data it holds and how each is handled, where that data lives, its own concepts, identifier formats and terms, and its sharing rules | `acme.opp.yaml` |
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

Organizations can also make any catalog class stricter company-wide, and give it their own field names and
phrases, with a **classification setting**; see [Customize for your company](customize.md).

A **concept** is an organization's own confidential topic, such as *coachee session notes* or *pricing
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
