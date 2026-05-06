"""
pages/07_Churn_Prediction.py
-----------------------------
Churn prediction using a Random Forest classifier.
Features: recency, frequency, monetary value, avg review score,
          avg delivery delay, and customer state (encoded).
"""
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from src.data_loader import load_data, build_master

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import (roc_auc_score, classification_report,
                              confusion_matrix, roc_curve)
from sklearn.preprocessing import LabelEncoder

st.set_page_config(page_title="Churn Prediction | Olist Analytics", layout="wide")
st.title("Churn Prediction Model")
st.caption(
    "Random Forest classifier trained on RFM-based features to predict "
    "which customers are at risk of churning."
)

# ── Load data ─────────────────────────────────────────────────────────────────
dfs, is_sample = load_data()
master = build_master(dfs)

if is_sample:
    st.info("Running on sample dataset (12% of full data). Metrics are indicative.")

# ── Feature engineering ───────────────────────────────────────────────────────
@st.cache_data(show_spinner="Building features...")
def build_features(_master):
    df = _master[_master["order_status"] == "delivered"].copy()
    dataset_end  = df["order_purchase_timestamp"].max()
    churn_cutoff = dataset_end - pd.DateOffset(months=6)

    # RFM + behavioural features per customer
    feats = (
        df.groupby("customer_unique_id")
        .agg(
            recency_days       = ("order_purchase_timestamp",
                                  lambda x: (dataset_end - x.max()).days),
            frequency          = ("order_id",           "nunique"),
            monetary           = ("order_value",        "sum"),
            avg_order_value    = ("order_value",        "mean"),
            avg_review_score   = ("review_score",       "mean"),
            avg_delivery_delay = ("delivery_delay_days","mean"),
            customer_state     = ("customer_state",     "first"),
            last_purchase      = ("order_purchase_timestamp", "max"),
        )
        .reset_index()
    )

    # Label: churned = last purchase before cutoff
    feats["is_churned"] = (feats["last_purchase"] < churn_cutoff).astype(int)

    # Encode state
    le = LabelEncoder()
    feats["state_enc"] = le.fit_transform(feats["customer_state"].fillna("Unknown"))

    feats = feats.dropna(subset=["avg_review_score", "avg_delivery_delay"])
    return feats, le

feats, le = build_features(master)

FEATURE_COLS = ["recency_days","frequency","monetary","avg_order_value",
                "avg_review_score","avg_delivery_delay","state_enc"]
FEATURE_LABELS = {
    "recency_days":       "Recency (days since last order)",
    "frequency":          "Frequency (number of orders)",
    "monetary":           "Monetary (total spend, BRL)",
    "avg_order_value":    "Avg Order Value (BRL)",
    "avg_review_score":   "Avg Review Score",
    "avg_delivery_delay": "Avg Delivery Delay (days)",
    "state_enc":          "Customer State (encoded)",
}

X = feats[FEATURE_COLS]
y = feats["is_churned"]

# ── Model training ────────────────────────────────────────────────────────────
@st.cache_data(show_spinner="Training model...")
def train_model(_X, _y):
    X_train, X_test, y_train, y_test = train_test_split(
        _X, _y, test_size=0.2, random_state=42, stratify=_y
    )
    model = RandomForestClassifier(
        n_estimators=200, max_depth=8, min_samples_leaf=5,
        class_weight="balanced", random_state=42, n_jobs=-1
    )
    model.fit(X_train, y_train)
    y_prob = model.predict_proba(X_test)[:, 1]
    y_pred = (y_prob >= 0.5).astype(int)
    auc    = roc_auc_score(y_test, y_prob)
    fpr, tpr, _ = roc_curve(y_test, y_prob)
    cm     = confusion_matrix(y_test, y_pred)
    report = classification_report(y_test, y_pred, output_dict=True)
    return model, auc, fpr, tpr, cm, report, X_test, y_test, y_prob

model, auc, fpr, tpr, cm, report, X_test, y_test, y_prob = train_model(X, y)

# ── Model metrics row ─────────────────────────────────────────────────────────
st.subheader("Model Performance")
m1, m2, m3, m4 = st.columns(4)
m1.metric("ROC-AUC",    f"{auc:.3f}")
m2.metric("Precision",  f"{report['1']['precision']:.3f}")
m3.metric("Recall",     f"{report['1']['recall']:.3f}")
m4.metric("F1 Score",   f"{report['1']['f1-score']:.3f}")

st.divider()

col1, col2 = st.columns(2)

# ── ROC Curve ─────────────────────────────────────────────────────────────────
with col1:
    st.subheader("ROC Curve")
    fig_roc = go.Figure()
    fig_roc.add_trace(go.Scatter(
        x=fpr, y=tpr, mode="lines",
        line=dict(color="#2A6496", width=2.5),
        name=f"AUC = {auc:.3f}"
    ))
    fig_roc.add_trace(go.Scatter(
        x=[0,1], y=[0,1], mode="lines",
        line=dict(color="#CBD5E0", dash="dash", width=1),
        name="Random baseline", showlegend=True
    ))
    fig_roc.update_layout(
        height=360,
        xaxis_title="False Positive Rate",
        yaxis_title="True Positive Rate",
        margin=dict(l=0, r=0, t=10, b=0),
        paper_bgcolor="white", plot_bgcolor="#FAFAFA",
        legend=dict(x=0.55, y=0.1)
    )
    st.plotly_chart(fig_roc, use_container_width=True)

# ── Confusion Matrix ───────────────────────────────────────────────────────────
with col2:
    st.subheader("Confusion Matrix")
    cm_labels = ["Active", "Churned"]
    fig_cm = go.Figure(go.Heatmap(
        z=cm,
        x=cm_labels, y=cm_labels,
        text=[[str(v) for v in row] for row in cm],
        texttemplate="%{text}",
        colorscale="Blues",
        showscale=False,
    ))
    fig_cm.update_layout(
        height=360,
        xaxis_title="Predicted",
        yaxis_title="Actual",
        margin=dict(l=0, r=0, t=10, b=0),
        paper_bgcolor="white"
    )
    st.plotly_chart(fig_cm, use_container_width=True)

st.divider()

# ── Feature importance ────────────────────────────────────────────────────────
st.subheader("Feature Importance")
importance_df = (
    pd.DataFrame({
        "feature":    FEATURE_COLS,
        "importance": model.feature_importances_,
        "label":      [FEATURE_LABELS[f] for f in FEATURE_COLS],
    })
    .sort_values("importance")
)
fig_imp = px.bar(
    importance_df, x="importance", y="label", orientation="h",
    color="importance", color_continuous_scale="Blues",
    labels={"importance": "Importance Score", "label": "Feature"},
)
fig_imp.update_layout(
    height=340, coloraxis_showscale=False,
    margin=dict(l=0, r=0, t=10, b=0),
    paper_bgcolor="white", plot_bgcolor="white",
)
st.plotly_chart(fig_imp, use_container_width=True)

st.caption(
    "Recency dominates: how recently a customer purchased is the strongest signal "
    "of whether they will return. Monetary value and delivery delay are secondary drivers."
)

st.divider()

# ── High-risk customers ────────────────────────────────────────────────────────
st.subheader("Top At-Risk Customers")
st.caption("Customers with the highest predicted churn probability, ranked by risk.")

threshold = st.slider("Churn probability threshold", 0.50, 0.95, 0.70, 0.05)

all_probs = model.predict_proba(X)[:, 1]
feats["churn_probability"] = all_probs
feats["risk_flag"]         = (all_probs >= threshold).map({True: "High Risk", False: "Active"})

high_risk = (
    feats[feats["churn_probability"] >= threshold]
    .sort_values("churn_probability", ascending=False)
    .head(20)[["customer_state", "recency_days", "frequency",
               "monetary", "avg_review_score", "churn_probability"]]
    .rename(columns={
        "customer_state":    "State",
        "recency_days":      "Days Since Last Order",
        "frequency":         "Orders",
        "monetary":          "Total Spend (BRL)",
        "avg_review_score":  "Avg Review Score",
        "churn_probability": "Churn Probability",
    })
    .reset_index(drop=True)
)
high_risk.index += 1
high_risk["Total Spend (BRL)"]    = high_risk["Total Spend (BRL)"].map("R${:,.2f}".format)
high_risk["Churn Probability"]    = high_risk["Churn Probability"].map("{:.1%}".format)
high_risk["Avg Review Score"]     = high_risk["Avg Review Score"].map("{:.2f}".format)

st.dataframe(high_risk, use_container_width=True)

# ── Distribution of predicted probabilities ────────────────────────────────────
st.subheader("Churn Probability Distribution")
fig_dist = px.histogram(
    feats, x="churn_probability", nbins=50,
    color_discrete_sequence=["#2A6496"],
    labels={"churn_probability": "Predicted Churn Probability"},
)
fig_dist.add_vline(x=threshold, line_dash="dash", line_color="#E8A838",
                   annotation_text=f"Threshold: {threshold:.0%}",
                   annotation_position="top right")
fig_dist.update_layout(
    height=300,
    margin=dict(l=0, r=0, t=10, b=0),
    paper_bgcolor="white", plot_bgcolor="white",
    yaxis_title="Number of Customers",
)
st.plotly_chart(fig_dist, use_container_width=True)
