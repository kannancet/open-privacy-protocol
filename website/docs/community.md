---
title: Community
---

# Community

Open Privacy Protocol is developed in the open, under the Apache License 2.0. Everyone is welcome to
take part: privacy and legal specialists, data engineers, agent builders and tool vendors.

## Ways to contribute

- **Review the draft.** Read the [specification](spec/index.md) and open an issue for anything unclear,
  missing or wrong.
- **Extend the catalog.** Propose classes for your industry or jurisdiction, with their legal references.
- **Build an implementation.** Write a generator, a query engine, an enforcement point or a detector in
  your language of choice, and run it against the [conformance fixtures](https://github.com/kannancet/open-privacy-protocol/tree/main/conformance).
- **Share a privacy model.** Fictional but realistic examples help everyone test their tools.

## Repositories

One project, five repositories:

| Repository | Contents |
|---|---|
| [open-privacy-protocol](https://github.com/kannancet/open-privacy-protocol) | Specification, schemas, catalog, presets, conformance fixtures, reference validator and this website |
| [open-privacy-protocol-engine](https://github.com/kannancet/open-privacy-protocol-engine) | Generator and query engine |
| [opp-python](https://github.com/kannancet/opp-python) | Python SDK, published on PyPI as `open-privacy-protocol` |
| [opp-js](https://github.com/kannancet/opp-js) | JavaScript and TypeScript SDK, published on npm as `open-privacy-protocol` |
| open-privacy-protocol-model | Reference detector model and its training pipeline. Releases are published on Hugging Face (`tiny-bubble-company/opp-model`) |

## How decisions are made

Changes to the standard start as an issue, are discussed until there is rough consensus, and land as
a pull request that updates the specification, schemas, catalog and examples together. While the
specification is below `1.0`, breaking changes are batched into the next minor version.


## Code of conduct and security

Participation follows the [Contributor Covenant](https://github.com/kannancet/open-privacy-protocol/blob/main/CODE_OF_CONDUCT.md). Report security
problems privately as described in [SECURITY.md](https://github.com/kannancet/open-privacy-protocol/blob/main/SECURITY.md).
