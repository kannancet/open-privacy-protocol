---
title: Confidential AI and confidential LLM use
description: "Use LLMs on confidential business data without leaking trade secrets, deal terms or unreleased products. Open Privacy Protocol describes what your organization keeps confidential and how it may be used, so every AI agent and service can check before it shares."
---

<p class="opp-uc-kicker">Solutions &middot; Confidential AI</p>

# Confidential AI: using LLMs on confidential data

<p class="opp-uc-lead">Personal data is only half of the problem. The other half is what your company keeps secret.</p>

Confidential AI usually means protecting data while a model processes it. Hardware enclaves, encrypted
computation and private deployments protect content *while it is processed*. They do not tell an agent
*which* content is confidential in the first place: a codename, a pending acquisition, next quarter's
numbers. They also do not decide whether a use is permitted. The **Open Privacy Protocol** covers both
gaps: a machine-readable description of your confidential topics, and rules that say where each may go and
under which conditions.

## What "confidential" means to an agent

The baseline catalog includes 33 business-confidential classes alongside personal data. Seven of the
broadest:

| Class | Examples |
|---|---|
| `confidential.marking` | Documents labelled *confidential*, *internal only*, *privileged* |
| `confidential.financial` | Non-public financial information that fits no more specific class |
| `confidential.people` | Performance reviews, disciplinary matters, compensation |
| `confidential.legal` | Privileged advice, litigation, settlements |
| `confidential.security` | Internal hostnames, architecture, vulnerabilities |
| `confidential.customers` | Customer lists, contracts, pipeline |
| `confidential.product` | Roadmaps, codenames, unreleased features |

More specific classes cover revenue, margins, forecasts, pricing, planned deals, source code, privileged
communications and more; see the [baseline catalog](../catalog.md). Topic classes are found from cue
phrases, so a text that discusses a secret without any cue can pass unnoticed.

Organizations add their own **concepts** on top, each with cue phrases and a description. The
[OPP Model](../model/index.md), which is pre-release and not published yet, is designed to match
concepts by meaning from that description:

```yaml
concepts:
  - id: org.project_juniper
    label: Project Juniper acquisition
    description: The planned acquisition known inside the company as Project Juniper, its valuation and its terms.
    extends: confidential.financial
    sensitivity: restricted
    cues: [Project Juniper, target valuation, term sheet]
    status: certified

terms:
  - {term: Project Juniper, class: confidential.financial, status: certified}
```

## Confidential LLM workflows

- **Drafting with cloud assistants.** Agents check content before sending it to `external_ai`;
  with the default rules, confidential topics are blocked with a reason, and personal values such as
  names and email addresses are pseudonymized.
- **Retrieval-augmented generation.** Check retrieved chunks against the destination of the answer
  before they are added to a prompt. OPP Engine does not include a retriever; your pipeline calls
  `check`.
- **Agent tool calls.** An MCP server gives every agent the same `check` tool, so policies do not
  depend on how each agent was written. Where a rule must hold, put the check in a gateway or proxy the
  agent cannot bypass: a check that an agent may skip is advice, not enforcement.
- **Partner sharing.** The `partner` destination has its own rules, so a model can say what a
  contractor may receive. By default, restricted content is blocked for partners.

## Works with your confidential computing stack

OPP is complementary to secure enclaves, encrypted computation, private networking and self-hosted
models. Those control who can read data while it is processed. OPP says which data may be processed where,
for which purpose, and what the sender must do. Since specification 0.2 a rule can name the protection it
requires:

```yaml
rules:
  overrides:
    - id: juniper-enclave-only
      target: org.project_juniper
      destination: external_ai
      requires: {mechanism: tee, assurance: verified}
      action: allow
      obligations: [enforce_mode, no_plaintext_fallback, record_decision]
      reason: Deal documents may be summarized only inside a verified enclave.
```

The override applies only when the service is listed in your destination registry with a `tee` mode
recorded as `verified`, with attestation evidence that has not expired. A provider's own claim is not
enough. Through any other mode the content stays blocked. OPP Engine checks that the evidence is listed
and unexpired. It does not verify the attestation itself, so whoever maintains the registry has to check
it before recording the mode as `verified`. The obligations are carried out by whatever sends the
content, not by the engine. See [Encrypted and confidential inference](encrypted-inference.md) and
[Private LLM deployments](private-llm.md).

## Next steps

- Read the [specification](../spec/index.md)
- [Encrypted and confidential inference](encrypted-inference.md): rules for enclaves and encrypted services
- Browse [use cases by industry](../use-cases/index.md)
- [AI data governance](ai-data-governance.md): one auditable policy for every agent
