---
name: glue-design
description: Create or update a design document for a new AWS Glue job or an incremental change that requires schema changes. Skip this skill entirely for bug fixes or stories that involve no schema changes. Triggers on "design", "create design", "new job design", "schema change design", "design doc", "STTM", "DDL", "lineage", "design for jira ticket", "generate design".
---

# Glue Design Skill

Produce a design document for a new Glue job or a schema-changing incremental update. Place the output in `design_docs/` at the repo root, named `{jira_ticket}_design.md`.

## When to run

Run this skill when the story involves:
- A new Glue job
- A new source, target table, or column
- A schema change to an existing Silver or Gold table
- A new partition key or join key

**Do not run** for bug fixes, config changes, or stories with no schema impact.

## Step 1 — Read the Jira story

1. Look for `jirastory/{jira_ticket}` at the repo root (may be a file or a folder containing files).
2. If found → read it fully before doing anything else. This is the source of truth for scope, acceptance criteria, and business rules.
3. If not found → **stop immediately** and tell the user:
   > "No story dump found at `jirastory/{jira_ticket}`. Please add the Jira story content there before proceeding."

From the story dump, extract only:
- What the job must do (business intent)
- Business rules and SLA constraints
- Acceptance criteria

Do not expect the story to contain source tables, column names, types, or implementation details — derive those from the codebase in Step 2.

## Step 2 — Derive implementation details from the codebase

The story describes business intent only. All source tables, column names, types, and pipeline context must be derived by reading the codebase:

- `glue_data_engineer_sample/mappings/sttm_er_mapping.md` — existing ER flow and business rules
- `glue_data_engineer_sample/mappings/table_column_mapping.csv` — existing source/target columns and types
- `glue_data_engineer_sample/src/common/schema.py` — existing StructType definitions (authoritative column names and types)
- `glue_data_engineer_sample/src/jobs/` — existing job logic to understand what data is already available
- `glue_data_engineer_sample/configs/dev.yml` — buckets, prefixes, and config keys in use

From this, determine:
- Which existing tables/columns are relevant to the story
- What new columns or tables need to be introduced
- The **upstream job** that produces the input for this job (if any)
- The **downstream job** that consumes this job's output (if any)

Only ask the user for clarification on business intent that cannot be inferred from the story dump or the codebase.

## Step 3 — Produce the design document

Create `design_docs/` at the repo root if it does not exist. Write `design_docs/{jira_ticket}_design.md`.

Read `references/design_template.md` for the exact section structure and fill every section.

Key rules while writing:
- STTM rows must cover every source column that flows to the target. Use the CSV format from `table_column_mapping.csv` as the model.
- DDL must match the PySpark `StructType` convention used in `src/common/schema.py` — list each field with nullable flag.
- Lineage section must name the upstream job script and downstream job script explicitly.
- Orchestration section covers trigger, dependencies, SLA, and failure handling only — never implementation hooks.
- Alternatives section must list at least one rejected approach with a one-line reason.
- Pipeline overview section shows upstream → this job → downstream with S3 paths.

## Step 4 — Update existing mapping files

After writing the design doc, append the new STTM rows to:
- `glue_data_engineer_sample/mappings/table_column_mapping.csv`
- `glue_data_engineer_sample/mappings/sttm_er_mapping.md` (add new entity to the ER flow and business rules)

## Step 5 — Updating an existing design

If the user provides review comments on an existing design doc:
1. Read the existing `design_docs/{jira_ticket}_design.md`
2. Apply each comment as a targeted edit — do not rewrite sections that were not mentioned
3. Re-check STTM and DDL consistency after edits
4. Note what changed at the top of the doc under a `## Revision History` section

## Output checklist

Before finishing, verify:
- [ ] `design_docs/` folder exists
- [ ] File named `{jira_ticket}_design.md`
- [ ] All sections from the template are present and non-empty
- [ ] STTM rows cover every source column
- [ ] DDL matches StructType convention
- [ ] Upstream and downstream jobs named explicitly
- [ ] `table_column_mapping.csv` updated
- [ ] `sttm_er_mapping.md` updated
