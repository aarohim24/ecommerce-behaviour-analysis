-- =============================================================================
-- FILE: 02_business_queries.sql
-- PURPOSE: Answer key business questions using the Olist dataset.
--          All queries are written for SQLite; minor adjustments needed for
--          PostgreSQL (e.g., DATE_TRUNC vs strftime).
-- =============================================================================


-- =============================================================================
-- SECTION 1: ORDER CONVERSION FUNNEL
-- Question: What percentage of orders progress through each stage?
--           (placed → approved → shipped → delivered)
-- =============================================================================

SELECT
    COUNT(*)                                                                        AS total_placed,
    -- Approved: order_approved_at is not null
    COUNT(order_approved_at)                                                        AS total_approved,
    -- Shipped: delivered_carrier_date is not null (carrier has picked up)
    COUNT(order_delivered_carrier_date)                                             AS total_shipped,
    -- Delivered: delivered_customer_date is not null
    COUNT(order_delivered_customer_date)                                            AS total_delivered,

    -- Funnel drop-off rates (as a % of total placed)
    ROUND(COUNT(order_approved_at)        * 100.0 / COUNT(*), 2)                   AS pct_approved,
    ROUND(COUNT(order_delivered_carrier_date) * 100.0 / COUNT(*), 2)               AS pct_shipped,
    ROUND(COUNT(order_delivered_customer_date) * 100.0 / COUNT(*), 2)              AS pct_delivered
FROM orders;


-- =============================================================================
-- SECTION 2A: TOP PRODUCT CATEGORIES BY REVENUE
-- Question: Which product categories generate the highest revenue?
-- =============================================================================

SELECT
    COALESCE(t.product_category_name_english, p.product_category_name, 'Unknown')  AS category,
    COUNT(DISTINCT oi.order_id)                                                     AS total_orders,
    ROUND(SUM(oi.price), 2)                                                        AS total_revenue,
    ROUND(AVG(oi.price), 2)                                                        AS avg_item_price
FROM order_items oi
JOIN products    p  ON p.product_id  = oi.product_id
LEFT JOIN product_category_name_translation t
    ON t.product_category_name = p.product_category_name
GROUP BY category
ORDER BY total_revenue DESC
LIMIT 15;


-- =============================================================================
-- SECTION 2B: PRODUCT CATEGORIES WITH LOWEST REVIEW SCORES
-- Question: Which categories have the worst customer satisfaction?
-- =============================================================================

SELECT
    COALESCE(t.product_category_name_english, p.product_category_name, 'Unknown')  AS category,
    COUNT(DISTINCT oi.order_id)                                                     AS total_orders,
    ROUND(AVG(r.review_score), 2)                                                  AS avg_review_score,
    -- Orders with score <= 2 treated as "poor experience"
    SUM(CASE WHEN r.review_score <= 2 THEN 1 ELSE 0 END)                           AS low_score_count,
    ROUND(
        SUM(CASE WHEN r.review_score <= 2 THEN 1 ELSE 0 END) * 100.0
        / NULLIF(COUNT(DISTINCT oi.order_id), 0), 2
    )                                                                               AS pct_low_score
FROM order_items    oi
JOIN products       p  ON p.product_id   = oi.product_id
JOIN order_reviews  r  ON r.order_id     = oi.order_id
LEFT JOIN product_category_name_translation t
    ON t.product_category_name = p.product_category_name
GROUP BY category
HAVING total_orders >= 50   -- filter out low-volume categories for statistical reliability
ORDER BY avg_review_score ASC
LIMIT 15;


-- =============================================================================
-- SECTION 3: AVERAGE ORDER VALUE (AOV) BY CUSTOMER STATE
-- Question: Which states have the highest average spending per order?
-- =============================================================================

SELECT
    c.customer_state                                                                AS state,
    COUNT(DISTINCT o.order_id)                                                      AS total_orders,
    COUNT(DISTINCT c.customer_unique_id)                                            AS unique_customers,
    ROUND(SUM(oi.price + oi.freight_value) / COUNT(DISTINCT o.order_id), 2)        AS aov,
    ROUND(AVG(oi.price), 2)                                                        AS avg_product_price,
    ROUND(AVG(oi.freight_value), 2)                                                AS avg_freight
FROM orders      o
JOIN customers   c  ON c.customer_id = o.customer_id
JOIN order_items oi ON oi.order_id   = o.order_id
WHERE o.order_status = 'delivered'   -- restrict to completed transactions
GROUP BY state
ORDER BY aov DESC;


-- =============================================================================
-- SECTION 4: REPEAT vs ONE-TIME BUYERS
-- Question: What percentage of customers have made more than one purchase?
-- =============================================================================

-- Step 1: Count purchases per unique customer
WITH customer_order_counts AS (
    SELECT
        c.customer_unique_id,
        COUNT(DISTINCT o.order_id) AS order_count
    FROM orders    o
    JOIN customers c ON c.customer_id = o.customer_id
    WHERE o.order_status NOT IN ('canceled', 'unavailable')
    GROUP BY c.customer_unique_id
),

-- Step 2: Classify customers
classified AS (
    SELECT
        customer_unique_id,
        order_count,
        CASE
            WHEN order_count = 1 THEN 'one_time_buyer'
            ELSE                      'repeat_buyer'
        END AS buyer_type
    FROM customer_order_counts
)

SELECT
    buyer_type,
    COUNT(*)                                                                        AS customer_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2)                            AS pct_of_total,
    ROUND(AVG(order_count), 2)                                                     AS avg_orders_per_customer
FROM classified
GROUP BY buyer_type
ORDER BY customer_count DESC;


-- =============================================================================
-- SECTION 5: DELIVERY DELAY vs REVIEW SCORE
-- Question: Does a longer delivery delay correlate with lower review scores?
-- =============================================================================

-- Delivery delay = actual delivery date - estimated delivery date (in days)
-- Positive value = delivered late; negative = delivered early
WITH delivery_analysis AS (
    SELECT
        o.order_id,
        r.review_score,
        ROUND(
            (JULIANDAY(o.order_delivered_customer_date)
             - JULIANDAY(o.order_estimated_delivery_date)),
            1
        )                                                                           AS delay_days
    FROM orders        o
    JOIN order_reviews r ON r.order_id = o.order_id
    WHERE o.order_delivered_customer_date IS NOT NULL
      AND o.order_estimated_delivery_date IS NOT NULL
      AND r.review_score IS NOT NULL
)

SELECT
    -- Bucket delays into bands for readability
    CASE
        WHEN delay_days <= -10          THEN 'Early (>10 days)'
        WHEN delay_days BETWEEN -10 AND -1 THEN 'Early (1-10 days)'
        WHEN delay_days = 0             THEN 'On time'
        WHEN delay_days BETWEEN 1 AND 7  THEN 'Late (1-7 days)'
        WHEN delay_days BETWEEN 8 AND 14 THEN 'Late (8-14 days)'
        ELSE                               'Late (>14 days)'
    END                                                                             AS delay_bucket,
    COUNT(*)                                                                        AS order_count,
    ROUND(AVG(review_score), 2)                                                    AS avg_review_score,
    ROUND(AVG(delay_days), 1)                                                      AS avg_delay_days
FROM delivery_analysis
GROUP BY delay_bucket
ORDER BY avg_delay_days;


-- =============================================================================
-- BONUS: MONTHLY REVENUE TREND
-- Useful for understanding seasonality and business growth over time
-- =============================================================================

SELECT
    strftime('%Y-%m', o.order_purchase_timestamp)                                   AS year_month,
    COUNT(DISTINCT o.order_id)                                                      AS total_orders,
    ROUND(SUM(oi.price), 2)                                                        AS total_revenue,
    ROUND(AVG(oi.price + oi.freight_value), 2)                                     AS avg_order_value
FROM orders      o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY year_month
ORDER BY year_month;


-- =============================================================================
-- BONUS: PAYMENT METHOD DISTRIBUTION
-- =============================================================================

SELECT
    payment_type,
    COUNT(DISTINCT order_id)                                                        AS total_orders,
    ROUND(SUM(payment_value), 2)                                                   AS total_revenue,
    ROUND(AVG(payment_installments), 1)                                            AS avg_installments
FROM order_payments
GROUP BY payment_type
ORDER BY total_orders DESC;


-- =============================================================================
-- END OF BUSINESS QUERIES
-- =============================================================================
