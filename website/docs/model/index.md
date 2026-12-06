---
title: OPP Model
---

# OPP Model

OPP Model is the reference detector of the Open Privacy Protocol. It is one small model,
meant to be used the same way by every organization: it finds private values in text, scores the OPP
topic classes, and produces a text vector for matching an organization's own concepts by meaning. It is
designed to run on an ordinary laptop CPU, so that text does not have to leave the machine to be
classified. The model detects. It does not decide: the rules of a privacy model turn its findings into
an action.

!!! note "Preview release: v1 on Hugging Face"
    OPP Model `v1` is published on [Hugging Face](https://huggingface.co/tiny-bubble-company/opp-model) as a public
    preview (Apache 2.0, 39 MB int8 ONNX). It meets its size, memory and int8 accuracy targets but not yet
    its precision, false-positive and latency targets; the release's `metrics.json` has every figure.
    [OPP Engine](../engine/index.md) downloads it on first use and applies it when generating, and every
    class it finds is `proposed` until a person reviews it. The engine still works without it, on its
    built-in rules.

## Use it

```bash
pip install open-privacy-protocol-engine
opp-engine scan ./data --org "Acme"          # downloads OPP Model once, then uses it
opp-engine model pull                                  # or download it ahead of time
opp-engine model info                                  # version, cache folder, acceptance results
```

Each engine release pins a model release and checks its SHA-256 digests. New versions are published on
Hugging Face as new tags; `OPP_MODEL_REVISION` picks one, and `OPP_MODEL=off` turns the model off. See
[Detectors and OPP Model](../engine/detectors.md#opp-model).

## Outputs

One int8 ONNX file (opset 17). Inputs are only `input_ids` and `attention_mask`.

| Output | Shape | Meaning |
|---|---|---|
| `logits` | `[batch, seq, 17]` | BIO tags for 8 value types, each mapped to an OPP class |
| `category_logits` | `[batch, 15]` | 15 OPP topic classes: seven `confidential.*` classes and eight GDPR special categories `special.*` |
| `text_vec` | `[batch, 256]` | A text vector used to match an organization's own concepts by their description |

The 8 value types are names, organizations, addresses, locations, dates of birth, ID numbers, usernames
and secrets. Values with a fixed shape, such as emails, phone numbers, IBANs and card numbers, are left
to rule detectors. Concept matching through `text_vec` is used only when a release marks it `ready`;
otherwise its status is `experimental` and runtimes must not use it.

Nothing is trained per organization, and no organization's data is used for training.

## Benchmark

OPP Model v1 against other open detectors, on the release's held-out test set: 1,183 texts in 7 languages
(English, French, German, Spanish, Italian, Portuguese, Dutch) with 4,900 labelled values of the 8 value
types. Recall is the share of those values a detector found; precision is the share of what it reported that
was right.

| Detector | Recall | Precision | F1 | Harmless texts flagged |
|---|---|---|---|---|
| **OPP Model v1** | 79.6% | 30.1% | 43.6% | 71.3% |
| GLiNER PII large (knowledgator) | 54.9% | 40.9% | 46.9% | 84.7% |
| GLiNER multi PII (urchade) | 54.1% | 31.0% | 39.4% | 98.1% |
| GLiNER2 privacy filter (fastino) | 48.9% | 34.8% | 40.7% | 61.2% |
| OpenAI Privacy Filter | 38.8% | 32.0% | 35.0% | 29.1% |
| Microsoft Presidio | 20.9% | 19.3% | 20.1% | 56.3% |

**Where v1 is ahead.** It finds the most: 79.6% of the labelled values, twice the share of OpenAI Privacy
Filter (38.8%) and almost four times that of Microsoft Presidio (20.9%), and it has a higher F1 than both. It does so as one 39 MB file on a CPU.

**Where it is behind.** Its precision (30.1%) is slightly below OpenAI Privacy Filter (32.0%) and below the
GLiNER models, and the largest GLiNER model has a higher F1 (46.9% against 43.6%). On 268 texts with nothing
private in them, v1 reported something in 71.3%; OpenAI Privacy Filter did so in 29.1% and Presidio in 56.3%.
This is why v1 is a preview and why everything it finds is `proposed` until a person reviews it.

**Read the figures with these limits in mind.**

- The test set is synthetic, and its labels come from the text generator. No text has been reviewed by a
  person yet; the release says so and will be scored again after review.
- Every detector's labels were mapped to OPP's 8 value types. A detector that has no label for a type, for
  example organizations or usernames in OpenAI Privacy Filter, scores zero on it, which lowers its recall here.
- Values count as found when the label matches and the character overlap is at least 50%.
- The other detectors are the teachers OPP Model was distilled from. Each ran in its default configuration;
  Presidio ran with a spaCy model for each language.
- NVIDIA GLiNER-PII is not in the comparison: its licence did not allow use in this pipeline.

Every figure, per label and per language, is in the release's
[`metrics.json`](https://huggingface.co/tiny-bubble-company/opp-model/blob/v1/metrics.json).

## How it is built

- **Distilled from permissively licensed teachers**, all Apache 2.0, with a rule-based CPU teacher.
  Teachers whose training-data licences do not allow an Apache-licensed release stay off.
- **Synthetic data at the core**: generated text stratified over all 1,012 NAICS 2022 industry codes,
  the 15 OPP topic classes with look-alike negatives, and about 20,000 company-specific categories
  with near misses, in 7 languages.
- **Public datasets on top**, only where the licence allows commercial use.
- **Meant to be verifiable**: a release is to ship `verify.py`, a held-out test set with at least 200
  human-reviewed texts, and checksums, so that anyone can reproduce the reported scores on a CPU. That
  review has not been completed.

## Acceptance criteria

These are the targets a release has to meet before it is accepted. They are not measured results.

| Check | Target |
|---|---|
| Overall overlap recall | within 3 points of the best single teacher |
| Precision | ≥ 0.60 |
| Hard-negative texts with a false positive | ≤ 5% |
| `model.onnx` size | ≤ 60 MB |
| 512-token median latency, 4 CPU threads | ≤ 60 ms |
| Peak memory | < 500 MB |
| int8 / fp32 token agreement | ≥ 98% |

A release carries a manifest that states what the model covers and whether its scores rest on at least
200 human-reviewed texts. OPP Engine cites the model's id, version and digest in every decision. When
the model is unsure about a topic class, the engine answers `review` where the rules would not simply
allow that class.

The model design and the training pipeline are in the `open-privacy-protocol-model` repository, which is
not public yet. The code and weights are to be released under the Apache License 2.0.
