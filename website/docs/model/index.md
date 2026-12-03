---
title: OPP Model
---

# OPP Model

OPP Model is the reference detector of the Open Privacy Protocol, in development. It is one small model,
meant to be used the same way by every organization: it finds private values in text, scores the OPP
topic classes, and produces a text vector for matching an organization's own concepts by meaning. It is
designed to run on an ordinary laptop CPU, so that text does not have to leave the machine to be
classified. The model detects. It does not decide: the rules of a privacy model turn its findings into
an action.

!!! warning "Pre-release: not published and not yet validated"
    No release of OPP Model can be downloaded. `opp-model-v1` has not been released, and the model
    repository is not public yet. The scores measured so far rest on labels made by generators and
    teacher models; no test text has been reviewed by a person yet. Human review of the test set is in
    progress. Until it is done, no accuracy figure for this model should be read as validated.
    [OPP Engine](../engine/index.md) works without the model, using its built-in rules.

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
