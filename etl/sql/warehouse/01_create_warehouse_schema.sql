-- 1. Create Schemas
CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS staging;
CREATE SCHEMA IF NOT EXISTS warehouse;
CREATE SCHEMA IF NOT EXISTS analytics;

-- 2. Create Warehouse Dimensions

CREATE TABLE IF NOT EXISTS warehouse.dim_date (
    date_key INT PRIMARY KEY, -- YYYYMMDD
    full_date DATE NOT NULL,
    day INT NOT NULL,
    week INT NOT NULL,
    month INT NOT NULL,
    quarter INT NOT NULL,
    year INT NOT NULL,
    weekday_flag BOOLEAN NOT NULL
);

CREATE TABLE IF NOT EXISTS warehouse.dim_geography (
    geography_key SERIAL PRIMARY KEY,
    zip_code INT NOT NULL,
    city VARCHAR(100),
    state VARCHAR(2),
    latitude NUMERIC(10, 6),
    longitude NUMERIC(10, 6)
);

CREATE TABLE IF NOT EXISTS warehouse.dim_customer (
    customer_key SERIAL PRIMARY KEY,
    customer_id VARCHAR(50) NOT NULL,
    customer_unique_id VARCHAR(50) NOT NULL,
    geography_key INT REFERENCES warehouse.dim_geography(geography_key),
    first_purchase_date DATE,
    customer_segment VARCHAR(50),
    churn_status VARCHAR(20) -- Active, At Risk, Churned
);

CREATE TABLE IF NOT EXISTS warehouse.dim_product (
    product_key SERIAL PRIMARY KEY,
    product_id VARCHAR(50) NOT NULL,
    category VARCHAR(100),
    product_weight_g NUMERIC,
    product_length_cm NUMERIC,
    product_height_cm NUMERIC,
    product_width_cm NUMERIC,
    price_band VARCHAR(50)
);

CREATE TABLE IF NOT EXISTS warehouse.dim_seller (
    seller_key SERIAL PRIMARY KEY,
    seller_id VARCHAR(50) NOT NULL,
    geography_key INT REFERENCES warehouse.dim_geography(geography_key)
);

CREATE TABLE IF NOT EXISTS warehouse.dim_channel (
    channel_key SERIAL PRIMARY KEY,
    channel_name VARCHAR(50) NOT NULL, -- Google Ads, Facebook Ads, etc.
    campaign_type VARCHAR(50)
);

-- 3. Create Warehouse Facts

CREATE TABLE IF NOT EXISTS warehouse.fact_sales (
    sales_key SERIAL PRIMARY KEY,
    order_id VARCHAR(50) NOT NULL,
    order_item_id INT NOT NULL,
    customer_key INT REFERENCES warehouse.dim_customer(customer_key),
    product_key INT REFERENCES warehouse.dim_product(product_key),
    seller_key INT REFERENCES warehouse.dim_seller(seller_key),
    geography_key INT REFERENCES warehouse.dim_geography(geography_key),
    date_key INT REFERENCES warehouse.dim_date(date_key),
    channel_key INT REFERENCES warehouse.dim_channel(channel_key),
    
    -- Measures
    revenue NUMERIC(10, 2),
    freight_value NUMERIC(10, 2),
    payment_value NUMERIC(10, 2), -- Allocated payment value for this item
    quantity INT DEFAULT 1,
    delivery_time_days INT
);

CREATE TABLE IF NOT EXISTS warehouse.fact_marketing (
    marketing_key SERIAL PRIMARY KEY,
    date_key INT REFERENCES warehouse.dim_date(date_key),
    channel_key INT REFERENCES warehouse.dim_channel(channel_key),
    
    -- Measures
    spend_amount NUMERIC(10, 2),
    impressions INT,
    clicks INT,
    conversions INT
);

-- 4. Create Indexes
CREATE INDEX idx_fact_sales_date ON warehouse.fact_sales(date_key);
CREATE INDEX idx_fact_sales_customer ON warehouse.fact_sales(customer_key);
CREATE INDEX idx_fact_sales_product ON warehouse.fact_sales(product_key);
CREATE INDEX idx_fact_marketing_date ON warehouse.fact_marketing(date_key);

-- Note: Fact Table Partitioning strategy involves partitioning fact_sales by date_key (range partitioning). 
-- This will be implemented if data scales beyond 10M rows.
