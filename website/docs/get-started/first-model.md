---
title: Your first privacy model
---

# Your first privacy model

This walkthrough builds a small privacy model by hand. A generator such as
[OPP Engine](../engine/index.md) writes the same document automatically; knowing its parts makes the
generated draft easy to review.

## Header

```yaml
opp: "0.1.0.dev0"
name: acme
organization: Acme Ltd
catalog: {name: baseline, version: "0.1.0"}
```

## Sources, datasets and fields

Describe where private data lives. Locators identify a source without credentials.

```yaml
sources:
  - id: crm
    type: database
    locator: postgresql://crm.internal/crm
    datasets:
      - name: public.customers
        type: table
        fields:
          - name: email
            classes:
              - {class: personal.email, confidence: 0.99, status: certified}
          - name: notes
            classes:
              - {class: org.account_notes, confidence: 0.8, status: proposed}
```

## Concepts

Add the organization's own confidential topics. A concept extends a catalog class.

```yaml
concepts:
  - id: org.account_notes
    label: Account notes
    description: Notes account managers write about a named customer's plans and problems.
    extends: confidential.people
    sensitivity: restricted
    cues: [renewal risk, escalation, churn]
    status: certified
```

## Identifiers and terms

```yaml
identifiers:
  - {id: customer_id, label: Customer ID, class: personal.record_identifier, pattern: "CU-[0-9]{6}", status: certified}

terms:
  - {term: Project Juniper, class: confidential.product, status: certified}
```

## Rules

Start from the default matrix and add only the exceptions you need. The concept above is restricted
and extends a class whose handling is `block`, so by default it is blocked for every destination. This
override lets it be shared inside the organization in pseudonymized form.

```yaml
rules:
  overrides:
    - target: org.account_notes
      destination: internal
      action: pseudonymize
      reason: Notes are shared internally with the customer's name replaced.
```

An override can also carry conditions: a purpose, a requirement on how the destination processes the
content, and obligations for the sender. See [Conditional overrides](concepts.md#conditional-overrides).
A model that uses them declares `opp: "0.2.0.dev0"`. This walkthrough uses none of the newer fields, so it
is valid as written.

## The overview a generator adds

A generated model also has `description`, `industry`, `frameworks` and `data_types` on top: the industry, the
laws that apply, and for each kind of data its handling, allowed destinations, risk and clauses. They are a
summary a generator derives from everything above, and nothing is decided from them, so a model written by hand
can leave them out. A model that has them declares `opp: "0.2.0.dev0"`. See
[step 3 of the guide](../guide/generate.md#what-you-get) and the
[specification, section 4.11](../spec/index.md#411-overview-industry-frameworks-and-data-types).

## Validate

```bash
opp validate acme.opp.yaml
```

The complete annotated example is
[`examples/northwind-coaching.opp.yaml`](https://github.com/kannancet/open-privacy-protocol/blob/main/examples/northwind-coaching.opp.yaml).
