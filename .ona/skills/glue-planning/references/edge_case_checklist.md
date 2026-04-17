# Mandatory Edge-Case Checklist

Every implementation plan must map test cases to these items. A plan is incomplete if any checklist item has no corresponding test.

| ID | Edge case | Why it matters |
|---|---|---|
| EC-1 | Empty string / whitespace in string columns | `trim()` and `lower()`/`upper()` must not produce unexpected nulls or spaces |
| EC-2 | Case normalisation (upper / lower) | Business rules require consistent casing; mixed-case input must be handled |
| EC-3 | Null primary key | `drop_null_keys` must remove these rows; they must not reach the join |
| EC-4 | Duplicate keys (same key, different `updated_at`) | `deduplicate` must keep only the latest row |
| EC-5 | Empty input DataFrame | Job must return an empty DataFrame without raising an exception |
| EC-6 | Schema drift (extra or missing column in source) | Explicit schema enforcement must reject or ignore unexpected columns gracefully |
| EC-7 | Idempotency | Running the same job twice on the same input must produce identical output |
| EC-8 | One row per transform branch | Every conditional transform path must be exercised by at least one test row |
| EC-9 | Type cast failure (e.g. non-numeric string cast to double) | Cast must produce null, not raise; downstream aggregations must handle nulls |
| EC-10 | Join producing nulls (LEFT join, no matching customer) | Silver dataset must include orders with no matching customer; nulls in customer columns are valid |
