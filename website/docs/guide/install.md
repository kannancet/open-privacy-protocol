---
title: "1. Install"
description: "Step 1 of 7: install OPP Engine and the opp validator."
---

# Step 1 of 7: Install

Install OPP Engine with the extras for serving over HTTP and MCP. The engine also installs the `opp` package,
which gives you the `opp validate` command.

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install "open-privacy-protocol-engine[server,mcp] @ git+https://github.com/kannancet/open-privacy-protocol-engine"
```

!!! note "Why from GitHub"
    This installs the engine's main branch, which implements specification 0.2 (destination registries,
    purposes, obligations and the decision record). PyPI still carries engine `0.1.0a1`. The `opp` library is
    on PyPI and npm as `open-privacy-protocol`.

Add the extras for the sources you will connect in step 2:

| Source | Extra |
|---|---|
| PostgreSQL | `[postgres]` |
| MySQL, MariaDB | `[mysql]` |
| MongoDB | `[mongodb]` |
| PDF and Word documents | `[documents]` |
| Parquet files | `[parquet]` |

For example `pip install "open-privacy-protocol-engine[server,mcp,postgres,documents] @ git+https://github.com/kannancet/open-privacy-protocol-engine"`.
Other databases (SQL Server, Oracle, Snowflake, BigQuery and more) need their own driver; see
[Data sources](../engine/data-sources.md).

## Check that it worked

```bash
opp-engine --version
opp validate --help
```

`opp-engine --version` prints the engine version and the OPP specification it implements.

[Next: 2. Connect your data &rarr;](connect.md){ .md-button .md-button--primary }
