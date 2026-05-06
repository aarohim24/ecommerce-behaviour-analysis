"""
pages/05_Cohort.py  —  Monthly cohort retention heatmap.
"""
import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from src.data_loader import load_data, build_master

st.set_page_config(page_title="Cohort | Olist Analytics", layout="wide")
st.title("Cohort Retention Analysis")
st.caption(
    "Customers grouped by first purchase month. "
    "Retention = fraction returning in each subsequent month."
)

dfs, is_sample = load_data()
master = build_master(dfs)

df = master[master["order_status"] == "delivered"].copy()
df["order_month"] = df["order_purchase_timestamp"].dt.to_period("M")

first_purchase = (df.groupby("customer_unique_id")["order_month"]
                  .min().reset_index(name="cohort_month"))
df = df.merge(first_purchase, on="customer_unique_id", how="left")
df["period"] = (df["order_month"] - df["cohort_month"]).apply(lambda x: x.n)
df = df[df["period"].between(0, 6)]

pivot = (df.groupby(["cohort_month","period"])["customer_unique_id"]
         .nunique().unstack(fill_value=0))

cohort_size = pivot[0]
retention   = pivot.divide(cohort_size, axis=0).round(3)

# Trim to cohorts with enough data
retention = retention[cohort_size >= 50]

labels = [[f"{v:.0%}" if v > 0 else "" for v in row]
          for row in retention.values]

fig = go.Figure(go.Heatmap(
    z=retention.values,
    x=[f"Month {i}" for i in retention.columns],
    y=[str(c) for c in retention.index],
    text=labels,
    texttemplate="%{text}",
    colorscale="Blues",
    zmin=0, zmax=0.12,
    colorbar=dict(title="Retention", tickformat=".0%"),
))
fig.update_layout(
    height=max(400, len(retention) * 28),
    margin=dict(l=0, r=0, t=20, b=0),
    paper_bgcolor="white",
    xaxis_title="Period (months since first purchase)",
    yaxis_title="Cohort Month",
    yaxis_autorange="reversed",
)
st.plotly_chart(fig, use_container_width=True)

st.divider()
st.subheader("Cohort Size")
size_df = cohort_size[cohort_size >= 50].reset_index()
size_df.columns = ["Cohort Month","Customers"]
size_df["Cohort Month"] = size_df["Cohort Month"].astype(str)
st.bar_chart(size_df.set_index("Cohort Month")["Customers"])
