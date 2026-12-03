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
pip install "open-privacy-protocol-engine[server,mcp] @ git+https://github.com/kannancet/open-privacy-protocol-engine"
opp-engine --version
```

This installs the engine's main branch (`0.2.0a1`), which implements specification 0.2. PyPI currently
carries engine `0.1.0a1`, which predates the destination registry, purposes, obligations and the decision
record. It also installs the `opp` package and its command-line validator. For other data sources add extras:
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
its reason and the rule that produced it, a safe version of the text to send instead, and a decision
record: an id and an expiry time, the destination and how it processes content, digests of the content and
the model, the rules that applied and any obligations. There is no safe version when the verdict is `block`
or `review`. The verdict is a decision, not an action: your code or gateway has to act on it.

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

Both clients tell the engine that the caller handles obligations. When `decision.obligations` is not
empty, fulfil each one before sending, or do not send. Read them with `opp.client.obligations(r)` in Python
or `mustEnforce(r)` in TypeScript.

## 6. Add how each destination processes content

A rule can depend on how a destination processes content: an ordinary API, a confidential enclave,
encrypted computation or a local model. Describe your services in a destination registry, declare the
purposes your rules name in the model's `purposes`, and start the engine with both:

```bash
opp-engine serve acme.opp.yaml --http 127.0.0.1:8765 \
    --destinations acme.destinations.yaml --allow-purpose medical_analysis --decision-log decisions.jsonl
```

The [example registry](https://github.com/kannancet/open-privacy-protocol/blob/main/examples/northwind.destinations.yaml) is a starting point. See
[Core concepts](concepts.md#destination-registry-and-mechanisms) for the registry, conditional rules,
obligations and the decision record.

## Next steps

<div class="grid cards" markdown>

- **[Core concepts](concepts.md)**: classes, sensitivity, handling, destinations, rules, the destination registry and decisions.
- **[Customize for your company](customize.md)**: your own confidential data, field names and ID formats.
- **[Connecting agents](../engine/agents.md)**: MCP tools, the REST API and agent instructions.
- **[Specification](../spec/index.md)**: the normative text, for tool builders.

</div>
