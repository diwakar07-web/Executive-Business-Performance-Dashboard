import time
import sys
import os

# Add parent directory to path so we can import etl modules
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from etl.extract.extract import extract_to_raw
from etl.transform.transform import transform_data
from etl.load.load import load_data

def run_pipeline():
    print("========================================")
    print("   Starting Olist ETL Pipeline")
    print("========================================")
    
    start_time = time.time()
    
    try:
        extract_to_raw()
    except Exception as e:
        print(f"Extraction failed: {e}")
        return
        
    try:
        transform_data()
    except Exception as e:
        print(f"Transformation failed: {e}")
        return
        
    try:
        load_data()
    except Exception as e:
        print(f"Load failed: {e}")
        return
        
    end_time = time.time()
    elapsed = end_time - start_time
    
    print("========================================")
    print(f"   Pipeline completed in {elapsed:.2f} seconds")
    print("========================================")

if __name__ == "__main__":
    run_pipeline()
