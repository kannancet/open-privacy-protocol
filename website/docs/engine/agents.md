---
title: Connecting agents
---

# Connecting agents

The query engine answers one question before an agent shares data: *may this go there, under which
conditions, and what in it is confidential?*

## MCP

```json
{
  "mcpServers": {
    "opp": {
      "command": "opp-engine",
      "args": ["serve", "/path/to/acme.opp.yaml", "--mcp"]
    }
  }
}
```

| Tool | Arguments | Returns |
|---|---|---|
| `overview` | none | the industry, the frameworks, and one entry per kind of private data held: sensitivity, handling, the action for each destination, risk, how often it was found (counts only, no source names) and the clauses that cover it |
| `check` | `content` (text, a record or a list of records), `destination` (`internal`, `partner`, `external_ai`, `public`, or an id listed by `list_destinations`), optional `dataset`, `mode`, `purpose`, `stage` (`input`, `output`, `tool_call`), `obligations_supported` | `verdict`, `summary`, `findings` (class, sensitivity, action, rule, reason, offsets or field), `safe_content`, `decision` (id, time and expiry, stage, destination with mode, mechanism and assurance, purpose and whether it was authorised, digests of the model, the registry and the content, rules, obligations, evidence references, detectors) |
| `list_destinations` | none | the registered services, their modes (`plaintext`, `tee`, `fhe`, `mpc`, `local`) and the assurance of each |
| `explain` | `query`: a field, table, identifier value, term, class or concept | what the model records about it, with the action for each destination |
| `list_classes` | optional `group` | the classes and concepts the organization tracks |

`safe_content` is empty when the verdict is `block` or `review`. Findings carry offsets or field names,
never the values themselves.

Add to the agent's instructions:

> Before sending data outside the system it came from, call `check`. Send `safe_content` instead of
> the original. If the verdict is `block` or `review`, do not send, and say why. If
> `decision.obligations` is not empty, fulfil each one or do not send. Before passing an answer or a
> tool result on, call `check` on it with the destination it is going to.

## REST API

```bash
OPP_TOKEN=change-me opp-engine serve acme.opp.yaml --http 127.0.0.1:8765
curl -s -H "Authorization: Bearer change-me" -H 'content-type: application/json' \
  -d '{"content": "Email jane@example.com about CU-123456", "destination": "external_ai"}' \
  http://127.0.0.1:8765/v1/check
```

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/v1/check` | Verdict, findings, safe content and the decision for text or records |
| `POST` | `/v1/explain` | what the model records about a field, value, class or concept (`{"query": ...}`). `GET /v1/explain?q=` still works, but puts the value you ask about in the URL |
| `GET` | `/v1/destinations` | The destination registry, when one is loaded |
| `GET` | `/v1/classes` | Classes and concepts in use (`?group=` to filter) |
| `GET` | `/v1/overview` | The overview: industry, frameworks and the kinds of data held, as the `overview` tool returns it |
| `GET` | `/v1/model` | The loaded privacy model |
| `GET` | `/healthz` | Liveness |

## Registry destinations, purposes and obligations

Specification 0.2 adds destination registries, purposes and decisions with obligations; see
[Core concepts](../get-started/concepts.md#destination-registry-and-mechanisms). Start the engine with
a registry and the purposes its callers are authorised for:

```bash
opp-engine serve acme.opp.yaml --http 127.0.0.1:8765 \
    --destinations acme.destinations.yaml --allow-purpose medical_analysis --decision-log decisions.jsonl
```

A request then names a registry id and one of its modes:

```bash
curl -s -H "Authorization: Bearer $OPP_TOKEN" -H 'content-type: application/json' \
  -d '{"content": "Summarise the oncology file.", "destination": "hosted-llm", "mode": "confidential",
       "purpose": "medical_analysis", "obligations_supported": true}' \
  http://127.0.0.1:8765/v1/check
```

- The engine resolves the mode from its own registry. A caller cannot describe a mode. A bare category
  means an ordinary plaintext service with `asserted` assurance.
- A stated purpose counts only when the engine was started with `--allow-purpose` for it. The decision
  reports the purpose as `authorised` or `asserted`.
- Send `obligations_supported: true` only if the caller really fulfils obligations. Without it, a
  conditional `allow` is answered as `review`. The Python and JavaScript clients always send it, so code
  that uses them must read `decision.obligations` and fulfil each one before sending.
- To check a model's answer or a tool call, send it with `"stage": "output"` or `"stage": "tool_call"`
  and the destination it is about to go to.
- `--decision-log` appends one JSON line per decision, with counts per class and no content.

## Security defaults

- `serve --http` refuses an address other than loopback without a bearer token (`OPP_TOKEN`) unless you
  pass `--insecure`.
- `serve --mcp streamable-http` and `--mcp sse` have no caller authentication. They need `--insecure` and
  belong behind an authenticating proxy. `--mcp` over stdio is unaffected.
- The HTTP access log is off, so request lines are not written to disk.
- Purposes are authorised per engine instance. Per-caller identities are not implemented; run one
  instance per trust domain.

## Where to run it

Next to the agent: on the same machine or inside the organization's network. The content sent to
`check` is the data being checked, so the engine must never be a third-party cloud service. There is no
hosted OPP service.

## What checking does not do

An agent that asks gets a decision; an agent that does not ask gets nothing. An agent can skip the call,
and injected text can tell it to. The specification calls the engine a *decision point* and whatever
actually sends the content an *enforcement point*: a gateway, a proxy, an application or an agent
runtime. A check that an agent may skip is advice, not enforcement. Where a rule must hold, put the check
in a component the agent cannot bypass, such as a proxy that inspects AI traffic. It can use the same
privacy model. OPP Engine is a decision point only; it does not ship an enforcement point.

The engine also does not verify evidence cryptographically and does not sign decisions; see
[What the engine does not do](index.md#what-the-engine-does-not-do).
