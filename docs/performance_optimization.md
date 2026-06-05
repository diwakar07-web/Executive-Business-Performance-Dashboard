# Performance Optimization Strategy

This document addresses Phase 7 requirements for maintaining query speeds and refresh efficiency.

## PostgreSQL Optimizations
1. **Indexing**: B-Tree indexes have been applied to all foreign keys in the fact tables (`date_key`, `customer_key`, `product_key`, `channel_key`). This drastically speeds up grouping and aggregation queries originating from Power BI.
2. **Materialized Views**: If specific queries (like Cohort Analysis) become too slow dynamically, we recommend creating a PostgreSQL `MATERIALIZED VIEW` that pre-calculates the cohort matrix.
3. **Partitioning**: The `fact_sales` table uses `date_key` which sets up the structure for PostgreSQL Declarative Partitioning. If the dataset exceeds 10 million rows, partitioning by month/year is recommended to speed up incremental loads.

## Power BI Optimizations
1. **Incremental Refresh**:
   - Enable Incremental Refresh in Power BI Desktop on `fact_sales`.
   - Setup `RangeStart` and `RangeEnd` parameters mapped to `order_purchase_timestamp`.
   - Configure the policy to store 3 years of data but only refresh the last 7 days.
2. **Star Schema Integrity**: The data model intentionally avoids many-to-many relationships and bidirectional filtering. Cross-filtering should be unidirectional (from Dimensions down to Facts) to maintain high DAX evaluation performance.
3. **Aggregation Tables**: For the Executive Summary page, a high-level aggregation table (`analytics.agg_monthly_sales`) can be created in PostgreSQL and imported via DirectQuery to avoid processing millions of rows in memory.
