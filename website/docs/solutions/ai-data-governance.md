---
title: AI data governance and AI DLP
description: "An open standard for AI data governance: describe sensitive data once, enforce it across every AI agent and LLM, and explain each decision. Mapped to GDPR, HIPAA, PCI DSS and the CCPA."
---

<p class="opp-uc-kicker">Solutions &middot; AI data governance</p>

# AI data governance and AI data-loss prevention

<p class="opp-uc-lead">One auditable privacy policy for every agent, model and data platform.</p>

AI data governance asks three questions: what sensitive data do we hold, where may it go, and can we
prove what happened? Traditional data-loss prevention (DLP) answers them per product, in proprietary
formats. The **Open Privacy Protocol** answers them in an open, vendor-neutral document.

## The building blocks

| Need | OPP feature |
|---|---|
| Inventory of sensitive data | Sources, datasets and fields mapped to catalog classes |
| Classification you can trust | Evidence on every entry, `proposed` until a person `certified` it |
| Policy | Sensitivity × destination rules with per-class and per-concept overrides |
| Regulatory mapping | Each class references GDPR, HIPAA, PCI DSS and CCPA provisions |
| Enforcement | Any engine that conforms to the spec; [OPP Engine](../engine/index.md) is the reference |
| Explanation | Every finding returns its class, sensitivity, action and reason |

## Regulations

The [baseline catalog](../catalog.md) references the provisions that define each class, for example
GDPR Art. 9 for special-category data, HIPAA identifiers for health records and PCI DSS for card data.
Industry [presets](../presets.md) list the classes each sector usually holds.

## AI DLP without lock-in

OPP is not a DLP product. It is the shared description DLP tools, AI gateways, proxies, catalogs and
agents can all read, so changing a vendor does not mean rebuilding your policy.

## Next steps

- [Use cases by industry](../use-cases/index.md)
- [JSON Schemas](../schemas.md) for tooling
- [Community](../community.md): help shape the standard
