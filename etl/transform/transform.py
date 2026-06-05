import pandas as pd
from etl.db import get_engine
import numpy as np

def transform_data():
    engine = get_engine()
    print("Starting Transformation Phase...")
    
    # 1. Customers
    print("Transforming customers...")
    df_cust = pd.read_sql_table('customers', con=engine, schema='raw')
    df_cust = df_cust.drop_duplicates()
    df_cust.to_sql('customers', con=engine, schema='staging', if_exists='replace', index=False)
    
    # 2. Orders (Date standardization)
    print("Transforming orders...")
    df_orders = pd.read_sql_table('orders', con=engine, schema='raw')
    df_orders = df_orders.drop_duplicates()
    
    date_cols = ['order_purchase_timestamp', 'order_approved_at', 
                 'order_delivered_carrier_date', 'order_delivered_customer_date', 
                 'order_estimated_delivery_date']
    for col in date_cols:
        df_orders[col] = pd.to_datetime(df_orders[col], errors='coerce')
        
    df_orders.to_sql('orders', con=engine, schema='staging', if_exists='replace', index=False)
    
    # 3. Order Items
    print("Transforming order items...")
    df_items = pd.read_sql_table('order_items', con=engine, schema='raw')
    df_items = df_items.drop_duplicates()
    df_items['shipping_limit_date'] = pd.to_datetime(df_items['shipping_limit_date'], errors='coerce')
    df_items.to_sql('order_items', con=engine, schema='staging', if_exists='replace', index=False)
    
    # 4. Products (Null handling)
    print("Transforming products...")
    df_prod = pd.read_sql_table('products', con=engine, schema='raw')
    df_prod = df_prod.drop_duplicates()
    df_prod['product_category_name'] = df_prod['product_category_name'].fillna('unknown')
    for col in ['product_weight_g', 'product_length_cm', 'product_height_cm', 'product_width_cm']:
        df_prod[col] = df_prod[col].fillna(df_prod[col].median())
    df_prod.to_sql('products', con=engine, schema='staging', if_exists='replace', index=False)
    
    # 5. Sellers
    print("Transforming sellers...")
    df_sellers = pd.read_sql_table('sellers', con=engine, schema='raw')
    df_sellers = df_sellers.drop_duplicates()
    df_sellers.to_sql('sellers', con=engine, schema='staging', if_exists='replace', index=False)
    
    # 6. Geolocation
    print("Transforming geolocation...")
    df_geo = pd.read_sql_table('geolocation', con=engine, schema='raw')
    # Group by zip code to prevent cartesian products later
    df_geo_grouped = df_geo.groupby('geolocation_zip_code_prefix').agg({
        'geolocation_lat': 'mean',
        'geolocation_lng': 'mean',
        'geolocation_city': 'first',
        'geolocation_state': 'first'
    }).reset_index()
    df_geo_grouped.to_sql('geolocation', con=engine, schema='staging', if_exists='replace', index=False)
    
    # 7. Payments
    print("Transforming payments...")
    df_payments = pd.read_sql_table('order_payments', con=engine, schema='raw')
    df_payments = df_payments.drop_duplicates()
    df_payments.to_sql('order_payments', con=engine, schema='staging', if_exists='replace', index=False)

    print("Transformation Phase Complete.")

if __name__ == "__main__":
    transform_data()
