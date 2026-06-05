import random
import pandas as pd
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from etl.db import get_engine, get_connection

def generate_synthetic_data():
    engine = get_engine()
    print("Starting Synthetic Data Generation...")
    
    channels = [
        {'channel_key': 1, 'channel_name': 'Google Ads', 'campaign_type': 'Search'},
        {'channel_key': 2, 'channel_name': 'Facebook Ads', 'campaign_type': 'Social'},
        {'channel_key': 3, 'channel_name': 'Instagram', 'campaign_type': 'Social'},
        {'channel_key': 4, 'channel_name': 'Email Marketing', 'campaign_type': 'Retention'},
        {'channel_key': 5, 'channel_name': 'Organic Search', 'campaign_type': 'Organic'}
    ]
    
    df_channels = pd.DataFrame(channels)
    
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("TRUNCATE TABLE warehouse.dim_channel;")
            
    df_channels.to_sql('dim_channel', con=engine, schema='warehouse', if_exists='append', index=False)
    print("Populated dim_channel.")
    
    # Generate Fact Marketing
    # Dates from dim_date
    df_dates = pd.read_sql("SELECT date_key FROM warehouse.dim_date WHERE year BETWEEN 2016 AND 2019", engine)
    
    marketing_records = []
    for date_key in df_dates['date_key']:
        for channel in channels:
            # Different spend patterns based on channel
            spend = random.uniform(50, 500) if channel['channel_key'] != 5 else 0 # Organic is free
            impressions = int(spend * random.uniform(10, 50)) if spend > 0 else random.randint(100, 1000)
            clicks = int(impressions * random.uniform(0.01, 0.05))
            conversions = int(clicks * random.uniform(0.02, 0.10))
            
            marketing_records.append({
                'date_key': date_key,
                'channel_key': channel['channel_key'],
                'spend_amount': round(spend, 2),
                'impressions': impressions,
                'clicks': clicks,
                'conversions': conversions
            })
            
    df_marketing = pd.DataFrame(marketing_records)
    
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("TRUNCATE TABLE warehouse.fact_marketing;")
            
    df_marketing.to_sql('fact_marketing', con=engine, schema='warehouse', if_exists='append', index=False)
    print("Populated fact_marketing.")
    
    # Attribute channels to fact_sales
    print("Attributing channels to fact_sales...")
    with get_connection() as conn:
        with conn.cursor() as cur:
            # Randomly assign a channel_key (1 to 5) to all rows in fact_sales
            cur.execute("""
                UPDATE warehouse.fact_sales
                SET channel_key = floor(random() * 5 + 1)::int
                WHERE channel_key IS NULL;
            """)
            conn.commit()
            
    print("Synthetic Data Generation Complete.")

if __name__ == "__main__":
    generate_synthetic_data()
