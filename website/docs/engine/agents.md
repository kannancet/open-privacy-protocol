---
title: Connecting agents
---

# Connecting agents

The query engine answers one question before an agent shares data: *is this safe to send there, and
what in it is confidential?*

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
| `check` | `content` (text, a record or a list of records), `destination` (`internal`, `partner`, `external_ai`, `public`, or an id listed by `list_destinations`), optional `dataset`, `mode`, `purpose`, `stage` (`input`, `output`, `tool_call`), `obligations_supported` | `verdict`, `summary`, `findings` (class, sensitivity, action, rule, reason, offsets or field), `safe_content`, `decision` (id, expiry, destination and mode, purpose, obligations, digests) |
| `list_destinations` | none | the registered services, their modes and the assurance of each |
| `explain` | `query`: a field, table, identifier value, term, class or concept | what the model records about it, with the action for each destination |
| `list_classes` | optional `group` | the classes and concepts the organization tracks |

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
| `POST` | `/v1/check` | Verdict, findings and safe content for text or records |
| `POST` | `/v1/explain` | what the model records about a field, value, class or concept (`{"query": ...}`) |
| `GET` | `/v1/destinations` | The destination registry, when one is loaded |
| `GET` | `/v1/classes` | Classes and concepts in use |
| `GET` | `/v1/model` | The loaded privacy model |
| `GET` | `/healthz` | Liveness |

## Where to run it

Next to the agent: on the same machine or inside the organization's network. The content sent to
`check` is the data being checked, so the engine must never be a third-party cloud service.

## What checking does not do

An agent that asks is protected; an agent that does not ask is not. The specification calls the engine a
*decision point* and whatever actually sends the content an *enforcement point*: a gateway, a proxy, an
application or an agent runtime. A check that an agent may skip is advice, not enforcement. Where a rule
must hold, put the check in a component the agent cannot bypass, such as a proxy that inspects AI
traffic. It can use the same privacy model.

Specification 0.2 adds destination registries, purposes and decisions with obligations; see
[Core concepts](../get-started/concepts.md#destination-registry-and-mechanisms). Start the engine with
`--destinations acme.destinations.yaml` to use registry ids and modes, and `--allow-purpose` to authorise
a purpose for its callers.
