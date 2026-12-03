"""Generate realistic synthetic datasets for Project 1: Healthcare Support & SLA Analytics."""

from __future__ import annotations

import csv
from datetime import datetime, timedelta
from pathlib import Path
import random

SEED = 42
OUT_DIR = Path(__file__).resolve().parent


def main() -> None:
    rng = random.Random(SEED)

    agents = [
        ("AG01", "Aarav Mehta", "UK Morning (08:00-16:00)", "Tier 1", "2024-06-10"),
        ("AG02", "Nitin Kumar", "UK Morning (08:00-16:00)", "Tier 1", "2025-01-15"),
        ("AG03", "Priya Sharma", "UK Morning (08:00-16:00)", "Tier 2", "2024-02-01"),
        ("AG04", "Rohan Verma", "UK Morning (08:00-16:00)", "Tier 1", "2024-11-04"),
        ("AG05", "Sneha Nair", "UK Midday (11:00-19:00)", "Tier 1", "2024-08-19"),
        ("AG06", "Kabir Gill", "UK Midday (11:00-19:00)", "Tier 2", "2023-10-12"),
        ("AG07", "Ananya Joshi", "UK Midday (11:00-19:00)", "Tier 1", "2025-02-03"),
        ("AG08", "Vikram Singh", "UK Midday (11:00-19:00)", "Tier 1", "2024-09-23"),
        ("AG09", "Meera Patel", "UK Evening (14:00-22:00)", "Tier 1", "2024-05-14"),
        ("AG10", "Devansh Kapoor", "UK Evening (14:00-22:00)", "Tier 2", "2024-01-08"),
        ("AG11", "Ishita Bansal", "UK Evening (14:00-22:00)", "Tier 1", "2025-03-01"),
        ("AG12", "Harshita Rao", "UK Evening (14:00-22:00)", "Tier 1", "2024-12-01"),
    ]

    with (OUT_DIR / "agents.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["agent_id", "agent_name", "shift", "tier", "hire_date"])
        writer.writerows(agents)

    categories = [
        ("Prescription Delay", 0.28, "High", 120, 0.34),
        ("Delivery Tracking", 0.25, "Medium", 180, 0.12),
        ("Dosage / Clinical Query", 0.17, "High", 90, 0.42),
        ("Payment / Refund", 0.16, "Medium", 180, 0.18),
        ("Account Verification", 0.14, "Low", 240, 0.08),
    ]
    channels = [("Live Chat", 0.42), ("Email", 0.36), ("Phone", 0.22)]
    uk_cities = ["Leicester", "London", "Birmingham", "Manchester", "Leeds", "Bristol", "Nottingham"]

    start_dt = datetime(2025, 7, 1, 8, 0)
    end_dt = datetime(2025, 12, 31, 21, 30)
    total_days = (end_dt.date() - start_dt.date()).days + 1

    tickets_rows: list[list[object]] = []
    orders_rows: list[list[object]] = []

    num_patients = 950
    ticket_id_num = 1001
    order_id_num = 5001

    for day_offset in range(total_days):
        curr_date = start_dt.date() + timedelta(days=day_offset)
        weekday = curr_date.weekday()  # 0=Mon, 6=Sun
        # Higher volume on Mon/Tue and slight growth Oct-Dec
        month_factor = 1.0 + 0.05 * (curr_date.month - 7)
        day_factor = 1.25 if weekday in (0, 1) else (0.65 if weekday in (5, 6) else 1.0)
        daily_tickets = max(6, int(round(13 * month_factor * day_factor + rng.gauss(0, 1.8))))

        for _ in range(daily_tickets):
            cat_name, _, base_priority, sla_target_mins, base_esc_prob = rng.choices(
                categories, weights=[c[1] for c in categories], k=1
            )[0]
            channel = rng.choices([c[0] for c in channels], weights=[c[1] for c in channels], k=1)[0]

            hour = rng.choices(range(8, 22), weights=[4, 6, 8, 9, 9, 8, 8, 8, 7, 7, 6, 5, 4, 3], k=1)[0]
            minute = rng.randint(0, 59)
            created_at = datetime(curr_date.year, curr_date.month, curr_date.day, hour, minute)

            if hour < 12:
                eligible_agents = [a for a in agents if "Morning" in a[2]]
            elif hour < 17:
                eligible_agents = [a for a in agents if "Midday" in a[2]]
            else:
                eligible_agents = [a for a in agents if "Evening" in a[2]]
            agent = rng.choice(eligible_agents)

            # Channel-driven response time
            if channel == "Live Chat":
                first_resp_mins = max(1, int(round(rng.lognormvariate(1.45, 0.45))))
            elif channel == "Phone":
                first_resp_mins = max(1, int(round(rng.lognormvariate(1.65, 0.40))))
            else:  # Email
                evening_penalty = 1.35 if hour >= 17 else 1.0
                first_resp_mins = max(5, int(round(rng.lognormvariate(3.35, 0.55) * evening_penalty)))

            # Escalation probability depends on category and agent tier
            esc_prob = base_esc_prob * (0.65 if agent[3] == "Tier 2" else 1.08)
            if weekday in (0, 1) and cat_name == "Prescription Delay":
                esc_prob += 0.08
            escalated = 1 if rng.random() < min(0.85, esc_prob) else 0

            # Resolution time (mins)
            base_res = {
                "Prescription Delay": 105,
                "Dosage / Clinical Query": 82,
                "Delivery Tracking": 70,
                "Payment / Refund": 95,
                "Account Verification": 55,
            }[cat_name]
            channel_mult = {"Live Chat": 0.72, "Phone": 0.85, "Email": 1.38}[channel]
            esc_mult = 1.85 if escalated else 1.0
            evening_mult = 1.22 if hour >= 17 else 1.0
            resolution_mins = max(
                first_resp_mins + 5,
                int(round(rng.lognormvariate(0, 0.35) * base_res * channel_mult * esc_mult * evening_mult)),
            )

            sla_breached = 1 if resolution_mins > sla_target_mins else 0
            resolved_at = created_at + timedelta(minutes=resolution_mins)

            # CSAT (1-5) drops when SLA breached or escalated
            csat_mean = 4.55 - (0.95 if sla_breached else 0.0) - (0.45 if escalated else 0.0)
            if channel == "Live Chat" and not sla_breached:
                csat_mean += 0.2
            csat_score = max(1, min(5, int(round(rng.gauss(csat_mean, 0.55)))))

            patient_id = f"PT{rng.randint(1, num_patients):04d}"
            city = rng.choice(uk_cities)
            ticket_id = f"TK-{ticket_id_num}"
            ticket_id_num += 1

            tickets_rows.append(
                [
                    ticket_id,
                    patient_id,
                    city,
                    agent[0],
                    created_at.strftime("%Y-%m-%d %H:%M:%S"),
                    resolved_at.strftime("%Y-%m-%d %H:%M:%S"),
                    channel,
                    cat_name,
                    base_priority,
                    first_resp_mins,
                    resolution_mins,
                    sla_target_mins,
                    sla_breached,
                    escalated,
                    csat_score,
                ]
            )

            # Linked prescription/consultation order & 30-day repeat behavior
            order_value_gbp = round(rng.uniform(28.0, 145.0), 2)
            repeat_prob = 0.72 - (0.24 if sla_breached else 0.0) - (0.14 if escalated else 0.0)
            repeat_30d = 1 if rng.random() < repeat_prob else 0
            orders_rows.append(
                [
                    f"ORD-{order_id_num}",
                    ticket_id,
                    patient_id,
                    curr_date.strftime("%Y-%m-%d"),
                    order_value_gbp,
                    repeat_30d,
                ]
            )
            order_id_num += 1

    with (OUT_DIR / "tickets.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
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
            ]
        )
        writer.writerows(tickets_rows)

    with (OUT_DIR / "orders.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "order_id",
                "ticket_id",
                "patient_id",
                "order_date",
                "order_value_gbp",
                "repeat_order_30d",
            ]
        )
        writer.writerows(orders_rows)

    print(f"Generated Project 1 datasets: {len(agents)} agents, {len(tickets_rows)} tickets, {len(orders_rows)} orders.")


if __name__ == "__main__":
    main()
