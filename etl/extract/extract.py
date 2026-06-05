import os
import glob
import pandas as pd
from etl.db import get_engine

def extract_to_raw():
    engine = get_engine()
    raw_dir = os.path.join("data", "raw")
    csv_files = glob.glob(os.path.join(raw_dir, "*.csv"))
    
    print("Starting Extraction Phase...")
    
    for f in csv_files:
        filename = os.path.basename(f)
        table_name = filename.replace(".csv", "").replace("olist_", "").replace("_dataset", "")
        
        print(f"Extracting {filename} to raw.{table_name}...")
        df = pd.read_csv(f)
        df.to_sql(table_name, con=engine, schema='raw', if_exists='replace', index=False)
        print(f"Successfully loaded {len(df)} rows into raw.{table_name}.")

if __name__ == "__main__":
    extract_to_raw()
