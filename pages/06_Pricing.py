"""
pages/06_Pricing.py  —  Freight ratio vs review score (pricing impact).
"""
import streamlit as st
import plotly.express as px
import pandas as pd
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from src.data_loader import load_data, build_master

st.set_page_config(page_title="Pricing | Olist Analytics", layout="wide")
st.title("Pricing Impact Analysis")
st.caption(
    "Freight-to-product-value ratio as a proxy for pricing pressure. "
    "Higher ratios indicate shipping costs that are large relative to item price."
)

dfs, is_sample = load_data()
master = build_master(dfs)

df = master[
    (master["total_price"] > 0) &
    master["review_score"].notna() &
    (master["order_status"] == "delivered")
].copy()

df["freight_ratio"] = df["total_freight"] / df["total_price"]
cap = df["freight_ratio"].quantile(0.99)
df  = df[df["freight_ratio"] <= cap]

# ── Scatter ───────────────────────────────────────────────────────────────────
st.subheader("Freight Ratio vs Review Score")
sample = df.sample(min(6000, len(df)), random_state=42)
fig = px.scatter(
    sample,
    x="freight_ratio", y="review_score",
    color="review_score",
    color_continuous_scale=["#C0392B","#F39C12","#27AE60"],
    range_color=[1, 5],
    opacity=0.35,
    labels={"freight_ratio":"Freight / Product Value",
            "review_score":"Review Score"},
    hover_data=["product_category_name_english","order_value"],
)
fig.update_layout(height=420, margin=dict(l=0,r=0,t=10,b=0),
                  paper_bgcolor="white", plot_bgcolor="#FAFAFA",
                  coloraxis_colorbar=dict(title="Score"))
st.plotly_chart(fig, use_container_width=True)

corr = df["freight_ratio"].corr(df["review_score"])
st.info(f"Pearson correlation between freight ratio and review score: **{corr:.3f}**")

st.divider()

# ── Avg review by freight bucket ──────────────────────────────────────────────
st.subheader("Avg Review Score by Freight Ratio Band")
df["ratio_band"] = pd.cut(
    df["freight_ratio"],
    bins=[0, 0.1, 0.2, 0.3, 0.4, 0.6, 1.0, cap],
    labels=["0-10%","10-20%","20-30%","30-40%","40-60%","60-100%",">100%"]
)
band_df = (df.groupby("ratio_band", observed=True)
           .agg(avg_score=("review_score","mean"),
                order_count=("order_id","count"))
           .reset_index())
band_df["ratio_band"] = band_df["ratio_band"].astype(str)

col1, col2 = st.columns(2)
with col1:
    fig2 = px.bar(band_df, x="ratio_band", y="avg_score",
                  color="avg_score",
                  color_continuous_scale=["#C0392B","#F39C12","#27AE60"],
                  range_color=[1,5],
                  text=band_df["avg_score"].round(2),
                  labels={"ratio_band":"Freight Band","avg_score":"Avg Score"})
    fig2.update_traces(textposition="outside")
    fig2.update_layout(height=340, coloraxis_showscale=False,
                       margin=dict(l=0,r=0,t=10,b=0),
                       paper_bgcolor="white", plot_bgcolor="white",
                       yaxis_range=[0,5.5])
    st.plotly_chart(fig2, use_container_width=True)

with col2:
    fig3 = px.bar(band_df, x="ratio_band", y="order_count",
                  color_discrete_sequence=["#2A6496"],
                  text=band_df["order_count"].apply(lambda x: f"{x:,}"),
                  labels={"ratio_band":"Freight Band","order_count":"Orders"})
    fig3.update_traces(textposition="outside")
    fig3.update_layout(height=340, margin=dict(l=0,r=0,t=10,b=0),
                       paper_bgcolor="white", plot_bgcolor="white")
    st.plotly_chart(fig3, use_container_width=True)
