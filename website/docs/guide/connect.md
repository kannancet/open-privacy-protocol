---
title: "2. Connect your data"
description: "Step 2 of 7: point OPP Engine at your databases, files, documents and web pages, safely."
---

# Step 2 of 7: Connect your data

The engine reads the places your data lives. You pass each source as an argument in step 3; there is no separate
connection setup. Pick the sources that hold the data your agents and applications will touch.

## Choose your sources

| Source | How you pass it | Example |
|---|---|---|
| PostgreSQL | a database URL | `postgresql+psycopg://reader:•••@db.internal:5432/crm` |
| MySQL, MariaDB | a database URL | `mysql+pymysql://reader:•••@db.internal:3306/shop` |
| SQLite | a file URL | `sqlite:///data/app.db` |
| SQL Server, Oracle, Snowflake, BigQuery, Redshift, ClickHouse, DuckDB, Trino | a SQLAlchemy URL | see [Data sources](../engine/data-sources.md#sql-databases) |
| MongoDB | a MongoDB URL | `mongodb://reader:•••@mongo.internal:27017/crm` |
| Files | a path or a folder | `./exports` (CSV, TSV, JSON, Parquet, text, Markdown, HTML, PDF, Word) |
| Web pages | a URL | `https://intranet.example/handbook` |

## Connect safely

- **Use a read-only account.** The engine only runs `SELECT` and find queries, with a row limit.
- **Keep passwords out of your shell history.** Put each URL in an environment variable:

    ```bash
    export CRM_URL='postgresql+psycopg://reader:•••@db.internal:5432/crm'
    export DOCS_DIR=./policies
    ```

- **Credentials never reach the model.** Only the scheme, host, port and database name are kept as the source's
  locator.
- **Values stay in memory.** By default 200 rows or documents per table are sampled, used to classify, and
  discarded. Change it with `--sample N` in step 3.
- **Run it inside your network.** The machine that runs the engine needs to reach your sources; nothing is sent
  anywhere else.

## Check that it worked

Run a small first pass on one source. If the engine can connect, it prints `reading ...` for each source and
writes a file; if it cannot, it stops with the database driver's error.

```bash
opp-engine generate "$CRM_URL" --name trial --org "Acme" --sample 20 -o /tmp/trial.opp.yaml
```

Common problems are a missing driver (install the extra from step 1), a firewall between the engine and the
database, or an account without read rights. See [Troubleshooting](../engine/data-sources.md#troubleshooting).

[Next: 3. Generate the privacy model &rarr;](generate.md){ .md-button .md-button--primary }
