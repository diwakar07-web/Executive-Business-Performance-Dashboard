import traceback
import pandas as pd
from etl.db import get_engine

try:
    e = get_engine()
    items = pd.read_sql_table('order_items', e, schema='staging')
    orders = pd.read_sql_table('orders', e, schema='staging')
    fact_sales = pd.merge(items, orders[['order_id', 'customer_id', 'order_purchase_timestamp', 'order_delivered_customer_date']], on='order_id', how='inner')
    dim_cust = pd.read_sql_table('dim_customer', e, schema='warehouse')[['customer_key', 'customer_id', 'geography_key']]
    dim_prod = pd.read_sql_table('dim_product', e, schema='warehouse')[['product_key', 'product_id']]
    dim_seller = pd.read_sql_table('dim_seller', e, schema='warehouse')[['seller_key', 'seller_id']]
    fact_sales = pd.merge(fact_sales, dim_cust, on='customer_id', how='left')
    fact_sales = pd.merge(fact_sales, dim_prod, on='product_id', how='left')
    fact_sales = pd.merge(fact_sales, dim_seller, on='seller_id', how='left')
    fact_sales['date_key'] = pd.to_datetime(fact_sales['order_purchase_timestamp']).dt.strftime('%Y%m%d').fillna(-1).astype(int)
    fact_sales = fact_sales[fact_sales['date_key'] != -1]
    fact_sales = fact_sales.rename(columns={'price': 'revenue'})
    fact_sales['quantity'] = 1
    fact_sales['payment_value'] = fact_sales['revenue'] + fact_sales['freight_value']
    fact_sales['channel_key'] = None
    fact_sales['delivery_time_days'] = (pd.to_datetime(fact_sales['order_delivered_customer_date']) - pd.to_datetime(fact_sales['order_purchase_timestamp'])).dt.days
    
    fact_final = fact_sales[['order_id', 'order_item_id', 'customer_key', 'product_key', 'seller_key', 'geography_key', 'date_key', 'channel_key', 'revenue', 'freight_value', 'payment_value', 'quantity', 'delivery_time_days']]
    
    print('Loading to SQL...', len(fact_final), 'rows')
    fact_final.to_sql('fact_sales', con=e, schema='warehouse', if_exists='append', index=False)
    print('Loaded successfully.')
except Exception as ex:
    print('Exception:')
    traceback.print_exc()
