---
title: Get started
description: "Install OPP Engine, generate a privacy model from your own data, and let AI agents check content before they share it, in about ten minutes."
---

# Get started

In about ten minutes you will install OPP Engine, generate a privacy model from your own data, and see an agent
get a verdict before it shares something. Everything runs on your machine; no data leaves it.

**You need:** Python 3.10 or newer, and a database, a folder of files or a few documents to point at.
No data of your own yet? Step 2 shows how to try it on sample data.

## 1. Install the engine

```bash
pip install "open-privacy-protocol-engine[server,mcp]"
opp-engine --version
```

This also installs the `opp` package and its command-line validator. For other data sources add extras:
`[postgres]`, `[mysql]`, `[mongodb]`, `[documents]` (PDF, Word), `[parquet]`. See
[Connecting data sources](../engine/data-sources.md).

## 2. Generate your privacy model

Point the engine at one or more sources. It samples values in memory, classifies every field and document
against the 179-class catalog, and writes two files:

```bash
opp-engine generate postgresql://readonly@localhost/crm ./exports \
    --name acme --org "Acme" -o acme.opp.yaml --report review.md
```

- `acme.opp.yaml` is your privacy model. No data value is ever written into it.
- `review.md` lists what was found, with evidence, for a person to check.

No data at hand? Download the [example model](https://github.com/kannancet/open-privacy-protocol/blob/main/examples/northwind-coaching.opp.yaml) and use it in the next steps.

## 3. Review and validate

Open `review.md`, correct anything wrong in `acme.opp.yaml`, and mark entries you agree with `certified`.
Then add what only your company knows, for example that revenue is restricted or what your client IDs look like
([Customize for your company](customize.md)). Check the file:

```bash
opp validate acme.opp.yaml
```

## 4. Check content before it is shared

```bash
opp-engine check acme.opp.yaml --dest external_ai "Email jane@example.com about CU-123456"
```

You get a verdict (`allow`, `generalize`, `pseudonymize`, `redact`, `review` or `block`), every finding with
its reason, and a safe version of the text to send instead.

## 5. Connect your agents

```bash
opp-engine serve acme.opp.yaml --mcp                         # Claude, Cursor and any MCP client
opp-engine serve acme.opp.yaml --http 127.0.0.1:8765         # REST API for your own code
```

Call it from your code with the SDKs:

=== "Python"

    ```python
    # pip install open-privacy-protocol
    from opp.client import EngineClient

    r = EngineClient("http://127.0.0.1:8765").check(text, destination="external_ai")
    if r["verdict"] not in ("block", "review"):
        send(r["safe_content"])
    ```

=== "TypeScript"

    ```ts
    // npm install open-privacy-protocol
    import { EngineClient } from "open-privacy-protocol";

    const r = await new EngineClient("http://127.0.0.1:8765").check(text, "external_ai");
    if (r.verdict !== "block" && r.verdict !== "review") await send(r.safe_content);
    ```

## Next steps

<div class="grid cards" markdown>

- **[Core concepts](concepts.md)**: classes, sensitivity, handling, destinations and rules.
- **[Customize for your company](customize.md)**: your own confidential data, field names and ID formats.
- **[Connecting agents](../engine/agents.md)**: MCP tools, the REST API and agent instructions.
- **[Specification](../spec/index.md)**: the normative text, for tool builders.

</div>
