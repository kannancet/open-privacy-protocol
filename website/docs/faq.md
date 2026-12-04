---
title: FAQ
---

# Frequently asked questions

??? question "Is OPP a product?"
    No. OPP is an open specification under the Apache License 2.0. OPP Engine and the Python and
    JavaScript SDKs are reference tools under the same licence, and any vendor can build their own. OPP
    Model, the reference detector, is an open-weight preview on Hugging Face. There is no hosted service:
    you run the tools yourself.

??? question "How is OPP different from a data catalog's PII tags?"
    Catalog tags usually say *whether* a column is personal data. OPP adds how sensitive it is, how it
    may be handled, where it may go, under which conditions and for which purpose, the organization's
    own confidential concepts and identifiers, the evidence behind each classification, and whether a
    person has certified it.

??? question "Does OPP replace data-loss prevention?"
    No. OPP is the shared description that DLP tools, proxies, agents and catalogs can all read, and the
    format of the decision they act on. Enforcement remains the job of those tools.

??? question "Does a check enforce anything?"
    No. A query engine is a decision point: it returns a verdict, the findings, a safe version of the
    content and any obligations. Whatever sends the content is the enforcement point, and it has to act
    on the decision. A check that an agent may skip is advice. Where a rule must hold, put the check in
    a gateway, a proxy or application code the agent cannot bypass.

??? question "Does any data leave my organization?"
    Not through OPP's tools. A conforming generator reads sample values only to classify them and never
    writes a value into a model, report or log. The query engine runs next to the agent, on your own
    machines, and a decision holds no data value.

??? question "How does OPP relate to Ossie semantic models?"
    Ossie standardizes what data means; OPP standardizes what in it is private. A privacy model can
    reference the fields of an Ossie semantic model, so organizations do not describe their data twice.

??? question "Which regulations does the catalog cover?"
    The baseline catalog's 179 classes carry references to 30 laws and standards,
    among them GDPR, UK GDPR, HIPAA, PCI DSS, the CCPA, GLBA, LGPD, PIPL and ISO 27001; see
    [Compliance coverage](compliance.md). A reference shows where a source names a class. It is a
    starting point, not legal advice, and using OPP does not by itself make an organization compliant.

??? question "Does OPP encrypt or protect data itself?"
    No. OPP says what may be used where, and under which conditions. Redaction, pseudonymization,
    encryption, trusted execution environments and local models are ways to meet a condition, and a rule
    can name any of them. Encryption and enclaves protect content while it is processed. They do not
    decide whether the use is permitted, for which purpose, or what happens to the result.

??? question "Does the reference engine verify attestations or sign decisions?"
    No. OPP Engine records the evidence a destination's mode lists and stops counting it once it has
    expired. It does not verify an attestation or a client build cryptographically, so whoever maintains
    the destination registry has to check the claim before recording it as `verified`. Decisions are
    not signed, and purposes are authorised per engine instance, not per caller.

??? question "Is OPP stable?"
    Not yet. The specification is a draft (`0.2.0.dev0`) and may change before `0.2.0`. The SDKs are
    alpha releases on PyPI (`0.2.0a2`) and npm (`0.2.0-alpha.2`). The engine that implements 0.2 is on
    PyPI as `open-privacy-protocol-engine` (`0.2.0a2`). OPP Model `v1` is a preview on Hugging Face.
