"""
analysis.py
-----------
Modular analysis functions for the Olist E-Commerce project.
Each function accepts a cleaned master DataFrame and returns a result
DataFrame ready for plotting.
"""

import pandas as pd
import numpy as np


# ---------------------------------------------------------------------------
# Cohort Retention Analysis
# ---------------------------------------------------------------------------

def build_cohort_retention(master: pd.DataFrame) -> pd.DataFrame:
    """
    Group customers by their first purchase month (cohort) and track
    the fraction who return in subsequent months (up to 6 months).

    Parameters
    ----------
    master : pd.DataFrame
        Master DataFrame with columns: customer_unique_id,
        order_purchase_timestamp, order_status.

    Returns
    -------
    pd.DataFrame
        Pivot table — rows = cohort month, cols = period index (0..6),
        values = retention rate (0.0 – 1.0).
    """
    df = master[master["order_status"] == "delivered"].copy()
    df["order_month"] = df["order_purchase_timestamp"].dt.to_period("M")

    # First purchase month per customer
    first_purchase = (
        df.groupby("customer_unique_id")["order_month"]
        .min()
        .reset_index()
        .rename(columns={"order_month": "cohort_month"})
    )

    df = df.merge(first_purchase, on="customer_unique_id", how="left")
    df["period_index"] = (df["order_month"] - df["cohort_month"]).apply(lambda x: x.n)

    # Keep only first 7 periods (0 = cohort month, 1-6 = follow-up months)
    df = df[df["period_index"] <= 6]

    cohort_pivot = (
        df.groupby(["cohort_month", "period_index"])["customer_unique_id"]
        .nunique()
        .unstack(fill_value=0)
    )

    # Normalize by cohort size (period 0 count)
    cohort_size = cohort_pivot[0]
    retention = cohort_pivot.divide(cohort_size, axis=0).round(3)
    return retention


# ---------------------------------------------------------------------------
# Customer Lifetime Value (CLV)
# ---------------------------------------------------------------------------

def compute_clv(master: pd.DataFrame) -> pd.DataFrame:
    """
    Compute a simple CLV per unique customer:
        CLV = average order value * purchase frequency

    Returns a DataFrame sorted by CLV descending.
    """
    df = master[master["order_status"] == "delivered"].copy()

    clv = (
        df.groupby("customer_unique_id")
        .agg(
            total_orders=("order_id", "nunique"),
            total_spend=("order_value", "sum"),
        )
        .reset_index()
    )

    clv["avg_order_value"]    = clv["total_spend"] / clv["total_orders"]
    # Purchase frequency relative to the median customer (normalised to 1.0)
    median_orders             = clv["total_orders"].median()
    clv["purchase_frequency"] = clv["total_orders"] / median_orders
    clv["clv"]                = clv["avg_order_value"] * clv["purchase_frequency"]

    return clv.sort_values("clv", ascending=False).reset_index(drop=True)


# ---------------------------------------------------------------------------
# Churn Analysis
# ---------------------------------------------------------------------------

def flag_churn(master: pd.DataFrame, churn_months: int = 6) -> pd.DataFrame:
    """
    Define churn as no purchase in the last `churn_months` of the dataset.

    Returns a customer-level DataFrame with a boolean `is_churned` column.
    """
    df = master[master["order_status"] == "delivered"].copy()
    dataset_end = df["order_purchase_timestamp"].max()
    churn_cutoff = dataset_end - pd.DateOffset(months=churn_months)

    last_purchase = (
        df.groupby("customer_unique_id")["order_purchase_timestamp"]
        .max()
        .reset_index()
        .rename(columns={"order_purchase_timestamp": "last_purchase_date"})
    )

    last_purchase["is_churned"] = last_purchase["last_purchase_date"] < churn_cutoff
    last_purchase["dataset_end"] = dataset_end
    last_purchase["churn_cutoff"] = churn_cutoff

    summary = last_purchase["is_churned"].value_counts(normalize=True).rename("pct").reset_index()
    summary.columns = ["is_churned", "pct"]
    print("[CHURN SUMMARY]")
    print(summary.to_string(index=False))

    return last_purchase


# ---------------------------------------------------------------------------
# Pricing / Freight Impact on Reviews
# ---------------------------------------------------------------------------

def compute_freight_ratio(master: pd.DataFrame) -> pd.DataFrame:
    """
    Compute freight-to-product-value ratio per order as a proxy for
    pricing/discount pressure, then pair with review score.

    Returns rows with valid price, freight, and review score only.
    """
    df = master[
        (master["total_price"] > 0) &
        (master["review_score"].notna()) &
        (master["order_status"] == "delivered")
    ].copy()

    df["freight_ratio"] = df["total_freight"] / df["total_price"]

    # Cap extreme outliers at the 99th percentile for cleaner visualisation
    cap = df["freight_ratio"].quantile(0.99)
    df["freight_ratio_capped"] = df["freight_ratio"].clip(upper=cap)

    return df[["order_id", "total_price", "total_freight",
               "freight_ratio_capped", "review_score",
               "product_category_name_english"]].dropna()
