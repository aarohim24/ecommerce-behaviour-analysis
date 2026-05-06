"""
scripts/create_sample_data.py
------------------------------
Creates a 10% stratified sample of the Olist dataset for Streamlit Cloud
deployment. Samples are saved in data/sample/ and committed to git so the
app works without the full 120MB dataset.

Run from the project root:
    python3 scripts/create_sample_data.py
"""
import os, sys
import pandas as pd
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

RAW    = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
SAMPLE = os.path.join(os.path.dirname(__file__), "..", "data", "sample")
os.makedirs(SAMPLE, exist_ok=True)

SEED       = 42
SAMPLE_PCT = 0.12   # 12% of orders → ~12,000 rows, keeps file sizes small

print("Loading full dataset...")
orders   = pd.read_csv(os.path.join(RAW, "olist_orders_dataset.csv"))
items    = pd.read_csv(os.path.join(RAW, "olist_order_items_dataset.csv"))
payments = pd.read_csv(os.path.join(RAW, "olist_order_payments_dataset.csv"))
reviews  = pd.read_csv(os.path.join(RAW, "olist_order_reviews_dataset.csv"))
custs    = pd.read_csv(os.path.join(RAW, "olist_customers_dataset.csv"))
products = pd.read_csv(os.path.join(RAW, "olist_products_dataset.csv"))
sellers  = pd.read_csv(os.path.join(RAW, "olist_sellers_dataset.csv"))
cats     = pd.read_csv(os.path.join(RAW, "product_category_name_translation.csv"))

# Sample orders first, then keep only related records (referential integrity)
sampled_orders = orders.sample(frac=SAMPLE_PCT, random_state=SEED)
oids = set(sampled_orders["order_id"])
cids = set(sampled_orders["customer_id"])

sampled_items    = items[items["order_id"].isin(oids)]
sampled_payments = payments[payments["order_id"].isin(oids)]
sampled_reviews  = reviews[reviews["order_id"].isin(oids)]
sampled_custs    = custs[custs["customer_id"].isin(cids)]

# Keep all products/sellers/cats (they are small reference tables)
pid = set(sampled_items["product_id"])
sid = set(sampled_items["seller_id"])
sampled_products = products[products["product_id"].isin(pid)]
sampled_sellers  = sellers[sellers["seller_id"].isin(sid)]

# Geolocation: skip (not used in analysis, saves 58MB)
# We write a tiny stub instead
geo_stub = pd.DataFrame({
    "geolocation_zip_code_prefix": ["01310"],
    "geolocation_lat":             [-23.561],
    "geolocation_lng":             [-46.656],
    "geolocation_city":            ["sao paulo"],
    "geolocation_state":           ["SP"],
})

saves = {
    "olist_orders_dataset.csv":                   sampled_orders,
    "olist_order_items_dataset.csv":              sampled_items,
    "olist_order_payments_dataset.csv":           sampled_payments,
    "olist_order_reviews_dataset.csv":            sampled_reviews,
    "olist_customers_dataset.csv":                sampled_custs,
    "olist_products_dataset.csv":                 sampled_products,
    "olist_sellers_dataset.csv":                  sampled_sellers,
    "product_category_name_translation.csv":      cats,
    "olist_geolocation_dataset.csv":              geo_stub,
}

print(f"\nSaving {SAMPLE_PCT*100:.0f}% sample to data/sample/")
for fname, df in saves.items():
    path = os.path.join(SAMPLE, fname)
    df.to_csv(path, index=False)
    size_kb = os.path.getsize(path) / 1024
    print(f"  {fname:50s} {len(df):>7,} rows  {size_kb:6.1f} KB")

print("\nSample dataset created successfully.")
