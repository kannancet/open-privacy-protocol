# OPP Specification

**Version:** 0.2.0.dev0 (draft; documents and schemas may change before 0.2.0)

OPP describes what an organization treats as private or confidential, where that data lives,
and how it may be used and shared, in a form any tool or agent can read. It says what is allowed and
under which conditions. It does not provide the protection itself: redaction, encryption, confidential
hardware and local processing are ways to meet a condition, and a rule can name any of them. The key words MUST, MUST NOT,
SHOULD and MAY are to be read as in RFC 2119.

## 1. Documents

OPP has four document kinds that people or generators write, each a single YAML or JSON object:

| Kind | Recognized by | Schema |
|---|---|---|
| Catalog | a root `classes` list | `schema/catalog.schema.json` |
| Privacy model | a root `catalog` reference | `schema/model.schema.json` |
| Presets | a root `presets` list | `schema/presets.schema.json` |
| Destination registry | a root `destinations` list | `schema/destinations.schema.json` |

A query engine answers with a fifth kind, the Decision (section 5.3, `schema/decision.schema.json`).

Documents SHOULD be named `<name>.catalog.yaml`, `<name>.opp.yaml`, `<name>.preset.yaml` and
`<name>.destinations.yaml`. Every document a person or generator writes has an `opp` field holding the
specification version it was written for; a Decision carries it as `decision.opp`.

YAML documents MUST be representable as JSON. Quote scalars YAML might read as booleans, numbers
or dates (`"yes"`, `"010"`, `"2026-01-01"`).

### 1.1 Versions and unknown fields

The `opp` field starts with `MAJOR.MINOR`. Schemas are closed: a field the schema does not define makes
the document invalid.

- An implementation MUST reject a document whose `MAJOR.MINOR` is higher than the version it implements.
- An implementation MUST reject a document that uses a field introduced in a later version than the
  document declares. A privacy model that uses `purposes`, `industry`, `frameworks` or `data_types`, or an override with `id`, `purpose`, `requires`,
  `obligations` or `on_unmet`, and every destination registry, MUST declare `0.2` or later.
- A document written for an earlier minor version that uses none of the newer fields is valid unchanged.
- An implementation MUST NOT ignore a field it does not understand. Ignoring a condition on a rule would
  turn a conditional `allow` into a plain `allow`.

## 2. Enumerations

### 2.1 Sensitivity

Four ordered levels, lowest first:

| Level | Meaning |
|---|---|
| `public` | May be published |
| `internal` | For people inside the organization; harmless if it leaks |
| `confidential` | Harm to people or the organization if it leaks |
| `restricted` | Serious harm; legal duties attach (special-category data, credentials, card data) |

"Stricter" means a higher level.

### 2.2 Handling

How content of a class is made safe when it may be shared at all, ordered from least to most
protective:

| Handling | Meaning |
|---|---|
| `allow` | Share as is |
| `generalize` | Share a coarser form: a year instead of a date, a city instead of an address, an aggregate instead of rows |
| `pseudonymize` | Replace each value with a consistent substitute that the organization can map back |
| `redact` | Remove the value and leave a typed placeholder |
| `block` | Do not share the content at all |

### 2.3 Destination

Where content is going:

| Destination | Meaning |
|---|---|
| `internal` | People and systems inside the organization |
| `partner` | A named outside party under contract |
| `external_ai` | A model or agent run by a third party, such as a cloud LLM |
| `public` | Anyone |

### 2.4 Action

The answer for one piece of content and one destination: `allow`, `generalize`, `pseudonymize`,
`redact`, `block`, or `review` (a person must decide). `handling` in a rule means "apply the
class's handling".

### 2.5 Status

`proposed` (written by a generator, not checked) or `certified` (checked by a person). A generator
MUST NOT overwrite a `certified` entry.

### 2.6 Mechanism

How a destination processes content. The mechanism says who can read the content while it is processed;
it says nothing about whether the processing is permitted.

| Mechanism | Meaning |
|---|---|
| `plaintext` | An ordinary service: the operator can read the content |
| `tee` | A trusted execution environment: content is readable only inside attested hardware |
| `fhe` | Fully homomorphic encryption: the service computes on ciphertext and holds no decryption key |
| `mpc` | Multi-party computation: no single party holds the content |
| `local` | A model or system the organization runs itself |

A mode of a destination also states `plaintext_access` (`none` < `enclave` < `provider`), `key_custody`
(`client`, `provider`, `shared`), `retention` (`none` < `transient` < `retained`) and optionally a `region`.
For `plaintext_access` and `retention`, a lower value is more protective.

### 2.7 Assurance

How far a capability claim is backed, lowest first:

| Assurance | Meaning |
|---|---|
| `asserted` | The provider says so. This never satisfies a rule. |
| `approved` | The organization has reviewed the claim and recorded an approval, a contract or an audit report |
| `verified` | The claim was checked technically: an attestation for a `tee`, or a known client build for `fhe` |

Evidence has a `kind` (`admin_approval`, `contract`, `audit_report`, `attestation`, `client_build`), a
`ref`, and optional `issued`, `expires` and `verifier`. Evidence never holds a data value.

The **effective assurance** of a mode on a given day (the current UTC date unless stated) is `asserted` when it has no evidence that is
unexpired on that day; otherwise `approved` when its declared level is `verified` but no unexpired
evidence is an `attestation` or a `client_build`; otherwise its declared level.

For `fhe` there is no server to attest. `verified` there means the client was verified: which build
encrypted the content and who generated the key. `fhe` hides the content from the service. It does not
hide the time, origin and size of a request, and it does not prove that the service ran the model it claims.

### 2.8 Obligation

Something the party that sends the content MUST do when a decision carries it:

| Obligation | Meaning |
|---|---|
| `enforce_mode` | Send the content only through the destination and mode named in the decision |
| `no_plaintext_fallback` | If that mode is unavailable, do not send; ask for a new decision |
| `check_output` | Ask for a decision on the result before it goes to any further destination |
| `record_decision` | Keep the decision, without data values, where it can be audited |
| `human_approval` | A person approves this request before it is sent |

## 3. Catalog

A catalog is the shared vocabulary. The baseline catalog `catalog/baseline.catalog.yaml` ships
with this specification; organizations MAY publish catalogs that extend it.

| Field | Type | Required | Description |
|---|---|---|---|
| `opp` | string | yes | Specification version |
| `name` | string | yes | Catalog name, unique within its publisher |
| `version` | string | yes | Catalog version |
| `description` | string | no | |
| `extends` | list of catalog references | no | Catalogs whose classes this one inherits |
| `groups` | list of Group | yes | Top-level families of classes |
| `classes` | list of Class | yes | |
| `references` | list of Reference source | no | The legal and industry sources the classes cite |

### 3.1 Group

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | yes | `personal`, `special`, `credential`, `confidential` in the baseline |
| `label` | string | yes | |
| `description` | string | no | |

### 3.2 Class

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | yes | Dotted, starting with its group id: `personal.email` |
| `label` | string | yes | |
| `description` | string | yes | What belongs in this class, in plain words |
| `group` | string | yes | A group id |
| `sensitivity` | Sensitivity | yes | Default level |
| `handling` | Handling | yes | Default handling |
| `kind` | `value` or `topic` | yes | `value`: a piece of data with a boundary (an email address). `topic`: what a text or record is about (a health condition, a legal dispute) |
| `refs` | list of Reference | no | Where law or an industry standard names this class |
| `hints` | Hints | no | Non-normative help for generators and detectors |

### 3.3 Reference

| Field | Type | Required | Description |
|---|---|---|---|
| `source` | string | yes | An id from the catalog's `references`: `gdpr`, `hipaa`, `pci_dss`, `ccpa` |
| `item` | string | yes | The article, section or list item, as written in the source: `Art. 9(1)`, `164.514(b)(2)(i)(F)` |
| `note` | string | no | |

A Reference source has `id`, `title` and `url`.

### 3.4 Hints

| Field | Type | Description |
|---|---|---|
| `name_hints` | list of string | Words that suggest the class in a column or field name, lowercase (`email`, `e_mail`, `mail_address`) |
| `value_types` | list of string | Detector types that find values of the class (`EMAIL`, `PERSON`, `IBAN`) |
| `cues` | list of string | Phrases that suggest a `topic` class in text |

Hints help a generator propose classifications; they never decide one on their own.

## 4. Privacy model

One organization's representation.

| Field | Type | Required | Description |
|---|---|---|---|
| `opp` | string | yes | Specification version |
| `name` | string | yes | |
| `organization` | string | yes | |
| `description` | string | no | The model in a few sentences |
| `industry` | Industry | no | The industry the organization belongs to (4.11) |
| `frameworks` | list of Framework | no | The laws and standards that apply to the data in the model (4.11) |
| `data_types` | list of Data type | no | The model by kind of data: how each is handled, where it may go, its risk and the clauses that cover it (4.11) |
| `catalog` | Catalog reference | yes | The catalog whose classes this model uses |
| `sources` | list of Source | yes | Where the data lives |
| `classifications` | list of Classification setting | no | How the organization classifies catalog classes: stricter levels and its own field names and phrases (4.9) |
| `concepts` | list of Concept | no | The organization's own confidential concepts |
| `identifiers` | list of Identifier | no | The organization's identifier formats |
| `terms` | list of Term | no | Names that are confidential in themselves: codenames, unreleased products |
| `rules` | Rules | no | Sharing rules; the defaults in section 5 apply when absent |
| `purposes` | list of Purpose | no | The purposes the rules may name (section 5): `id`, `label`, optional `description` |
| `provenance` | Provenance | no | How the model was produced |
| `extensions` | list of Extension | no | Vendor data, as in Ossie's `nonportable_extensions` |

A Catalog reference has `name`, `version` and an optional `url`.

### 4.1 Source

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | yes | Unique in the model |
| `type` | `database`, `file`, `document`, `web`, `api` | yes | |
| `locator` | string | yes | Where it is, without credentials: `postgresql://db.internal/crm`, `s3://bucket/exports/`, `https://intranet/policies` |
| `description` | string | no | |
| `datasets` | list of Dataset | yes | |
| `ossie` | Ossie reference | no | The Ossie semantic model that describes this source (section 6) |

A `locator` MUST NOT contain a password, token or key.

### 4.2 Dataset

A table, a collection, a file, a document or a page.

| Field | Type | Required | Description |
|---|---|---|---|
| `name` | string | yes | `crm.customers`, `exports/orders.csv`, `Employee handbook` |
| `type` | `table`, `collection`, `file`, `document`, `page` | yes | `collection` is a set of documents in a document or key-value store: a MongoDB or Firestore collection, an Elasticsearch index, a DynamoDB table |
| `description` | string | no | |
| `fields` | list of Field | no | Columns or keys; for tables, collections and structured files |
| `topics` | list of Classification | no | `topic` classes found in the content; for documents and pages |
| `sensitivity` | Sensitivity | no | Overrides the level computed from fields and topics |

A dataset's computed sensitivity is the strictest of its fields' and topics' sensitivities.

### 4.3 Field

| Field | Type | Required | Description |
|---|---|---|---|
| `name` | string | yes | Column name, or for nested data a field path (below) |
| `datatype` | string | no | As reported by the source |
| `classes` | list of Classification | no | Empty means nothing private was found |
| `sensitivity` | Sensitivity | no | Overrides the strictest of its classes |
| `handling` | Handling | no | Overrides the strictest of its classes |
| `identifier` | string | no | The id of an Identifier this field holds |
| `ossie_field` | string | no | `dataset.field` in the referenced Ossie model |

Field paths for nested data (collections and JSON files): keys joined with `.`, and `[]` after a key
whose value is a list, so every element is covered. Examples: `email`, `address.city`,
`orders[].card.last4`, `contacts[].phone`. A path names the field wherever it occurs in the dataset's
documents; documents that lack it are allowed.

### 4.4 Classification

| Field | Type | Required | Description |
|---|---|---|---|
| `class` | string | yes | A class id from the catalog, or a concept id from this model |
| `confidence` | number 0 to 1 | yes | |
| `status` | Status | yes | |
| `evidence` | list of Evidence | no | |

Evidence has `kind` (`name`, `values`, `detector`, `person`), `detail` (text) and, for `values`,
`share` (the share of sampled values that matched, 0 to 1) and `sampled` (how many were
sampled). Evidence MUST NOT contain data values.

### 4.5 Concept

Something the organization calls confidential in its own words.

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | yes | Unique in the model, outside the catalog's namespaces: `org.coachee_notes` |
| `label` | string | yes | |
| `description` | string | yes | Written as an admin would define it; tools MAY embed it to match text by meaning |
| `extends` | string | yes | The catalog class it specializes: `special.health`, `confidential.customers` |
| `sensitivity` | Sensitivity | no | Defaults to the class's; MUST NOT be lower |
| `handling` | Handling | no | Defaults to the class's; MUST NOT be less protective |
| `synonyms` | list of string | no | |
| `cues` | list of string | no | Phrases that suggest it in text |
| `name_hints` | list of string | no | Field or column names that hold it: `pricing_exception`, `special_discount` |
| `status` | Status | yes | |

### 4.6 Identifier

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | yes | |
| `label` | string | yes | `Coachee ID` |
| `class` | string | yes | Class or concept id |
| `pattern` | string | yes | A regular expression in the common subset of ECMAScript, Python and RE2 (no lookbehind, no backreferences) that matches one whole value |
| `keywords` | list of string | no | Words that, when near a match, confirm it |
| `status` | Status | yes | |

### 4.7 Term

| Field | Type | Required | Description |
|---|---|---|---|
| `term` | string | yes | Matched case-insensitively as a whole word |
| `class` | string | yes | Class or concept id |
| `status` | Status | yes | |

### 4.8 Provenance

`generator` (name and version), `generated_at` (RFC 3339 time), `reviewed_by` (list of names)
and `notes`.

### 4.9 Classification setting

How an organization classifies a catalog class across all of its data. Use it when a class matters more to
this organization than the catalog's default, or when the organization names it in its own way. A public
company before results day, for example, treats revenue as restricted, and its finance team calls the
column `net_sales`.

| Field | Type | Required | Description |
|---|---|---|---|
| `class` | string | yes | A catalog class id: `confidential.revenue` |
| `sensitivity` | Sensitivity | no | Replaces the class's default; MUST NOT be lower |
| `handling` | Handling | no | Replaces the class's default; MUST NOT be less protective |
| `name_hints` | list of string | no | The organization's field names for this class, added to the catalog's |
| `cues` | list of string | no | The organization's phrases for this class, added to the catalog's |
| `reason` | string | yes | Why, in the words of whoever decided it |
| `status` | Status | yes | |

A class appears at most once. Concepts that extend the class inherit the new levels, and a concept's own
`sensitivity` and `handling` MUST NOT be lower than them.

```yaml
classifications:
  - class: confidential.revenue
    sensitivity: restricted
    handling: block
    name_hints: [net_sales, gross_bookings]
    cues: [quarterly sales, bookings number]
    reason: Revenue is inside information until results are published.
    status: certified
```

### 4.10 Customizing for an organization

An organization describes its own data with five tools, from broadest to narrowest. None of them can lower
the protection the catalog gives a class; to share something more freely with one destination, use a rule
override with a `reason` (section 5).

| To... | Use | example |
|---|---|---|
| Make a catalog class stricter, or give it the organization's field names and phrases | `classifications` (4.9) | Revenue is restricted; it lives in `net_sales` |
| Define a confidential topic the catalog does not have | `concepts` (4.5) | `org.pricing_exceptions` extends `confidential.pricing` |
| Teach tools an identifier format | `identifiers` (4.6) | Matter numbers `M-[0-9]{4}-[0-9]{4}` |
| Mark a word as confidential in itself | `terms` (4.7) | `Project Juniper` is `confidential.deals` |
| Say what one field holds, or set its level | `sources` → `fields` (4.3) | `crm.accounts.arr` is `confidential.revenue`, restricted |

### 4.11 Overview: industry, frameworks and data types

A model's sources say where private data is. A reader, human or agent, first wants to know what kinds of data
there are and what may be done with each. `description`, `industry`, `frameworks` and `data_types` say that at
the top of the document. They are a summary: a generator derives them from the rest of the model and its
catalog.

- A decision point MUST NOT decide from these fields. Sensitivity, handling and actions come from the classes,
  the classification settings and the rules (sections 4 and 5); where a summary disagrees with them, the
  summary is wrong.
- A generator that writes them MUST write them again whenever it changes the model, and SHOULD list in
  `sources` only the datasets and fields where it found private or confidential data. A model is not a copy
  of a database schema.
- A tool that edits a model without being able to derive them SHOULD remove them or say that they are out
  of date.
- A version of the model made for enforcement points MAY leave them out.

**Industry**

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | yes | An industry preset id (section 7): `healthcare`, `finance`, `generic`, ... |
| `label` | string | yes | |
| `naics` | string | no | The NAICS 2022 code it was chosen by, 2 to 6 digits |
| `description` | string | no | |
| `basis` | string | no | How it was chosen, in words: set by a person, or guessed from the data |

**Framework**: a law or standard, one of the catalog's references (3.3).

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | yes | The reference id: `gdpr`, `hipaa`, `pci_dss`, ... Unique in the list |
| `title` | string | yes | |
| `url` | string | no | |
| `data_types` | integer | no | How many of the model's data types it names |
| `basis` | string | no | Why it is listed, in words: chosen by a person, or because it names data found |

**Data type**: one class or concept that the model's sources, identifiers, terms or concepts use.

| Field | Type | Required | Description |
|---|---|---|---|
| `class` | string | yes | A catalog class or a concept of this model. Listed once |
| `label` | string | yes | |
| `group` | string | no | The catalog group, or `organization` for a concept |
| `description` | string | no | |
| `extends` | string | no | For a concept, the class it extends |
| `sensitivity` | Sensitivity | yes | As section 4 gives it for this class |
| `handling` | Handling | yes | As section 4 gives it for this class |
| `destinations` | map of destination to Action | yes | The action section 5 gives for each destination category, with no mode and no purpose |
| `risk` | Risk | no | `score`, an integer from 0 to 100, and `level`: `low`, `medium`, `high` or `critical` |
| `found_in` | object | no | Counts of `fields`, `documents`, `identifiers` and `terms` that carry the class, and the ids of the `sources` |
| `review` | Status | no | `certified` when every entry that carries the class is certified, else `proposed` |
| `frameworks` | list | no | For each framework that names this data: its `id` and `clauses`, each with `clause` (the reference's own numbering), an optional `note` and an optional `summary` |

How a risk score is computed is the generator's choice; it SHOULD say how in its documentation. A clause
`summary` is a description in plain words, never the legal text, and a reader MUST NOT take it for the text.
When `frameworks` is present, every framework a data type names MUST be listed in it.

## 5. Rules

Rules decide the action for content of a given sensitivity going to a given destination.

| Field | Type | Description |
|---|---|---|
| `default` | map of Sensitivity → map of Destination → Action | The matrix below, overridden cell by cell |
| `overrides` | list of Override | Exceptions for one class, concept or dataset |

An Override has `target` (a class, concept or dataset name), `destination` and `action`, and an
optional `reason`. Since 0.2 it MAY also have:

| Field | Type | Description |
|---|---|---|
| `id` | string | A stable name, unique in the model, reported in decisions |
| `purpose` | Purpose id | The override applies only to requests made for this purpose |
| `requires` | Requirement, or `any_of` a list of Requirements | The override applies only when the mode used meets it |
| `obligations` | list of Obligation | What the sender must do when the override applies |
| `on_unmet` | `block` (default), `review` or `fall_through` | The action when `requires` is not met |

An override with `purpose` or `requires` is **conditional**. A model lists the purposes it uses in a root
`purposes` list (`id`, `label`, optional `description`); an override MUST NOT name a purpose that is not
listed.

A Requirement has one or more of `mechanism`, `key_custody`, `plaintext_access`, `retention`, `regions`
and `assurance` (`approved` or `verified`; `approved` when omitted). A mode meets a Requirement when its
`mechanism` and `key_custody` are equal to the required ones, its `plaintext_access` and `retention` are
no less protective than required, its `region` is one of `regions`, and its effective assurance (2.7) is
at least the required one.

Default matrix (applies when a model has no `rules`, and fills any cell a model omits):

| Sensitivity | internal | partner | external_ai | public |
|---|---|---|---|---|
| `public` | allow | allow | allow | allow |
| `internal` | allow | allow | allow | review |
| `confidential` | allow | handling | handling | block |
| `restricted` | handling | block | block | block |

Resolution for one piece of content:

1. Find every classification that applies (fields, topics, concepts, identifiers, terms).
2. For each, take its sensitivity and handling (entry override, else concept, else class).
3. Look up the action as described below. `handling` resolves to the entry's handling.
4. The content's action is the strictest of the actions, in the order `allow` < `generalize` <
   `pseudonymize` < `redact` < `review` < `block`. Content with no classification is `allow`.

Looking up the action for one classification, a destination category, the mode used (5.1) and the
purpose the caller is authorised for, if any:

1. The **matching** overrides are those whose `destination` equals the category and whose `target`
   equals the class or concept id, or the name of the dataset the content comes from. Matching is exact:
   an override on a class does not cover a concept that extends it.
2. Take the matching overrides in the order they are written. For each:
   1. If it is conditional and any matching override is an unconditional `block`, skip it.
   2. If it has a `purpose` that is not the caller's authorised purpose, skip it.
   3. If it has `requires` and the mode does not meet it: when `on_unmet` is `fall_through`, skip it;
      otherwise the action is `on_unmet` (`block` when omitted), the decision carries no obligations,
      and the lookup ends.
   4. Otherwise the action is the override's `action` with its `obligations`, and the lookup ends.
3. If no override ended the lookup, the action is the matrix cell for the sensitivity and the category.

The decision reports the rule that ended the lookup: the override's `id`, or `overrides[N]` (its position in the list, the first being 0) when it has none, or `default.<sensitivity>.<destination>` for the matrix. When step 1 skipped a
conditional override, the unconditional `block` is reached in its own turn and is the rule reported.

So the first applicable override wins, a conditional override has no effect where an unconditional
`block` matches (neither its action nor its `on_unmet`), and a requirement that is not met never results in the override's action. With no registry, no mode and
no purpose, this is exactly the 0.1 behaviour for a model without conditional overrides.

### 5.1 Destination registry

A destination category says what kind of party receives content. A registry lists the actual services
behind the categories and how each one processes content. It is a separate document because the privacy
model describes an organization and the registry describes one deployment.

| Field | Type | Description |
|---|---|---|
| `id` | string | Required. Unique; MUST NOT be a category name |
| `label` | string | Optional display name |
| `category` | Destination | Required. The category this service belongs to |
| `endpoints` | list of host patterns | Optional. Hosts the service is reached at; `*` matches any run of characters and nothing else is a wildcard |
| `modes` | list of Mode | At least one. Each has `id`, `mechanism`, `plaintext_access`, `key_custody`, `retention`, `assurance`, and optional `region`, `operations` (the operations the mode supports, informative) and `evidence` |

The registry itself has `opp`, `name`, `destinations`, and optional `version` and `description`. For a
`local` mode, `provider` in `plaintext_access` means whoever operates the system, which is the
organization itself.

A mode whose `assurance` is `approved` or `verified` MUST list evidence, and `verified` MUST list an
`attestation` or a `client_build`. A `plaintext` mode has `plaintext_access: provider`.

A request names either a category or a registry id. A category alone means an ordinary `plaintext`
service with `asserted` assurance. When a registry entry has more than one mode the request MUST name
the mode. A query engine MUST resolve the destination and its mode from its own registry and MUST NOT
accept a description of the mode from the caller.

### 5.2 Purposes

A purpose is a named use, such as `medical_analysis`. A caller may state a purpose, but a statement
is not an authorisation. A query engine MUST apply an override's `purpose` only when its own
configuration authorises the caller for that purpose, and MUST report in the decision whether the
purpose was `authorised` or only `asserted`.

### 5.3 Decision

A query engine answers a check with a Decision. Besides the verdict and the findings it MUST contain:

| Field | Description |
|---|---|
| `id`, `at`, `expires` | A unique id and the time window in which the decision may be acted on |
| `destination` | The category, and the registry id, mode, mechanism and effective assurance used |
| `purpose` | The purpose and whether it was `authorised` or `asserted`, when one was given |
| `model`, `registry` | Name and content digest of the documents the decision was made with |
| `content_digest` | A digest of the content that was checked |
| `rules` | The id of every rule that produced a finding's action |
| `obligations` | The union of the obligations of the rules that applied |
| `evidence` | The `ref` of the evidence the mode's assurance rests on |
| `detectors` | The detectors that looked at the content and what each covers |

A decision also states the `stage` of the check (`input`, `output` or `tool_call`). A response MAY carry
a human-readable `summary` and the transformed `safe_content` next to the decision; they are not part of
the record. A decision holds no data value. It applies only to the content with that digest, that destination and
mode, until `expires`. A sender MUST ask again when any of them changes.

When a decision carries obligations and the caller has not declared that it handles obligations, the
engine MUST answer `review` in place of a less strict verdict.

Checking a model's answer, or a tool call an agent is about to make, is the same operation: a check of
that content against the destination it is about to go to.

## 6. Ossie interoperability

A privacy model can describe data that an Ossie semantic model already describes:

- `Source.ossie` holds `name` and an optional `url` of the Ossie model.
- `Field.ossie_field` holds the Ossie `dataset.field` name.

A privacy model MAY instead be carried inside an Ossie document as a non-portable extension with
`vendor_name: OPP` and the privacy model's fields under `data`, until Ossie defines a portable
place for privacy metadata.

## 7. Industry presets

A presets document (`schema/presets.schema.json`) gives starting points by industry. The baseline
presets, `presets/industries.preset.yaml`, cover 15 industry groups matched by NAICS 2022 code
prefix (the longest matching prefix wins).

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | yes | `healthcare`, `finance`, `hr`, ... |
| `label` | string | yes | |
| `naics_prefixes` | list of string | yes | NAICS 2022 code prefixes, 2 to 6 digits |
| `focus_classes` | list of string | yes | Catalog classes most likely to matter in this industry |
| `typical_identifiers` | list of string | no | Identifier kinds, described in words, never as real values |
| `typical_documents` | list of string | no | |

A preset only proposes: a generator MAY use it to rank classes and to look for the identifiers it
names, and MUST NOT lower any class's sensitivity because of it.

## 8. Conformance

- A **conforming document** validates against its JSON Schema, and every class and concept id it
  uses resolves.
- A **conforming generator** writes conforming documents, writes no data values anywhere, marks
  its entries `proposed`, and preserves `certified` entries.
- A **conforming query engine** (a decision point) applies section 5 exactly and returns, for every
  finding, the class or concept, its sensitivity, the action, the rule and the reason, in a Decision (5.3).
  It passes every case in `conformance/cases.json` and rejects every document in `conformance/invalid/`.
  A clean result means the engine's detectors found nothing; it MUST NOT be presented as proof that the
  content holds nothing sensitive.
- A **conforming enforcement point** is whatever sends the content: a gateway, a proxy, an application
  or an agent runtime. It sends content only as a decision allows, applies the transformation the action
  names, and fulfils every obligation of the decision before sending. A caller that receives a decision
  and sends the content without fulfilling an obligation does not conform. A check that an agent may
  skip is advice, not enforcement.

## 9. Version history

- **0.2.0.dev0**: sharing rules can depend on how a destination processes content. Added the destination
  registry (5.1), conditional overrides with `purpose`, `requires`, `obligations` and `on_unmet` (5), the
  Decision (5.3), the Mechanism, Assurance and Obligation enumerations (2.6 to 2.8), the version rule (1.1)
  and the enforcement point role (8). Wrote down the override order, exact target matching and the empty
  case, which 0.1 left to the reference implementation. Every 0.1 document is valid unchanged; schemas
  are published under `/schema/0.2/`.

  Later in 0.2.0.dev0: privacy models gained `industry`, `frameworks` and `data_types` (4.11), a summary of
  the model by kind of data that a generator derives and no decision point decides from. A model that uses
  none of them is valid unchanged.

- **0.1.0.dev0**: first draft. The baseline catalog was later expanded from 33 to 179 classes and gained the
  `financial` and `national_id` groups and references to 30 laws and standards; privacy models gained
  `classifications` (4.9) and concept `name_hints`; with a `collection` dataset type and field paths for nested data; every earlier class id
  is unchanged.
