"""
pages/04_Customers.py  —  Repeat buyers, CLV, and churn.
"""
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from src.data_loader import load_data, build_master

st.set_page_config(page_title="Customers | Olist Analytics", layout="wide")
st.title("Customer Analytics")
st.caption("Repeat purchase behaviour, lifetime value, and churn segmentation")

dfs, is_sample = load_data()
master = build_master(dfs)

# ── Repeat vs one-time ────────────────────────────────────────────────────────
purchase_counts = (
    master[master["order_status"] != "canceled"]
    .groupby("customer_unique_id")["order_id"].nunique()
    .reset_index(name="order_count")
)
purchase_counts["buyer_type"] = purchase_counts["order_count"].map(
    lambda x: "One-time Buyer" if x == 1 else "Repeat Buyer"
)
buyer_df = purchase_counts["buyer_type"].value_counts().reset_index()
buyer_df.columns = ["Type","Count"]

col1, col2 = st.columns(2)
with col1:
    st.subheader("Buyer Type Distribution")
    fig = px.pie(buyer_df, names="Type", values="Count", hole=0.55,
                 color_discrete_sequence=["#2A6496","#E8A838"])
    fig.update_layout(height=320, margin=dict(l=0,r=0,t=10,b=0),
                      paper_bgcolor="white")
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("Purchase Frequency Distribution")
    fig2 = px.histogram(
        purchase_counts[purchase_counts["order_count"] <= 10],
        x="order_count", color_discrete_sequence=["#2A6496"],
        labels={"order_count":"Number of Orders"},
    )
    fig2.update_layout(height=320, margin=dict(l=0,r=0,t=10,b=0),
                       paper_bgcolor="white", plot_bgcolor="white",
                       xaxis_title="Orders per Customer",
                       yaxis_title="Number of Customers")
    st.plotly_chart(fig2, use_container_width=True)

st.divider()

# ── CLV ───────────────────────────────────────────────────────────────────────
st.subheader("Customer Lifetime Value (CLV)")

delivered = master[master["order_status"] == "delivered"]
clv = (delivered
       .groupby("customer_unique_id")
       .agg(total_orders=("order_id","nunique"),
            total_spend=("order_value","sum"))
       .reset_index())
clv["avg_order_value"] = clv["total_spend"] / clv["total_orders"]
clv["clv"]             = clv["avg_order_value"] * clv["total_orders"]

cap = clv["clv"].quantile(0.95)
col3, col4, col5 = st.columns(3)
col3.metric("Median CLV",    f"R${clv['clv'].median():,.2f}")
col4.metric("Avg CLV",       f"R${clv['clv'].mean():,.2f}")
col5.metric("Top 5% CLV",    f"R${clv['clv'].quantile(0.95):,.2f}")

fig3 = px.histogram(clv[clv["clv"] <= cap], x="clv", nbins=60,
                    color_discrete_sequence=["#2A6496"],
                    labels={"clv":"Customer Lifetime Value (BRL)"})
median_clv = clv["clv"].median()
fig3.add_vline(x=median_clv, line_dash="dash", line_color="#E8A838",
               annotation_text=f"Median R${median_clv:,.0f}",
               annotation_position="top right")
fig3.update_layout(height=300, margin=dict(l=0,r=0,t=10,b=0),
                   paper_bgcolor="white", plot_bgcolor="white",
                   xaxis_tickprefix="R$", xaxis_tickformat=",.0f",
                   yaxis_title="Customers")
st.plotly_chart(fig3, use_container_width=True)

st.divider()

# ── Churn ─────────────────────────────────────────────────────────────────────
st.subheader("Churn Analysis (6-month window)")
st.caption("A customer is churned if their last purchase was more than 6 months before the dataset end date.")

dataset_end  = delivered["order_purchase_timestamp"].max()
churn_cutoff = dataset_end - pd.DateOffset(months=6)

last_buy = (delivered.groupby("customer_unique_id")["order_purchase_timestamp"]
            .max().reset_index(name="last_purchase"))
last_buy["status"] = last_buy["last_purchase"].apply(
    lambda d: "Churned" if d < churn_cutoff else "Active"
)

churn_summary = last_buy["status"].value_counts().reset_index()
churn_summary.columns = ["Status","Count"]

col6, col7 = st.columns(2)
with col6:
    fig4 = px.bar(churn_summary, x="Status", y="Count",
                  color="Status",
                  color_discrete_map={"Churned":"#C0392B","Active":"#27AE60"},
                  text="Count")
    fig4.update_traces(texttemplate="%{text:,}", textposition="outside")
    fig4.update_layout(height=320, showlegend=False,
                       margin=dict(l=0,r=0,t=10,b=0),
                       paper_bgcolor="white", plot_bgcolor="white",
                       yaxis_title="Customers")
    st.plotly_chart(fig4, use_container_width=True)

with col7:
    churn_rate = last_buy["status"].value_counts(normalize=True).mul(100).round(1)
    st.metric("Churn Rate",  f"{churn_rate.get('Churned',0):.1f}%")
    st.metric("Active Rate", f"{churn_rate.get('Active',0):.1f}%")
    st.metric("Dataset End Date",  str(dataset_end.date()))
    st.metric("Churn Cutoff Date", str(churn_cutoff.date()))
