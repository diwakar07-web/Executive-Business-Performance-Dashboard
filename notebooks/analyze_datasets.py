import pandas as pd
import os
import glob

raw_dir = r"d:\Executive Business Performance Dashboard\data\raw"
files = glob.glob(os.path.join(raw_dir, "*.csv"))

for f in files:
    filename = os.path.basename(f)
    print(f"=== {filename} ===")
    try:
        df = pd.read_csv(f, nrows=10000)
        print("Columns:")
        for col in df.columns:
            nulls = df[col].isnull().sum()
            print(f" - {col} ({df[col].dtype}): {nulls} nulls in 10000 rows")
    except Exception as e:
        print(f"Error reading {filename}: {e}")
    print()
