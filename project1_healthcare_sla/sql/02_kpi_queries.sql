-- Project 1: Healthcare Support & SLA Analytics — Core Business Queries
-- ANSI-compatible SQL verified against SQLite and compatible with MySQL 8.0+.

-- Q1: Executive Summary KPIs
SELECT
    COUNT(*) AS total_tickets,
    ROUND(AVG(first_response_mins), 1) AS avg_first_response_mins,
    ROUND(AVG(resolution_mins), 1) AS avg_resolution_mins,
    ROUND(100.0 * SUM(sla_breached) / COUNT(*), 2) AS sla_breach_pct,
    ROUND(100.0 * (COUNT(*) - SUM(sla_breached)) / COUNT(*), 2) AS sla_compliance_pct,
    ROUND(100.0 * SUM(escalated) / COUNT(*), 2) AS escalation_pct,
    ROUND(AVG(csat_score), 2) AS avg_csat
FROM tickets;

-- Q2: SLA Breach & Escalation Breakdown by Issue Category
SELECT
    category,
    COUNT(*) AS ticket_count,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM tickets), 1) AS share_pct,
    ROUND(AVG(sla_target_mins), 0) AS sla_target_mins,
    ROUND(AVG(resolution_mins), 1) AS avg_resolution_mins,
    ROUND(100.0 * SUM(sla_breached) / COUNT(*), 2) AS sla_breach_pct,
    ROUND(100.0 * SUM(escalated) / COUNT(*), 2) AS escalation_pct,
    ROUND(AVG(csat_score), 2) AS avg_csat
FROM tickets
GROUP BY category
ORDER BY sla_breach_pct DESC;

-- Q3: Channel Performance Comparison (Live Chat vs Email vs Phone)
SELECT
    channel,
    COUNT(*) AS total_tickets,
    ROUND(AVG(first_response_mins), 1) AS avg_first_resp_mins,
    ROUND(AVG(resolution_mins), 1) AS avg_resolution_mins,
    ROUND(100.0 * SUM(sla_breached) / COUNT(*), 2) AS sla_breach_pct,
    ROUND(AVG(csat_score), 2) AS avg_csat
FROM tickets
GROUP BY channel
ORDER BY avg_csat DESC;

-- Q4: Monthly Volume & SLA Trend
SELECT
    SUBSTR(created_at, 1, 7) AS year_month,
    COUNT(*) AS total_tickets,
    SUM(sla_breached) AS breached_tickets,
    ROUND(100.0 * SUM(sla_breached) / COUNT(*), 2) AS sla_breach_pct,
    ROUND(AVG(csat_score), 2) AS avg_csat
FROM tickets
GROUP BY SUBSTR(created_at, 1, 7)
ORDER BY year_month;

-- Q5: Shift & Tier Performance (Identifying Evening Shift Bottleneck)
SELECT
    a.shift,
    a.tier,
    COUNT(t.ticket_id) AS tickets_handled,
    ROUND(AVG(t.first_response_mins), 1) AS avg_first_resp_mins,
    ROUND(AVG(t.resolution_mins), 1) AS avg_resolution_mins,
    ROUND(100.0 * SUM(t.sla_breached) / COUNT(t.ticket_id), 2) AS sla_breach_pct,
    ROUND(100.0 * SUM(t.escalated) / COUNT(t.ticket_id), 2) AS escalation_pct
FROM tickets t
JOIN agents a ON t.agent_id = a.agent_id
GROUP BY a.shift, a.tier
ORDER BY a.shift, a.tier;

-- Q6: Business Impact — How SLA Breaches & Escalations Affect 30-Day Repeat Orders
SELECT
    CASE WHEN t.sla_breached = 1 THEN 'SLA Breached' ELSE 'Within SLA' END AS sla_status,
    CASE WHEN t.escalated = 1 THEN 'Escalated' ELSE 'Not Escalated' END AS escalation_status,
    COUNT(*) AS ticket_orders,
    ROUND(AVG(o.order_value_gbp), 2) AS avg_order_gbp,
    ROUND(100.0 * SUM(o.repeat_order_30d) / COUNT(*), 2) AS repeat_30d_pct,
    ROUND(AVG(t.csat_score), 2) AS avg_csat
FROM tickets t
JOIN orders o ON t.ticket_id = o.ticket_id
GROUP BY t.sla_breached, t.escalated
ORDER BY repeat_30d_pct DESC;

-- Q7: Top Agents Ranked by Resolution Speed & CSAT (Window Function)
SELECT
    a.agent_id,
    a.agent_name,
    a.shift,
    a.tier,
    COUNT(t.ticket_id) AS tickets_handled,
    ROUND(100.0 * (COUNT(*) - SUM(t.sla_breached)) / COUNT(*), 2) AS sla_compliance_pct,
    ROUND(AVG(t.csat_score), 2) AS avg_csat,
    RANK() OVER (ORDER BY AVG(t.csat_score) DESC, SUM(t.sla_breached) ASC) AS quality_rank
FROM agents a
JOIN tickets t ON a.agent_id = t.agent_id
GROUP BY a.agent_id, a.agent_name, a.shift, a.tier
ORDER BY quality_rank;
