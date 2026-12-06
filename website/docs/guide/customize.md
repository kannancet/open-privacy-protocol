---
title: "4. Review and customize"
description: "Step 4 of 7: review the generated privacy model, certify it, and add your own confidential topics, identifiers, purposes and sharing rules."
---

# Step 4 of 7: Review and customize

The engine drafts; people decide. In this step you confirm what the engine found and add what only your
organization knows.

## 1. Review the findings

Run `opp-engine view`. It opens the model in your browser, on this machine only: the overview by kind of data,
the full model as a tree, the version machines get, and the YAML. For each finding:

- **Correct**: press Certify (in the file: `status: proposed` becomes `status: certified`).
- **Wrong class**: change the `class`, then certify it.
- **Not sensitive**: remove the entry.

Save writes the file, checked against the schema, with the overview brought up to date. You can also edit
`acme.opp.yaml` in a text editor; leave `description`, `industry`, `frameworks` and `data_types` alone there and
run `opp-engine generate` afterwards, which writes them again. Prefer a document to read? `opp-engine report
acme.opp.yaml` writes the findings as tables.

Certified entries are never overwritten by a later `scan` and `generate`.

## 2. Add what only you know

| You want to | Add | Example |
|---|---|---|
| Make a class stricter, under your own names | `classifications` | revenue is restricted and lives in `net_sales` |
| Name a confidential topic the catalog lacks | `concepts` | pricing exceptions agreed with key accounts |
| Recognize your ID formats anywhere | `identifiers` | matter numbers `M-[0-9]{4}-[0-9]{4}` |
| Mark a codename as confidential in itself | `terms` | `Project Juniper` |

```yaml
concepts:
  - id: org.pricing_exceptions
    label: Pricing exceptions
    description: Discounts and custom prices agreed with individual clients outside the price list.
    extends: confidential.pricing
    cues: [special discount, custom price]
    status: certified

identifiers:
  - {id: matter, label: Matter number, class: personal.record_identifier, pattern: "M-[0-9]{4}-[0-9]{4}", status: certified}

terms:
  - {term: Project Juniper, class: confidential.deals, status: certified}
```

Nothing you add can make a class less protected than the catalog says. Details and more examples:
[Customize for your company](../get-started/customize.md).

## 3. Decide what may go where

Without rules, the [default matrix](../get-started/concepts.md) applies: for example confidential data is
pseudonymized or blocked for outside AI, and restricted data is blocked. Add `rules.overrides` where your
organization decides differently. Since OPP 0.2 a rule can name a purpose and require a way of processing,
such as a verified enclave; such rules also need `opp: "0.2.0.dev0"` and a `purposes` list.

```yaml
rules:
  overrides:
    - target: org.pricing_exceptions        # never to outside AI, whatever protects it
      destination: external_ai
      action: block
      reason: Commercially sensitive.
```

## 4. Validate and commit

```bash
opp validate acme.opp.yaml
git add acme.opp.yaml && git commit -m "Privacy model"
```

Keep the model in git, change it through pull requests, and run `opp validate` in CI. When your sources
change, run `scan` and `generate` again; your work in the model is kept.

## Check that it worked

`opp validate` prints `ok`, and `opp-engine explain acme.opp.yaml "Project Juniper"` finds your term.

[Next: 5. Test decisions &rarr;](test.md){ .md-button .md-button--primary }
