-- SQL Queries for E-commerce Database Analysis

-- Query 1: User Spending Summary
-- Joins users, orders, order_items, products, and payments tables
-- Returns user_id, user_name, email, and total_amount_spent grouped by user

SELECT 
    u.user_id,
    u.first_name || ' ' || u.last_name AS user_name,
    u.email,
    COALESCE(SUM(DISTINCT o.total_amount), 0) AS total_amount_spent
FROM 
    users u
LEFT JOIN 
    orders o ON u.user_id = o.user_id
LEFT JOIN 
    order_items oi ON o.order_id = oi.order_id
LEFT JOIN 
    products p ON oi.product_id = p.product_id
LEFT JOIN 
    payments pay ON o.order_id = pay.order_id
GROUP BY 
    u.user_id, u.first_name, u.last_name, u.email
ORDER BY 
    total_amount_spent DESC;
