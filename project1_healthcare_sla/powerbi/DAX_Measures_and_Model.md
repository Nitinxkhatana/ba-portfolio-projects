# Power BI Data Model & DAX Measures — Project 1 (Healthcare SLA Analytics)

Use this guide to recreate the live Power BI report (`.pbix`) in **Power BI Desktop** using the CSVs in `../data/`.

---

## 1. Star-Schema Data Model
1. **Import CSVs:** `Get Data -> Text/CSV` for `agents.csv`, `tickets.csv`, `orders.csv`.
2. **Create Date Table (Calculated Table):**
```dax
DimDate =
ADDCOLUMNS(
    CALENDAR(DATE(2025, 7, 1), DATE(2025, 12, 31)),
    "YearMonth", FORMAT([Date], "YYYY-MM"),
    "MonthName", FORMAT([Date], "MMM YYYY"),
    "DayOfWeek", FORMAT([Date], "ddd"),
    "MonthNum", MONTH([Date])
)
```
3. **Add Date Key on `tickets`:**
   - Calculated column `TicketDate = DATEVALUE(tickets[created_at])`
4. **Relationships (Model View):**
   - `agents[agent_id]` (1) → `tickets[agent_id]` (*)
   - `DimDate[Date]` (1) → `tickets[TicketDate]` (*)
   - `tickets[ticket_id]` (1) ↔ `orders[ticket_id]` (1)
5. **Apply Theme:** `View -> Themes -> Browse for themes -> theme.json`.

---

## 2. Core DAX Measures (Create in a `_Measures` Table)

```dax
Total Tickets = COUNTROWS(tickets)

SLA Breached Tickets =
CALCULATE(
    COUNTROWS(tickets),
    tickets[sla_breached] = 1
)

SLA Compliance % =
DIVIDE([Total Tickets] - [SLA Breached Tickets], [Total Tickets], 0)

SLA Breach % =
DIVIDE([SLA Breached Tickets], [Total Tickets], 0)

Escalation Rate % =
DIVIDE(
    CALCULATE(COUNTROWS(tickets), tickets[escalated] = 1),
    [Total Tickets],
    0
)

Avg First Response (Mins) = AVERAGE(tickets[first_response_mins])

Avg Resolution (Mins) = AVERAGE(tickets[resolution_mins])

Avg CSAT = AVERAGE(tickets[csat_score])

30-Day Repeat Order % =
DIVIDE(
    CALCULATE(COUNTROWS(orders), orders[repeat_order_30d] = 1),
    COUNTROWS(orders),
    0
)

Repeat Rate (Within SLA) =
CALCULATE(
    [30-Day Repeat Order %],
    tickets[sla_breached] = 0
)

Repeat Rate (SLA Breached) =
CALCULATE(
    [30-Day Repeat Order %],
    tickets[sla_breached] = 1
)
```

---

## 3. Recommended Report Layout (2 Pages)
- **Page 1 — Executive SLA Overview:**
  - Top KPI Cards: `Total Tickets`, `SLA Compliance %`, `Avg First Response (Mins)`, `Escalation Rate %`, `Avg CSAT`.
  - Line + Clustered Column Chart: Monthly Tickets & `SLA Breach %` by `DimDate[MonthName]`.
  - Horizontal Bar Chart: `SLA Breach %` & `Escalation Rate %` by `tickets[category]`.
  - Clustered Bar Chart: Channel Comparison (`Live Chat`, `Phone`, `Email`) for First Response & Breach %.
  - Slicers: `MonthName`, `shift`, `channel`, `priority`.
- **Page 2 — Shift Bottleneck & Retention Impact:**
  - Matrix: `agents[shift]` × `agents[tier]` showing Tickets, Breach %, Escalation %, Avg Resolution.
  - Clustered Column Chart: `30-Day Repeat Order %` split by `sla_breached` and `escalated`.
  - Agent Leaderboard Table: `agent_name`, `shift`, `Total Tickets`, `SLA Compliance %`, `Avg CSAT`.
