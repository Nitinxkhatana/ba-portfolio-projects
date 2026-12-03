-- Project 2: TiffinBox Delivery — Funnel, Payment & Retention Analytics
-- ANSI-compatible SQL verified against SQLite and compatible with MySQL 8.0+.

-- Q1: Executive Revenue & Unit Economics Summary
SELECT
    COUNT(*) AS total_orders,
    SUM(CASE WHEN order_status = 'Delivered' THEN 1 ELSE 0 END) AS delivered_orders,
    ROUND(100.0 * SUM(CASE WHEN order_status = 'Cancelled' THEN 1 ELSE 0 END) / COUNT(*), 2) AS cancellation_rate_pct,
    ROUND(SUM(net_revenue_inr), 2) AS total_net_revenue_inr,
    ROUND(SUM(net_revenue_inr - food_cost_inr - delivery_cost_inr), 2) AS gross_contribution_inr,
    ROUND(100.0 * SUM(net_revenue_inr - food_cost_inr - delivery_cost_inr) / NULLIF(SUM(net_revenue_inr), 0), 2) AS contribution_margin_pct,
    ROUND(SUM(net_revenue_inr) / NULLIF(SUM(CASE WHEN order_status = 'Delivered' THEN 1 ELSE 0 END), 0), 2) AS avg_delivered_aov_inr
FROM orders;

-- Q2: End-to-End E-Commerce Conversion Funnel
SELECT
    SUM(visited_site) AS step1_visits,
    SUM(viewed_menu) AS step2_menu_views,
    SUM(added_to_cart) AS step3_cart_adds,
    SUM(started_checkout) AS step4_checkout_starts,
    SUM(completed_order) AS step5_orders_completed,
    ROUND(100.0 * SUM(viewed_menu) / SUM(visited_site), 2) AS visit_to_menu_pct,
    ROUND(100.0 * SUM(added_to_cart) / SUM(viewed_menu), 2) AS menu_to_cart_pct,
    ROUND(100.0 * SUM(started_checkout) / SUM(added_to_cart), 2) AS cart_to_checkout_pct,
    ROUND(100.0 * SUM(completed_order) / SUM(started_checkout), 2) AS checkout_to_order_pct,
    ROUND(100.0 * SUM(completed_order) / SUM(visited_site), 2) AS overall_conversion_pct
FROM funnel_events;

-- Q3: Payment Method Performance — Cancellation & Revenue Impact (GPay vs PhonePe vs COD)
SELECT
    payment_method,
    COUNT(*) AS total_orders,
    SUM(CASE WHEN order_status = 'Cancelled' THEN 1 ELSE 0 END) AS cancelled_orders,
    ROUND(100.0 * SUM(CASE WHEN order_status = 'Cancelled' THEN 1 ELSE 0 END) / COUNT(*), 2) AS cancel_rate_pct,
    ROUND(SUM(net_revenue_inr), 2) AS net_revenue_inr,
    ROUND(SUM(net_revenue_inr - food_cost_inr - delivery_cost_inr), 2) AS net_contribution_inr
FROM orders
GROUP BY payment_method
ORDER BY cancel_rate_pct DESC;

-- Q4: Monthly Checkout Conversion Anomaly (Spotting October PhonePe Gateway Dip)
SELECT
    SUBSTR(session_date, 1, 7) AS year_month,
    selected_payment,
    SUM(started_checkout) AS checkouts_started,
    SUM(completed_order) AS orders_completed,
    ROUND(100.0 * SUM(completed_order) / NULLIF(SUM(started_checkout), 0), 2) AS checkout_success_pct
FROM funnel_events
WHERE selected_payment IN ('GPay', 'PhonePe', 'COD')
GROUP BY SUBSTR(session_date, 1, 7), selected_payment
ORDER BY year_month, selected_payment;

-- Q5: Zone Profitability (Identifying High Delivery-Cost Zones)
SELECT
    zone,
    COUNT(*) AS total_orders,
    ROUND(SUM(net_revenue_inr), 2) AS net_revenue_inr,
    ROUND(SUM(delivery_cost_inr), 2) AS total_delivery_cost_inr,
    ROUND(SUM(net_revenue_inr - food_cost_inr - delivery_cost_inr), 2) AS contribution_inr,
    ROUND(100.0 * SUM(net_revenue_inr - food_cost_inr - delivery_cost_inr) / NULLIF(SUM(net_revenue_inr), 0), 2) AS margin_pct
FROM orders
GROUP BY zone
ORDER BY margin_pct ASC;

-- Q6: Meal Plan Revenue & Margin Comparison
SELECT
    meal_plan,
    COUNT(*) AS total_orders,
    SUM(CASE WHEN order_status = 'Delivered' THEN qty_meals ELSE 0 END) AS meals_delivered,
    ROUND(SUM(net_revenue_inr), 2) AS net_revenue_inr,
    ROUND(SUM(net_revenue_inr - food_cost_inr - delivery_cost_inr), 2) AS contribution_inr,
    ROUND(100.0 * SUM(net_revenue_inr - food_cost_inr - delivery_cost_inr) / NULLIF(SUM(net_revenue_inr), 0), 2) AS margin_pct
FROM orders
GROUP BY meal_plan
ORDER BY contribution_inr DESC;

-- Q7: Repeat Purchase Rate by Customer Segment (CTE + Aggregation)
WITH customer_orders AS (
    SELECT
        c.customer_id,
        c.segment,
        COUNT(CASE WHEN o.order_status = 'Delivered' THEN 1 END) AS delivered_count,
        COALESCE(SUM(o.net_revenue_inr), 0) AS lifetime_revenue_inr
    FROM customers c
    LEFT JOIN orders o ON c.customer_id = o.customer_id
    GROUP BY c.customer_id, c.segment
)
SELECT
    segment,
    COUNT(*) AS total_customers,
    SUM(CASE WHEN delivered_count >= 2 THEN 1 ELSE 0 END) AS repeat_customers,
    ROUND(100.0 * SUM(CASE WHEN delivered_count >= 2 THEN 1 ELSE 0 END) / COUNT(*), 2) AS repeat_customer_pct,
    ROUND(AVG(lifetime_revenue_inr), 2) AS avg_ltv_inr
FROM customer_orders
GROUP BY segment
ORDER BY avg_ltv_inr DESC;
