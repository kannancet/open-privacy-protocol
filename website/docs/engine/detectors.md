---
title: Detectors
---

# Detectors

Detectors find what is in the content. They do not decide what may happen to it; the privacy model's
rules do. Built-in rules find values with a fixed shape: emails, phone numbers, IBANs (mod-97 checked),
payment cards (Luhn checked), IP and MAC addresses, US social security numbers, API keys with known
prefixes, private keys, JSON web tokens and `key=value` secrets. Topic classes are found from the
catalog's cue phrases and the model's concept cues. The organization's own identifiers and terms are
matched from the privacy model.

Every decision lists the detectors that looked at the content and what each covers. A clean result means
those detectors found nothing. It is not proof that the content holds nothing sensitive.

## Custom detectors

Names, addresses, organizations and free-text meaning need a machine-learning model. Any object with
a `name` and a `find(text)` method that yields spans is a detector:

```python
from opp_engine.detect import RuleDetector, Span
from opp_engine.engine import Engine

class MyNer:
    name = "my-ner"
    def find(self, text):
        for start, end, label in my_model(text):          # label: PERSON, ADDRESS, ORG, ...
            yield Span(label, start, end, score=0.9, detector=self.name)

engine = Engine(model, detectors=[RuleDetector(), MyNer()])
```

Span types map to classes through the catalog's `hints.value_types`. The generator uses the same
detectors, so a model that finds names in prompts also finds name columns whose headers say nothing.
A detector that is unsure about a class can say so, and the engine then answers `review` for that class
where the rules would not simply allow it.

## OPP Model

[OPP Model](../model/index.md) is the project's reference detector. It is pre-release: no release is
published yet, and its scores have not been validated on human-reviewed text. Once a release exists, one
folder (`model.onnx`, `tokenizer.json`, `labels.json`) adds values in free text and topic probabilities
without cue words. Meaning-based matching of an organization's own concepts is used only when the
release marks it `ready`.

```bash
opp-engine serve acme.opp.yaml --mcp --opp-model ./opp-model-v1      # or OPP_MODEL=./opp-model-v1
```

Source: [`src/opp_engine/detect.py`](https://github.com/kannancet/open-privacy-protocol-engine/blob/main/src/opp_engine/detect.py).
