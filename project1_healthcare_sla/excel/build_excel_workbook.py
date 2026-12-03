"""Build Project 1 Excel Workbook with real formulas (COUNTIFS, SUMIFS, AVERAGEIFS, VLOOKUP, IF)."""

from __future__ import annotations

import csv
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from shared.xlsx_writer import (  # noqa: E402
    FormulaCell,
    STYLE_CURRENCY_GBP,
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
OUT_XLSX = Path(__file__).resolve().parent / "healthcare_sla_analysis.xlsx"


def load_csv_dicts(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main() -> None:
    agents = load_csv_dicts(DATA_DIR / "agents.csv")
    tickets = load_csv_dicts(DATA_DIR / "tickets.csv")
    orders = load_csv_dicts(DATA_DIR / "orders.csv")

    n_t = len(tickets)
    t_end = n_t + 1  # header is row 1
    n_a = len(agents)
    a_end = n_a + 1
    n_o = len(orders)
    o_end = n_o + 1

    # Sheet 3: Tickets_Data (15 raw cols A..O + col P SLA_Status formula + col Q Agent_Shift VLOOKUP)
    tickets_header = [
        StyledCell(c, STYLE_HEADER)
        for c in [
            "ticket_id",
            "patient_id",
            "uk_city",
            "agent_id",
            "created_at",
            "resolved_at",
            "channel",
            "category",
            "priority",
            "first_response_mins",
            "resolution_mins",
            "sla_target_mins",
            "sla_breached",
            "escalated",
            "csat_score",
            "sla_status",
            "agent_shift",
        ]
    ]
    agent_shift_map = {a["agent_id"]: a["shift"] for a in agents}
    tickets_rows: list[list[object]] = [tickets_header]
    for r_idx, t in enumerate(tickets, start=2):
        breached = int(t["sla_breached"])
        sla_status = "Breached" if breached == 1 else "Within SLA"
        tickets_rows.append(
            [
                t["ticket_id"],
                t["patient_id"],
                t["uk_city"],
                t["agent_id"],
                t["created_at"],
                t["resolved_at"],
                t["channel"],
                t["category"],
                t["priority"],
                StyledCell(int(t["first_response_mins"]), STYLE_INT),
                StyledCell(int(t["resolution_mins"]), STYLE_INT),
                StyledCell(int(t["sla_target_mins"]), STYLE_INT),
                StyledCell(breached, STYLE_INT),
                StyledCell(int(t["escalated"]), STYLE_INT),
                StyledCell(int(t["csat_score"]), STYLE_INT),
                FormulaCell(f'IF(M{r_idx}=1,"Breached","Within SLA")', sla_status, 0),
                FormulaCell(f"VLOOKUP(D{r_idx},Agent_Scorecard!$A$2:$C${a_end},3,FALSE)", agent_shift_map[t["agent_id"]], 0),
            ]
        )

    # Sheet 4: Orders_Data (6 raw cols A..F + col G Ticket_Category VLOOKUP + col H SLA_Breached VLOOKUP)
    ticket_cat_map = {t["ticket_id"]: t["category"] for t in tickets}
    ticket_breach_map = {t["ticket_id"]: int(t["sla_breached"]) for t in tickets}
    orders_header = [
        StyledCell(c, STYLE_HEADER)
        for c in [
            "order_id",
            "ticket_id",
            "patient_id",
            "order_date",
            "order_value_gbp",
            "repeat_order_30d",
            "ticket_category",
            "sla_breached",
        ]
    ]
    orders_rows: list[list[object]] = [orders_header]
    for r_idx, o in enumerate(orders, start=2):
        tid = o["ticket_id"]
        orders_rows.append(
            [
                o["order_id"],
                tid,
                o["patient_id"],
                o["order_date"],
                StyledCell(float(o["order_value_gbp"]), STYLE_CURRENCY_GBP),
                StyledCell(int(o["repeat_order_30d"]), STYLE_INT),
                FormulaCell(f"VLOOKUP(B{r_idx},Tickets_Data!$A$2:$H${t_end},8,FALSE)", ticket_cat_map[tid], 0),
                FormulaCell(f"VLOOKUP(B{r_idx},Tickets_Data!$A$2:$M${t_end},13,FALSE)", ticket_breach_map[tid], STYLE_INT),
            ]
        )

    # Sheet 2: Agent_Scorecard
    score_header = [
        StyledCell(c, STYLE_HEADER)
        for c in [
            "agent_id",
            "agent_name",
            "shift",
            "tier",
            "tickets_handled",
            "breached_tickets",
            "sla_compliance_pct",
            "avg_resolution_mins",
            "avg_csat",
        ]
    ]
    score_rows: list[list[object]] = [score_header]
    for r_idx, a in enumerate(agents, start=2):
        aid = a["agent_id"]
        a_tickets = [t for t in tickets if t["agent_id"] == aid]
        cnt = len(a_tickets)
        breaches = sum(int(t["sla_breached"]) for t in a_tickets)
        comp = (cnt - breaches) / cnt if cnt else 0.0
        avg_res = sum(int(t["resolution_mins"]) for t in a_tickets) / cnt if cnt else 0.0
        avg_csat = sum(int(t["csat_score"]) for t in a_tickets) / cnt if cnt else 0.0
        score_rows.append(
            [
                aid,
                a["agent_name"],
                a["shift"],
                a["tier"],
                FormulaCell(f"COUNTIF(Tickets_Data!$D$2:$D${t_end},A{r_idx})", cnt, STYLE_INT),
                FormulaCell(f'COUNTIFS(Tickets_Data!$D$2:$D${t_end},A{r_idx},Tickets_Data!$M$2:$M${t_end},1)', breaches, STYLE_INT),
                FormulaCell(f"IF(E{r_idx}=0,0,(E{r_idx}-F{r_idx})/E{r_idx})", round(comp, 4), STYLE_PCT),
                FormulaCell(f"AVERAGEIF(Tickets_Data!$D$2:$D${t_end},A{r_idx},Tickets_Data!$K$2:$K${t_end})", round(avg_res, 2), STYLE_DEC2),
                FormulaCell(f"AVERAGEIF(Tickets_Data!$D$2:$D${t_end},A{r_idx},Tickets_Data!$O$2:$O${t_end})", round(avg_csat, 2), STYLE_DEC2),
            ]
        )

    # Sheet 1: Executive_Summary
    total_breached = sum(int(t["sla_breached"]) for t in tickets)
    total_esc = sum(int(t["escalated"]) for t in tickets)
    avg_first_resp = sum(int(t["first_response_mins"]) for t in tickets) / n_t
    avg_res_all = sum(int(t["resolution_mins"]) for t in tickets) / n_t
    avg_csat_all = sum(int(t["csat_score"]) for t in tickets) / n_t

    exec_rows: list[list[object]] = [
        [StyledCell("Healthcare Operations & Patient Support SLA Analysis", STYLE_TITLE)],
        [StyledCell("Dynamic Excel Workbook (formulas reference Tickets_Data & Orders_Data)", STYLE_SUBTITLE)],
        [],
        [StyledCell("Executive KPI", STYLE_HEADER), StyledCell("Value", STYLE_HEADER), StyledCell("Target / Note", STYLE_HEADER)],
        [StyledCell("Total Tickets Handled", STYLE_KPI_LABEL), FormulaCell(f"COUNTA(Tickets_Data!A2:A{t_end})", n_t, STYLE_KPI_VALUE_INT), "Jul–Dec 2025"],
        [StyledCell("SLA Compliance Rate", STYLE_KPI_LABEL), FormulaCell(f"(B5-COUNTIF(Tickets_Data!M2:M{t_end},1))/B5", round((n_t - total_breached) / n_t, 4), STYLE_KPI_VALUE_PCT), "Target >= 85.0%"],
        [StyledCell("SLA Breach Rate", STYLE_KPI_LABEL), FormulaCell(f"COUNTIF(Tickets_Data!M2:M{t_end},1)/B5", round(total_breached / n_t, 4), STYLE_KPI_VALUE_PCT), "Breached tickets / Total"],
        [StyledCell("Escalation Rate", STYLE_KPI_LABEL), FormulaCell(f"COUNTIF(Tickets_Data!N2:N{t_end},1)/B5", round(total_esc / n_t, 4), STYLE_KPI_VALUE_PCT), "Tier-2 escalations"],
        [StyledCell("Avg First Response (mins)", STYLE_KPI_LABEL), FormulaCell(f"AVERAGE(Tickets_Data!J2:J{t_end})", round(avg_first_resp, 2), STYLE_KPI_VALUE_DEC), "Target <= 15.0 mins"],
        [StyledCell("Avg Resolution Time (mins)", STYLE_KPI_LABEL), FormulaCell(f"AVERAGE(Tickets_Data!K2:K{t_end})", round(avg_res_all, 2), STYLE_KPI_VALUE_DEC), "Across all channels"],
        [StyledCell("Average CSAT (1–5)", STYLE_KPI_LABEL), FormulaCell(f"AVERAGE(Tickets_Data!O2:O{t_end})", round(avg_csat_all, 2), STYLE_KPI_VALUE_DEC), "Target >= 4.40"],
        [],
        [
            StyledCell("Issue Category", STYLE_HEADER),
            StyledCell("Tickets", STYLE_HEADER),
            StyledCell("Breached", STYLE_HEADER),
            StyledCell("SLA Breach %", STYLE_HEADER),
            StyledCell("Avg Resolution (m)", STYLE_HEADER),
            StyledCell("Avg CSAT", STYLE_HEADER),
        ],
    ]

    categories = [
        "Dosage / Clinical Query",
        "Prescription Delay",
        "Payment / Refund",
        "Delivery Tracking",
        "Account Verification",
    ]
    for r_idx, cat in enumerate(categories, start=14):
        c_rows = [t for t in tickets if t["category"] == cat]
        c_cnt = len(c_rows)
        c_br = sum(int(t["sla_breached"]) for t in c_rows)
        c_res = sum(int(t["resolution_mins"]) for t in c_rows) / c_cnt
        c_csat = sum(int(t["csat_score"]) for t in c_rows) / c_cnt
        exec_rows.append(
            [
                cat,
                FormulaCell(f"COUNTIF(Tickets_Data!$H$2:$H${t_end},A{r_idx})", c_cnt, STYLE_INT),
                FormulaCell(f'COUNTIFS(Tickets_Data!$H$2:$H${t_end},A{r_idx},Tickets_Data!$M$2:$M${t_end},1)', c_br, STYLE_INT),
                FormulaCell(f"C{r_idx}/B{r_idx}", round(c_br / c_cnt, 4), STYLE_PCT),
                FormulaCell(f"AVERAGEIF(Tickets_Data!$H$2:$H${t_end},A{r_idx},Tickets_Data!$K$2:$K${t_end})", round(c_res, 2), STYLE_DEC2),
                FormulaCell(f"AVERAGEIF(Tickets_Data!$H$2:$H${t_end},A{r_idx},Tickets_Data!$O$2:$O${t_end})", round(c_csat, 2), STYLE_DEC2),
            ]
        )

    exec_rows.append([])
    exec_rows.append(
        [
            StyledCell("Channel", STYLE_HEADER),
            StyledCell("Tickets", STYLE_HEADER),
            StyledCell("Avg First Resp (m)", STYLE_HEADER),
            StyledCell("SLA Breach %", STYLE_HEADER),
            StyledCell("Avg CSAT", STYLE_HEADER),
        ]
    )
    for r_idx, ch in enumerate(["Live Chat", "Phone", "Email"], start=21):
        ch_rows = [t for t in tickets if t["channel"] == ch]
        ch_cnt = len(ch_rows)
        ch_fr = sum(int(t["first_response_mins"]) for t in ch_rows) / ch_cnt
        ch_br = sum(int(t["sla_breached"]) for t in ch_rows) / ch_cnt
        ch_csat = sum(int(t["csat_score"]) for t in ch_rows) / ch_cnt
        exec_rows.append(
            [
                ch,
                FormulaCell(f"COUNTIF(Tickets_Data!$G$2:$G${t_end},A{r_idx})", ch_cnt, STYLE_INT),
                FormulaCell(f"AVERAGEIF(Tickets_Data!$G$2:$G${t_end},A{r_idx},Tickets_Data!$J$2:$J${t_end})", round(ch_fr, 2), STYLE_DEC2),
                FormulaCell(f'COUNTIFS(Tickets_Data!$G$2:$G${t_end},A{r_idx},Tickets_Data!$M$2:$M${t_end},1)/B{r_idx}', round(ch_br, 4), STYLE_PCT),
                FormulaCell(f"AVERAGEIF(Tickets_Data!$G$2:$G${t_end},A{r_idx},Tickets_Data!$O$2:$O${t_end})", round(ch_csat, 2), STYLE_DEC2),
            ]
        )

    exec_rows.append([])
    exec_rows.append(
        [
            StyledCell("30-Day Order Retention Impact", STYLE_HEADER),
            StyledCell("Orders", STYLE_HEADER),
            StyledCell("Repeat 30d Orders", STYLE_HEADER),
            StyledCell("Repeat Rate %", STYLE_HEADER),
            StyledCell("Avg Order Value", STYLE_HEADER),
        ]
    )
    for r_idx, (label, flag) in enumerate([("Within SLA (0)", 0), ("SLA Breached (1)", 1)], start=26):
        sub = [o for o in orders if ticket_breach_map[o["ticket_id"]] == flag]
        s_cnt = len(sub)
        s_rep = sum(int(o["repeat_order_30d"]) for o in sub)
        s_val = sum(float(o["order_value_gbp"]) for o in sub) / s_cnt
        exec_rows.append(
            [
                label,
                FormulaCell(f"COUNTIF(Orders_Data!$H$2:$H${o_end},{flag})", s_cnt, STYLE_INT),
                FormulaCell(f"COUNTIFS(Orders_Data!$H$2:$H${o_end},{flag},Orders_Data!$F$2:$F${o_end},1)", s_rep, STYLE_INT),
                FormulaCell(f"C{r_idx}/B{r_idx}", round(s_rep / s_cnt, 4), STYLE_PCT),
                FormulaCell(f"AVERAGEIF(Orders_Data!$H$2:$H${o_end},{flag},Orders_Data!$E$2:$E${o_end})", round(s_val, 2), STYLE_CURRENCY_GBP),
            ]
        )

    write_xlsx(
        OUT_XLSX,
        [
            {"name": "Executive_Summary", "rows": exec_rows, "col_widths": [28, 16, 22, 16, 20, 14]},
            {"name": "Agent_Scorecard", "rows": score_rows, "col_widths": [10, 18, 26, 10, 16, 17, 19, 20, 12], "freeze_row": 1},
            {"name": "Tickets_Data", "rows": tickets_rows, "col_widths": [12, 12, 14, 10, 20, 20, 12, 24, 10, 18, 16, 16, 13, 11, 11, 13, 26], "freeze_row": 1},
            {"name": "Orders_Data", "rows": orders_rows, "col_widths": [12, 12, 12, 14, 16, 18, 24, 14], "freeze_row": 1},
        ],
    )
    print(f"Wrote {OUT_XLSX}")


if __name__ == "__main__":
    main()
