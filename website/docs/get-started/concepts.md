---
title: Core concepts
---

# Core concepts

OPP is small on purpose. Five ideas cover the whole standard.

## Three documents

| Document | What it holds | Typical file |
|---|---|---|
| **Catalog** | The shared vocabulary of classes: personal data, special-category data, credentials and business-confidential information | `baseline.catalog.yaml` |
| **Privacy model** | One organization's representation: where its private data lives, its own concepts, identifier formats and terms, and its sharing rules | `acme.opp.yaml` |
| **Presets** | Starting points by industry, matched by NAICS 2022 code | `industries.preset.yaml` |

Every document is a single YAML or JSON object with an `opp` field holding the specification version.

## Classes and concepts

A **class** is a kind of private or confidential content defined in a catalog, such as
`personal.email`, `special.health` or `confidential.financial`. Each class has a default
sensitivity, a default handling, and references to the laws and standards that define it.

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

## Evidence and status

Every classification records its **evidence** (a column-name hint, the share of sampled values that
matched a pattern, a detector) and a **status**: `proposed` by a generator or `certified` by a person.
Generators keep certified entries on every later run.
