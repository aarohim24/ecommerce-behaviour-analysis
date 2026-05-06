"""
pages/01_Overview.py  —  KPI dashboard and funnel.
"""
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from src.data_loader import load_data, build_master

st.set_page_config(page_title="Overview | Olist Analytics", layout="wide")

st.title("Business Overview")
st.caption("High-level KPIs and order conversion funnel — Olist E-Commerce (2016–2018)")

dfs, is_sample = load_data()
master = build_master(dfs)
orders = dfs["orders"]
deliv  = master[master["order_status"] == "delivered"]

# ── KPI row ───────────────────────────────────────────────────────────────────
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Orders",         f"{len(orders):,}")
k2.metric("Delivered Orders",     f"{len(deliv):,}")
k3.metric("Avg Order Value",      f"R${deliv['order_value'].mean():,.2f}")
k4.metric("Avg Review Score",     f"{master['review_score'].mean():.2f} / 5")
k5.metric("Unique Customers",     f"{master['customer_unique_id'].nunique():,}")

st.divider()

# ── Funnel ────────────────────────────────────────────────────────────────────
st.subheader("Order Conversion Funnel")

stages = ["Placed", "Approved", "Shipped", "Delivered"]
counts = [
    len(orders),
    int(orders["order_approved_at"].notna().sum()),
    int(orders["order_delivered_carrier_date"].notna().sum()),
    int(orders["order_delivered_customer_date"].notna().sum()),
]
pcts = [round(c / counts[0] * 100, 1) for c in counts]

fig = go.Figure(go.Funnel(
    y=stages, x=counts,
    textinfo="value+percent initial",
    marker=dict(color=["#2A6496","#3A85C5","#5BA3D9","#A8D4F0"]),
))
fig.update_layout(height=320, margin=dict(l=0,r=0,t=10,b=0),
                  paper_bgcolor="white", plot_bgcolor="white")
st.plotly_chart(fig, use_container_width=True)

col1, col2 = st.columns(2)
with col1:
    st.subheader("Order Status Breakdown")
    status = master["order_status"].value_counts().reset_index()
    status.columns = ["Status", "Count"]
    fig2 = px.bar(status, x="Count", y="Status", orientation="h",
                  color="Count", color_continuous_scale="Blues")
    fig2.update_layout(showlegend=False, height=300,
                       margin=dict(l=0,r=0,t=10,b=0),
                       coloraxis_showscale=False,
                       paper_bgcolor="white", plot_bgcolor="white")
    st.plotly_chart(fig2, use_container_width=True)

with col2:
    st.subheader("Payment Method Mix")
    pay = dfs["order_payments"]["payment_type"].value_counts().reset_index()
    pay.columns = ["Type","Count"]
    fig3 = px.pie(pay, names="Type", values="Count", hole=0.55,
                  color_discrete_sequence=px.colors.sequential.Blues_r)
    fig3.update_layout(height=300, margin=dict(l=0,r=0,t=10,b=0),
                       paper_bgcolor="white")
    st.plotly_chart(fig3, use_container_width=True)
