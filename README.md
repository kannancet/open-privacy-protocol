# Apache Privet

**An open standard, toolkit and model for representing what is private and confidential in any
organization's data, so that every agent and tool can know before it shares.**

> Privet is intended for proposal to the Apache Software Foundation Incubator. It is not yet an
> Apache project; "Apache Privet" is used here as the intended name.

Apache Privet has three parts, all under the Apache License 2.0:

| Part | Repository | What it is |
|---|---|---|
| **Privet Spec** | `privet` (this repository) | The standard: specification, JSON Schemas, baseline catalog of 33 classes, industry presets, validator |
| **Privet Kit** | [`privet-kit`](https://github.com/kannancet/privet-kit) | Connectors for databases, files, documents and web pages; the generator that writes an organization's privacy model; the query server agents call over MCP or HTTP |
| **Privet Sense** | [`privet-sense`](https://github.com/kannancet/privet-sense) | The open-weight model that recognizes private values and confidential topics in any text, and its training pipeline |

```
 any source ──► Privet Kit generate ──► <org>.privet.yaml ──► Privet Kit serve ──► any agent
                     ▲  uses Privet Sense      (Privet Spec)        ▲  uses Privet Sense     (MCP / HTTP)
```

## Privet Spec

- **Catalog** ([`catalog/baseline.catalog.yaml`](catalog/baseline.catalog.yaml)): personal data, the
  GDPR special categories, credentials and business-confidential topics, each with a default
  sensitivity and handling and references to GDPR, HIPAA, PCI DSS and the CCPA.
- **Privacy model** ([example](examples/northwind-coaching.privet.yaml)): one organization's
  representation: where its private data lives, its own confidential concepts, identifier formats
  and terms, and its sharing rules.
- **Presets** ([`presets/industries.preset.yaml`](presets/industries.preset.yaml)): starting points
  for 15 industries, matched by NAICS 2022 code.
- **Sharing rules**: a sensitivity × destination matrix (internal, partner, external AI, public)
  that resolves to allow, generalize, pseudonymize, redact, review or block.

Specification: [`spec/spec.md`](spec/spec.md) · Architecture: [`docs/architecture.md`](docs/architecture.md)

```bash
pip install -e .
privet validate examples/northwind-coaching.privet.yaml
privet classes --group special
```

```python
import privet
m = privet.Model("examples/northwind-coaching.privet.yaml")
m.action("personal.email", "external_ai")      # 'pseudonymize'
privet.preset_for_naics("622110")["id"]         # 'healthcare'
```

## Relation to Apache Ossie

Ossie standardizes what data means (datasets, fields, metrics); Privet standardizes what in it is
private. A privacy model can point at the fields of an Ossie semantic model, or travel inside an
Ossie document as a non-portable extension (spec section 6).

## Status

Draft `0.1.0.dev0`. Documents and schemas may change before 0.1.0.

## License

Apache License 2.0. See [LICENSE](LICENSE) and [NOTICE](NOTICE).
