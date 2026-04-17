---
name: glue-planning
description: Create an implementation plan for any ticket — new jobs, schema changes, bug fixes, and config changes alike. For stories that create a new job or change an existing schema, a design doc must exist first; the skill stops and asks the user to run glue-design if it is missing. For bug fixes and no-schema-change stories, no design doc is needed. Triggers on "plan", "create plan", "implementation plan", "planning", "plan for jira ticket", "generate plan", "what files do I need to change".
---

# Glue Planning Skill

Translate an approved design document into a concrete, file-level implementation plan. Place the output in `plan_docs/` at the repo root, named `{jira_ticket}_plan.md`.

## When to run

Run this skill for **every ticket** — bug fixes, config changes, schema changes, and new jobs alike.

## Step 1 — Read the Jira story and locate documents

First, read the story dump:
1. Look for `jirastory/{jira_ticket}` at the repo root (may be a file or a folder containing files).
2. If found → read it fully before doing anything else.
3. If not found → **stop immediately** and tell the user:
   > "No story dump found at `jirastory/{jira_ticket}`. Please add the Jira story content there before proceeding."

Then, classify the story:

**Does this story create a new Glue job or change an existing schema (new columns, new tables, new partition keys, type changes)?**

- **YES (schema-changing story):**
  1. Check whether `design_docs/{jira_ticket}_design.md` exists.
  2. If it does **not** exist → **stop immediately** and tell the user:
     > "No design doc found for `{jira_ticket}`. Please run the `glue-design` skill first to generate `design_docs/{jira_ticket}_design.md` before planning."
  3. If it exists → read it fully before proceeding.

- **NO (bug fix, config change, logic-only change — no schema impact):**
  - No design doc required. Proceed directly to Step 2.
  - Read the relevant job file(s) and tests to understand the current behaviour before planning.

The story describes business intent only — it will not contain source tables, column names, types, or implementation details. Derive all of that by reading the codebase:

- `glue_data_engineer_sample/src/jobs/` — existing job patterns to follow
- `glue_data_engineer_sample/src/common/schema.py` — authoritative column names and types
- `glue_data_engineer_sample/src/common/data_quality.py` — DQ helpers available
- `glue_data_engineer_sample/mappings/table_column_mapping.csv` — existing transformations
- `glue_data_engineer_sample/mappings/sttm_er_mapping.md` — existing lineage
- `glue_data_engineer_sample/tests/test_cleaning.py` — existing test patterns
- `glue_data_engineer_sample/pyproject.toml` — available dependencies

For schema-changing stories, the design doc is the additional source of truth for new columns and tables — use it alongside the codebase, not instead of it.

## Step 2 — Produce the plan document

Create `plan_docs/` at the repo root if it does not exist. Write `plan_docs/{jira_ticket}_plan.md`.

Read `references/plan_template.md` for the exact section structure and fill every section.

Key rules while writing:

**Files to create or modify:**
- List every file with its full path relative to the repo root.
- For each file state whether it is a new file or a modification.
- For modifications, name the specific function or class being changed.

**Transform logic:**
- Describe each transformation in prose using exact column names from the STTM.
- Reference the specific `common/` helper to use (e.g., `drop_null_keys(df, ["order_id"])`, `deduplicate(df, ["order_id"], "updated_at")`).
- Follow the standard 6-step development pattern: read → enforce schema → clean → deduplicate → join/aggregate → write.

**Test cases:**
- Map every test case to the mandatory edge-case checklist in `references/edge_case_checklist.md`.
- Each test must assert schema contract, transform correctness, or a specific edge case.
- Tests use `SparkSession.builder.master("local[1]")` — no AWS credentials needed.

**Out-of-scope list:**
- Be explicit. List anything the design mentions that will NOT be implemented in this story (e.g., deployment automation, downstream job changes, monitoring).

**Metadata artifacts:**
- List every file that must be updated beyond the job code: `table_column_mapping.csv`, `sttm_er_mapping.md`, `schema.py`, `AGENTS.md` if patterns change.

**Rollback procedure:**
- State the exact steps to revert: which S3 paths to delete, which schema changes to reverse, which git commits to revert.

## Step 3 — Validate the plan

Before finishing, verify:
- [ ] `plan_docs/` folder exists
- [ ] File named `{jira_ticket}_plan.md`
- [ ] Every file listed exists or is explicitly marked as new
- [ ] Every STTM column from the design doc is covered by a transform step
- [ ] Test cases cover all mandatory edge cases from the checklist
- [ ] Out-of-scope list is present and non-empty
- [ ] Rollback procedure is actionable (no vague steps)
- [ ] Metadata artifacts section lists all derived docs to update
