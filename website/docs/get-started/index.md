---
title: Get started
description: "Start using Open Privacy Protocol: try it in five minutes on the example model, or follow the seven-step guide to connect your data, generate a privacy model and serve it to AI agents over MCP."
---

# Get started

Pick the path that fits. Both run entirely on your own machine.

<div class="grid cards" markdown>

-   **Set it up for your organization**

    ---

    Seven steps from your own data to agents that ask before they share: install, connect your data, generate
    the privacy model, review and customize it, test decisions, serve it over MCP, deploy it as a service.

    [Start the step-by-step guide &rarr;](../guide/index.md)

-   **Try it in five minutes**

    ---

    No data needed. Install the engine, download the example privacy model and ask it a question, as below.

    [Learn the concepts first &rarr;](concepts.md)

</div>

## The seven steps

1. [Install](../guide/install.md) OPP Engine and the `opp` validator.
2. [Connect your data](../guide/connect.md): databases, files, documents and web pages, read-only.
3. [Generate the privacy model](../guide/generate.md) with `opp-engine generate`.
4. [Review and customize](../guide/customize.md) it: certify findings, add your own topics, ID formats and rules.
5. [Test decisions](../guide/test.md) with `opp-engine check`.
6. [Serve it to agents over MCP](../guide/mcp.md): Claude, Cursor and any MCP client.
7. [Deploy it as a service](../guide/deploy.md) for gateways and applications.

## Try it in five minutes

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install "open-privacy-protocol-engine[server,mcp] @ git+https://github.com/kannancet/open-privacy-protocol-engine"
curl -sO https://raw.githubusercontent.com/kannancet/open-privacy-protocol/main/examples/northwind-coaching.opp.yaml

opp-engine check northwind-coaching.opp.yaml --dest external_ai \
    "Summarise the coaching session notes for CE-204817 and email ana@example.com"
```

You get a decision: the verdict, each finding with the rule that decided it, and a safe version of the text
when one may be sent. Then connect an agent to the same model:

```bash
claude mcp add opp -- $(which opp-engine) serve $PWD/northwind-coaching.opp.yaml --mcp
```

Other MCP clients: [step 6 of the guide](../guide/mcp.md).
