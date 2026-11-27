# Privet

**An open standard for representing what is private and confidential in an organization's data.**

Agents and AI tools move company data around without knowing what that company considers
confidential. Privet gives them a shared, machine-readable answer: which fields and documents
hold which kinds of private data, the organization's own confidential concepts and identifier
formats, and what may be shared with whom.

- **Catalog**: a shared vocabulary of 33 classes (personal data, GDPR special categories,
  credentials, business-confidential topics), each with a default sensitivity and handling and
  references to GDPR, HIPAA, PCI DSS and the CCPA: [`catalog/baseline.catalog.yaml`](catalog/baseline.catalog.yaml).
- **Privacy model**: one organization's representation, generated from its sources and reviewed by
  people: [example](examples/northwind-coaching.privet.yaml).
- **Sharing rules**: a sensitivity × destination matrix (internal, partner, external AI, public)
  that resolves to allow, generalize, pseudonymize, redact, review or block.

Specification: [`spec/spec.md`](spec/spec.md) · Architecture: [`docs/architecture.md`](docs/architecture.md) ·
JSON Schemas: [`schema/`](schema/)

The toolkit that generates privacy models from databases, files, documents and web pages, and
serves them to agents over HTTP and MCP, is [`privet-kit`](https://github.com/kannancet/privet-kit).

## Use

```bash
pip install -e .
privet validate examples/northwind-coaching.privet.yaml
privet classes --group special
```

```python
import privet
m = privet.Model("examples/northwind-coaching.privet.yaml")
m.action("personal.email", "external_ai")      # 'pseudonymize'
m.action("special.health", "external_ai")      # 'block'
```

## Status

Draft `0.1.0.dev0`. Documents and schemas may change before 0.1.0. Privet is intended for proposal
to the Apache Software Foundation Incubator; it is not an Apache project.

## Relation to Apache Ossie

Ossie standardizes what data means (datasets, fields, metrics). Privet standardizes what is private
in it. A privacy model can point at the fields of an Ossie semantic model (`ossie`, `ossie_field`),
or travel inside an Ossie document as a non-portable extension (spec section 6).

## License

Apache License 2.0. See [LICENSE](LICENSE) and [NOTICE](NOTICE).
