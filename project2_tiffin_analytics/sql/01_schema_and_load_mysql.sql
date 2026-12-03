-- Project 2: TiffinBox Delivery — Funnel, Payment & Retention Analytics
-- Target RDBMS: MySQL 8.0+

CREATE DATABASE IF NOT EXISTS tiffinbox_analytics_db;
USE tiffinbox_analytics_db;

DROP TABLE IF EXISTS funnel_events;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    customer_id VARCHAR(20) PRIMARY KEY,
    signup_date DATE NOT NULL,
    zone VARCHAR(40) NOT NULL,
    acquisition_channel VARCHAR(30) NOT NULL,
    segment VARCHAR(30) NOT NULL
);

CREATE TABLE orders (
    order_id VARCHAR(20) PRIMARY KEY,
    customer_id VARCHAR(20) NOT NULL,
    order_date DATE NOT NULL,
    zone VARCHAR(40) NOT NULL,
    meal_plan VARCHAR(40) NOT NULL,
    qty_meals INT NOT NULL,
    payment_method VARCHAR(20) NOT NULL,
    order_status VARCHAR(20) NOT NULL,
    gross_amount_inr DECIMAL(10, 2) NOT NULL,
    discount_inr DECIMAL(10, 2) NOT NULL,
    net_revenue_inr DECIMAL(10, 2) NOT NULL,
    food_cost_inr DECIMAL(10, 2) NOT NULL,
    delivery_cost_inr DECIMAL(10, 2) NOT NULL,
    INDEX idx_orders_cust (customer_id),
    INDEX idx_orders_date (order_date),
    CONSTRAINT fk_orders_cust FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

CREATE TABLE funnel_events (
    session_id VARCHAR(20) PRIMARY KEY,
    session_date DATE NOT NULL,
    zone VARCHAR(40) NOT NULL,
    acquisition_channel VARCHAR(30) NOT NULL,
    selected_payment VARCHAR(20) NOT NULL,
    visited_site TINYINT NOT NULL,
    viewed_menu TINYINT NOT NULL,
    added_to_cart TINYINT NOT NULL,
    started_checkout TINYINT NOT NULL,
    completed_order TINYINT NOT NULL,
    INDEX idx_funnel_date (session_date)
);
