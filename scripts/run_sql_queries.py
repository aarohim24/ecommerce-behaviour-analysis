"""
run_sql_queries.py
------------------
Run all SQL business queries against the SQLite database and print
formatted results to stdout.

Run from the project root:
    python scripts/run_sql_queries.py
"""

import sqlite3, os, textwrap

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "processed", "olist.db")
SQL_DIR = os.path.join(os.path.dirname(__file__), "..", "sql")

QUERIES = {
    "Order Conversion Funnel": """
        SELECT
            COUNT(*)                                              AS total_placed,
            COUNT(order_approved_at)                              AS total_approved,
            COUNT(order_delivered_carrier_date)                   AS total_shipped,
            COUNT(order_delivered_customer_date)                  AS total_delivered,
            ROUND(COUNT(order_approved_at)*100.0/COUNT(*),2)      AS pct_approved,
            ROUND(COUNT(order_delivered_carrier_date)*100.0/COUNT(*),2) AS pct_shipped,
            ROUND(COUNT(order_delivered_customer_date)*100.0/COUNT(*),2) AS pct_delivered
        FROM orders
    """,
    "Top 10 Categories by Revenue": """
        SELECT
            COALESCE(t.product_category_name_english,
                     p.product_category_name,'Unknown')           AS category,
            COUNT(DISTINCT oi.order_id)                           AS total_orders,
            ROUND(SUM(oi.price),2)                               AS total_revenue
        FROM order_items oi
        JOIN products p  ON p.product_id = oi.product_id
        LEFT JOIN product_category_name_translation t
            ON t.product_category_name = p.product_category_name
        GROUP BY category
        ORDER BY total_revenue DESC LIMIT 10
    """,
    "AOV by State (Top 10)": """
        SELECT
            c.customer_state                                       AS state,
            ROUND(SUM(oi.price+oi.freight_value)/COUNT(DISTINCT o.order_id),2) AS aov
        FROM orders o
        JOIN customers c   ON c.customer_id = o.customer_id
        JOIN order_items oi ON oi.order_id  = o.order_id
        WHERE o.order_status='delivered'
        GROUP BY state ORDER BY aov DESC LIMIT 10
    """,
    "Repeat vs One-time Buyers": """
        WITH counts AS (
            SELECT c.customer_unique_id,
                   COUNT(DISTINCT o.order_id) AS n
            FROM orders o
            JOIN customers c ON c.customer_id=o.customer_id
            WHERE o.order_status NOT IN ('canceled','unavailable')
            GROUP BY c.customer_unique_id
        )
        SELECT
            CASE WHEN n=1 THEN 'one_time_buyer' ELSE 'repeat_buyer' END AS buyer_type,
            COUNT(*) AS customer_count,
            ROUND(COUNT(*)*100.0/SUM(COUNT(*)) OVER(),2) AS pct
        FROM counts GROUP BY buyer_type
    """,
    "Delay Buckets vs Review Score": """
        WITH d AS (
            SELECT o.order_id, r.review_score,
                   ROUND(JULIANDAY(o.order_delivered_customer_date)
                         - JULIANDAY(o.order_estimated_delivery_date),1) AS delay
            FROM orders o
            JOIN order_reviews r ON r.order_id=o.order_id
            WHERE o.order_delivered_customer_date IS NOT NULL
              AND o.order_estimated_delivery_date IS NOT NULL
              AND r.review_score IS NOT NULL
        )
        SELECT
            CASE WHEN delay<=-10 THEN 'Early >10d'
                 WHEN delay<0   THEN 'Early 1-10d'
                 WHEN delay=0   THEN 'On time'
                 WHEN delay<=7  THEN 'Late 1-7d'
                 WHEN delay<=14 THEN 'Late 8-14d'
                 ELSE 'Late >14d' END           AS delay_bucket,
            COUNT(*)                            AS orders,
            ROUND(AVG(review_score),2)          AS avg_score
        FROM d GROUP BY delay_bucket ORDER BY AVG(delay)
    """,
}


def run_all():
    if not os.path.exists(DB_PATH):
        print(f"[ERROR] Database not found at {DB_PATH}.")
        print("        Run the notebook first to populate the database.")
        return

    conn = sqlite3.connect(DB_PATH)
    for title, sql in QUERIES.items():
        print(f"\n{'='*60}")
        print(f"  {title}")
        print(f"{'='*60}")
        try:
            import pandas as pd
            df = pd.read_sql_query(textwrap.dedent(sql), conn)
            print(df.to_string(index=False))
        except Exception as e:
            print(f"[QUERY ERROR] {e}")
    conn.close()


if __name__ == "__main__":
    run_all()
