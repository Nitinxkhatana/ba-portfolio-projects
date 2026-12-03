"""Generate realistic synthetic datasets for Project 2: TiffinBox Delivery Funnel & Revenue Analytics."""

from __future__ import annotations

import csv
from datetime import date, datetime, timedelta
from pathlib import Path
import random

SEED = 108
OUT_DIR = Path(__file__).resolve().parent


def main() -> None:
    rng = random.Random(SEED)

    zones = [
        ("Chandigarh Sectors", 0.34, 24.0),
        ("Mohali Phase 3-7", 0.30, 30.0),
        ("Panchkula", 0.18, 34.0),
        ("Zirakpur / IT Park", 0.18, 52.0),  # Higher delivery cost erodes margin
    ]
    plans = [
        ("Standard Veg Tiffin", 0.44, 140.0, 72.0),
        ("Executive Homestyle", 0.33, 195.0, 96.0),
        ("High-Protein Fitness", 0.23, 250.0, 112.0),
    ]
    channels = [("Instagram Ads", 0.38), ("Google Search", 0.27), ("Referral", 0.20), ("Direct / Organic", 0.15)]
    payments = [("GPay", 0.42), ("PhonePe", 0.34), ("COD", 0.24)]

    # 1,400 customers acquired Jul-Dec 2025
    customers_rows: list[list[object]] = []
    start_d = date(2025, 7, 1)
    for i in range(1, 1401):
        cid = f"CUST-{i:04d}"
        signup_offset = rng.randint(0, 175)
        signup_date = start_d + timedelta(days=signup_offset)
        zone = rng.choices([z[0] for z in zones], weights=[z[1] for z in zones], k=1)[0]
        acq = rng.choices([c[0] for c in channels], weights=[c[1] for c in channels], k=1)[0]
        seg = rng.choices(["Student / PG", "Working Professional", "Fitness Enthusiast"], weights=[0.35, 0.45, 0.20], k=1)[0]
        customers_rows.append([cid, signup_date.strftime("%Y-%m-%d"), zone, acq, seg])

    with (OUT_DIR / "customers.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["customer_id", "signup_date", "zone", "acquisition_channel", "segment"])
        w.writerows(customers_rows)

    # Generate orders & funnel sessions
    orders_rows: list[list[object]] = []
    funnel_rows: list[list[object]] = []

    order_num = 20001
    session_num = 80001
    end_d = date(2025, 12, 31)

    zone_cost_map = {z[0]: z[2] for z in zones}
    plan_map = {p[0]: (p[2], p[3]) for p in plans}

    for cid, signup_str, zone, acq, seg in customers_rows:
        signup_d = datetime.strptime(signup_str, "%Y-%m-%d").date()
        # Preferred plan depends on segment
        if seg == "Fitness Enthusiast":
            pref_plan = rng.choices([p[0] for p in plans], weights=[0.10, 0.25, 0.65], k=1)[0]
            base_orders = rng.randint(2, 6)
        elif seg == "Working Professional":
            pref_plan = rng.choices([p[0] for p in plans], weights=[0.25, 0.50, 0.25], k=1)[0]
            base_orders = rng.randint(1, 5)
        else:
            pref_plan = rng.choices([p[0] for p in plans], weights=[0.65, 0.25, 0.10], k=1)[0]
            base_orders = rng.randint(1, 4)

        curr_d = signup_d
        for ord_idx in range(base_orders):
            if curr_d > end_d:
                break
            plan = pref_plan if rng.random() < 0.8 else rng.choice([p[0] for p in plans])
            unit_price, food_cost = plan_map[plan]
            qty_meals = rng.choices([1, 5, 15, 26], weights=[0.28, 0.32, 0.24, 0.16], k=1)[0]
            # Multi-meal pack discount
            discount_pct = 0.0 if qty_meals == 1 else (0.05 if qty_meals == 5 else (0.10 if qty_meals == 15 else 0.15))
            gross_amt = round(unit_price * qty_meals, 2)
            discount_amt = round(gross_amt * discount_pct, 2)
            net_revenue = round(gross_amt - discount_amt, 2)
            total_food_cost = round(food_cost * qty_meals, 2)
            delivery_cost = round(zone_cost_map[zone] * (1 if qty_meals == 1 else min(qty_meals, 14) * 0.7), 2)

            payment_method = rng.choices([p[0] for p in payments], weights=[p[1] for p in payments], k=1)[0]
            if seg == "Student / PG" and rng.random() < 0.25:
                payment_method = "COD"

            # COD has higher cancellation/RTO; UPI in October had a brief gateway issue
            cancel_prob = 0.185 if payment_method == "COD" else 0.035
            if payment_method == "PhonePe" and curr_d.month == 10:
                cancel_prob = 0.095
            status = "Cancelled" if rng.random() < cancel_prob else "Delivered"

            orders_rows.append(
                [
                    f"TIF-{order_num}",
                    cid,
                    curr_d.strftime("%Y-%m-%d"),
                    zone,
                    plan,
                    qty_meals,
                    payment_method,
                    status,
                    gross_amt,
                    discount_amt,
                    net_revenue if status == "Delivered" else 0.0,
                    total_food_cost if status == "Delivered" else round(total_food_cost * 0.35, 2),
                    delivery_cost if status == "Delivered" else round(delivery_cost * 0.5, 2),
                ]
            )
            order_num += 1

            # Record corresponding successful funnel session
            funnel_rows.append(
                [
                    f"SES-{session_num}",
                    curr_d.strftime("%Y-%m-%d"),
                    zone,
                    acq,
                    payment_method,
                    1,
                    1,
                    1,
                    1,
                    1 if status == "Delivered" else 0,
                ]
            )
            session_num += 1

            # Next order gap depends on meal pack size
            curr_d = curr_d + timedelta(days=max(3, qty_meals + rng.randint(1, 10)))
            if status == "Cancelled" and rng.random() < 0.65:
                break

    # Add non-converting drop-off sessions across the 6 months (~2,600 drop-off sessions)
    for _ in range(2600):
        d = start_d + timedelta(days=rng.randint(0, 183))
        zone = rng.choices([z[0] for z in zones], weights=[z[1] for z in zones], k=1)[0]
        acq = rng.choices([c[0] for c in channels], weights=[c[1] for c in channels], k=1)[0]
        # Drop-off stage: 1=bounced at menu, 2=menu->no cart, 3=cart abandoned, 4=checkout failed
        stage = rng.choices([1, 2, 3, 4], weights=[0.28, 0.30, 0.27, 0.15], k=1)[0]
        pay = rng.choices([p[0] for p in payments], weights=[p[1] for p in payments], k=1)[0] if stage >= 3 else "None"
        # Extra checkout drop-off in Oct for PhonePe gateway latency
        if d.month == 10 and stage == 4 and rng.random() < 0.5:
            pay = "PhonePe"

        funnel_rows.append(
            [
                f"SES-{session_num}",
                d.strftime("%Y-%m-%d"),
                zone,
                acq,
                pay,
                1,
                1 if stage >= 2 else 0,
                1 if stage >= 3 else 0,
                1 if stage >= 4 else 0,
                0,
            ]
        )
        session_num += 1

    with (OUT_DIR / "orders.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(
            [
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
            ]
        )
        w.writerows(orders_rows)

    with (OUT_DIR / "funnel_events.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "session_id",
                "session_date",
                "zone",
                "acquisition_channel",
                "selected_payment",
                "visited_site",
                "viewed_menu",
                "added_to_cart",
                "started_checkout",
                "completed_order",
            ]
        )
        w.writerows(funnel_rows)

    print(
        f"Generated Project 2 datasets: {len(customers_rows)} customers, "
        f"{len(orders_rows)} orders, {len(funnel_rows)} funnel sessions."
    )


if __name__ == "__main__":
    main()
