---
title: AI data governance and AI DLP
description: "An open standard for AI data governance: describe sensitive data once, let every AI agent and gateway ask before it shares, and keep a record of each decision. Classes reference 30 laws and standards, including GDPR, HIPAA, PCI DSS and the CCPA."
---

<p class="opp-uc-kicker">Solutions &middot; AI data governance</p>

# AI data governance and AI data-loss prevention

<p class="opp-uc-lead">One privacy policy that every agent, model and data platform can read, with a record of each decision.</p>

AI data governance asks three questions: what sensitive data do we hold, where may it go, and can we
show what was decided? Traditional data-loss prevention (DLP) answers them per product, in proprietary
formats. The **Open Privacy Protocol** gives the answers one open, vendor-neutral form: a privacy model
for the first two, and a decision record for the third.

## The building blocks

| Need | OPP feature |
|---|---|
| Inventory of sensitive data | Sources, datasets and fields mapped to catalog classes |
| Classification you can trust | Evidence on every entry, `proposed` until a person `certified` it |
| Policy | Sensitivity × destination rules with per-class and per-concept overrides, which can depend on the purpose and on how a destination processes content |
| Regulatory mapping | Classes reference the provisions of 30 laws and standards that name them, among them GDPR, HIPAA, PCI DSS, the CCPA, GLBA and ISO 27001; see [Compliance coverage](../compliance.md) |
| Destinations | A destination registry lists the services behind each category, how each one processes content (`plaintext`, `tee`, `fhe`, `mpc`, `local`), and the evidence for each claim |
| Decision | Any query engine that conforms to the spec; [OPP Engine](../engine/index.md) is the reference |
| Enforcement | The gateway, proxy, application or agent runtime that sends the content and fulfills the decision's obligations |
| Explanation | Every finding returns its class, sensitivity, action, rule and reason; a decision records the destination and mode, the obligations and the evidence, without data values |
| Record | OPP Engine can append every decision to a log (`--decision-log`): one line per decision with counts per class and no content |

## Regulations

The [baseline catalog](../catalog.md) references the provisions that define each class, for example
GDPR Art. 9 for special-category data, HIPAA identifiers for health records and PCI DSS for card data.
Industry [presets](../presets.md) list the classes each sector usually holds.

A reference shows where a law or standard names a class. It is a starting point, not legal advice, and
describing data in OPP does not by itself make an organization compliant.

## What OPP does not do

OPP decides and records. It does not enforce: the gateway, proxy or application that sends the content
has to act on each decision, and a check that an agent may skip is advice. The reference engine does not
sign decisions, does not verify a provider's attestation cryptographically (it records the evidence and
checks its expiry), and authorizes purposes per engine instance, not per user.

## AI DLP without lock-in

OPP is not a DLP product. It is the shared description DLP tools, AI gateways, proxies, catalogs and
agents can all read, so changing a vendor does not mean rebuilding your policy.

## Next steps

- [Use cases by industry](../use-cases/index.md)
- [Encrypted and confidential inference](encrypted-inference.md): rules for enclaves and encrypted services
- [JSON Schemas](../schemas.md) for tooling
- [Community](../community.md): help shape the standard
