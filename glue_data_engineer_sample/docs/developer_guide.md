# Developer Guide

## Where to add new work

### New Glue job
Create a new file under `src/jobs/`.

### Shared helper logic
Place reusable functions under `src/common/`.

### Source-to-target mapping
Update `mappings/sttm_er_mapping.md` and `mappings/table_column_mapping.csv`.

### Environment settings
Add or update YAML files under `configs/`.

## Development pattern

1. Read the source dataset from S3.
2. Apply schema enforcement.
3. Clean and standardize columns.
4. Deduplicate by business key and timestamp.
5. Join or aggregate into the target layer.
6. Write Parquet back to S3 or register a Glue table.
