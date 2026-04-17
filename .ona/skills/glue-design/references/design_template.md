# {JIRA_TICKET} — Design Document

## Revision History
| Version | Date | Author | Summary |
|---|---|---|---|
| 1.0 | {date} | {author} | Initial design |

---

## 1. Story Summary

{One paragraph describing what this job does, why it is needed, and which business question it answers.}

---

## 2. Pipeline Overview

```
[Upstream Job: {upstream_job_script}.py]
  └─► S3: s3://{source_bucket}/{source_prefix}/{source_table}/
          │
          ▼
  [{THIS JOB: job_script.py}]
  └─► S3: s3://{target_bucket}/{target_prefix}/{target_table}/
          │
          ▼
  [Downstream Job: {downstream_job_script}.py]
  └─► S3: s3://{target_bucket}/{downstream_prefix}/{downstream_table}/
```

If there is no upstream or downstream job, write "None — reads directly from Bronze" or "None — terminal Gold layer".

---

## 3. Source-to-Target Mapping (STTM)

| source_system | source_table | source_column | target_layer | target_table | target_column | transformation | notes |
|---|---|---|---|---|---|---|---|
| {SYS} | {src_table} | {src_col} | {layer} | {tgt_table} | {tgt_col} | {transform} | {notes} |

Add one row per source column that flows to the target. Use the same transformation vocabulary as `table_column_mapping.csv`:
- `cast string`, `cast date`, `cast double`, `cast timestamp`
- `trim`, `lower(trim())`, `upper(trim())`
- `group by`, `count distinct`, `sum`, `avg`
- `derived: {expression}` for computed columns

---

## 4. DDL — Target Table Schema

```python
# src/common/schema.py addition
{TARGET_TABLE_UPPER}_SCHEMA = StructType([
    StructField("{column_name}", {SparkType}(), nullable={True|False}),
    # ... one line per column
])
```

List partition columns last and note them with `# partition key`.

---

## 5. Lineage

**Upstream sources:**
- Job: `src/jobs/{upstream_job}.py`
- Reads from: `s3://{bucket}/{prefix}/{table}/`
- Produced by: {upstream job description or "Bronze ingestion — no Glue job"}

**Downstream consumers:**
- Job: `src/jobs/{downstream_job}.py`
- Reads from: `s3://{bucket}/{prefix}/{this_table}/`
- Produces: {downstream table description}

**Mapping files to update:**
- `mappings/table_column_mapping.csv` — append new STTM rows
- `mappings/sttm_er_mapping.md` — add entity to ER flow and business rules

---

## 6. Business Rules

List each business rule as a numbered item. Each rule must be traceable to a specific transform in the STTM or a DQ step.

1. {rule}
2. {rule}

---

## 7. Orchestration Requirements

- **Trigger:** {schedule / event / manual}
- **Dependencies:** {list upstream jobs that must succeed first}
- **SLA:** {expected completion window}
- **Failure handling:** {retry policy, alerting, dead-letter behaviour}
- **Job bookmark:** {enable / disable — and why}

> This section describes requirements only. Implementation (Airflow DAG, Step Functions, etc.) is out of scope for this document.

---

## 8. Open Questions

| # | Question | Owner | Resolution |
|---|---|---|---|
| 1 | {question} | {owner} | {open / resolved: answer} |

---

## 9. Alternatives Considered

| Option | Rejected because |
|---|---|
| {alternative approach} | {one-line reason} |

At least one alternative must be listed.
