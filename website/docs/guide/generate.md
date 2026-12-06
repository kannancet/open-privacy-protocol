---
title: "3. Generate the privacy model"
description: "Step 3 of 7: scan the rest of your sources, write the privacy model with opp-engine generate, and open it in your browser."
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

## The commands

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

`scan`, `sources` and `remove` work on the scan file in the current folder; `generate`, `view`, `sync` and `send` on the
`.opp.yaml` next to it. Name another model with `--model FILE`. `remove` also writes the model again without the source.

```bash
opp-engine sources
opp-engine remove exports          # scanned the wrong folder? take it out
opp-engine scan ./exports-2026     # and scan the right one
```

## Options of scan

| Option | What it does |
|---|---|
| `--org`, `--name` | Your organization's name and the model's name. Asked for, or taken from the Hub, when the model is new; not needed afterwards |
| `--sample N` | Rows or documents read per table (default 200, kept in memory only) |
| `--hub LINK` | Scan, write the model and send it to a Hub in one go |
| `--no-opp-model` | Read with the rule detectors only |

## Options of generate

| Option | What it does |
|---|---|
| `--industry` | A NAICS code (`622110`) or a preset (`healthcare`, `finance`, `legal`, `hr`, ...). Without it the engine guesses from the data found, and says so. The choice is remembered |
| `--frameworks` | The laws and standards that apply, for example `gdpr,hipaa,pci_dss`. Without it, every one that names data found in the model is listed. The choice is remembered |
| `--report FILE` | Also write a Markdown review report for people to check |
| `-o FILE` | Write the model somewhere else |

## What you get

**`acme.opp.yaml`**, your privacy model. It is a summary of what matters, not a copy of your database schema.
It has two parts.

**On top, the overview**: what an agent or a reviewer needs first.

```yaml
opp: 0.2.0.dev0
name: acme
organization: Acme
description: 'Privacy model of Acme: 9 kinds of private or confidential data, found in 1 source ...'
industry:
  id: hr
  label: HR and staffing
  basis: set when the model was generated
frameworks:
- id: gdpr
  title: Regulation (EU) 2016/679 (General Data Protection Regulation)
  url: https://eur-lex.europa.eu/eli/reg/2016/679/oj
  data_types: 6                       # how many kinds of data in this model it names
  basis: chosen when the model was generated
data_types:
- class: special.health
  label: Health data
  group: special
  sensitivity: restricted
  handling: block
  destinations:                       # the action for each kind of destination
    internal: block
    partner: block
    external_ai: block
    public: block
  risk:
    score: 91                         # 0 to 100
    level: critical                   # low, medium, high or critical
  found_in:
    fields: 2
    documents: 1
    sources: [crm]
  review: proposed                    # certified once every finding of this kind is
  frameworks:
  - id: gdpr
    clauses:
    - clause: Art. 9(1)
      summary: Prohibits processing of special categories ... unless an exception in Art. 9(2) applies.
```

| Key | What it holds |
|---|---|
| `description` | The model in a few sentences, written by the engine |
| `industry` | The industry the organization belongs to: a preset id or a NAICS code, and whether it was set or guessed |
| `frameworks` | The laws and standards that apply, each with a link and the number of data types it names |
| `data_types` | One entry per kind of private data found, highest risk first: sensitivity, handling, the action for each destination, a risk score, where it was found (as counts), and the clauses of each framework that cover it |

The overview is derived. The engine writes it again on every `generate` and on every save in `view`, so do not
edit it by hand: change a class, a rule or a certification, and the overview follows. No decision is made
from it; sensitivity, handling and actions come from the classes and the rules. The clause summaries are plain
words, not the legal text. See the [specification, section 4.11](../spec/index.md#411-overview-industry-frameworks-and-data-types).

**Below, the findings and your vocabulary**: `catalog`, then `sources` with only the tables, fields and
documents where private or confidential data was found. Each field carries the classes found in it
(`personal.email`, `special.health`, ...) with a confidence, a status and the evidence. A table with nothing
private in it is not listed; it stays in the scan file. Then come your own `classifications`, `concepts`,
`identifiers`, `terms` and `rules`, once you add them in step 4. Every entry starts as `status: proposed`. No data value is ever written into the
model. The last lines record which detectors read the data, for example
`detectors: rule detectors + OPP Model v1`.

**A review report**, with `--report review.md` or later with `opp-engine report acme.opp.yaml`: the same findings
as tables, for a person to read and decide.

Both files are rewritten in a fixed layout, so keep your notes in the model's `description` fields rather than in
YAML comments. Entries people certified, and the concepts, terms and rules they added, are kept on every `generate`.

A full example is at [`/examples/northwind-overview.opp.yaml`](/examples/northwind-overview.opp.yaml).

## In scripts

`opp-engine generate` writes a whole model from the sources named in one go, which suits a job that rebuilds
the model from scratch:

```bash
opp-engine generate "$CRM_URL" ./exports --name acme --org "Acme" -o acme.opp.yaml --report review.md
```

Pass `--merge acme.opp.yaml` to keep what people certified or added. Sources not named are dropped; use `scan`
and then `generate` without sources when you want them kept.

## Check that it worked

```bash
opp-engine sources
opp validate acme.opp.yaml
opp-engine explain acme.opp.yaml email
```

`sources` lists every source you scanned. `opp validate` prints `acme.opp.yaml: ok`. `explain` shows what the model now says
about a field, a value format or a class, and the action for each destination.

[Next: 4. Review and customize &rarr;](customize.md){ .md-button .md-button--primary }
