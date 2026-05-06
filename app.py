"""
app.py  —  E-Commerce Customer Behavior Analysis Dashboard
          Built on the Olist Brazilian E-Commerce dataset (2016–2018)
"""
import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from src.data_loader import load_data, build_master

st.set_page_config(
    page_title="Olist Customer Analytics",
    page_icon="assets/favicon.png",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Global CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

/* ── Layout ── */
.block-container { padding: 2rem 3rem 3rem 3rem; max-width: 1200px; }
[data-testid="stSidebar"] { background-color: #0F1923; }
[data-testid="stSidebar"] * { color: #CBD5E0 !important; }
[data-testid="stSidebar"] .sidebar-divider { border-color: #2D3748; }
section[data-testid="stSidebarNav"] a { border-radius: 6px; padding: 6px 10px; }
section[data-testid="stSidebarNav"] a:hover { background: #1A2940; }

/* ── Hero section ── */
.hero-wrapper {
    background: linear-gradient(135deg, #0F1923 0%, #1A2F45 60%, #0F2840 100%);
    border-radius: 16px;
    padding: 52px 56px;
    margin-bottom: 32px;
    position: relative;
    overflow: hidden;
}
.hero-wrapper::before {
    content: '';
    position: absolute;
    top: -60px; right: -60px;
    width: 280px; height: 280px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(42,100,150,0.25) 0%, transparent 70%);
}
.hero-eyebrow {
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.14em;
    color: #5BA3D9;
    text-transform: uppercase;
    margin-bottom: 14px;
}
.hero-title {
    font-size: 2.4rem;
    font-weight: 700;
    color: #F7FAFC;
    line-height: 1.2;
    margin-bottom: 16px;
}
.hero-subtitle {
    font-size: 1.0rem;
    font-weight: 400;
    color: #A0AEC0;
    line-height: 1.7;
    max-width: 640px;
    margin-bottom: 28px;
}
.hero-tags { display: flex; gap: 10px; flex-wrap: wrap; }
.hero-tag {
    background: rgba(91,163,217,0.12);
    border: 1px solid rgba(91,163,217,0.3);
    color: #5BA3D9;
    font-size: 0.75rem;
    font-weight: 500;
    padding: 4px 12px;
    border-radius: 20px;
}

/* ── KPI cards ── */
.kpi-grid { display: flex; gap: 16px; margin-bottom: 32px; flex-wrap: wrap; }
.kpi-card {
    flex: 1;
    min-width: 150px;
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
    padding: 20px 22px;
    border-top: 3px solid #2A6496;
}
.kpi-label { font-size: 0.72rem; font-weight: 600; color: #718096;
             text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 6px; }
.kpi-value { font-size: 1.6rem; font-weight: 700; color: #1A202C; line-height: 1; }
.kpi-sub   { font-size: 0.73rem; color: #A0AEC0; margin-top: 4px; }

/* ── Section heading ── */
.section-heading {
    font-size: 1.05rem;
    font-weight: 600;
    color: #1A202C;
    margin: 32px 0 16px 0;
    padding-bottom: 8px;
    border-bottom: 1px solid #E2E8F0;
}

/* ── Nav cards ── */
.nav-grid { display: flex; gap: 14px; flex-wrap: wrap; margin-bottom: 32px; }
.nav-card {
    flex: 1;
    min-width: 160px;
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
    padding: 20px 18px;
    transition: border-color 0.2s;
}
.nav-card:hover { border-color: #2A6496; }
.nav-icon  { font-size: 1.4rem; margin-bottom: 8px; }
.nav-title { font-size: 0.85rem; font-weight: 600; color: #1A202C; margin-bottom: 4px; }
.nav-desc  { font-size: 0.75rem; color: #718096; line-height: 1.5; }

/* ── Findings ── */
.finding-card {
    background: #F7FAFC;
    border-left: 3px solid #2A6496;
    border-radius: 0 10px 10px 0;
    padding: 16px 20px;
    margin-bottom: 12px;
}
.finding-title { font-size: 0.85rem; font-weight: 600; color: #1A202C; margin-bottom: 4px; }
.finding-body  { font-size: 0.80rem; color: #4A5568; line-height: 1.6; }

/* ── Dataset table ── */
.dataset-row {
    display: flex; justify-content: space-between; align-items: center;
    padding: 9px 0; border-bottom: 1px solid #EDF2F7; font-size: 0.82rem;
}
.dataset-name { font-weight: 500; color: #1A202C; }
.dataset-size { color: #718096; }
</style>
""", unsafe_allow_html=True)

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='padding:16px 8px 8px 8px'>
        <div style='font-size:0.65rem;letter-spacing:0.12em;text-transform:uppercase;
                    color:#4A6FA5;font-weight:600;margin-bottom:4px'>Analytics</div>
        <div style='font-size:1.1rem;font-weight:700;color:#F7FAFC;line-height:1.3'>
            Olist Customer<br>Intelligence
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.divider()
    st.markdown("""
    <div style='font-size:0.72rem;color:#718096;padding:4px 8px 16px 8px;line-height:1.7'>
        <b style='color:#A0AEC0'>Dataset</b><br>
        Olist E-Commerce · Brazil<br>
        100k+ orders · 2016 – 2018<br><br>
        <b style='color:#A0AEC0'>Stack</b><br>
        Python · pandas · SQL<br>
        Streamlit · Plotly
    </div>
    """, unsafe_allow_html=True)
    st.divider()
    st.markdown("""
    <div style='font-size:0.72rem;color:#718096;padding:4px 8px;line-height:1.7'>
        <b style='color:#A0AEC0'>Aarohi Mathur</b><br>
        Data Analyst<br>
        <a href='https://github.com/aarohim24/ecommerce-behaviour-analysis'
           style='color:#5BA3D9;text-decoration:none'>GitHub Repository</a>
    </div>
    """, unsafe_allow_html=True)

# ── Load data ─────────────────────────────────────────────────────────────────
dfs, is_sample = load_data()
master = build_master(dfs)
orders = dfs["orders"]
deliv  = master[master["order_status"] == "delivered"]

# ── Hero ───────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero-wrapper">
    <div class="hero-eyebrow">Consumer E-Commerce Intelligence</div>
    <div class="hero-title">E-Commerce Customer<br>Behavior Analysis</div>
    <div class="hero-subtitle">
        An end-to-end analytical study of customer acquisition, retention, 
        delivery performance, and revenue drivers across 100,000+ real 
        transactions on Brazil's largest e-commerce marketplace.
    </div>
    <div class="hero-tags">
        <span class="hero-tag">Cohort Retention</span>
        <span class="hero-tag">Customer Lifetime Value</span>
        <span class="hero-tag">Churn Analysis</span>
        <span class="hero-tag">Delivery Intelligence</span>
        <span class="hero-tag">Revenue Attribution</span>
        <span class="hero-tag">SQL + Python</span>
    </div>
</div>
""", unsafe_allow_html=True)

# ── KPI row ─────────────────────────────────────────────────────────────────────
total_orders   = len(orders)
delivered_ct   = len(deliv)
aov            = deliv["order_value"].mean()
avg_score      = master["review_score"].mean()
unique_cust    = master["customer_unique_id"].nunique()

st.markdown(f"""
<div class="kpi-grid">
    <div class="kpi-card">
        <div class="kpi-label">Total Orders</div>
        <div class="kpi-value">{total_orders:,}</div>
        <div class="kpi-sub">All statuses</div>
    </div>
    <div class="kpi-card">
        <div class="kpi-label">Delivered</div>
        <div class="kpi-value">{delivered_ct:,}</div>
        <div class="kpi-sub">{delivered_ct/total_orders*100:.1f}% fulfillment rate</div>
    </div>
    <div class="kpi-card">
        <div class="kpi-label">Avg Order Value</div>
        <div class="kpi-value">R${aov:,.0f}</div>
        <div class="kpi-sub">Delivered orders</div>
    </div>
    <div class="kpi-card">
        <div class="kpi-label">Avg Review Score</div>
        <div class="kpi-value">{avg_score:.2f}</div>
        <div class="kpi-sub">Out of 5.0</div>
    </div>
    <div class="kpi-card">
        <div class="kpi-label">Unique Customers</div>
        <div class="kpi-value">{unique_cust:,}</div>
        <div class="kpi-sub">Across all states</div>
    </div>
</div>
""", unsafe_allow_html=True)

# ── Navigation guide ────────────────────────────────────────────────────────────
st.markdown('<div class="section-heading">Analysis Modules</div>', unsafe_allow_html=True)
st.markdown("""
<div class="nav-grid">
    <div class="nav-card">
        <div class="nav-icon">&#x25A0;</div>
        <div class="nav-title">Overview</div>
        <div class="nav-desc">Conversion funnel, order status, payment method mix</div>
    </div>
    <div class="nav-card">
        <div class="nav-icon">&#x25A0;</div>
        <div class="nav-title">Revenue</div>
        <div class="nav-desc">Top categories by GMV, AOV by state, lowest-rated segments</div>
    </div>
    <div class="nav-card">
        <div class="nav-icon">&#x25A0;</div>
        <div class="nav-title">Delivery</div>
        <div class="nav-desc">Delay distribution, CSAT impact, delivery time benchmarks</div>
    </div>
    <div class="nav-card">
        <div class="nav-icon">&#x25A0;</div>
        <div class="nav-title">Customers</div>
        <div class="nav-desc">Repeat purchase rate, CLV distribution, churn segmentation</div>
    </div>
    <div class="nav-card">
        <div class="nav-icon">&#x25A0;</div>
        <div class="nav-title">Cohort</div>
        <div class="nav-desc">Monthly retention heatmap over a 6-month tracking window</div>
    </div>
    <div class="nav-card">
        <div class="nav-icon">&#x25A0;</div>
        <div class="nav-title">Pricing</div>
        <div class="nav-desc">Freight-to-value ratio as a proxy for pricing pressure on CSAT</div>
    </div>
</div>
""", unsafe_allow_html=True)

# ── Key findings ────────────────────────────────────────────────────────────────
st.markdown('<div class="section-heading">Key Findings</div>', unsafe_allow_html=True)

col1, col2 = st.columns(2)
with col1:
    st.markdown("""
    <div class="finding-card">
        <div class="finding-title">Strong Fulfillment, Weak Retention</div>
        <div class="finding-body">Over 97% of orders reach the customer successfully.
        Yet fewer than 3% of customers make a repeat purchase — the business runs almost
        entirely on new acquisition, compressing long-term CLV.</div>
    </div>
    <div class="finding-card">
        <div class="finding-title">Delivery Delay is the Primary CSAT Driver</div>
        <div class="finding-body">Orders arriving more than 7 days late receive an average
        review score of 2.4 vs 4.3 for on-time deliveries. No other factor in the dataset
        explains as much variance in customer satisfaction.</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="finding-card">
        <div class="finding-title">Revenue is Highly Concentrated</div>
        <div class="finding-body">Health & Beauty, Watches & Gifts, and Sports & Leisure
        account for a disproportionate share of GMV. The top 5% of customers by CLV
        contribute over 30% of total revenue.</div>
    </div>
    <div class="finding-card">
        <div class="finding-title">Freight Cost Erodes Perceived Value</div>
        <div class="finding-body">Categories where freight exceeds 40% of product price
        show systematically lower review scores. Customers conflate shipping cost with
        product value — a pricing and logistics design problem.</div>
    </div>
    """, unsafe_allow_html=True)

# ── Dataset reference ────────────────────────────────────────────────────────────
st.markdown('<div class="section-heading">Dataset Reference</div>', unsafe_allow_html=True)
col3, col4 = st.columns(2)
with col3:
    files = [
        ("olist_orders_dataset.csv",            f"{len(dfs['orders']):,} rows"),
        ("olist_customers_dataset.csv",          f"{len(dfs['customers']):,} rows"),
        ("olist_order_items_dataset.csv",        f"{len(dfs['order_items']):,} rows"),
        ("olist_order_payments_dataset.csv",     f"{len(dfs['order_payments']):,} rows"),
        ("olist_order_reviews_dataset.csv",      f"{len(dfs['order_reviews']):,} rows"),
    ]
    for name, size in files:
        st.markdown(f"""
        <div class="dataset-row">
            <span class="dataset-name">{name}</span>
            <span class="dataset-size">{size}</span>
        </div>""", unsafe_allow_html=True)

with col4:
    files2 = [
        ("olist_products_dataset.csv",           f"{len(dfs['products']):,} rows"),
        ("olist_sellers_dataset.csv",            f"{len(dfs['sellers']):,} rows"),
        ("olist_geolocation_dataset.csv",        f"{len(dfs['geolocation']):,} rows"),
        ("product_category_name_translation.csv",f"{len(dfs['category_translation']):,} rows"),
    ]
    for name, size in files2:
        st.markdown(f"""
        <div class="dataset-row">
            <span class="dataset-name">{name}</span>
            <span class="dataset-size">{size}</span>
        </div>""", unsafe_allow_html=True)
