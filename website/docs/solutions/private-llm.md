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
| `internal` | Self-hosted or on-device models that your organization runs itself |
| `partner` | A named outside party under contract that is not a model or agent, such as a payroll provider or a contractor |
| `external_ai` | Any model or agent run by a third party: cloud LLM APIs, hosted assistants, and the same services offered in an enclave or under a data-processing agreement |
| `public` | Anything published |

A third-party model is always `external_ai`. An enclave, encrypted computation or a contract does not
move a provider into `partner` or `internal`. It gives the provider's entry in the destination registry
a better **mode**, and a rule can require that mode (next section).

With the default rules, confidential content such as an email address is allowed for `internal` and
handled (pseudonymized) for `external_ai`, and restricted content is blocked for `partner`,
`external_ai` and `public`. Your router or gateway calls `check` for the destination it is about to use
and acts on the verdict.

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

A hosted model that also offers an enclave stays in `external_ai` and gets two modes. From the same
registry:

```yaml
  - id: hosted-llm
    label: Hosted LLM API
    category: external_ai
    modes:
      - id: api
        mechanism: plaintext
        plaintext_access: provider
        key_custody: provider
        retention: transient
        assurance: asserted
      - id: confidential
        mechanism: tee
        plaintext_access: enclave
        key_custody: provider
        retention: none
        region: eu
        assurance: verified
        evidence:
          - {kind: attestation, ref: "attestation-policy-2026-11", issued: "2026-11-01", expires: "2027-05-01", verifier: static}
          - {kind: contract, ref: "DPA-2026-014"}
```

The contract is recorded as evidence for the mode. It does not change the category.

A rule can then require a mechanism, and a decision can carry the obligation `no_plaintext_fallback`: if
the required mode is unavailable, the router must not quietly send the prompt to an ordinary API. It asks
for a new decision. A private deployment is one way to meet a rule. Whether the use is permitted is still
the rule's call.

## A routing pattern

```text
request ──► check, destination external_ai
              ├─ allow          ──► cloud LLM
              ├─ pseudonymize   ──► cloud LLM with safe_content
              └─ block / review ──► check again, destination internal ──► private LLM (or a person)
```

A `block` for the cloud is not a permission for the private model. Ask for a second decision for the
destination you route to: with the default rules, restricted content is handled for `internal` too, so
a class whose handling is `block`, such as health data, needs an override before even a local model may
receive it. OPP Engine keeps pseudonyms consistent within one check and does not keep or return the
mapping, so putting the original names back into an answer is the router's job. The engine returns
the decision; the router or gateway is what enforces it.

## On-device detection

OPP Engine's built-in rules run locally with no model at all, so classification itself never needs a
cloud call. [OPP Model](../model/index.md), a small detector designed to run on an ordinary CPU, is
published on Hugging Face and runs on the same machine after a one-time download.

## Why a standard

- Switch models or providers without rewriting privacy logic.
- Show auditors one document that holds the rules behind every routing decision, and a decision record for each one.
- Let every team's agents share the same definitions.

## Next steps

- [PII redaction for LLMs](pii-redaction.md)
- [Encrypted and confidential inference](encrypted-inference.md)
- [Connecting agents](../engine/agents.md)
- [Core concepts](../get-started/concepts.md)
