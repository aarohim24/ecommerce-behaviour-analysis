"""
data_loader.py  —  Streamlit-cached data loading pipeline.
Auto-detects full dataset (data/raw/) or sample dataset (data/sample/).
The sample is committed to git for Streamlit Cloud compatibility.
"""
import os, sqlite3
import pandas as pd
import streamlit as st

_BASE   = os.path.join(os.path.dirname(__file__), "..")
RAW     = os.path.join(_BASE, "data", "raw")
SAMPLE  = os.path.join(_BASE, "data", "sample")
DB      = os.path.join(_BASE, "data", "processed", "olist.db")

def _data_dir() -> tuple[str, bool]:
    """Return (data_dir, is_sample). Uses full data if available, else sample."""
    probe = os.path.join(RAW, "olist_orders_dataset.csv")
    if os.path.exists(probe):
        return RAW, False
    return SAMPLE, True

CSV_MAP = {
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

DATE_COLS = {
    "orders": ["order_purchase_timestamp","order_approved_at",
               "order_delivered_carrier_date","order_delivered_customer_date",
               "order_estimated_delivery_date"],
    "order_reviews": ["review_creation_date","review_answer_timestamp"],
    "order_items":   ["shipping_limit_date"],
}

@st.cache_data(show_spinner="Loading dataset...")
def load_data() -> tuple[dict, bool]:
    data_dir, is_sample = _data_dir()
    dfs = {}
    for name, fname in CSV_MAP.items():
        path = os.path.join(data_dir, fname)
        dfs[name] = pd.read_csv(path, parse_dates=DATE_COLS.get(name, []), low_memory=False)
    return dfs, is_sample

@st.cache_data(show_spinner="Building master table...")
def build_master(_dfs):
    orders    = _dfs["orders"].copy()
    customers = _dfs["customers"]
    items     = _dfs["order_items"]
    payments  = _dfs["order_payments"]
    reviews   = _dfs["order_reviews"]
    products  = _dfs["products"]
    cats      = _dfs["category_translation"]

    pay_agg = payments.groupby("order_id").agg(
        payment_type=("payment_type", lambda x: x.mode().iloc[0]),
        payment_value=("payment_value","sum"),
    ).reset_index()

    rev_agg = reviews.groupby("order_id").agg(
        review_score=("review_score","mean")
    ).reset_index()

    item_agg = items.groupby("order_id").agg(
        item_count=("order_item_id","count"),
        total_price=("price","sum"),
        total_freight=("freight_value","sum"),
    ).reset_index()

    prod = products.merge(cats, on="product_category_name", how="left")
    primary = items[items["order_item_id"]==1][["order_id","product_id"]].merge(
        prod[["product_id","product_category_name_english"]], on="product_id", how="left"
    )

    master = (orders
        .merge(customers, on="customer_id", how="left")
        .merge(item_agg,  on="order_id",    how="left")
        .merge(rev_agg,   on="order_id",    how="left")
        .merge(pay_agg,   on="order_id",    how="left")
        .merge(primary[["order_id","product_category_name_english"]], on="order_id", how="left")
    )
    master["order_value"]         = master["total_price"] + master["total_freight"]
    master["delivery_delay_days"] = (
        (master["order_delivered_customer_date"] - master["order_estimated_delivery_date"])
        .dt.total_seconds() / 86400
    )
    master["delivery_time_days"]  = (
        (master["order_delivered_customer_date"] - master["order_purchase_timestamp"])
        .dt.total_seconds() / 86400
    )
    return master
