SELECT
    u.user_id,
    u.name AS customer_name,
    COUNT(DISTINCT o.order_id) AS total_orders,
    SUM(oi.quantity) AS total_items,
    SUM(p.amount) AS total_amount_spent
FROM users u
LEFT JOIN orders o ON o.user_id = u.user_id
LEFT JOIN order_items oi ON oi.order_id = o.order_id
LEFT JOIN products pr ON pr.product_id = oi.product_id
LEFT JOIN payments p ON p.order_id = o.order_id
GROUP BY u.user_id, u.name
HAVING total_orders > 0
ORDER BY total_amount_spent DESC, total_orders DESC;

