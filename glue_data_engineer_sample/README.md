# AWS Glue Data Engineer Sample Project

A sample Python + PySpark repository for a data engineering workflow on AWS Glue.

## What this repo contains

- AWS Glue job scripts in `src/jobs/`
- Reusable utilities in `src/common/`
- Environment configuration in `configs/`
- Developer mapping docs in `mappings/`
- Example input data in `data/sample/`
- Basic unit tests in `tests/`

## Sample pipeline

This sample shows a simple lakehouse-style flow:

- **Bronze**: raw orders and customers from S3
- **Silver**: cleaned, typed, deduplicated records
- **Gold**: aggregated daily order metrics

## Suggested folder layout

```text
.
├── configs/
├── data/
├── docs/
├── mappings/
├── scripts/
├── src/
│   ├── common/
│   └── jobs/
└── tests/
```

## How the sample is organized

### `src/jobs/`
Glue job entry points.

### `src/common/`
Shared code used by multiple Glue jobs: logging, config, path helpers, quality checks, and mapping helpers.

### `mappings/`
Developer-facing documentation that explains source-to-target mapping and table/column mapping.

### `configs/`
Environment-specific settings such as bucket names, database names, and job defaults.

## Local development

Install dependencies:

```bash
pip install pyspark pytest pyyaml
```

Run tests:

```bash
pytest -q
```

## Glue job arguments

Example:

```bash
--JOB_NAME customer_orders_silver
--ENV dev
--source_bucket my-raw-bucket
--target_bucket my-curated-bucket
--glue_db analytics
```

## Notes

This is a sample project. It is structured like a production repo, but it does not include deployment automation, IAM, or production monitoring by default.
