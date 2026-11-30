---
title: Ecosystem
---

# Ecosystem

OPP is useful in proportion to the number of tools that read it. This page lists implementations and
related standards. To add yours, open a pull request against
[`website/docs/ecosystem.md`](https://github.com/kannancet/open-privacy-protocol/blob/main/website/docs/ecosystem.md).

## Project implementations

| Project | Role |
|---|---|
| [OPP Engine](https://github.com/kannancet/open-privacy-protocol-engine) | Reference generator and query engine (MCP, HTTP) |
| [OPP Model](https://github.com/kannancet/open-privacy-protocol-model) | Reference open-weight detector (ONNX) |
| [`opp` Python package](https://github.com/kannancet/open-privacy-protocol) | Reference loader, validator and rule resolution |

## Adopters

| Product | How it uses OPP |
|---|---|
| **Shadow** | An endpoint privacy layer for AI traffic. It reports findings as OPP class ids, loads OPP Model as an on-device detector, and imports an organization's privacy model as policy. |

## Related standards

| Standard | Relation |
|---|---|
| [Apache Ossie](https://ossie.apache.org/) | Ossie describes what data means; OPP describes what in it is private. A privacy model can point at Ossie fields or travel inside an Ossie document as an extension. |
| [Model Context Protocol](https://modelcontextprotocol.io/) | OPP Engine serves privacy models to agents as an MCP server. |
| [JSON Schema](https://json-schema.org/) | All OPP documents are defined by JSON Schemas (draft 2020-12). |
