---
title: "3. Generate the privacy model"
description: "Step 3 of 7: run opp-engine generate to write a draft privacy model and a review report from your sources."
---

# Step 3 of 7: Generate the privacy model

Pass every source from step 2 to `opp-engine generate`. It samples values in memory, classifies each field,
document and topic against the shared catalog, and writes a draft.

```bash
opp-engine generate "$CRM_URL" ./exports ./policies \
    --name acme --org "Acme" --industry healthcare \
    -o acme.opp.yaml --report review.md
```

| Option | What it does |
|---|---|
| `--name`, `--org` | The model's name and your organization's name |
| `--industry` | A NAICS code (`622110`) or a preset (`healthcare`, `finance`, `legal`, `hr`, ...) that focuses the draft on the data your industry usually holds |
| `-o` | Where to write the model (default `<name>.opp.yaml`) |
| `--report` | Also write a Markdown review report for people to check |
| `--sample N` | Rows or documents read per table (default 200, kept in memory only) |
| `--merge FILE` | Regenerate on top of an existing model, keeping everything people certified or added |

## What you get

- **`acme.opp.yaml`**, your privacy model. It lists each source, each field with the classes found in it
  (`personal.email`, `special.health`, ...) and a confidence, the topics of each document, and the evidence
  for each finding. Every entry starts as `status: proposed`. No data value is ever written into it.
- **`review.md`**, the same findings as tables, for a person to read and decide.

## Check that it worked

```bash
opp validate acme.opp.yaml
opp-engine explain acme.opp.yaml email
```

`opp validate` prints `ok`. `explain` shows what the model now says about a field, a value format or a class,
and the action for each destination.

[Next: 4. Review and customize &rarr;](customize.md){ .md-button .md-button--primary }
