---
title: "2. Connect your data"
description: "Step 2 of 7: scan your first source with one command, safely and read-only."
---

# Step 2 of 7: Connect your data

One command reads a source. There is no connection setup and no configuration file: you name the source, the
engine reads a sample of it and writes down everything it saw in a scan file, `<name>.scan.yaml`, in the folder
you are in. Step 3 writes the privacy model out of that file.

```bash
opp-engine scan postgres://reader@db.internal/crm --org "Acme"
```

The engine asks for the password with hidden input, uses it for the connection and forgets it. It then prints
what it found in each table and writes `acme.scan.yaml`. You only say `--org` the first time.

## What a source can be

| Source | How you write it | Example |
|---|---|---|
| PostgreSQL | a database URL | `postgres://reader@db.internal:5432/crm` |
| MySQL, MariaDB | a database URL | `mysql://reader@db.internal:3306/shop` |
| SQLite | a file URL | `sqlite:///data/app.db` |
| SQL Server, Oracle, Snowflake, BigQuery, Redshift, ClickHouse, DuckDB, Trino | a SQLAlchemy URL | see [Data sources](../engine/data-sources.md#sql-databases) |
| MongoDB | a MongoDB URL | `mongodb://u.clone@mongo.internal:27017/crm` |
| Files | a path or a folder | `./exports` (CSV, TSV, JSON, Parquet, text, Markdown, HTML, PDF, Word) |
| Web pages | a URL | `https://intranet.example/handbook` |
| A URL kept in the environment | `env:` and the variable's name | `env:CRM_URL` |

## Connect safely

- **Use a read-only account.** The engine only runs `SELECT` and find queries, with a row limit.
- **Leave the password out of the command.** At a terminal the engine asks for it. In a script or in CI, put
  the whole URL in an environment variable and name it:

    ```bash
    opp-engine scan env:CRM_URL
    ```

- **Credentials never reach the scan file or the model.** Only the scheme, host, port and database name are kept as the source's
  locator.
- **Values stay in memory.** By default 200 rows or documents per table are sampled, used to classify, and
  discarded. Change it with `--sample N`.
- **Run it inside your network.** The machine that runs the engine needs to reach your sources; nothing is sent
  anywhere else.

## Check that it worked

The scan ends with a summary like this one, and the file is in your folder:

```text
Scanned 1 source with rule detectors + OPP Model v1.

  crm  (database, postgresql://db.internal/crm)
      12 datasets, 84 fields, 23 with private data
      found: Email address (4), Person's name (6), Health data (2)

Wrote acme.scan.yaml: 1 source scanned so far.
Scan more sources the same way, then:
Next: opp-engine generate   (writes the privacy model acme.opp.yaml)
```

The scan file lists every table, field and document that was read, also the ones with nothing private in them.
It is the working file of the engine: you do not edit it, serve it or send it anywhere. No data value is in it.

The first line names what read your data: the rule detectors and OPP Model, which the engine downloads from
Hugging Face once, verifies, and then uses from a local cache. `opp-engine model info` shows where it is.

If the scan stops instead, it says why without showing the password. Common problems are a firewall between
the engine and the database, an account without read rights, or a database that needs its own driver. See
[Troubleshooting](../engine/data-sources.md#troubleshooting).

[Next: 3. Generate the privacy model &rarr;](generate.md){ .md-button .md-button--primary }
