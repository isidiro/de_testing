# AGENTS.md

Guidelines for AI agents working in this repository.

---

## Project Overview

AWS Glue PySpark data engineering project implementing a **Medallion Architecture** (Bronze → Silver → Gold) lakehouse pipeline.

```
[S3 Bronze]                  [S3 Silver]                    [S3 Gold]
crm.customers (Parquet) ──►
                             silver/customer_orders    ──►  gold/daily_order_metrics
oms.orders    (Parquet) ──►  (partitioned by order_month)   (daily aggregates)
```

**Job execution order is strict:** `customer_orders_silver_job` must complete before `orders_daily_agg_job`, because the gold job reads from the exact S3 path the silver job writes to.

---

## Repository Layout

```
glue_data_engineer_sample/
├── src/
│   ├── jobs/
│   │   ├── customer_orders_silver_job.py   # Bronze → Silver
│   │   └── orders_daily_agg_job.py         # Silver → Gold
│   └── common/
│       ├── config.py           # Loads configs/{env}.yml into AppConfig dataclass
│       ├── data_quality.py     # drop_null_keys(), deduplicate()
│       ├── glue_context.py     # Env-aware Spark/Glue session factory
│       ├── logger.py           # CloudWatch-friendly Python logger
│       ├── mapping_loader.py   # Reads mappings/table_column_mapping.csv
│       ├── s3_paths.py         # Immutable S3 URI builder
│       └── schema.py           # Explicit PySpark StructType definitions
├── configs/
│   ├── dev.yml
│   └── prod.yml
├── mappings/
│   ├── table_column_mapping.csv   # Source of truth for all column transformations
│   └── sttm_er_mapping.md         # Source-to-target mapping narrative + ER diagram
├── tests/
│   └── test_cleaning.py
├── data/sample/
│   ├── customers.csv
│   └── orders.csv
├── docs/
│   └── developer_guide.md
├── scripts/
│   └── run_local_example.sh
└── pyproject.toml
```

---

## Architecture Decisions

### Frozen Dataclasses
`AppConfig` and `S3Paths` are frozen dataclasses — do not add mutable fields or convert them to plain dicts.

### Graceful AWS Fallback
`glue_context.py` wraps the `awsglue` import in a `try/except`. This allows the same code to run locally (plain `SparkSession`) and on Glue (full `GlueContext`) without modification. Do not remove this pattern.

### Schema Enforcement
All Parquet reads use explicit `StructType` schemas from `schema.py`. Never use schema inference (`inferSchema=True`) on Bronze data — it is unreliable for production pipelines.

### Data Quality Pipeline
The standard DQ sequence applied before every join is:
```python
df = drop_null_keys(df, key_cols)
df = deduplicate(df, key_cols, order_col)
```
Always apply both steps in this order. `drop_null_keys` rejects records with null primary keys; `deduplicate` keeps the latest version of each record.

### Relative Path Resolution
`config.py` and `mapping_loader.py` resolve file paths via `Path(__file__).resolve().parents[N]`. This keeps them location-independent. Do not replace with hardcoded or `os.getcwd()`-based paths.

---

## Configuration

Environment is selected at job runtime via the `--env` CLI argument (e.g., `--env dev`).

`configs/dev.yml` and `configs/prod.yml` share the same 8 keys. Environment-specific keys:

| Key | dev | prod |
|---|---|---|
| `environment` | `dev` | `prod` |
| `source_bucket` | `sample-raw-dev` | `sample-raw-prod` |
| `glue_database` | `analytics_dev` | `analytics_prod` |

When adding a new config key, add it to **both** files.

---

## Mappings

`mappings/table_column_mapping.csv` is the **single source of truth** for all column transformations across the pipeline. It covers:
- `CRM.customers → silver.customer_orders` (5 transformations)
- `OMS.orders → silver.customer_orders` (6 transformations)
- `silver.customer_orders → gold.daily_order_metrics` (5 transformations)

`mapping_loader.py` exposes `load_table_column_mapping()` to read this file. It is currently available but not yet wired into the job code — the jobs implement the transformations directly. Keep the CSV in sync with any changes to job transformation logic.

---

## Development Workflow

The standard pattern for every job (from `docs/developer_guide.md`):

1. Read source data with explicit schema
2. Apply `drop_null_keys` → `deduplicate`
3. Clean/transform columns
4. Join or aggregate
5. Write output Parquet

---

## Running Tests

```bash
# From project root
export PYTHONPATH=src
pytest -q

# Or via the helper script
bash scripts/run_local_example.sh
```

`pyproject.toml` sets `pythonpath = ["src"]` for pytest, so `from jobs.X import Y` and `from common.X import Y` resolve correctly without installing the package.

Tests use a local `SparkSession(master="local[1]")` — no AWS credentials or Glue runtime required.

---

## Skills

Three skills are available for structured development work. `glue-planning` runs for **every ticket**. `glue-design` and the design doc prerequisite for `glue-planning` only apply to schema-changing stories. `glue-implementation` always requires a plan doc.

### Decision tree

```
Is the story a bug fix or config-only change (no schema change)?
│
├── YES → Skip glue-design.
│         Does plan_docs/{jira_ticket}_plan.md exist?
│           NO  → Run glue-planning (no design doc required).
│           YES → Continue.
│         Run glue-implementation.
│
└── NO (new job or schema change)
      │
      ├── Does design_docs/{jira_ticket}_design.md exist?
      │     NO  → Run glue-design first.
      │     YES → Continue.
      │
      ├── Does plan_docs/{jira_ticket}_plan.md exist?
      │     NO  → Run glue-planning next.
      │     YES → Continue.
      │
      └── Run glue-implementation.
```

### glue-design

**Trigger phrases:** "design", "create design", "new job design", "schema change design", "design doc", "STTM", "DDL", "lineage", "design for [ticket]", "generate design"

**Required before running:** Nothing — this is the first step.

**Produces:** `design_docs/{jira_ticket}_design.md`

**Skip when:** Story is a bug fix or has no schema changes.

Outputs: STTM rows, DDL for new/modified tables, lineage entries (upstream + downstream jobs), orchestration requirements, alternatives considered.

---

### glue-planning

**Trigger phrases:** "plan", "create plan", "implementation plan", "planning", "plan for [ticket]", "generate plan", "what files do I need to change"

**Required before running:** Always run for every ticket.
- Schema-changing stories: `design_docs/{jira_ticket}_design.md` must exist first. If missing → stop and ask user to run `glue-design` first.
- Bug fixes / no-schema-change stories: no design doc required — proceed directly.

**Produces:** `plan_docs/{jira_ticket}_plan.md`

Outputs: files to create/modify with locations, transform logic in prose with exact column references, test cases mapped to the edge-case checklist, explicit out-of-scope list, metadata artifacts to update, rollback procedure.

---

### glue-implementation

**Trigger phrases:** "implement", "write the code", "execute the plan", "code the job", "implement the plan", "build the job", "implement [ticket]", "write tests", "open PR"

**Required before running (all stories):** `plan_docs/{jira_ticket}_plan.md` must exist. If missing → stop and tell the user to run `glue-planning` first.

**Required before running (schema-changing stories additionally):** `design_docs/{jira_ticket}_design.md` must also exist. If missing → stop and tell the user to run `glue-design` first.

Outputs: job code + tests written together, metadata artifacts updated, all automated checks passing, PR opened.

---

### Document folder conventions

| Folder | Contents | Naming |
|---|---|---|
| `jirastory/` | Jira story dumps (read-only input) | `{jira_ticket}` (file or folder per ticket) |
| `design_docs/` | Design documents | `{jira_ticket}_design.md` |
| `plan_docs/` | Implementation plans | `{jira_ticket}_plan.md` |

`design_docs/` and `plan_docs/` live at the repo root. Create them if they do not exist.

### Reading a Jira story

When a user provides a ticket ID, **always read the story dump first** before doing any other work:

1. Look for `jirastory/{jira_ticket}` at the repo root (may be a file or a folder containing files).
2. If found → read it fully. This is the source of truth for business intent, acceptance criteria, and scope.
3. If not found → stop and tell the user:
   > "No story dump found at `jirastory/{jira_ticket}`. Please add the Jira story content there before proceeding."

**The story dump contains business intent only — not implementation details.** Source tables, column names, types, transformations, and pipeline context must always be derived by reading the codebase (`src/common/schema.py`, `mappings/`, `src/jobs/`). Never ask the user to provide implementation details that can be inferred from the code.

---

## Known Gaps

When working in this codebase, be aware of the following areas that lack coverage:

- **Tests:** `build_silver_dataset`, `drop_null_keys`, `deduplicate`, `main()` in both jobs, and the entire gold job are untested.
- **`mapping_loader` integration:** `load_table_column_mapping()` exists but is not called by any job. If wiring it in, ensure the CSV-driven transformations stay consistent with the existing job logic.
- **Deployment:** No IaC (CDK/Terraform), IAM roles, or CI/CD pipeline exists in this repo.

---

## Python Version & Dependencies

- Python ≥ 3.10
- `pyspark >= 3.4.0`
- `pyyaml >= 6.0`
- `pytest >= 8.0`

Do not introduce dependencies outside `pyproject.toml` without updating it.
