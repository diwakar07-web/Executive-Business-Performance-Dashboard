# Setup Guide & Deployment Instructions

## Prerequisites
1. **Python 3.8+** installed.
2. **PostgreSQL** installed locally and running.
3. **Power BI Desktop** installed.

## Folder Structure
```text
project/
├── data/
│   ├── raw/                (Place original Olist CSV files here)
│   ├── processed/          (Temporary files)
├── etl/
│   ├── extract/            (Python scripts to load CSV -> raw schema)
│   ├── transform/          (Python scripts to clean data -> staging schema)
│   ├── load/               (Python scripts to map data -> warehouse schema)
│   ├── sql/                (SQL DDL scripts for all schemas)
│   ├── main.py             (Orchestration script)
│   ├── synthetic_data.py   (Generates Phase 4 marketing data)
├── dashboards/             (Contains the .pbix Power BI file)
├── docs/                   (Architecture and Data Dictionary)
├── logs/                   (ETL execution logs)
```

## Step 1: Database Setup
1. Open your PostgreSQL client and create a new database called `olist_warehouse`.
2. Ensure you have copied the `.env` template and set `DB_PASS` to your local password.
3. Run the DDL script to create the schemas and tables:
   ```bash
   python etl/sql_runner.py
   ```

## Step 2: Running the ETL Pipeline
1. Place all 9 Olist CSV files into the `data/raw/` directory.
2. Run the main ETL script. This will extract the CSVs, clean the data, generate the dimension and fact tables, and calculate churn indicators.
   ```bash
   python etl/main.py
   ```

## Step 3: Generate Synthetic Marketing Data
1. Run the synthetic data generator to simulate marketing spend and campaign performance across multiple channels. This will also attribute orders to marketing channels.
   ```bash
   python etl/synthetic_data.py
   ```

## Step 4: Power BI Integration
1. Open Power BI Desktop.
2. Select **Get Data -> PostgreSQL Database**.
3. Server: `localhost`, Database: `olist_warehouse`.
4. Import the following tables from the `warehouse` schema:
   - `fact_sales`
   - `fact_marketing`
   - `dim_customer`
   - `dim_product`
   - `dim_date`
   - `dim_geography`
   - `dim_channel`
   - `dim_seller`
5. Connect the relationships in the Model View (Star Schema).
6. Create DAX measures according to the `kpi_dictionary.md`.
