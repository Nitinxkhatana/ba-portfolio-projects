-- Project 1: Healthcare Operations & Patient Support SLA Analytics
-- Target RDBMS: MySQL 8.0+
-- Description: Relational schema and CSV import template.

CREATE DATABASE IF NOT EXISTS healthcare_sla_db;
USE healthcare_sla_db;

DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS tickets;
DROP TABLE IF EXISTS agents;

CREATE TABLE agents (
    agent_id VARCHAR(10) PRIMARY KEY,
    agent_name VARCHAR(80) NOT NULL,
    shift VARCHAR(40) NOT NULL,
    tier VARCHAR(15) NOT NULL,
    hire_date DATE NOT NULL
);

CREATE TABLE tickets (
    ticket_id VARCHAR(20) PRIMARY KEY,
    patient_id VARCHAR(20) NOT NULL,
    uk_city VARCHAR(50) NOT NULL,
    agent_id VARCHAR(10) NOT NULL,
    created_at DATETIME NOT NULL,
    resolved_at DATETIME NOT NULL,
    channel VARCHAR(20) NOT NULL,
    category VARCHAR(40) NOT NULL,
    priority VARCHAR(15) NOT NULL,
    first_response_mins INT NOT NULL,
    resolution_mins INT NOT NULL,
    sla_target_mins INT NOT NULL,
    sla_breached TINYINT NOT NULL,
    escalated TINYINT NOT NULL,
    csat_score TINYINT NOT NULL,
    INDEX idx_tickets_created (created_at),
    INDEX idx_tickets_category (category),
    INDEX idx_tickets_agent (agent_id),
    CONSTRAINT fk_tickets_agent FOREIGN KEY (agent_id) REFERENCES agents(agent_id)
);

CREATE TABLE orders (
    order_id VARCHAR(20) PRIMARY KEY,
    ticket_id VARCHAR(20) NOT NULL,
    patient_id VARCHAR(20) NOT NULL,
    order_date DATE NOT NULL,
    order_value_gbp DECIMAL(10, 2) NOT NULL,
    repeat_order_30d TINYINT NOT NULL,
    INDEX idx_orders_ticket (ticket_id),
    CONSTRAINT fk_orders_ticket FOREIGN KEY (ticket_id) REFERENCES tickets(ticket_id)
);

-- Example MySQL CSV load commands (enable local_infile=1 or use MySQL Workbench Import Wizard):
-- LOAD DATA LOCAL INFILE 'agents.csv' INTO TABLE agents FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' IGNORE 1 LINES;
-- LOAD DATA LOCAL INFILE 'tickets.csv' INTO TABLE tickets FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' IGNORE 1 LINES;
-- LOAD DATA LOCAL INFILE 'orders.csv' INTO TABLE orders FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' IGNORE 1 LINES;
