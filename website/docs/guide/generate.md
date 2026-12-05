---
title: "3. Generate the privacy model"
description: "Step 3 of 7: add the rest of your sources with opp-engine scan, list them, and take one out again."
---

# Step 3 of 7: Generate the privacy model

Step 2 scanned your first source. Now scan the other places your data lives, then write the model. Each scan
adds to `<name>.scan.yaml` in the folder; it never starts over. `generate` writes the privacy model,
`<name>.opp.yaml`, out of everything scanned, and `view` opens it in your browser.

```bash
opp-engine scan ./exports ./policies https://intranet.example/handbook
opp-engine generate
opp-engine view
```

The model holds only the fields and documents where private or confidential data was found. On top it has a
description, the industry, the laws and standards that name the data, and for every kind of data its sensitivity,
handling, allowed destinations, risk score and the clauses that cover it.

## The four commands

| Command | What it does |
|---|---|
| `opp-engine scan SOURCE...` | Reads the sources into the scan file: every table and field it saw. Sources scanned before and not named again stay exactly as they are; a source named again is read afresh. |
| `opp-engine generate` | Writes the privacy model out of the scan, with the overview on top. `--industry healthcare` and `--frameworks gdpr,hipaa` say which apply. Entries people certified, concepts, terms and rules are kept. |
| `opp-engine sources` | Lists the sources scanned and what was found in each. |
| `opp-engine remove ID...` | Takes sources out, by the id `sources` shows or by locator. Identifier formats that only they used go with them, unless certified. |
| `opp-engine enroll LINK` | Connects this machine to a Hub, once, with the link the Hub shows. What it keeps can only send drafts; `opp-engine unenroll` ends it. |
| `opp-engine sync` | Sends the model to the Hub this machine is enrolled with, as a draft. A draft edited on the Hub since the last sync is not replaced without `--force`. |
| `opp-engine send LINK` | Sends the model to a Hub as a draft without enrolling, for CI. `scan SOURCE --hub LINK` scans and sends in one go. |
| `opp-engine profiles` | Lists the versions of the model that can be served: `full` for review, `enforcement` for machines. |
| `opp-engine export --profile enforcement -o FILE` | Writes the enforcement version, with no source, table or field names and no evidence. |
| `opp-engine view` | Opens the model in your browser as a tree you can search and edit: change values, certify what was proposed, add and remove entries, or edit the YAML. Shows the full model and the version machines get. Edits are checked against the schema and saved to the file. Served on this machine only. |

`scan`, `sources`, `remove`, `sync` and `send` work on the `.opp.yaml` in the current folder. Name another with `--model FILE`.

```bash
opp-engine sources
opp-engine remove exports          # scanned the wrong folder? take it out
opp-engine scan ./exports-2026     # and scan the right one
```

## Options of scan

| Option | What it does |
|---|---|
| `--org`, `--name` | Your organization's name and the model's name. Asked for, or taken from the Hub, when the model is new; not needed afterwards |
| `--industry` | A NAICS code (`622110`) or a preset (`healthcare`, `finance`, `legal`, `hr`, ...). The review report then lists the classes your industry usually holds that were not found |
| `--report FILE` | Also write a Markdown review report for people to check |
| `--sample N` | Rows or documents read per table (default 200, kept in memory only) |
| `--hub LINK` | Send the model to a Hub when the scan is done |
| `--no-opp-model` | Read with the rule detectors only |

## What you get

- **`acme.opp.yaml`**, your privacy model. It lists each source, each field with the classes found in it
  (`personal.email`, `special.health`, ...) and a confidence, the topics of each document, and the evidence
  for each finding. Every entry starts as `status: proposed`. No data value is ever written into it. The last
  lines record which detectors read the data, for example `detectors: rule detectors + OPP Model v1`.
- **A review report**, with `--report review.md` or later with `opp-engine report acme.opp.yaml`: the same
  findings as tables, for a person to read and decide.

The file is rewritten in a fixed layout on every scan and removal, so keep your notes in the model's
`description` fields rather than in YAML comments.

## In scripts

`opp-engine generate` writes a whole model from the sources named in one go, which suits a job that rebuilds
the model from scratch:

```bash
opp-engine generate "$CRM_URL" ./exports --name acme --org "Acme" -o acme.opp.yaml --report review.md
```

Pass `--merge acme.opp.yaml` to keep what people certified or added. Sources not named are dropped; use `scan`
when you want them kept.

## Check that it worked

```bash
opp-engine sources
opp validate acme.opp.yaml
opp-engine explain acme.opp.yaml email
```

`sources` lists every source you scanned. `opp validate` prints `ok`. `explain` shows what the model now says
about a field, a value format or a class, and the action for each destination.

[Next: 4. Review and customize &rarr;](customize.md){ .md-button .md-button--primary }
