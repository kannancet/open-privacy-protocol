---
title: Confidential AI and confidential LLM use
description: "Use LLMs on confidential business data without leaking trade secrets, deal terms or unreleased products. Open Privacy Protocol describes what your organization keeps confidential and how it may be used, so every AI agent and service respects it."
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

The baseline catalog includes business-confidential classes alongside personal data:

| Class | Examples |
|---|---|
| `confidential.marking` | Documents labelled *confidential*, *internal only*, *privileged* |
| `confidential.financial` | Unreleased results, forecasts, pricing, margins, deal terms |
| `confidential.people` | Performance reviews, disciplinary matters, compensation |
| `confidential.legal` | Privileged advice, litigation, settlements |
| `confidential.security` | Internal hostnames, architecture, vulnerabilities |
| `confidential.customers` | Customer lists, contracts, pipeline |
| `confidential.product` | Roadmaps, codenames, unreleased features |

Organizations add their own **concepts** on top, each with cue phrases and a description that the
open-weight [OPP Model](../model/index.md) can match by meaning:

```yaml
concepts:
  - id: org.project_juniper
    label: Project Juniper acquisition
    extends: confidential.financial
    sensitivity: restricted
    cues: [Project Juniper, target valuation, term sheet]

terms:
  - {term: Project Juniper, class: confidential.financial, status: certified}
```

## Confidential LLM workflows

- **Drafting with cloud assistants.** Agents check content before sending it to `external_ai`;
  restricted topics are blocked with a reason, the rest is pseudonymized.
- **Retrieval-augmented generation.** Index documents with their OPP classes and filter retrieved
  chunks by the destination of the answer.
- **Agent tool calls.** An MCP server gives every agent the same `check` tool, so policies do not
  depend on how each agent was written. Where a rule must hold, put the check in a gateway or proxy the
  agent cannot bypass: a check that an agent may skip is advice, not enforcement.
- **Partner sharing.** The `partner` destination has its own rules, so contractors see what the
  contract covers and nothing more.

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

The override applies only when the service is listed in your destination registry with a `tee` mode whose
attestation has been checked and has not expired. A provider's own claim is not enough. Through any other
mode the content stays blocked. See [Encrypted and confidential inference](encrypted-inference.md) and
[Private LLM deployments](private-llm.md).

## Next steps

- Read the [specification](../spec/index.md)
- [Encrypted and confidential inference](encrypted-inference.md): rules for enclaves and encrypted services
- Browse [use cases by industry](../use-cases/index.md)
- [AI data governance](ai-data-governance.md): one auditable policy for every agent
