# Mandatory Edge-Case Checklist

Every implementation must have a test for each applicable item. Mark non-applicable items as N/A with a reason.

| ID | Edge case | Test pattern |
|---|---|---|
| EC-1 | Empty string / whitespace in string columns | Input row with `" Alice "` → assert output is `"Alice"` |
| EC-2 | Case normalisation (upper / lower) | Input `"new"` → assert output `"NEW"` for status; `"ALICE@X.COM"` → `"alice@x.com"` for email |
| EC-3 | Null primary key | Input row with `customer_id=None` → assert row is absent from output |
| EC-4 | Duplicate keys (same key, two rows, different `updated_at`) | Input two rows with same key → assert only the row with the later `updated_at` survives |
| EC-5 | Empty input DataFrame | `spark.createDataFrame([], schema)` → assert output is empty, no exception raised |
| EC-6 | Schema contract | `assert set(result.columns) == {expected_columns}` and `assert result.schema == EXPECTED_SCHEMA` |
| EC-7 | Idempotency | Apply transform twice: `f(f(df))` must equal `f(df)` |
| EC-8 | One row per transform branch | Each `when/otherwise` or conditional path must be exercised by at least one input row |
| EC-9 | Type cast failure | Input `"not_a_number"` for a double column → assert output is `null`, not an exception |
| EC-10 | LEFT join null propagation | Order with no matching customer → assert row is present in Silver with null customer columns |

## Test file conventions

- File: `tests/test_{job_name}.py`
- SparkSession: `SparkSession.builder.master("local[1]").appName("tests").getOrCreate()`
- Fixtures: `spark.createDataFrame(rows, schema)` — never read from disk
- Assertions: use `.collect()[0]` for single-row checks; use `.count()` for cardinality checks
- Import only the pure functions under test — never import `main()`
