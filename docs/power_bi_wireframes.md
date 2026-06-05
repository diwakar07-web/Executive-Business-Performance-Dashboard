# Power BI Development & Wireframes

This document outlines the visual structure, interactions, and semantic model requirements for the Executive Business Performance Dashboard, corresponding to Phase 6.

## Semantic Model
1. **Fact Tables**: `fact_sales`, `fact_marketing`
2. **Dimension Tables**: `dim_customer`, `dim_product`, `dim_date`, `dim_geography`, `dim_channel`, `dim_seller`
3. **Relationships**:
   - `fact_sales[date_key]` -> `dim_date[date_key]` (1:*)
   - `fact_sales[customer_key]` -> `dim_customer[customer_key]` (1:*)
   - `fact_sales[product_key]` -> `dim_product[product_key]` (1:*)
   - `fact_marketing[date_key]` -> `dim_date[date_key]` (1:*)
   - `fact_marketing[channel_key]` -> `dim_channel[channel_key]` (1:*)

## Dashboard Pages

### PAGE 1 — Executive Summary
**Purpose**: High-level overview for C-suite to monitor core health metrics.
- **Top Row**: KPI Cards for Total Revenue, Orders, Active Customers, Churn Rate, CAC, ROI.
- **Left Column**: Revenue Trend Chart (Line chart by Month/Year).
- **Right Column**: Top Product Categories (Bar chart).
- **Bottom Row**: Regional Revenue Map (Filled map by state).

### PAGE 2 — Customer Analytics
**Purpose**: Deep dive into customer behavior and retention.
- **Visuals**:
  - Cohort Retention Matrix (Matrix visual: Cohort Month vs. Month Number).
  - LTV Trends over time.
  - Customer Segmentation Breakdown (Pie/Donut chart).
  - Active vs. At Risk vs. Churned counts.

### PAGE 3 — Product Performance
**Purpose**: Merchandising insights.
- **Visuals**:
  - Revenue by Category (Treemap).
  - Top Selling Products by Quantity.
  - Seasonal Category Trends (Line chart).
  - Average Order Value by Price Band (Bar chart).

### PAGE 4 — Marketing Analytics
**Purpose**: Evaluate ad spend effectiveness.
- **Visuals**:
  - Spend vs. Revenue by Channel (Clustered column chart).
  - CAC by Channel (Bar chart).
  - ROI Analysis.
  - Conversion Funnel (Funnel visual: Impressions -> Clicks -> Conversions).

### PAGE 5 — Geographic Insights
**Purpose**: Logistic and expansion planning.
- **Visuals**:
  - Revenue Density Map (Bubble map based on zip code / lat / lng).
  - Growth Trends by State.
  - Average Delivery Time by State (Bar chart).
