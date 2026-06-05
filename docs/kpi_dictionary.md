# KPI Dictionary

This document defines the key performance indicators (KPIs) implemented in the Executive Business Performance Dashboard, exactly as requested in the PRD.

| KPI Name | Description | Calculation Logic / Formula | DAX Implementation Concept |
|---|---|---|---|
| **Total Revenue** | Total sales revenue generated from orders. | `SUM(fact_sales[revenue])` | `SUM('fact_sales'[revenue])` |
| **Average Order Value (AOV)** | The average amount spent per order. | `Revenue / DISTINCTCOUNT(fact_sales[order_id])` | `DIVIDE([Total Revenue], DISTINCTCOUNT('fact_sales'[order_id]))` |
| **Customer Acquisition Cost (CAC)** | The cost to acquire a new customer. | `SUM(fact_marketing[spend_amount]) / COUNT(New Customers)` | `DIVIDE([Total Marketing Spend], [New Customers Acquired])` |
| **Customer Lifetime Value (LTV)** | The expected total revenue from a single customer over their lifespan. | `Average Revenue Per Customer * Customer Lifespan` | `[Average Revenue Per Customer] * [Average Lifespan in Years]` |
| **Churn Rate** | The percentage of total customers who have stopped purchasing. | `COUNT(Churned Customers) / COUNT(Total Customers)` | `DIVIDE([Churned Customers Count], [Total Customers])` |
| **Marketing ROI** | Return on investment from marketing spend. | `((Revenue - Cost) / Cost) * 100` | `DIVIDE([Total Revenue] - [Total Spend], [Total Spend]) * 100` |
| **Conversion Rate** | The percentage of clicks that result in an order. | `(Conversions / Clicks) * 100` | `DIVIDE(SUM('fact_marketing'[conversions]), SUM('fact_marketing'[clicks])) * 100` |
| **YTD Revenue** | Total revenue generated from the beginning of the year to the current date. | Uses standard Time Intelligence. | `TOTALYTD([Total Revenue], 'dim_date'[full_date])` |
| **QoQ Revenue** | Revenue growth compared to the previous quarter. | Uses standard Time Intelligence. | `DIVIDE([Total Revenue] - [Revenue Last Quarter], [Revenue Last Quarter])` |
| **MoM Revenue** | Revenue growth compared to the previous month. | Uses standard Time Intelligence. | `DIVIDE([Total Revenue] - [Revenue Last Month], [Revenue Last Month])` |

## Churn Definition
A customer is classified as **Churned** if no purchase exists within the previous 90 days.
Status logic is maintained in `dim_customer.churn_status`:
- `Active`: Purchase within 60 days.
- `At Risk`: Purchase between 60 and 90 days.
- `Churned`: No purchase > 90 days.
