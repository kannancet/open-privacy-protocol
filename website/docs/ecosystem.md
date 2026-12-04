---
title: Ecosystem
---

# Ecosystem

OPP is useful in proportion to the number of tools that read it. This page lists implementations and
related standards. To add yours, open a pull request against
[`website/pages.py`](https://github.com/kannancet/open-privacy-protocol/blob/main/website/pages.py), which generates this page.

## Project implementations

| Project | Role | Status |
|---|---|---|
| [`opp` reference package](https://github.com/kannancet/open-privacy-protocol/tree/main/src/opp) | Reference loader, validator and rule resolution (`Model.decide`, `Destinations`), with the `opp` command line | Tracks the specification draft |
| [OPP for Python](https://github.com/kannancet/opp-python) | `pip install open-privacy-protocol`: the reference package plus a client for OPP Engine | Alpha on PyPI (`0.2.0a2`) |
| [OPP for JavaScript](https://github.com/kannancet/opp-js) | `npm install open-privacy-protocol`: the same API for Node.js, Bun and Deno | Alpha on npm (`0.2.0-alpha.2`) |
| [OPP Engine](https://github.com/kannancet/open-privacy-protocol-engine) | Reference generator and query engine, a decision point served over MCP and HTTP | Alpha on PyPI (`0.2.0a2`) |
| [OPP Model](model/index.md) | Reference detector (ONNX) for private values and confidential topics | Preview `v1` on [Hugging Face](https://huggingface.co/tiny-bubble-company/opp-model) |

The project does not ship an enforcement point (a gateway or proxy that sends content only as a decision
allows) and does not run a hosted service. Both are open for others to build.

## Conformance

The [`conformance/`](https://github.com/kannancet/open-privacy-protocol/tree/main/conformance) directory holds the fixtures for query engines: one
privacy model, one destination registry, the expected action, rule and obligations for each case, and
documents that must be rejected. An engine that returns the expected answer for every case and rejects
every invalid document conforms to section 5 of the specification.

## Related standards

| Standard | Relation |
|---|---|
| Ossie semantic models | Ossie describes what data means; OPP describes what in it is private. A privacy model can point at Ossie fields or travel inside an Ossie document as an extension. |
| [Model Context Protocol](https://modelcontextprotocol.io/) | OPP Engine serves privacy models to agents as an MCP server. |
| [JSON Schema](https://json-schema.org/) | All OPP documents are defined by JSON Schemas (draft 2020-12). |
