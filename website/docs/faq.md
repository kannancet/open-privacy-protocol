---
title: FAQ
---

# Frequently asked questions

??? question "Is OPP a product?"
    No. OPP is an open specification. OPP Engine and OPP Model are reference implementations under the
    Apache License 2.0, and any vendor can build their own.

??? question "How is OPP different from a data catalog's PII tags?"
    Catalog tags usually say *whether* a column is personal data. OPP adds how sensitive it is, how it
    may be handled, where it may go, the organization's own confidential concepts and identifiers, the
    evidence behind each classification, and whether a person has certified it.

??? question "Does OPP replace data-loss prevention?"
    No. OPP is the shared description that DLP tools, proxies, agents and catalogs can all read.
    Enforcement remains the job of those tools.

??? question "Does any data leave my organization?"
    No. A conforming generator reads sample values only to classify them and never writes a value into
    a model, report or log. The query engine runs next to the agent.

??? question "How does OPP relate to Ossie semantic models?"
    Ossie standardizes what data means; OPP standardizes what in it is private. A privacy model can
    reference the fields of an Ossie semantic model, so organizations do not describe their data twice.

??? question "Which regulations does the catalog cover?"
    Baseline classes carry references to GDPR, HIPAA, PCI DSS and the CCPA. Organizations and
    industry presets can add others.

??? question "Does OPP encrypt or protect data itself?"
    No. OPP says what may be used where, and under which conditions. Redaction, pseudonymization,
    encryption, trusted execution environments and local models are ways to meet a condition, and a rule
    can name any of them. Encryption and enclaves protect content while it is processed. They do not
    decide whether the use is permitted, for which purpose, or what happens to the result.

??? question "Is OPP stable?"
    Not yet. It is a draft (`0.2.0.dev0`) and may change before `0.2.0`.
