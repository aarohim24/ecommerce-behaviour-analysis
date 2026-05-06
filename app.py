"""
app.py  —  Streamlit entry point for the Olist E-Commerce Analytics Dashboard.

Run locally:
    streamlit run app.py
"""
import streamlit as st

st.set_page_config(
    page_title="Olist Analytics Dashboard",
    page_icon="assets/favicon.png",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* Sidebar */
    [data-testid="stSidebar"] { background-color: #F5F7FA; }
    [data-testid="stSidebar"] h1 { color: #2A6496; }

    /* Metric cards */
    [data-testid="stMetric"] {
        background: #F5F7FA;
        border-radius: 10px;
        padding: 16px 20px;
        border-left: 4px solid #2A6496;
    }
    [data-testid="stMetricLabel"] { font-size: 0.80rem; color: #666; }
    [data-testid="stMetricValue"] { font-size: 1.4rem; font-weight: 700; color: #1A1A2E; }

    /* Headings */
    h1 { color: #1A1A2E; font-weight: 700; }
    h2, h3 { color: #2A6496; }

    /* Remove default top padding */
    .block-container { padding-top: 1.5rem; }
</style>
""", unsafe_allow_html=True)

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## Olist Analytics")
    st.markdown("**E-Commerce Customer Behavior Analysis**")
    st.divider()
    st.markdown("""
    **Dataset**
    Olist Brazilian E-Commerce
    100k+ real orders · 2016–2018

    **Pages**
    - Overview — KPIs & Funnel
    - Revenue — Categories & AOV
    - Delivery — Delays & CSAT
    - Customers — Loyalty & Churn
    - Cohort — Retention Heatmap
    - Pricing — Freight Impact
    """)
    st.divider()
    st.caption("Built by Aarohi Mathur")
    st.caption("Tools: Python · SQL · Streamlit")

# ── Landing content ───────────────────────────────────────────────────────────
st.title("E-Commerce Customer Behavior Analysis")
st.markdown(
    "A portfolio-grade analytics project simulating the work of a "
    "Data Analyst at a consumer e-commerce company. "
    "Use the **sidebar** to navigate between analysis sections."
)

st.divider()

col1, col2, col3 = st.columns(3)
col1.info("**Overview**\nKPI summary, order conversion funnel, payment methods")
col2.info("**Revenue**\nTop categories, AOV by state, worst-rated categories")
col3.info("**Delivery**\nDelay analysis, review score impact, delivery time")

col4, col5, col6 = st.columns(3)
col4.info("**Customers**\nRepeat vs one-time buyers, CLV, churn segmentation")
col5.info("**Cohort**\nMonthly retention heatmap over 6-month window")
col6.info("**Pricing**\nFreight-to-value ratio vs customer satisfaction")

st.divider()

st.subheader("Key Findings")
c1, c2 = st.columns(2)
with c1:
    st.markdown("""
    **97% fulfillment rate, 3% repeat purchase rate**
    Orders reach customers reliably, but almost no customer returns.
    The business is acquisition-dependent — a major CLV gap.

    **Delivery delay = direct CSAT loss**
    Orders late by 7+ days score 2.3–2.6 vs 4.3 for on-time orders.
    Logistics reliability is the strongest lever for review scores.
    """)
with c2:
    st.markdown("""
    **Top 5% of customers drive 30%+ of revenue**
    High CLV customers concentrate in Health & Beauty, Watches, Sports.
    A loyalty tier for this segment has an asymmetric payoff.

    **High freight ratios correlate with low satisfaction**
    Categories where shipping exceeds 40% of product value
    show systematically lower review scores across all regions.
    """)
