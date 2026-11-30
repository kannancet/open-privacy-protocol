# Contributing to OPP Spec

Thank you for helping build the Open Privacy Protocol. This repository holds the specification, JSON Schemas, baseline catalog, industry presets and the reference validator.
Issues, pull requests, reviews and documentation are all welcome.

## Ground rules

- **Never put real personal data or real secrets** in code, tests, fixtures, issues or pull
  requests. Use obviously fictional values (`jane@example.com`, `CE-123456`).
- **Security problems go to [SECURITY.md](SECURITY.md)**, not to public issues.
- Open an issue before starting a large change, so we can agree on the approach first.
- Be kind. This project follows the [Code of Conduct](CODE_OF_CONDUCT.md).

## Development setup

```bash
python -m venv .venv && . .venv/bin/activate
pip install -e ".[test]"
pytest
opp validate examples/*.opp.yaml
```

## Proposing a change to the specification

Changes to `spec/`, `schema/`, `catalog/` or `presets/` change the standard, so they follow a
short process:

1. **Open an issue** describing the problem, who it affects and a proposed change. Link any law,
   standard or real-world data model that motivates it.
2. **Discuss** until there is rough consensus among maintainers and participants.
3. **Open a pull request** that updates the specification text, the JSON Schemas, the baseline
   catalog or presets, the examples and the tests together, and adds a line to the version history
   (spec section 9).
4. Breaking changes are batched into the next minor version while the spec is below `1.0`.

New catalog classes need a description, a default sensitivity and handling, and at least one
reference (GDPR, HIPAA, PCI DSS, CCPA or another named source).

Changes to the website live in `website/`; preview them with
`pip install -r website/requirements.txt && mkdocs serve -f website/mkdocs.yml`. Maintainers publish
the site with `website/deploy/deploy.sh`. The home page demo replays real engine output; regenerate it with
`python website/tools/demo.py` after changing the example model.

## Pull requests

- Keep each pull request focused on one change, with tests and documentation updated alongside it.
- Explain *why* in the description; the diff shows *what*.
- All checks must pass before review.
- By contributing, you agree that your contribution is licensed under the
  [Apache License, Version 2.0](LICENSE).

## Where to start

Issues labelled `good first issue` are a good entry point. Questions are welcome as issues too.
