# Warehouse Design Documentation

This document describes the design of the PostgreSQL data warehouse for the Executive Business Performance Dashboard.

## Schema Architecture

We use a multi-schema approach to logically separate data throughout the ETL lifecycle:

1. **`raw` Schema**: Stores the exact copy of the CSV data ingested. This ensures we always have a traceable, un-transformed source.
2. **`staging` Schema**: Stores cleaned data where basic transformations (null handling, data type casting, date standardization) have been applied.
3. **`warehouse` Schema**: Stores the final dimensional data model (Star Schema). This layer is optimized for analytical querying.
4. **`analytics` Schema**: Stores business-level aggregations and materialized views directly consumed by Power BI.

## Dimensional Modeling (Star Schema)

The core reporting structure uses a Star Schema. 

### Fact Tables

#### 1. `fact_sales`
- **Grain**: One row per order item.
- **Description**: The core transactional sales table. This grain allows for maximum flexibility when analyzing product-level or geography-level revenue.
- **Measures**: `revenue`, `freight_value`, `payment_value`, `quantity`, `delivery_time_days`.

#### 2. `fact_marketing`
- **Grain**: One row per channel per day.
- **Description**: Aggregated marketing spend and performance metrics.
- **Measures**: `spend_amount`, `impressions`, `clicks`, `conversions`.

### Dimension Tables

1. **`dim_date`**: Centralized time intelligence. Contains day, week, month, quarter, year, and weekday attributes. Primary key is an integer in `YYYYMMDD` format.
2. **`dim_customer`**: Contains customer metadata, segmentation, and churn status.
3. **`dim_product`**: Contains product categories, physical dimensions, and derived price bands.
4. **`dim_geography`**: Contains zip codes, cities, states, and coordinates.
5. **`dim_seller`**: Contains seller identifiers and links to geography.
6. **`dim_channel`**: Contains marketing acquisition channels (e.g., Google Ads, Organic).

## Surrogate Key Strategy

- All dimension tables (except `dim_date`) use an auto-incrementing integer `SERIAL` column as their primary surrogate key (e.g., `customer_key`, `product_key`).
- This isolates the warehouse from upstream changes in natural keys (`customer_id`, `product_id`) and improves join performance.

## Indexing and Partitioning Strategy

- **Indexing**: B-Tree indexes are applied on foreign keys in the fact tables (`date_key`, `customer_key`, `product_key`) to optimize aggregation queries.
- **Partitioning**: If the `fact_sales` table scales significantly (e.g., millions of rows), we will implement PostgreSQL **Declarative Partitioning** using Range Partitioning on the `date_key`. This significantly improves the performance of time-bound queries and incremental data purges.
