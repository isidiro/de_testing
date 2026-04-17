# {JIRA_TICKET} — Implementation Plan

**Design doc:** `design_docs/{jira_ticket}_design.md`
**Created:** {date}

---

## 1. Files to Create or Modify

| Action | File | Scope of change |
|---|---|---|
| CREATE | `glue_data_engineer_sample/src/jobs/{job_name}.py` | New job entry point |
| MODIFY | `glue_data_engineer_sample/src/common/schema.py` | Add `{TARGET}_SCHEMA` StructType |
| MODIFY | `glue_data_engineer_sample/mappings/table_column_mapping.csv` | Append {N} new STTM rows |
| MODIFY | `glue_data_engineer_sample/mappings/sttm_er_mapping.md` | Add entity to ER flow |
| CREATE | `glue_data_engineer_sample/tests/test_{job_name}.py` | Unit tests for new job |
| MODIFY | `glue_data_engineer_sample/configs/dev.yml` | Add new config keys (if any) |
| MODIFY | `glue_data_engineer_sample/configs/prod.yml` | Add new config keys (if any) |

---

## 2. Transform Logic

Describe each step in prose. Use exact column names from the STTM. Reference specific helpers.

### Step 1 — Read source data
Read `s3://{source_bucket}/{prefix}/{table}/` using `spark.read.schema({SOURCE}_SCHEMA).parquet(...)`.

### Step 2 — Enforce schema
Schema is enforced at read time via the explicit `StructType`. No additional cast needed at this step.

### Step 3 — Clean columns
Apply `clean_{entity}(df)` — a pure `DataFrame → DataFrame` function:
- `{column}`: `{transformation}` (e.g., `F.upper(F.trim(F.col("status")))`)
- `{column}`: `{transformation}`

### Step 4 — Deduplicate
```python
df = drop_null_keys(df, ["{key_col}"])
df = deduplicate(df, ["{key_col}"], "{order_col}")
```

### Step 5 — Join / Aggregate
{Describe the join keys and join type, or the groupBy columns and aggregation functions.}

### Step 6 — Write output
```python
df.write.mode("overwrite").partitionBy("{partition_col}").parquet(paths.uri("{layer}", "{table}"))
```

---

## 3. Test Cases

Map each test to the mandatory edge-case checklist.

| Test function | Checklist item | What it asserts |
|---|---|---|
| `test_clean_{entity}_trims_whitespace` | EC-1: empty string / whitespace | Output column has no leading/trailing spaces |
| `test_clean_{entity}_normalises_case` | EC-2: case normalisation | Output matches expected case (upper/lower) |
| `test_drop_null_keys_removes_nulls` | EC-3: null primary key | Rows with null key are dropped |
| `test_deduplicate_keeps_latest` | EC-4: duplicate keys | Only the row with the latest `updated_at` survives |
| `test_{job}_empty_input` | EC-5: empty DataFrame | Job returns empty DataFrame without error |
| `test_{job}_schema_contract` | EC-6: schema drift | Output schema matches declared StructType exactly |
| `test_{job}_idempotency` | EC-7: idempotency | Running the transform twice produces the same result |
| `test_{job}_single_row` | EC-8: one row per branch | Each transform branch is exercised by at least one row |

---

## 4. Out of Scope

The following items are explicitly excluded from this story:

- Deployment automation (IAM roles, CDK/Terraform, CI/CD)
- Changes to downstream jobs not listed in the Files section
- Monitoring / alerting setup
- Backfill of historical data
- {any other item from the design doc not being implemented now}

---

## 5. Metadata Artifacts to Update

| Artifact | Change required |
|---|---|
| `mappings/table_column_mapping.csv` | Append {N} rows for new STTM |
| `mappings/sttm_er_mapping.md` | Add `{new_entity}` to ER flow; add business rules {N}–{M} |
| `src/common/schema.py` | Add `{TARGET}_SCHEMA` |
| `AGENTS.md` | Update Known Gaps if coverage improves |

---

## 6. Rollback Procedure

1. Delete S3 output: `aws s3 rm s3://{target_bucket}/{prefix}/{table}/ --recursive`
2. Revert schema change: remove `{TARGET}_SCHEMA` from `src/common/schema.py`
3. Revert STTM: remove appended rows from `table_column_mapping.csv`
4. Revert ER doc: remove added entity from `sttm_er_mapping.md`
5. Git revert: `git revert {commit_sha}` or delete the feature branch
6. Notify downstream teams if the Silver/Gold path was already consumed
