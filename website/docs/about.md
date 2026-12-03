---
title: About Open Privacy Protocol
description: "Why Open Privacy Protocol exists: the vision of an SSL-like privacy protocol for the AI era, the mission to become the universal privacy context layer for AI, and the founder behind it."
hide: [navigation, toc]
---

<div class="opp-about" markdown>

<p class="opp-uc-kicker">About</p>

# The privacy context layer for the AI era

<p class="opp-uc-lead">In the early days of the web, people were afraid to type their credit card number into a website, and with good reason: the number travelled across the network in plain text, readable by anyone sitting in between. SSL fixed that by encrypting the connection, and online shopping took off. AI agents now face the same moment. Every prompt, document and tool call they send can carry personal data and company secrets, and nothing tells them which parts are private or where they may go. Open Privacy Protocol is that missing layer, built in the open.</p>

<div class="opp-vm" markdown>

<div class="opp-vm__card" markdown>
<span class="opp-vm__label" id="vision">Vision</span>

### Be to AI what SSL was to the web

A world where every AI agent, model and tool speaks one open protocol for privacy, so that sharing data with an agent is as routine and as trusted as typing a card number into a website. Privacy becomes a property of the infrastructure, not a promise each vendor makes on its own.
</div>

<div class="opp-vm__card" markdown>
<span class="opp-vm__label">Mission</span>

### Become the universal privacy context layer for AI

Help organizations describe once what they treat as private, where it lives, where it may go, how it must be protected there and for which purpose, in an open standard that every agent, LLM gateway and data platform can read, enforce and explain. Free, vendor-neutral and Apache-licensed, with reference tools to start from.
</div>

</div>

## Why a protocol, and why now

Agents now query databases, read documents and send text to cloud models on our behalf, thousands of times a day. Each tool decides on its own what counts as personal or confidential, and none of them know that *Project Juniper* is an unannounced acquisition or that `CE-204817` is a patient. The result is the familiar choice between blocking AI and accepting the risk.

The web faced the same problem once. Before SSL, every site invented its own way to protect data, and few users trusted any of them. A shared protocol changed that: it was open, it was boring to adopt, and it let everyone build on top. OPP aims for the same three properties:

| SSL / TLS for the web | OPP for AI agents |
|---|---|
| A standard handshake any browser and server understand | A standard privacy model any agent and tool understands |
| Certificates say who you are talking to | Classes and concepts say what the data is |
| Cipher suites set how traffic is protected | Sharing rules set how each class is handled for each destination |
| Open specification, many implementations | Open specification, reference engine and SDKs, any vendor can implement |

The analogy stops there. SSL protects data by encrypting it. OPP does not encrypt or protect anything by itself: it says what may be used where and under which conditions. Redaction, encryption, enclaves and local models do the protecting, and a rule can require any of them.

## what we believe

- **Privacy is infrastructure.** It belongs in a shared layer, not re-implemented inside every product.
- **Open beats proprietary.** A standard only works if anyone can implement it, so OPP is open source under the Apache License 2.0.
- **Data stays home.** Describing and checking data never requires sending it to someone else.
- **Explain every decision.** An agent, an auditor and a regulator should all be able to see why content was allowed, redacted or blocked.
- **Adoption must be easy.** A standard nobody uses protects nobody: `pip install` or `npm install`, one document, one `check` call.

## Founder {#founder}

<div class="opp-founder" markdown>

<img class="opp-founder__photo" src="../assets/founder.jpg" alt="Kannan Reghu, founder of Open Privacy Protocol" width="400" height="400">

<div class="opp-founder__body" markdown>

### Kannan Reghu

<p class="opp-founder__role">Founder, Open Privacy Protocol · Berlin, Germany</p>

Kannan is a seasoned CTO with 18 years of industry experience. He was part of the teams that launched two unicorns, **Circles.Life** and **Grover**, bootstrapped **BetterCoach** into a profitable business serving large enterprises, and built and sold his own startup, **Playback**, in the United States.

As **CTO and CISO of BetterCoach**, he was responsible for information security and governance, risk and compliance (GRC) for large enterprise clients, including **Deutsche Telekom**, **Lanxess**, **BCG**, **CISCO** and **ASML**: the security reviews, data-processing agreements and audits that decide whether a vendor is trusted with an enterprise's people data.

For the past five years he has also worked as an **ISO certification consultant**, guiding clients successfully through ISO 27001 and related certifications.

**Why he is building OPP.** "In every enterprise security review I sat through, the same question came up, and the answer lived in a spreadsheet, a policy PDF and someone's head: *what data is sensitive here, and where may it go?* AI agents ask that question thousands of times a day and nobody has given them an answer they can read. I want to give them one: an open, boring, universally understood protocol, the way SSL gave the web one."

<p class="opp-founder__links">
  <a href="https://github.com/kannancet">GitHub</a>
  <a href="mailto:__OPP_CONTACT_EMAIL__">Email</a>
  <a href="https://www.linkedin.com/in/kannanreghu/">LinkedIn</a>
</p>

</div>
</div>

## Contact

<div class="opp-contact" markdown>

**Implementing Open Privacy Protocol at your company, or have a question?** Write to me directly at <a href="mailto:__OPP_CONTACT_EMAIL__">__OPP_CONTACT_EMAIL__</a>. I am happy to help you map your data, write your first privacy model and connect your agents.

</div>

## Get involved

OPP is early, and it will only become a standard with many voices. Review the [specification](spec/index.md), propose classes for your industry, build an implementation, or tell us how your organization would use it. See [Community](community.md).

</div>
