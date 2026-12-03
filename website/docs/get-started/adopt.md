---
title: Adopt OPP in your organization
description: "The path to adopting Open Privacy Protocol: connect your data sources, build and customize your privacy model and destination registry, then deploy the decision engine where your agents and gateways can reach it."
---

# Adopt OPP in your organization

Adopting OPP takes three phases. You **connect** OPP Engine to the places your data lives, **build** a privacy
model and a destination registry and make them yours, then **deploy** the engine as the decision point your
agents and gateways ask before they share. Everything runs on your own machines; no data value leaves them or
is written into any document.

| Phase | You do | You get |
|---|---|---|
| [1. Connect](#1-connect-your-data-sources) | Point the engine at databases, files, documents and web pages | A first draft of the privacy model and a review report |
| [2. Build](#2-build-and-customize-the-privacy-model) | Review the draft, add your own concepts and rules, write the destination registry | `acme.opp.yaml` and `acme.destinations.yaml`, validated and in git |
| [3. Deploy](#3-deploy-the-decision-engine) | Run the engine over HTTP or MCP next to your agents, put a gateway in the path | Decisions with obligations for every share, and a decision log |

!!! note "Versions"
    Destination registries, purposes and obligations are part of OPP 0.2. The engine that implements them is on
    GitHub and is installed from there until its 0.2 release is on PyPI. The Python and JavaScript libraries are on
    PyPI and npm as `open-privacy-protocol`.

```bash
pip install "open-privacy-protocol-engine[server,mcp] @ git+https://github.com/kannancet/open-privacy-protocol-engine"
```

## 1. Connect your data sources

`opp-engine generate` reads any mix of sources, samples their values in memory, and writes a draft model.

| Source | Pass | Notes |
|---|---|---|
| SQL databases | a SQLAlchemy URL: `postgresql+psycopg://...`, `mysql+pymysql://...`, `sqlite:///crm.db`, Snowflake, BigQuery, Redshift, SQL Server, Oracle | Install the driver; every schema the account can read is scanned |
| MongoDB | `mongodb://host:27017/crm` | Collections and nested fields |
| Files | a path or a folder: CSV, TSV, JSON, Parquet, text, Markdown, HTML, PDF, Word | A folder reads every supported file in it |
| Web pages | an `https://` URL | One page per URL |

```bash
export CRM_URL='postgresql+psycopg://readonly:••••@crm.internal:5432/crm'   # keep passwords out of history
opp-engine generate "$CRM_URL" ./exports ./policies https://intranet.example/handbook \
    --name acme --org "Acme Ltd" --industry healthcare \
    -o acme.opp.yaml --report review.md
```

- **Use a read-only account.** The engine only runs `SELECT` and find queries with a row limit.
- **Credentials never reach the model.** Only scheme, host, port and database name are kept in a source's locator.
- **Values stay in memory.** 200 rows or documents per table are sampled by default (`--sample N`), used to
  classify, and discarded.
- **`--industry`** takes a NAICS code or a preset id (`healthcare`, `finance`, `legal`, ...) and focuses the draft
  on the classes that industry usually holds.

Full list of sources and drivers: [Data sources](../engine/data-sources.md).

## 2. Build and customize the privacy model

### Review the draft

Open `review.md`. For every field, document and topic the engine proposes a class with a confidence and the
evidence it used. Confirm each entry by changing its `status` to `certified`, correct the ones that are wrong, and
delete the ones that do not apply. Certified entries are never overwritten when you regenerate.

### Add what only your organization knows

| You want to | Add | Example |
|---|---|---|
| Make a catalog class stricter, under your own names | `classifications` | revenue is restricted and lives in `net_sales` |
| Name a confidential topic the catalog lacks | `concepts` | pricing exceptions agreed with key accounts |
| Recognize your ID formats anywhere | `identifiers` | matter numbers `M-[0-9]{4}-[0-9]{4}` |
| Mark a codename as confidential in itself | `terms` | `Project Juniper` |
| Declare the uses you allow | `purposes` | `medical_analysis` |
| Change what may go where | `rules.overrides` | allow health data to outside AI only inside a verified enclave |

```yaml
purposes:
  - {id: medical_analysis, label: Clinical analysis of patient records}

rules:
  overrides:
    - target: org.pricing_exceptions        # never, whatever protects it
      destination: external_ai
      action: block
    - id: health-private-compute            # allowed, but only like this
      target: special.health
      destination: external_ai
      purpose: medical_analysis
      requires: {mechanism: tee, assurance: verified}
      action: allow
      obligations: [enforce_mode, no_plaintext_fallback, check_output, record_decision]
      reason: Approved by the data protection officer.
```

Step-by-step: [Customize for your company](customize.md) and [Core concepts](concepts.md).

### Write the destination registry

The registry lists the services you actually send content to, and how each one processes it. It is written by
hand, because only you know your contracts and approvals.

```yaml
opp: "0.2.0.dev0"
name: acme-destinations
destinations:
  - id: hosted-llm
    category: external_ai
    endpoints: ["api.llm.example"]
    modes:
      - {id: api, mechanism: plaintext, plaintext_access: provider, key_custody: provider,
         retention: transient, assurance: asserted}
      - id: confidential
        mechanism: tee
        plaintext_access: enclave
        key_custody: provider
        retention: none
        region: eu
        assurance: verified
        evidence:
          - {kind: attestation, ref: "attestation-policy-7", expires: "2027-06-30"}
  - id: office-llm
    category: internal
    modes:
      - {id: local, mechanism: local, plaintext_access: provider, key_custody: client,
         retention: transient, assurance: approved, evidence: [{kind: admin_approval, ref: "IT-0457"}]}
```

A provider's own claim (`asserted`) never satisfies a rule. `approved` needs an approval, contract or audit
report on record; `verified` needs an attestation or a known client build. Evidence with an `expires` date stops
counting on that date. The engine checks that the evidence is listed and unexpired; it does not verify an
attestation cryptographically.

### Validate, test and commit

```bash
opp validate acme.opp.yaml acme.destinations.yaml
opp-engine check acme.opp.yaml --destinations acme.destinations.yaml \
    --dest hosted-llm --mode confidential "Summarise the oncology file for the ward round."
git add acme.opp.yaml acme.destinations.yaml && git commit -m "Privacy model and destination registry"
```

Keep both files in git and review changes in pull requests. Run `opp validate` in CI so every tool reads a
correct document. When your sources change, run `generate ... --merge acme.opp.yaml`: your certified entries,
concepts, terms and rules are kept.

## 3. Deploy the decision engine

The engine is the **decision point**: it answers. Whatever sends the content is the **enforcement point**: it
sends only as the decision allows and fulfils its obligations. Deploy the engine where your senders can reach it,
on your own infrastructure, never as a third-party cloud service: the content it checks is the data itself.

### Choose where it runs

| Setup | Command | Use it for |
|---|---|---|
| Next to one agent | `opp-engine serve acme.opp.yaml --mcp` | Desktop agents and MCP clients; stdio, no network |
| A shared service for a team | `OPP_TOKEN=... opp-engine serve acme.opp.yaml --http 0.0.0.0:8765 --destinations acme.destinations.yaml --allow-purpose medical_analysis --decision-log /var/log/opp/decisions.jsonl` | Gateways, back-end services, RAG pipelines |
| A container | see below | Kubernetes, Docker hosts |

Security defaults you can rely on:

- `--http` on a non-loopback address refuses to start without a bearer token in `OPP_TOKEN`.
- MCP over a network transport (`streamable-http`, `sse`) has no caller authentication and needs `--insecure`;
  put it behind an authenticating proxy on a private network.
- The HTTP access log is off, and the decision log holds counts per class, never content or values.
- A purpose is authorised per engine instance with `--allow-purpose`. Per-caller identities are not
  implemented yet, so run one instance per trust domain.

### Run it in a container

Build the image from the engine repository and mount your two documents read-only:

```bash
git clone https://github.com/kannancet/open-privacy-protocol-engine && cd open-privacy-protocol-engine
docker build -t opp-engine .
docker run -d --name opp-engine -p 127.0.0.1:8765:8765 -e OPP_TOKEN \
  -v $PWD/acme.opp.yaml:/model.opp.yaml:ro \
  -v $PWD/acme.destinations.yaml:/destinations.yaml:ro \
  opp-engine --http 0.0.0.0:8765 --destinations /destinations.yaml --allow-purpose medical_analysis
curl -s -H "Authorization: Bearer $OPP_TOKEN" http://127.0.0.1:8765/healthz
```

The engine reads the documents at start-up. Restart it after you merge a change to either file.

### Put the enforcement point in the path

| Sender | How it uses the decision |
|---|---|
| LLM gateway or proxy | Calls `POST /v1/check` with the destination, mode and purpose; sends only as allowed; applies the obligations. An agent cannot skip it. |
| Your application | Uses the [Python](https://pypi.org/project/open-privacy-protocol/) or [JavaScript](https://www.npmjs.com/package/open-privacy-protocol) client; the client declares that it handles obligations and returns them to you. |
| An MCP agent | Calls the `check` tool. This guides a cooperative agent; it does not stop one that skips the call. |

Check outputs too: before an answer or a tool call goes anywhere else, check it with `"stage": "output"` or
`"tool_call"` and the destination it is going to.

### Operate it

- **Health:** `GET /healthz` for liveness.
- **Audit:** keep `--decision-log`; each line has the decision id, destination, mode, rules, obligations and
  counts per class.
- **Change:** edit the documents in a pull request, run `opp validate` in CI, merge, restart the engine.
- **Evidence:** renew approvals and attestations before their `expires` date; expired evidence fails closed.

Next: [Connecting agents](../engine/agents.md) for every tool, route and field.
