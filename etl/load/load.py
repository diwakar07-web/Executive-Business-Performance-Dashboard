import pandas as pd
from etl.db import get_engine, get_connection

def load_data():
    engine = get_engine()
    print("Starting Load Phase...")
    
    # --- DIMENSIONS ---
    
    # 1. Geography Dimension
    print("Loading dim_geography...")
    df_geo = pd.read_sql_table('geolocation', con=engine, schema='staging')
    df_geo = df_geo.rename(columns={
        'geolocation_zip_code_prefix': 'zip_code',
        'geolocation_city': 'city',
        'geolocation_state': 'state',
        'geolocation_lat': 'latitude',
        'geolocation_lng': 'longitude'
    })
    # Truncate and load
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("TRUNCATE TABLE warehouse.dim_geography CASCADE;")
    df_geo.to_sql('dim_geography', con=engine, schema='warehouse', if_exists='append', index=False)
    
    # 2. Date Dimension (Generate dates from 2016 to 2019)
    print("Loading dim_date...")
    date_range = pd.date_range(start='2016-01-01', end='2019-12-31')
    df_date = pd.DataFrame({
        'full_date': date_range,
        'date_key': date_range.strftime('%Y%m%d').astype(int),
        'day': date_range.day,
        'week': date_range.isocalendar().week,
        'month': date_range.month,
        'quarter': date_range.quarter,
        'year': date_range.year,
        'weekday_flag': date_range.weekday < 5
    })
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("TRUNCATE TABLE warehouse.dim_date CASCADE;")
    df_date.to_sql('dim_date', con=engine, schema='warehouse', if_exists='append', index=False)

    # Fetch dim_geo to map geography_key
    dim_geo = pd.read_sql_table('dim_geography', con=engine, schema='warehouse')[['geography_key', 'zip_code']]
    
    # 3. Customer Dimension
    print("Loading dim_customer...")
    df_cust = pd.read_sql_table('customers', con=engine, schema='staging')
    df_orders = pd.read_sql_table('orders', con=engine, schema='staging')
    
    # Determine first purchase date & churn logic
    cust_orders = pd.merge(df_cust, df_orders, on='customer_id', how='left')
    first_purchase = cust_orders.groupby('customer_unique_id')['order_purchase_timestamp'].min().reset_index()
    first_purchase.columns = ['customer_unique_id', 'first_purchase_date']
    last_purchase = cust_orders.groupby('customer_unique_id')['order_purchase_timestamp'].max().reset_index()
    last_purchase.columns = ['customer_unique_id', 'last_purchase_date']
    
    max_dataset_date = df_orders['order_purchase_timestamp'].max()
    
    df_cust = pd.merge(df_cust, first_purchase, on='customer_unique_id', how='left')
    df_cust = pd.merge(df_cust, last_purchase, on='customer_unique_id', how='left')
    
    # Churn Status: If max_dataset_date - last_purchase_date > 90 days
    df_cust['days_since_last_purchase'] = (max_dataset_date - df_cust['last_purchase_date']).dt.days
    
    def get_churn_status(days):
        if pd.isna(days): return 'Unknown'
        if days > 90: return 'Churned'
        if days > 60: return 'At Risk'
        return 'Active'
        
    df_cust['churn_status'] = df_cust['days_since_last_purchase'].apply(get_churn_status)
    df_cust['customer_segment'] = 'Standard' # Can be updated later with LTV
    
    df_cust = pd.merge(df_cust, dim_geo, left_on='customer_zip_code_prefix', right_on='zip_code', how='left')
    df_cust_final = df_cust[['customer_id', 'customer_unique_id', 'geography_key', 'first_purchase_date', 'customer_segment', 'churn_status']]
    
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("TRUNCATE TABLE warehouse.dim_customer CASCADE;")
    df_cust_final.to_sql('dim_customer', con=engine, schema='warehouse', if_exists='append', index=False)
    
    # 4. Product Dimension
    print("Loading dim_product...")
    df_prod = pd.read_sql_table('products', con=engine, schema='staging')
    
    def get_price_band(weight):
        if weight < 1000: return 'Light'
        if weight < 5000: return 'Medium'
        return 'Heavy'
        
    df_prod['price_band'] = df_prod['product_weight_g'].apply(get_price_band)
    df_prod_final = df_prod[['product_id', 'product_category_name', 'product_weight_g', 'product_length_cm', 'product_height_cm', 'product_width_cm', 'price_band']]
    df_prod_final = df_prod_final.rename(columns={'product_category_name': 'category'})
    
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("TRUNCATE TABLE warehouse.dim_product CASCADE;")
    df_prod_final.to_sql('dim_product', con=engine, schema='warehouse', if_exists='append', index=False)

    # 5. Seller Dimension
    print("Loading dim_seller...")
    df_seller = pd.read_sql_table('sellers', con=engine, schema='staging')
    df_seller = pd.merge(df_seller, dim_geo, left_on='seller_zip_code_prefix', right_on='zip_code', how='left')
    df_seller_final = df_seller[['seller_id', 'geography_key']]
    
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("TRUNCATE TABLE warehouse.dim_seller CASCADE;")
    df_seller_final.to_sql('dim_seller', con=engine, schema='warehouse', if_exists='append', index=False)
    
    # --- FACTS ---
    
    # 6. Sales Fact
    print("Loading fact_sales...")
    df_items = pd.read_sql_table('order_items', con=engine, schema='staging')
    
    # Fetch generated dimension keys
    dim_cust = pd.read_sql_table('dim_customer', con=engine, schema='warehouse')[['customer_key', 'customer_id', 'geography_key']]
    dim_prod = pd.read_sql_table('dim_product', con=engine, schema='warehouse')[['product_key', 'product_id']]
    dim_seller = pd.read_sql_table('dim_seller', con=engine, schema='warehouse')[['seller_key', 'seller_id']]
    
    # Merge to get order dates
    fact_sales = pd.merge(df_items, df_orders[['order_id', 'customer_id', 'order_purchase_timestamp', 'order_delivered_customer_date']], on='order_id', how='inner')
    
    # Calculate date_key
    fact_sales['date_key'] = fact_sales['order_purchase_timestamp'].dt.strftime('%Y%m%d')
    # Handle NaT explicitly
    fact_sales['date_key'] = fact_sales['date_key'].fillna(-1).astype(int)
    # Remove -1 date keys or map them to a default. We will just filter them out for simplicity if they exist.
    fact_sales = fact_sales[fact_sales['date_key'] != -1]

    # Calculate delivery time days
    fact_sales['delivery_time_days'] = (fact_sales['order_delivered_customer_date'] - fact_sales['order_purchase_timestamp']).dt.days
    
    # Merge dimensions
    fact_sales = pd.merge(fact_sales, dim_cust, on='customer_id', how='left')
    fact_sales = pd.merge(fact_sales, dim_prod, on='product_id', how='left')
    fact_sales = pd.merge(fact_sales, dim_seller, on='seller_id', how='left')
    
    # Rename measures
    fact_sales = fact_sales.rename(columns={'price': 'revenue'})
    fact_sales['quantity'] = 1 # Grain is 1 row per order item
    fact_sales['payment_value'] = fact_sales['revenue'] + fact_sales['freight_value'] # Approximation since multiple items share payment
    
    # We will leave channel_key as null for now, synthetic data will populate it in Phase 4.
    fact_sales['channel_key'] = None
    
    fact_final = fact_sales[['order_id', 'order_item_id', 'customer_key', 'product_key', 'seller_key', 'geography_key', 'date_key', 'channel_key', 'revenue', 'freight_value', 'payment_value', 'quantity', 'delivery_time_days']]
    
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("TRUNCATE TABLE warehouse.fact_sales CASCADE;")
    fact_final.to_sql('fact_sales', con=engine, schema='warehouse', if_exists='append', index=False)
    
    print("Load Phase Complete.")

if __name__ == "__main__":
    load_data()
