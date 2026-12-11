-- Wiremit Transfers Service queries
-- PostgreSQL

-- (a) PENDING transfers created more than one hour ago,
--     including the customer and recipient names.
SELECT
    t.id AS transfer_id,
    c.full_name AS customer_name,
    r.full_name AS recipient_name,
    t.amount,
    t.fee,
    t.total,
    t.status,
    t.created_at
FROM transfers AS t
JOIN customers AS c
    ON c.id = t.customer_id
JOIN recipients AS r
    ON r.id = t.recipient_id
   AND r.customer_id = t.customer_id
WHERE t.status = 'PENDING'
  AND t.created_at < CURRENT_TIMESTAMP - INTERVAL '1 hour'
ORDER BY t.created_at ASC;


-- (b) Total transfer amounts and fees per customer for the current month,
--     highest total transfer amount first.
--     The date range is month-to-date, using the database session time zone.
SELECT
    c.id AS customer_id,
    c.full_name AS customer_name,
    COALESCE(SUM(t.amount), 0.00) AS total_amount,
    COALESCE(SUM(t.fee), 0.00) AS total_fees
FROM customers AS c
JOIN transfers AS t
    ON t.customer_id = c.id
WHERE t.created_at >= DATE_TRUNC('month', CURRENT_TIMESTAMP)
  AND t.created_at <  DATE_TRUNC('month', CURRENT_TIMESTAMP) + INTERVAL '1 month'
GROUP BY c.id, c.full_name
ORDER BY total_amount DESC, c.full_name ASC;


-- (c) Customers who have never sent a transfer.
SELECT
    c.id AS customer_id,
    c.full_name AS customer_name,
    c.email
FROM customers AS c
WHERE NOT EXISTS (
    SELECT 1
    FROM transfers AS t
    WHERE t.customer_id = c.id
)
ORDER BY c.full_name ASC;
