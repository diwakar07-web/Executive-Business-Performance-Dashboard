# Source to Target Mapping and Data Dictionary

This document explains the business meaning, primary keys, relationships, data quality issues, and KPI dependencies for the Olist dataset to be mapped into our Star Schema Data Warehouse.

## 1. Business Meaning of Datasets

* **`olist_customers_dataset.csv`**: Contains customer dimensional data and their location details. `customer_id` is unique per order, while `customer_unique_id` represents the actual individual customer across multiple orders.
* **`olist_orders_dataset.csv`**: Contains core order metadata including status and key timestamps (purchase, approved, delivered, estimated).
* **`olist_order_items_dataset.csv`**: Contains the line-item level details of each order, including product, seller, price, and freight value.
* **`olist_order_payments_dataset.csv`**: Contains payment details (type, installments, value) for each order.
* **`olist_order_reviews_dataset.csv`**: Contains customer satisfaction reviews for orders.
* **`olist_products_dataset.csv`**: Contains product metadata including category and physical dimensions.
* **`olist_sellers_dataset.csv`**: Contains seller dimensional data and their location details.
* **`olist_geolocation_dataset.csv`**: Contains Brazilian zip codes and their lat/long coordinates.
* **`product_category_name_translation.csv`**: Translates Portuguese product categories to English.

## 2. Primary Keys and Relationships

| Source Table | Primary Key | Foreign Keys |
|---|---|---|
| `customers` | `customer_id` | `customer_zip_code_prefix` -> `geolocation` |
| `orders` | `order_id` | `customer_id` -> `customers` |
| `order_items` | `(order_id, order_item_id)` | `order_id` -> `orders`, `product_id` -> `products`, `seller_id` -> `sellers` |
| `order_payments` | `(order_id, payment_sequential)` | `order_id` -> `orders` |
| `order_reviews` | `review_id` (mostly) | `order_id` -> `orders` |
| `products` | `product_id` | `product_category_name` -> `translation` |
| `sellers` | `seller_id` | `seller_zip_code_prefix` -> `geolocation` |
| `geolocation` | `geolocation_zip_code_prefix` | None |

## 3. Data Quality Issues Identified

Based on the raw data analysis (first 10,000 rows sample):
1. **Missing Timestamps:** `orders` dataset contains nulls in `order_approved_at`, `order_delivered_carrier_date`, and `order_delivered_customer_date`. This usually happens when orders are canceled or currently in transit.
2. **Missing Product Details:** `products` dataset contains missing values (nulls) for category name and dimensions (weight, length, width). Default values ("Unknown" or averages) will be needed.
3. **Missing Reviews:** `order_reviews` has a large number of missing values for `review_comment_title` and `review_comment_message`.
4. **Data Types:** Date columns are stored as strings (`str`) in the raw CSVs and will need to be cast to `TIMESTAMP` or `DATE` during the ETL process.

## 4. Missing Fields Required for KPIs

To satisfy the requirements from the PRD, the following fields are structurally missing from the Olist dataset and will need to be synthesized or derived:
1. **Marketing & Acquisition Data:** Missing data on ad spend, impressions, clicks, conversions, and attribution channels (Google Ads, Facebook, etc.). *Will be addressed in Phase 4.*
2. **Explicit Churn Flags:** No explicit indicators for when a customer cancels an account. *Will be derived using the 90-day inactivity rule.*
3. **Customer Segments & LTV:** Missing explicit segmentation groupings. *Will be calculated in Phase 5.*
4. **Price Bands:** Not provided in the raw data. *Will be bucketed dynamically during the ETL Phase 3.*
