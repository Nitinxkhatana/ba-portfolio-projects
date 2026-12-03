# Power BI Data Model & DAX Measures — Project 2 (TiffinBox Analytics)

*(Includes brand-aligned Mustard & Blue `theme.json` matching your Tiffin Service Website UI/UX project.)*

---

## 1. Star-Schema Data Model
1. **Import CSVs:** `customers.csv`, `orders.csv`, `funnel_events.csv`.
2. **Create Date Table:**
```dax
DimDate =
ADDCOLUMNS(
    CALENDAR(DATE(2025, 7, 1), DATE(2025, 12, 31)),
    "YearMonth", FORMAT([Date], "YYYY-MM"),
    "MonthName", FORMAT([Date], "MMM YYYY"),
    "MonthNum", MONTH([Date])
)
```
3. **Relationships:**
   - `customers[customer_id]` (1) → `orders[customer_id]` (*)
   - `DimDate[Date]` (1) → `orders[order_date]` (*)
   - `DimDate[Date]` (1) → `funnel_events[session_date]` (*)
   - Optional disconnected `DimZone` / `DimPayment` bridge table if filtering both `orders` and `funnel_events` simultaneously.

---

## 2. Core DAX Measures

```dax
Total Orders = COUNTROWS(orders)

Delivered Orders =
CALCULATE(COUNTROWS(orders), orders[order_status] = "Delivered")

Cancellation Rate % =
DIVIDE(
    CALCULATE(COUNTROWS(orders), orders[order_status] = "Cancelled"),
    [Total Orders],
    0
)

Total Net Revenue (INR) = SUM(orders[net_revenue_inr])

Total Food Cost (INR) = SUM(orders[food_cost_inr])

Total Delivery Cost (INR) = SUM(orders[delivery_cost_inr])

Gross Contribution (INR) =
[Total Net Revenue (INR)] - [Total Food Cost (INR)] - [Total Delivery Cost (INR)]

Contribution Margin % =
DIVIDE([Gross Contribution (INR)], [Total Net Revenue (INR)], 0)

Avg Delivered AOV (INR) =
DIVIDE([Total Net Revenue (INR)], [Delivered Orders], 0)

-- Funnel Measures
Site Visits = SUM(funnel_events[visited_site])
Menu Views = SUM(funnel_events[viewed_menu])
Cart Adds = SUM(funnel_events[added_to_cart])
Checkout Starts = SUM(funnel_events[started_checkout])
Orders Completed = SUM(funnel_events[completed_order])

Overall Funnel Conversion % = DIVIDE([Orders Completed], [Site Visits], 0)
Checkout Success % = DIVIDE([Orders Completed], [Checkout Starts], 0)

-- Retention
Repeat Customers (2+ Orders) =
COUNTROWS(
    FILTER(
        VALUES(customers[customer_id]),
        CALCULATE([Delivered Orders]) >= 2
    )
)

Repeat Customer Rate % =
DIVIDE([Repeat Customers (2+ Orders)], COUNTROWS(customers), 0)
```

---

## 3. Recommended Report Layout (2 Pages)
- **Page 1 — Revenue, Margins & Payment Reliability:**
  - KPI Cards: `Total Net Revenue (INR)`, `Gross Contribution (INR)`, `Contribution Margin %`, `Cancellation Rate %`, `Avg Delivered AOV (INR)`.
  - Clustered Column Chart: Cancellation Rate % & Contribution by `payment_method` (highlights 18.28% COD cancellation).
  - Bar Chart: `Contribution Margin %` & `Total Delivery Cost` by `zone` (highlights Zirakpur/IT Park cost drag).
  - Donut / Bar Chart: Revenue & Margin % by `meal_plan`.
- **Page 2 — E-Commerce Conversion Funnel & Cohort Retention:**
  - Funnel Visual: `Site Visits` → `Menu Views` → `Cart Adds` → `Checkout Starts` → `Orders Completed`.
  - Line Chart: Monthly `Checkout Success %` by `selected_payment` (spotlights October PhonePe dip to 76.7%).
  - Clustered Bar Chart: `Repeat Customer Rate %` & Avg LTV by `customers[segment]`.
