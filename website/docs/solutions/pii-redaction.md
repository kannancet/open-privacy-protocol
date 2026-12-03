---
title: PII redaction for LLMs and AI agents
description: "Redact or pseudonymize PII before prompts reach an LLM. Open Privacy Protocol defines what counts as personal data and how it may be handled for each destination. Redaction is one of the actions a rule can name."
---

<p class="opp-uc-kicker">Solutions &middot; PII redaction</p>

# PII redaction for LLMs and AI agents

<p class="opp-uc-lead">Decide what happens to personal data before it reaches a model, using rules your whole organization shares.</p>

Every prompt, retrieved document and tool call that an AI agent sends can carry personally identifiable
information (PII): names, email addresses, phone numbers, account numbers, health details. PII redaction
tools exist, but each one decides on its own what counts as PII and what to do with it. The
**Open Privacy Protocol (OPP)** makes that decision explicit, portable and auditable.

Redaction is one of the actions an OPP rule can name. It is not the whole standard: OPP says how sensitive
information may be used and shared, and `redact`, `pseudonymize` and `generalize` are three ways to make
content fit a rule. OPP itself does not remove anything: the rules name the action, and a tool such as
OPP Engine or your gateway applies it.

## Why redaction alone is not enough

| Common approach | The problem | What OPP adds |
|---|---|---|
| Regex lists per tool | Every tool redacts differently; gaps between tools | One catalog of 179 classes shared by every tool |
| Redact everything | The model loses meaning: it cannot tell two people apart | Per-class handling: `pseudonymize`, `generalize`, `redact` or `block` |
| Generic PII detectors | Miss your own identifiers (client IDs, matter numbers) | Your identifier formats and terms are part of the model |
| Opaque decisions | Hard to audit or explain to a regulator | Every finding carries its class, sensitivity, action and reason |

## How PII redaction works with OPP

1. **Describe.** A privacy model maps your data to catalog classes such as `personal.email`,
   `personal.government_id` and `special.health`, each with a default sensitivity and handling.
2. **Detect.** [OPP Engine](../engine/index.md) finds values with checksummed rules (cards, IBANs),
   patterns (emails, phones, keys), your declared identifiers, and optionally the open-weight
   [OPP Model](../model/index.md) for names, addresses and free-text topics.
3. **Decide.** The sharing rules resolve each finding to one action for the destination, and the
   strictest action wins.
4. **Transform.** The agent receives `safe_content`: values replaced by consistent placeholders such
   as `<EMAIL_1>` or removed, with the findings that say what was found and why, and a decision record.
   Sending `safe_content` instead of the original is up to the caller.

```bash
opp-engine check acme.opp.yaml --dest external_ai \
  "Write a welcome email to jane.doe@example.com about client CE-204817's plan upgrade."
# verdict: pseudonymize
# safe_content: Write a welcome email to <EMAIL_1> about client <RECORD_IDENTIFIER_1>'s plan upgrade.
```

## Redaction, pseudonymization and generalization

| Action | What happens | Use it for |
|---|---|---|
| `generalize` | A coarser value: a year instead of a date, a city instead of an address | Analytics and reporting |
| `pseudonymize` | A consistent substitute that the organization can map back | Drafting, summarising, anything that must keep who-is-who |
| `redact` | The value is removed and a typed placeholder left | Content the model does not need |
| `block` | The content is not sent at all | Credentials, special-category data to external models |

Two limits of the reference engine: it keeps pseudonyms consistent within one check and does not keep or
return the mapping, so mapping values back is the caller's job; and it generalizes a date of birth to its
year, while other generalized values become a typed placeholder such as `[ADDRESS]`.

## When redaction is not the only answer

Redaction and pseudonymization change content so that an ordinary API may receive it. Some work needs the
real values, for example clinical analysis of a patient record. Since specification 0.2 a rule can allow
that for a named purpose when the destination processes the content in a required way, such as inside a
verified enclave, while the same content is still pseudonymized or blocked for an ordinary API. See
[Encrypted and confidential inference](encrypted-inference.md).

A clean check has limits too. It means the detectors found nothing; it is not proof that the content holds
nothing sensitive.

## Covered PII and sensitive data

Personal data (names, dates of birth, addresses, locations, emails, phones, usernames, government IDs,
account and card numbers, record identifiers, online and vehicle identifiers, images, affiliations),
personal financial data, GDPR special categories (health, genetic, biometric, ethnic origin, political
opinion, belief, trade-union membership, sex life, criminal records), credentials and national
identifiers. See the full [baseline catalog](../catalog.md). The catalog defines the classes. Which of
them a given tool can find depends on its detectors: OPP Engine's built-in rules find values with a
fixed shape, and names and addresses in free text need a model-based detector.

## Next steps

- [Get started](../get-started/index.md) in about ten minutes
- [Connect an agent over MCP](../engine/agents.md)
- [Confidential AI](confidential-ai.md): beyond PII, protect business secrets too
