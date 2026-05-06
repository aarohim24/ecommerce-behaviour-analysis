"""
pages/02_Revenue.py  —  Revenue by category and AOV by state.
"""
import streamlit as st
import plotly.express as px
import pandas as pd
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from src.data_loader import load_data, build_master

st.set_page_config(page_title="Revenue | Olist Analytics", layout="wide")
st.title("Revenue Analysis")
st.caption("Top product categories by revenue and average order value by customer state")

dfs, is_sample = load_data()
master = build_master(dfs)

# ── Revenue by category ───────────────────────────────────────────────────────
st.subheader("Top Product Categories by Revenue")

items = dfs["order_items"]
prods = dfs["products"]
cats  = dfs["category_translation"]

rev = (items
    .merge(prods[["product_id","product_category_name"]], on="product_id")
    .merge(cats, on="product_category_name", how="left")
    .assign(category=lambda d: d["product_category_name_english"]
            .fillna(d["product_category_name"]).fillna("Unknown"))
    .groupby("category")["price"].sum()
    .reset_index(name="total_revenue")
    .sort_values("total_revenue", ascending=False)
)

top_n = st.slider("Number of categories", 5, 20, 12)
fig = px.bar(rev.head(top_n).sort_values("total_revenue"),
             x="total_revenue", y="category", orientation="h",
             color="total_revenue", color_continuous_scale="Blues",
             labels={"total_revenue":"Revenue (BRL)","category":"Category"})
fig.update_layout(height=420, coloraxis_showscale=False,
                  margin=dict(l=0,r=0,t=10,b=0),
                  paper_bgcolor="white", plot_bgcolor="white")
fig.update_xaxes(tickprefix="R$", tickformat=",.0f")
st.plotly_chart(fig, use_container_width=True)

st.divider()

col1, col2 = st.columns(2)

# ── AOV by state ──────────────────────────────────────────────────────────────
with col1:
    st.subheader("Average Order Value by State")
    aov = (master[master["order_status"]=="delivered"]
           .groupby("customer_state")["order_value"].mean()
           .reset_index(name="aov")
           .sort_values("aov", ascending=False))
    fig2 = px.bar(aov, x="customer_state", y="aov",
                  color="aov", color_continuous_scale="Blues",
                  labels={"customer_state":"State","aov":"Avg Order Value (BRL)"})
    fig2.update_layout(height=380, coloraxis_showscale=False,
                       margin=dict(l=0,r=0,t=10,b=0),
                       paper_bgcolor="white", plot_bgcolor="white")
    fig2.update_yaxes(tickprefix="R$", tickformat=",.0f")
    st.plotly_chart(fig2, use_container_width=True)

# ── Worst-rated categories ────────────────────────────────────────────────────
with col2:
    st.subheader("Categories by Avg Review Score")
    reviews = dfs["order_reviews"]
    cat_score = (items
        .merge(prods[["product_id","product_category_name"]], on="product_id")
        .merge(cats, on="product_category_name", how="left")
        .assign(category=lambda d: d["product_category_name_english"]
                .fillna(d["product_category_name"]).fillna("Unknown"))
        .merge(reviews[["order_id","review_score"]], on="order_id", how="left")
        .groupby("category")
        .filter(lambda g: len(g) >= 50)
        .groupby("category")["review_score"].mean()
        .reset_index(name="avg_score")
        .sort_values("avg_score")
    )
    fig3 = px.bar(cat_score.head(12),
                  x="avg_score", y="category", orientation="h",
                  color="avg_score",
                  color_continuous_scale=["#C0392B","#F39C12","#27AE60"],
                  range_color=[1,5],
                  labels={"avg_score":"Avg Review Score","category":"Category"})
    fig3.update_layout(height=380, coloraxis_showscale=False,
                       margin=dict(l=0,r=0,t=10,b=0),
                       paper_bgcolor="white", plot_bgcolor="white")
    fig3.update_xaxes(range=[0,5])
    st.plotly_chart(fig3, use_container_width=True)
