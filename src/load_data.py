"""
load_data.py
------------
Utility module for loading and merging all Olist CSV files into a SQLite
database and returning analysis-ready DataFrames.

Usage (from the project root):
    from src.load_data import load_all_csvs, build_master_df, get_db_connection
"""

import os
import sqlite3
import pandas as pd

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DATA_DIR = os.path.join(PROJECT_ROOT, "data", "raw")
DB_PATH      = os.path.join(PROJECT_ROOT, "data", "processed", "olist.db")

# Mapping: logical name -> CSV filename
CSV_FILES = {
    "customers":            "olist_customers_dataset.csv",
    "geolocation":          "olist_geolocation_dataset.csv",
    "order_items":          "olist_order_items_dataset.csv",
    "order_payments":       "olist_order_payments_dataset.csv",
    "order_reviews":        "olist_order_reviews_dataset.csv",
    "orders":               "olist_orders_dataset.csv",
    "products":             "olist_products_dataset.csv",
    "sellers":              "olist_sellers_dataset.csv",
    "category_translation": "product_category_name_translation.csv",
}

# Columns to parse as datetime
DATETIME_COLS = {
    "orders": [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ],
    "order_reviews": ["review_creation_date", "review_answer_timestamp"],
    "order_items":   ["shipping_limit_date"],
}


# ---------------------------------------------------------------------------
# Core loader
# ---------------------------------------------------------------------------

def load_all_csvs() -> dict[str, pd.DataFrame]:
    """
    Load all nine Olist CSV files from data/raw/ into a dictionary of
    DataFrames.  Datetime columns are parsed automatically.

    Returns
    -------
    dict[str, pd.DataFrame]
        Keys match the logical names defined in CSV_FILES.
    """
    dfs = {}
    for name, filename in CSV_FILES.items():
        filepath = os.path.join(RAW_DATA_DIR, filename)
        if not os.path.exists(filepath):
            print(f"[WARNING] File not found, skipping: {filepath}")
            continue

        parse_dates = DATETIME_COLS.get(name, [])
        dfs[name] = pd.read_csv(filepath, parse_dates=parse_dates, low_memory=False)
        print(f"[LOADED] {name:25s} | shape: {dfs[name].shape}")

    return dfs


# ---------------------------------------------------------------------------
# Database helper
# ---------------------------------------------------------------------------

def get_db_connection() -> sqlite3.Connection:
    """
    Return a SQLite connection.  Creates the database file if it does not
    exist.  Call conn.close() when done.
    """
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row   # enables dict-like row access
    return conn


def save_to_sqlite(dfs: dict[str, pd.DataFrame]) -> None:
    """
    Persist all DataFrames into the SQLite database (replace if exists).
    """
    conn = get_db_connection()
    for name, df in dfs.items():
        df.to_sql(name, conn, if_exists="replace", index=False)
        print(f"[DB WRITE] {name:25s} -> {DB_PATH}")
    conn.close()


# ---------------------------------------------------------------------------
# Master DataFrame builder
# ---------------------------------------------------------------------------

def build_master_df(dfs: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """
    Join the key tables into a single analysis-ready DataFrame.

    Joins performed
    ---------------
    orders -> customers (many-to-one)
           -> order_items (one-to-many)
           -> order_reviews (one-to-many, left join)
           -> order_payments (one-to-many, left join)
           -> products -> category_translation

    Returns
    -------
    pd.DataFrame
        Flat master DataFrame with all relevant columns merged.
    """
    orders    = dfs["orders"].copy()
    customers = dfs["customers"]
    items     = dfs["order_items"]
    payments  = dfs["order_payments"]
    reviews   = dfs["order_reviews"]
    products  = dfs["products"]
    cats      = dfs["category_translation"]

    # Aggregate payments per order (some orders have multiple payment rows)
    payments_agg = (
        payments
        .groupby("order_id")
        .agg(
            payment_type=("payment_type", lambda x: x.mode().iloc[0] if len(x) > 0 else None),
            payment_value=("payment_value", "sum"),
            payment_installments=("payment_installments", "sum"),
        )
        .reset_index()
    )

    # Aggregate reviews per order (some orders have duplicate review rows)
    reviews_agg = (
        reviews
        .groupby("order_id")
        .agg(review_score=("review_score", "mean"))
        .reset_index()
    )

    # Aggregate items per order
    items_agg = (
        items
        .groupby("order_id")
        .agg(
            item_count=("order_item_id", "count"),
            total_price=("price", "sum"),
            total_freight=("freight_value", "sum"),
        )
        .reset_index()
    )

    # Attach category English name to products
    products_with_cat = products.merge(
        cats,
        on="product_category_name",
        how="left",
    )

    # Primary product per order (order_item_id == 1)
    primary_item = items[items["order_item_id"] == 1][
        ["order_id", "product_id", "price", "freight_value"]
    ].merge(products_with_cat[["product_id", "product_category_name_english"]], on="product_id", how="left")

    # Build master
    master = (
        orders
        .merge(customers,     on="customer_id",  how="left")
        .merge(items_agg,     on="order_id",     how="left")
        .merge(reviews_agg,   on="order_id",     how="left")
        .merge(payments_agg,  on="order_id",     how="left")
        .merge(primary_item[["order_id", "product_category_name_english"]],
               on="order_id", how="left")
    )

    # Derived columns
    master["order_value"] = master["total_price"] + master["total_freight"]
    master["delivery_delay_days"] = (
        (master["order_delivered_customer_date"] - master["order_estimated_delivery_date"])
        .dt.total_seconds() / 86_400
    )
    master["delivery_time_days"] = (
        (master["order_delivered_customer_date"] - master["order_purchase_timestamp"])
        .dt.total_seconds() / 86_400
    )

    print(f"\n[MASTER DF] shape: {master.shape}")
    return master
