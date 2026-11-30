---
title: Confidential AI and confidential LLM use
description: "Use LLMs on confidential business data without leaking trade secrets, deal terms or unreleased products. Open Privacy Protocol describes what your organization keeps confidential so every AI agent respects it."
---

<p class="opp-uc-kicker">Solutions &middot; Confidential AI</p>

# Confidential AI: using LLMs on confidential data

<p class="opp-uc-lead">Personal data is only half of the problem. The other half is what your company keeps secret.</p>

Confidential AI usually means protecting data while a model processes it. Hardware enclaves and
private deployments protect *where* the computation happens. They do not tell an agent *which* content
is confidential in the first place: a codename, a pending acquisition, next quarter's numbers. The
**Open Privacy Protocol** fills that gap with a machine-readable description of your confidential topics.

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
  depend on how each agent was written.
- **Partner sharing.** The `partner` destination has its own rules, so contractors see what the
  contract covers and nothing more.

## Works with your confidential computing stack

OPP is complementary to secure enclaves, private networking and self-hosted models: those control
where data is processed, OPP controls what data may be processed where. See
[Private LLM deployments](private-llm.md).

## Next steps

- Read the [specification](../spec/index.md)
- Browse [use cases by industry](../use-cases/index.md)
- [AI data governance](ai-data-governance.md): one auditable policy for every agent
