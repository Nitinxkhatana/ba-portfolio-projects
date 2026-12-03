"""Build Project 2 Excel Workbook with real formulas (SUMIFS, COUNTIFS, AVERAGEIFS, VLOOKUP)."""

from __future__ import annotations

import csv
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from shared.xlsx_writer import (  # noqa: E402
    FormulaCell,
    STYLE_CURRENCY_INR,
    STYLE_DEC2,
    STYLE_HEADER,
    STYLE_INT,
    STYLE_KPI_LABEL,
    STYLE_KPI_VALUE_DEC,
    STYLE_KPI_VALUE_INT,
    STYLE_KPI_VALUE_PCT,
    STYLE_PCT,
    STYLE_SUBTITLE,
    STYLE_TITLE,
    StyledCell,
    write_xlsx,
)

PROJ_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJ_DIR / "data"
OUT_XLSX = Path(__file__).resolve().parent / "tiffin_unit_economics.xlsx"


def load_csv_dicts(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main() -> None:
    customers = load_csv_dicts(DATA_DIR / "customers.csv")
    orders = load_csv_dicts(DATA_DIR / "orders.csv")

    n_c = len(customers)
    c_end = n_c + 1
    n_o = len(orders)
    o_end = n_o + 1

    cust_seg_map = {c["customer_id"]: c["segment"] for c in customers}

    # Sheet 3: Orders_Data (13 raw cols A..M + N Contribution_INR + O Margin_Pct + P Segment VLOOKUP)
    orders_header = [
        StyledCell(c, STYLE_HEADER)
        for c in [
            "order_id",
            "customer_id",
            "order_date",
            "zone",
            "meal_plan",
            "qty_meals",
            "payment_method",
            "order_status",
            "gross_amount_inr",
            "discount_inr",
            "net_revenue_inr",
            "food_cost_inr",
            "delivery_cost_inr",
            "contribution_inr",
            "margin_pct",
            "customer_segment",
        ]
    ]
    orders_rows: list[list[object]] = [orders_header]
    for r_idx, o in enumerate(orders, start=2):
        net_rev = float(o["net_revenue_inr"])
        food_c = float(o["food_cost_inr"])
        deliv_c = float(o["delivery_cost_inr"])
        contrib = round(net_rev - food_c - deliv_c, 2)
        margin = round(contrib / net_rev, 4) if net_rev > 0 else 0.0
        cid = o["customer_id"]
        orders_rows.append(
            [
                o["order_id"],
                cid,
                o["order_date"],
                o["zone"],
                o["meal_plan"],
                StyledCell(int(o["qty_meals"]), STYLE_INT),
                o["payment_method"],
                o["order_status"],
                StyledCell(float(o["gross_amount_inr"]), STYLE_CURRENCY_INR),
                StyledCell(float(o["discount_inr"]), STYLE_CURRENCY_INR),
                StyledCell(net_rev, STYLE_CURRENCY_INR),
                StyledCell(food_c, STYLE_CURRENCY_INR),
                StyledCell(deliv_c, STYLE_CURRENCY_INR),
                FormulaCell(f"K{r_idx}-L{r_idx}-M{r_idx}", contrib, STYLE_CURRENCY_INR),
                FormulaCell(f"IF(K{r_idx}>0,N{r_idx}/K{r_idx},0)", margin, STYLE_PCT),
                FormulaCell(f"VLOOKUP(B{r_idx},Customers_Data!$A$2:$E${c_end},5,FALSE)", cust_seg_map[cid], 0),
            ]
        )

    # Sheet 4: Customers_Data (5 raw cols A..E + F Delivered_Orders + G Lifetime_Revenue_INR)
    cust_header = [
        StyledCell(c, STYLE_HEADER)
        for c in [
            "customer_id",
            "signup_date",
            "zone",
            "acquisition_channel",
            "segment",
            "delivered_orders",
            "lifetime_revenue_inr",
        ]
    ]
    delivered_by_cust: dict[str, int] = {}
    rev_by_cust: dict[str, float] = {}
    for o in orders:
        cid = o["customer_id"]
        if o["order_status"] == "Delivered":
            delivered_by_cust[cid] = delivered_by_cust.get(cid, 0) + 1
            rev_by_cust[cid] = rev_by_cust.get(cid, 0.0) + float(o["net_revenue_inr"])

    cust_rows: list[list[object]] = [cust_header]
    for r_idx, c in enumerate(customers, start=2):
        cid = c["customer_id"]
        d_cnt = delivered_by_cust.get(cid, 0)
        ltv = round(rev_by_cust.get(cid, 0.0), 2)
        cust_rows.append(
            [
                cid,
                c["signup_date"],
                c["zone"],
                c["acquisition_channel"],
                c["segment"],
                FormulaCell(f'COUNTIFS(Orders_Data!$B$2:$B${o_end},A{r_idx},Orders_Data!$H$2:$H${o_end},"Delivered")', d_cnt, STYLE_INT),
                FormulaCell(f"SUMIF(Orders_Data!$B$2:$B${o_end},A{r_idx},Orders_Data!$K$2:$K${o_end})", ltv, STYLE_CURRENCY_INR),
            ]
        )

    # Sheet 1: Executive_KPIs
    deliv_orders = sum(1 for o in orders if o["order_status"] == "Delivered")
    cancel_orders = n_o - deliv_orders
    total_rev = sum(float(o["net_revenue_inr"]) for o in orders)
    total_contrib = sum(float(o["net_revenue_inr"]) - float(o["food_cost_inr"]) - float(o["delivery_cost_inr"]) for o in orders)
    avg_aov = total_rev / deliv_orders

    exec_rows: list[list[object]] = [
        [StyledCell("TiffinBox Delivery — Revenue, Payment & Unit Economics", STYLE_TITLE)],
        [StyledCell("Dynamic Excel Workbook (formulas reference Orders_Data & Customers_Data)", STYLE_SUBTITLE)],
        [],
        [StyledCell("Executive KPI", STYLE_HEADER), StyledCell("Value", STYLE_HEADER), StyledCell("Notes", STYLE_HEADER)],
        [StyledCell("Total Orders Placed", STYLE_KPI_LABEL), FormulaCell(f"COUNTA(Orders_Data!A2:A{o_end})", n_o, STYLE_KPI_VALUE_INT), "Jul–Dec 2025"],
        [StyledCell("Delivered Orders", STYLE_KPI_LABEL), FormulaCell(f'COUNTIF(Orders_Data!H2:H{o_end},"Delivered")', deliv_orders, STYLE_KPI_VALUE_INT), "Completed deliveries"],
        [StyledCell("Overall Cancellation Rate", STYLE_KPI_LABEL), FormulaCell(f'COUNTIF(Orders_Data!H2:H{o_end},"Cancelled")/B5', round(cancel_orders / n_o, 4), STYLE_KPI_VALUE_PCT), "Driven heavily by COD"],
        [StyledCell("Total Net Revenue (INR)", STYLE_KPI_LABEL), FormulaCell(f"SUM(Orders_Data!K2:K{o_end})", round(total_rev, 2), STYLE_CURRENCY_INR), "Excludes cancelled orders"],
        [StyledCell("Gross Contribution (INR)", STYLE_KPI_LABEL), FormulaCell(f"SUM(Orders_Data!N2:N{o_end})", round(total_contrib, 2), STYLE_CURRENCY_INR), "Net Rev - Food - Delivery"],
        [StyledCell("Contribution Margin %", STYLE_KPI_LABEL), FormulaCell("B9/B8", round(total_contrib / total_rev, 4), STYLE_KPI_VALUE_PCT), "Target >= 35.0%"],
        [StyledCell("Avg Delivered Order Value (INR)", STYLE_KPI_LABEL), FormulaCell("B8/B6", round(avg_aov, 2), STYLE_KPI_VALUE_DEC), "Average basket size"],
        [],
        [
            StyledCell("Payment Method", STYLE_HEADER),
            StyledCell("Total Orders", STYLE_HEADER),
            StyledCell("Cancelled", STYLE_HEADER),
            StyledCell("Cancel Rate %", STYLE_HEADER),
            StyledCell("Net Revenue (INR)", STYLE_HEADER),
            StyledCell("Contribution (INR)", STYLE_HEADER),
        ],
    ]
    for r_idx, pm in enumerate(["COD", "PhonePe", "GPay"], start=14):
        p_rows = [o for o in orders if o["payment_method"] == pm]
        p_cnt = len(p_rows)
        p_can = sum(1 for o in p_rows if o["order_status"] == "Cancelled")
        p_rev = sum(float(o["net_revenue_inr"]) for o in p_rows)
        p_con = sum(float(o["net_revenue_inr"]) - float(o["food_cost_inr"]) - float(o["delivery_cost_inr"]) for o in p_rows)
        exec_rows.append(
            [
                pm,
                FormulaCell(f"COUNTIF(Orders_Data!$G$2:$G${o_end},A{r_idx})", p_cnt, STYLE_INT),
                FormulaCell(f'COUNTIFS(Orders_Data!$G$2:$G${o_end},A{r_idx},Orders_Data!$H$2:$H${o_end},"Cancelled")', p_can, STYLE_INT),
                FormulaCell(f"C{r_idx}/B{r_idx}", round(p_can / p_cnt, 4), STYLE_PCT),
                FormulaCell(f"SUMIF(Orders_Data!$G$2:$G${o_end},A{r_idx},Orders_Data!$K$2:$K${o_end})", round(p_rev, 2), STYLE_CURRENCY_INR),
                FormulaCell(f"SUMIF(Orders_Data!$G$2:$G${o_end},A{r_idx},Orders_Data!$N$2:$N${o_end})", round(p_con, 2), STYLE_CURRENCY_INR),
            ]
        )

    # Sheet 2: Zone_Plan_Matrix
    zp_rows: list[list[object]] = [
        [StyledCell("Zone & Meal Plan Margin Breakdown", STYLE_TITLE)],
        [],
        [
            StyledCell("Zone", STYLE_HEADER),
            StyledCell("Orders", STYLE_HEADER),
            StyledCell("Net Revenue (INR)", STYLE_HEADER),
            StyledCell("Delivery Cost (INR)", STYLE_HEADER),
            StyledCell("Contribution (INR)", STYLE_HEADER),
            StyledCell("Margin %", STYLE_HEADER),
        ],
    ]
    for r_idx, zn in enumerate(["Chandigarh Sectors", "Mohali Phase 3-7", "Panchkula", "Zirakpur / IT Park"], start=4):
        z_rows = [o for o in orders if o["zone"] == zn]
        z_cnt = len(z_rows)
        z_rev = sum(float(o["net_revenue_inr"]) for o in z_rows)
        z_del = sum(float(o["delivery_cost_inr"]) for o in z_rows)
        z_con = sum(float(o["net_revenue_inr"]) - float(o["food_cost_inr"]) - float(o["delivery_cost_inr"]) for o in z_rows)
        zp_rows.append(
            [
                zn,
                FormulaCell(f"COUNTIF(Orders_Data!$D$2:$D${o_end},A{r_idx})", z_cnt, STYLE_INT),
                FormulaCell(f"SUMIF(Orders_Data!$D$2:$D${o_end},A{r_idx},Orders_Data!$K$2:$K${o_end})", round(z_rev, 2), STYLE_CURRENCY_INR),
                FormulaCell(f"SUMIF(Orders_Data!$D$2:$D${o_end},A{r_idx},Orders_Data!$M$2:$M${o_end})", round(z_del, 2), STYLE_CURRENCY_INR),
                FormulaCell(f"SUMIF(Orders_Data!$D$2:$D${o_end},A{r_idx},Orders_Data!$N$2:$N${o_end})", round(z_con, 2), STYLE_CURRENCY_INR),
                FormulaCell(f"E{r_idx}/C{r_idx}", round(z_con / z_rev, 4), STYLE_PCT),
            ]
        )

    zp_rows.append([])
    zp_rows.append(
        [
            StyledCell("Meal Plan", STYLE_HEADER),
            StyledCell("Orders", STYLE_HEADER),
            StyledCell("Net Revenue (INR)", STYLE_HEADER),
            StyledCell("Food Cost (INR)", STYLE_HEADER),
            StyledCell("Contribution (INR)", STYLE_HEADER),
            StyledCell("Margin %", STYLE_HEADER),
        ]
    )
    for r_idx, mp in enumerate(["High-Protein Fitness", "Executive Homestyle", "Standard Veg Tiffin"], start=10):
        m_rows = [o for o in orders if o["meal_plan"] == mp]
        m_cnt = len(m_rows)
        m_rev = sum(float(o["net_revenue_inr"]) for o in m_rows)
        m_food = sum(float(o["food_cost_inr"]) for o in m_rows)
        m_con = sum(float(o["net_revenue_inr"]) - float(o["food_cost_inr"]) - float(o["delivery_cost_inr"]) for o in m_rows)
        zp_rows.append(
            [
                mp,
                FormulaCell(f"COUNTIF(Orders_Data!$E$2:$E${o_end},A{r_idx})", m_cnt, STYLE_INT),
                FormulaCell(f"SUMIF(Orders_Data!$E$2:$E${o_end},A{r_idx},Orders_Data!$K$2:$K${o_end})", round(m_rev, 2), STYLE_CURRENCY_INR),
                FormulaCell(f"SUMIF(Orders_Data!$E$2:$E${o_end},A{r_idx},Orders_Data!$L$2:$L${o_end})", round(m_food, 2), STYLE_CURRENCY_INR),
                FormulaCell(f"SUMIF(Orders_Data!$E$2:$E${o_end},A{r_idx},Orders_Data!$N$2:$N${o_end})", round(m_con, 2), STYLE_CURRENCY_INR),
                FormulaCell(f"E{r_idx}/C{r_idx}", round(m_con / m_rev, 4), STYLE_PCT),
            ]
        )

    write_xlsx(
        OUT_XLSX,
        [
            {"name": "Executive_KPIs", "rows": exec_rows, "col_widths": [30, 18, 26, 16, 20, 20]},
            {"name": "Zone_Plan_Matrix", "rows": zp_rows, "col_widths": [24, 14, 20, 20, 20, 14]},
            {"name": "Orders_Data", "rows": orders_rows, "col_widths": [12, 12, 13, 20, 22, 11, 16, 13, 16, 14, 16, 15, 16, 16, 12, 22], "freeze_row": 1},
            {"name": "Customers_Data", "rows": cust_rows, "col_widths": [14, 13, 20, 20, 22, 16, 20], "freeze_row": 1},
        ],
    )
    print(f"Wrote {OUT_XLSX}")


if __name__ == "__main__":
    main()
