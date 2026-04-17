# STTM-ER Mapping

## Purpose
This document explains how the source tables map to the target entities in the lakehouse.

## Source systems
- `crm.customers`
- `oms.orders`

## Target entities
- `silver.customer_orders`
- `gold.daily_order_metrics`

## Entity relationship flow

```text
crm.customers  --->  silver.customer_orders  --->  gold.daily_order_metrics
oms.orders     --->  silver.customer_orders  --->  gold.daily_order_metrics
```

## Business rules

1. `customer_id` is the join key between customers and orders.
2. Duplicate records are removed using the latest `updated_at` value.
3. Email is normalized to lowercase.
4. `status` is stored in uppercase.
5. `order_month` is derived from `order_date` and used for partitioning.
