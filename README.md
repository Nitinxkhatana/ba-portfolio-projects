# Business Analyst & Data Analytics Portfolio — Nitin Kumar

Two complete, domain-aligned Business Analyst projects built to prove hands-on **SQL, Excel, Power BI (DAX), and Business Requirements Documentation (BRD)** skills alongside your existing UK Healthcare Support and Tiffin Service Website experience.

---

## Folder Structure

| Folder | Project | Tools & Skills Covered |
| :--- | :--- | :--- |
| [project1_healthcare_sla/](project1_healthcare_sla/) | **Healthcare Patient Support & SLA Analytics** *(2,624 tickets & orders)* | MySQL/SQLite Window Functions & Joins, Excel (`COUNTIFS`, `AVERAGEIF`, `VLOOKUP`, `IF`), Power BI Star Schema & DAX, BRD (`AS-IS` / `TO-BE`) |
| [project2_tiffin_analytics/](project2_tiffin_analytics/) | **TiffinBox Delivery — Funnel, Payment & Margin Analytics** *(1,400 customers, 3,586 orders, 6,186 sessions)* | MySQL/SQLite CTEs & Funnel Conversion Queries, Excel Unit Economics (`SUMIFS`, `COUNTIFS`, `VLOOKUP`), Power BI DAX & Theme, Business Analysis Summary |
| [shared/](shared/) | Shared Python `.xlsx` OpenXML generator | Python |

---

## How to Use These Projects (Step-by-Step)

1. **View Dashboards Immediately:**
   - Open `project1_healthcare_sla/dashboard/index.html` and `project2_tiffin_analytics/dashboard/index.html` in your browser (works 100% offline with interactive filters).
   - High-resolution chart previews (`overview_charts.png`) are ready for GitHub READMEs and LinkedIn posts.
2. **Explore & Customize the Excel Workbooks:**
   - Open `project1_healthcare_sla/excel/healthcare_sla_analysis.xlsx` and `project2_tiffin_analytics/excel/tiffin_unit_economics.xlsx` in Microsoft Excel or Google Sheets. Inspect the formulas (`VLOOKUP`, `COUNTIFS`, `SUMIF`, `AVERAGEIF`, `IF`) on the summary and scorecard sheets.
3. **Run the SQL Queries Yourself (Practice Before Interviews):**
   - Run `python project1_healthcare_sla/sql/run_and_verify_sqlite.py` and `python project2_tiffin_analytics/sql/run_and_verify_sqlite.py`, or import the CSVs into **MySQL Workbench** using `01_schema_and_load_mysql.sql` and run `02_*.sql`.
4. **Build the `.pbix` Files in Power BI Desktop:**
   - Open Power BI Desktop (free on Windows) → `Get Data -> Text/CSV` → load the CSVs → follow `powerbi/DAX_Measures_and_Model.md` and import `powerbi/theme.json` → publish to Power BI Service or upload screenshots to GitHub/LinkedIn.

---

## Verified Resume Bullet Points (Ready to Add Once You Review & Run the Files)

### Project 1: Healthcare Patient Support & SLA Optimization (SQL | Excel | Power BI)
- Analyzed **2,624 UK healthcare support tickets** across Email, Live Chat, and Phone using **SQL (CTEs, joins, window functions)** and **Excel (`COUNTIFS`, `AVERAGEIF`, `VLOOKUP`)** to diagnose a **28.47% SLA breach rate**.
- Identified **Dosage/Clinical Queries (61.04% breach)**, **Email first-response lag (35.0 mins vs. 4.8 mins on Live Chat)**, and the **UK Evening shift (34.6%–36.6% breach)** as primary operational bottlenecks.
- Linked support data to order history, proving that **30-day repeat order rate drops from 71.26% (Within SLA) to 32.08% (Breached & Escalated)**, and authored a **BRD (`AS-IS`/`TO-BE`, FR-01 to FR-04)** targeting ~84%+ SLA compliance.

### Project 2: Tiffin Service Website — Conversion Funnel & Unit Economics (SQL | Excel | Power BI)
- Expanded the **Tiffin Service Website** design into an end-to-end analytics project covering **6,186 web sessions** and **3,586 orders** (**₹55.06L net revenue**, **33.55% contribution margin**, **53.28% visit-to-order conversion**).
- Built a **5-stage conversion funnel** and payment cohort analysis in **SQL**, uncovering an **18.28% COD cancellation rate** (vs. **3.28% GPay**, **4.49% PhonePe**) and a **11.65 percentage-point October PhonePe checkout drop**.
- Modeled zone and meal-plan unit economics in **Excel** and **Power BI DAX**, pinpointing **Zirakpur/IT Park delivery cost drag (28.07% margin vs. 36.74% in Chandigarh)** and **High-Protein Fitness plan profitability (39.55% margin, ₹6,414 segment LTV)**.

---

## Quick Interview Prep Q&A (Know These Cold)
1. **"Walk me through your Healthcare SLA project."**
   - *Answer:* Start with the business problem (28.47% SLA breach vs. 85% target), explain how you joined `tickets`, `agents`, and `orders` in SQL, highlight the 3 root causes (Clinical/Dosage queries, Email response time, Evening shift staffing), and tie it to revenue impact (repeat orders drop from 71.3% to 32.1%).
2. **"How did you use SQL in the Tiffin project?"**
   - *Answer:* Used `SUM`/`COUNT` aggregations for the 5-step funnel (`6,186 -> 3,296`), `SUBSTR` + `GROUP BY` to catch the October PhonePe checkout dip (`76.71%`), and a **CTE (`customer_orders`)** to calculate repeat purchase rate and LTV by segment (`86.04%` repeat & `₹6,414` LTV for Fitness Enthusiasts).
3. **"Which Excel functions did you use?"**
   - *Answer:* `VLOOKUP` to enrich orders with customer segments and ticket SLA flags, `COUNTIFS`/`SUMIF`/`AVERAGEIF` for agent scorecards, payment cancellation rates, and zone margin matrices, plus `IF` for dynamic status classification.
