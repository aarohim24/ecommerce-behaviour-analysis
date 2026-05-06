"""
pages/03_Delivery.py  —  Delivery performance and review score impact.
"""
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from src.data_loader import load_data, build_master

st.set_page_config(page_title="Delivery | Olist Analytics", layout="wide")
st.title("Delivery Performance")
st.caption("Delivery time distribution and the impact of delays on customer satisfaction")

dfs, is_sample = load_data()
master = build_master(dfs)
deliv  = master[
    master["order_delivered_customer_date"].notna() &
    master["order_estimated_delivery_date"].notna() &
    master["review_score"].notna()
].copy()

# ── Delay buckets ─────────────────────────────────────────────────────────────
deliv["delay_bucket"] = pd.cut(
    deliv["delivery_delay_days"],
    bins=[-np.inf, -10, -1, 0, 7, 14, np.inf],
    labels=["Early >10d","Early 1-10d","On time",
            "Late 1-7d","Late 8-14d","Late >14d"]
)

bucket_order = ["Early >10d","Early 1-10d","On time","Late 1-7d","Late 8-14d","Late >14d"]
delay_df = (deliv.groupby("delay_bucket", observed=True)
            .agg(order_count=("order_id","count"),
                 avg_score=("review_score","mean"))
            .reindex(bucket_order).reset_index())
delay_df["delay_bucket"] = delay_df["delay_bucket"].astype(str)

col1, col2 = st.columns(2)

with col1:
    st.subheader("Avg Review Score by Delivery Status")
    colors = ["#27AE60","#2ECC71","#3498DB","#E67E22","#E74C3C","#C0392B"]
    fig = go.Figure(go.Bar(
        x=delay_df["delay_bucket"],
        y=delay_df["avg_score"],
        marker_color=colors,
        text=delay_df["avg_score"].round(2),
        textposition="outside"
    ))
    fig.update_layout(height=360, yaxis_range=[0,5.5],
                      margin=dict(l=0,r=0,t=10,b=0),
                      paper_bgcolor="white", plot_bgcolor="white",
                      xaxis_title="Delivery Status",
                      yaxis_title="Avg Review Score")
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("Order Volume per Delay Bucket")
    fig2 = go.Figure(go.Bar(
        x=delay_df["delay_bucket"],
        y=delay_df["order_count"],
        marker_color="#2A6496",
        text=delay_df["order_count"].apply(lambda x: f"{x:,}"),
        textposition="outside"
    ))
    fig2.update_layout(height=360,
                       margin=dict(l=0,r=0,t=10,b=0),
                       paper_bgcolor="white", plot_bgcolor="white",
                       xaxis_title="Delivery Status",
                       yaxis_title="Number of Orders")
    st.plotly_chart(fig2, use_container_width=True)

st.divider()
st.subheader("Delivery Time Distribution")

delivered_clean = master[
    (master["order_status"]=="delivered") &
    master["delivery_time_days"].notna()
]
fig3 = px.histogram(
    delivered_clean,
    x=delivered_clean["delivery_time_days"].clip(0,60),
    nbins=60, color_discrete_sequence=["#2A6496"],
    labels={"x":"Delivery Time (days)"},
)
median_days = delivered_clean["delivery_time_days"].median()
fig3.add_vline(x=median_days, line_dash="dash", line_color="#E8A838",
               annotation_text=f"Median: {median_days:.1f} days",
               annotation_position="top right")
fig3.update_layout(height=320, margin=dict(l=0,r=0,t=10,b=0),
                   paper_bgcolor="white", plot_bgcolor="white",
                   xaxis_title="Days from Purchase to Delivery",
                   yaxis_title="Number of Orders")
st.plotly_chart(fig3, use_container_width=True)
