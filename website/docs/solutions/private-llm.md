---
title: Private LLM deployments and data routing
description: "Decide which data may go to a private, self-hosted LLM and which may go to a cloud model API. Open Privacy Protocol gives private LLM deployments a shared, auditable policy for sensitive data."
---

<p class="opp-uc-kicker">Solutions &middot; Private LLM</p>

# Private LLM deployments

<p class="opp-uc-lead">Run sensitive work on private models and everything else in the cloud, with one policy deciding which is which.</p>

Many organizations run a private LLM (self-hosted, in a virtual private cloud, or on device) next to
cloud model APIs. The hard part is routing: which prompts are safe for the cloud, and which must stay
on the private model? Without a shared definition, every application answers that differently.

## Destinations as policy

OPP sharing rules are defined per **destination**. A private deployment maps naturally onto them:

| Destination | Typical target |
|---|---|
| `internal` | Self-hosted or on-device models inside your network |
| `partner` | A model provider under a data-processing agreement, or a named contractor |
| `external_ai` | Public cloud LLM APIs and consumer AI assistants |
| `public` | Anything published |

The same content can be `allow` for `internal`, `pseudonymize` for `partner` and `block` for
`external_ai`. Your router or gateway calls `check` once and acts on the verdict.

## How each deployment processes content

A destination category says what kind of party receives content. Since specification 0.2 a **destination
registry** adds how each service processes it: `local` for a model you run yourself, `plaintext` for an
ordinary API, `tee` for an enclave, `fhe` for encrypted computation. An entry from the fictional example
registry, `examples/northwind.destinations.yaml`:

```yaml
destinations:
  - id: office-llm
    label: Model on the office server
    category: internal
    modes:
      - id: local
        mechanism: local
        plaintext_access: provider
        key_custody: client
        retention: transient
        assurance: approved
        evidence:
          - {kind: admin_approval, ref: "IT-0457"}
```

A rule can then require a mechanism, and a decision can carry the obligation `no_plaintext_fallback`: if
the required mode is unavailable, the router must not quietly send the prompt to an ordinary API. It asks
for a new decision. A private deployment is one way to meet a rule. Whether the use is permitted is still
the rule's call.

## A routing pattern

```text
request ──► opp-engine check --dest external_ai
              ├─ allow          ──► cloud LLM
              ├─ pseudonymize   ──► cloud LLM with safe_content, restore names in the answer
              └─ block / review ──► private LLM (or a person)
```

## On-device detection

[OPP Model](../model/index.md) is a small open-weight model that runs on an ordinary CPU, so
classification itself never needs a cloud call. Rules-only detection works with no model at all.

## Why a standard

- Switch models or providers without rewriting privacy logic.
- Show auditors one document that explains every routing decision.
- Let every team's agents share the same definitions.

## Next steps

- [PII redaction for LLMs](pii-redaction.md)
- [Encrypted and confidential inference](encrypted-inference.md)
- [Connecting agents](../engine/agents.md)
- [Core concepts](../get-started/concepts.md)
