import os
from db import get_connection

def run_sql_file(filepath):
    print(f"Executing SQL file: {filepath}")
    conn = get_connection()
    conn.autocommit = True
    cursor = conn.cursor()
    
    with open(filepath, 'r') as f:
        sql = f.read()
    
    try:
        cursor.execute(sql)
        print("Execution successful.")
    except Exception as e:
        print(f"Error executing SQL: {e}")
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    sql_path = os.path.join(os.path.dirname(__file__), "sql", "warehouse", "01_create_warehouse_schema.sql")
    run_sql_file(sql_path)
