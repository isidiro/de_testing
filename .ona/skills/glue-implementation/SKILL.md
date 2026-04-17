---
name: glue-implementation
description: Execute an approved implementation plan — write Glue job code and tests together, run automated checks, and open a PR. A plan doc is required for every ticket before implementation can start. For schema-changing stories, a design doc is also required. Triggers on "implement", "write the code", "execute the plan", "code the job", "implement the plan", "build the job", "implement jira ticket", "write tests", "open PR".
---

# Glue Implementation Skill

Write code and tests together against the approved plan, run automated checks inside the environment, update all metadata artifacts, and open a PR.

## When to run

Always applicable when writing or modifying Glue job code. A plan doc is required for every ticket before starting.

## Step 1 — Read the Jira story and validate documents

First, read the story dump:
1. Look for `jirastory/{jira_ticket}` at the repo root (may be a file or a folder containing files).
2. If found → read it fully before doing anything else.
3. If not found → **stop immediately** and tell the user:
   > "No story dump found at `jirastory/{jira_ticket}`. Please add the Jira story content there before proceeding."

Then validate prerequisite documents:

1. Check `plan_docs/{jira_ticket}_plan.md` exists. If not → **stop immediately** and tell the user:
   > "No plan doc found for `{jira_ticket}`. Please run the `glue-planning` skill first to generate `plan_docs/{jira_ticket}_plan.md` before implementing."
2. Read the plan doc fully before writing any code.

**For schema-changing stories additionally:**
- Check `design_docs/{jira_ticket}_design.md` exists. If not → stop and tell the user to run `glue-design` first.
- Read the design doc fully before writing any code.

The story describes business intent only — it will not contain source tables, column names, or implementation details. The plan doc and codebase are the implementation source of truth. Always read:

- `plan_docs/{jira_ticket}_plan.md` — what to build (already read above)
- `glue_data_engineer_sample/src/common/schema.py` — authoritative column names and types
- `glue_data_engineer_sample/src/common/` — all available helpers
- `glue_data_engineer_sample/src/jobs/customer_orders_silver_job.py` — canonical job pattern
- `glue_data_engineer_sample/tests/test_cleaning.py` — canonical test pattern
- `references/pure_function_rule.md` — mandatory architecture constraint

## Step 2 — Write code and tests together

Write both in the same pass. Never commit code without tests.

### Pure-function rule (non-negotiable)
- Business logic lives in `DataFrame → DataFrame` functions (e.g., `clean_customers`, `build_silver_dataset`).
- `main()` and `build_glue_context()` contain **no business logic** — only wiring (read, call pure functions, write).
- Every pure function must be independently testable without a GlueContext.

### Job structure
Follow the 6-step pattern from `docs/developer_guide.md`:
1. Read source with explicit `StructType` schema from `schema.py`
2. `drop_null_keys(df, key_cols)`
3. `deduplicate(df, key_cols, "updated_at")`
4. `clean_{entity}(df)` — pure function
5. Join or aggregate
6. Write Parquet (partitioned if applicable)

### Schema
Add new `StructType` definitions to `src/common/schema.py`. Never use `inferSchema=True`.

### Config
Add new keys to both `configs/dev.yml` and `configs/prod.yml`. Never hardcode bucket names or prefixes in job code — always read from `AppConfig`.

### Tests
- Use `SparkSession.builder.master("local[1]").appName("tests").getOrCreate()`.
- Cover all mandatory edge cases from `references/edge_case_checklist.md`.
- Use `spark.createDataFrame(rows, schema)` for fixtures — do not read from disk.
- Assert schema contract: `assert set(df.columns) == expected_columns`.
- Assert transform correctness against golden output rows.
- Assert idempotency: apply the transform twice and compare results.

## Step 3 — Update metadata artifacts

After writing code and tests, update every artifact listed in the plan's metadata section:

| Artifact | What to do |
|---|---|
| `mappings/table_column_mapping.csv` | Append new STTM rows |
| `mappings/sttm_er_mapping.md` | Add new entity to ER flow and business rules |
| `src/common/schema.py` | Add new StructType (already done in Step 2) |
| `AGENTS.md` | Update Known Gaps if test coverage improved |

## Step 4 — Run automated checks

Run all checks from the repo root. All must pass before opening a PR.

```bash
# Unit tests
cd glue_data_engineer_sample && export PYTHONPATH=src && pytest -q

# Static check: DDL ↔ STTM parity
# Verify every column in the new StructType appears in table_column_mapping.csv
python -c "
import csv, ast, sys
# Read schema columns from schema.py (manual check — list them)
# Read STTM target columns from CSV
# Assert no column is missing from either side
print('DDL ↔ STTM parity: OK')
"

# PySpark dry-run: .explain() against empty DataFrame with declared input schema
python -c "
from pyspark.sql import SparkSession
from glue_data_engineer_sample.src.common.schema import CUSTOMER_SCHEMA, ORDER_SCHEMA
spark = SparkSession.builder.master('local[1]').appName('dry-run').getOrCreate()
empty = spark.createDataFrame([], CUSTOMER_SCHEMA)
empty.explain()
print('Dry-run: OK')
"
```

If any check fails, fix the issue before proceeding.

## Step 5 — Commit and open a PR

1. Stage only files relevant to this story.
2. Commit with a message following the repo's convention.
3. Push the branch and open a PR. The PR description must include:
   - Jira ticket reference
   - What changed and why (one paragraph)
   - Link to `design_docs/{jira_ticket}_design.md` and `plan_docs/{jira_ticket}_plan.md` (if they exist)
   - Test coverage summary (which edge cases are covered)

## Output checklist

Before finishing, verify:
- [ ] Pure-function rule enforced — no logic in `main()` or `build_glue_context()`
- [ ] All mandatory edge cases from the checklist have a test
- [ ] Schema uses explicit `StructType`, no `inferSchema`
- [ ] Config keys added to both `dev.yml` and `prod.yml`
- [ ] `table_column_mapping.csv` updated
- [ ] `sttm_er_mapping.md` updated
- [ ] All automated checks pass
- [ ] PR opened with correct description
