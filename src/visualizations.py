"""
visualizations.py
-----------------
Reusable, consistently-styled plotting functions for the Olist project.

Design system
-------------
- Palette   : Muted blue-grey primary, amber accent
- Font      : DejaVu Sans (matplotlib default, no external dependency)
- Theme     : Light, minimal, clean grid lines only on y-axis
- Figure DPI: 150 (notebook-friendly, high-quality exports)
"""

import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns
import pandas as pd
import numpy as np

# ---------------------------------------------------------------------------
# Global style
# ---------------------------------------------------------------------------

PALETTE_PRIMARY = "#2A6496"
PALETTE_ACCENT  = "#E8A838"
PALETTE_NEG     = "#C0392B"
PALETTE_POS     = "#27AE60"
PALETTE_GREY    = "#7F8C8D"

SEQ_PALETTE   = "Blues_d"
DIV_PALETTE   = "RdYlGn"

def apply_global_style():
    """Apply a clean, minimal matplotlib style."""
    plt.rcParams.update({
        "figure.dpi":           150,
        "figure.facecolor":     "white",
        "axes.facecolor":       "white",
        "axes.edgecolor":       "#CCCCCC",
        "axes.linewidth":       0.8,
        "axes.spines.top":      False,
        "axes.spines.right":    False,
        "axes.grid":            True,
        "axes.grid.axis":       "y",
        "grid.color":           "#EBEBEB",
        "grid.linewidth":       0.6,
        "xtick.color":          "#444444",
        "ytick.color":          "#444444",
        "font.size":            11,
        "axes.titlesize":       13,
        "axes.titleweight":     "bold",
        "axes.labelsize":       11,
        "legend.frameon":       False,
        "legend.fontsize":      10,
    })

apply_global_style()


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

def _save_or_show(fig, path: str | None):
    plt.tight_layout()
    if path:
        fig.savefig(path, bbox_inches="tight", dpi=150)
    plt.show()


# ---------------------------------------------------------------------------
# Plot 1: Funnel chart
# ---------------------------------------------------------------------------

def plot_funnel(funnel_df: pd.DataFrame, save_path: str | None = None):
    """
    Bar chart showing order count and drop-off at each funnel stage.

    Parameters
    ----------
    funnel_df : pd.DataFrame
        Columns: stage (str), count (int), pct (float 0-100)
    """
    fig, ax = plt.subplots(figsize=(8, 4))
    bars = ax.barh(funnel_df["stage"], funnel_df["count"],
                   color=PALETTE_PRIMARY, height=0.55)

    # Annotate bars with percentage
    for bar, pct in zip(bars, funnel_df["pct"]):
        ax.text(bar.get_width() + funnel_df["count"].max() * 0.01,
                bar.get_y() + bar.get_height() / 2,
                f"{pct:.1f}%", va="center", fontsize=10, color=PALETTE_GREY)

    ax.invert_yaxis()
    ax.set_xlabel("Number of Orders")
    ax.set_title("Order Conversion Funnel")
    ax.xaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f"{x:,.0f}"))
    _save_or_show(fig, save_path)


# ---------------------------------------------------------------------------
# Plot 2: Revenue by category (horizontal bar)
# ---------------------------------------------------------------------------

def plot_revenue_by_category(revenue_df: pd.DataFrame,
                              top_n: int = 12,
                              save_path: str | None = None):
    df = revenue_df.head(top_n).sort_values("total_revenue")
    colors = [PALETTE_ACCENT if i == len(df) - 1 else PALETTE_PRIMARY
              for i in range(len(df))]

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(df["category"], df["total_revenue"] / 1_000, color=colors, height=0.6)
    ax.set_xlabel("Total Revenue (BRL thousands)")
    ax.set_title(f"Top {top_n} Product Categories by Revenue")
    ax.xaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f"R${x:,.0f}k"))
    _save_or_show(fig, save_path)


# ---------------------------------------------------------------------------
# Plot 3: AOV by state (color-encoded bar)
# ---------------------------------------------------------------------------

def plot_aov_by_state(aov_df: pd.DataFrame, save_path: str | None = None):
    df = aov_df.sort_values("aov", ascending=False).head(20)
    palette = sns.color_palette("Blues_r", len(df))

    fig, ax = plt.subplots(figsize=(10, 4))
    ax.bar(df["state"], df["aov"], color=palette, width=0.65)
    ax.set_xlabel("Customer State")
    ax.set_ylabel("Average Order Value (BRL)")
    ax.set_title("Average Order Value by Customer State")
    ax.yaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f"R${x:,.0f}"))
    _save_or_show(fig, save_path)


# ---------------------------------------------------------------------------
# Plot 4: Repeat vs one-time buyers (donut chart)
# ---------------------------------------------------------------------------

def plot_buyer_type(buyer_df: pd.DataFrame, save_path: str | None = None):
    labels  = buyer_df["buyer_type"].str.replace("_", " ").str.title()
    values  = buyer_df["customer_count"]
    colors  = [PALETTE_PRIMARY, PALETTE_ACCENT]

    fig, ax = plt.subplots(figsize=(5, 5))
    wedges, texts, autotexts = ax.pie(
        values, labels=labels, colors=colors,
        autopct="%1.1f%%", startangle=140,
        wedgeprops={"width": 0.55}  # donut
    )
    for t in autotexts:
        t.set_fontsize(11)
    ax.set_title("Buyer Type Distribution")
    _save_or_show(fig, save_path)


# ---------------------------------------------------------------------------
# Plot 5: Delivery delay vs review score
# ---------------------------------------------------------------------------

def plot_delay_vs_review(delay_df: pd.DataFrame, save_path: str | None = None):
    order_map = [
        "Early (>10 days)", "Early (1-10 days)", "On time",
        "Late (1-7 days)", "Late (8-14 days)", "Late (>14 days)"
    ]
    df = delay_df.set_index("delay_bucket").reindex(order_map).reset_index()

    colors = [PALETTE_POS if "Early" in b or b == "On time" else PALETTE_NEG
              for b in df["delay_bucket"]]

    fig, ax = plt.subplots(figsize=(9, 4))
    ax.bar(df["delay_bucket"], df["avg_review_score"], color=colors, width=0.6)
    ax.set_xlabel("Delivery Delay Bucket")
    ax.set_ylabel("Average Review Score")
    ax.set_ylim(0, 5.5)
    ax.set_title("Average Review Score by Delivery Delay")
    ax.tick_params(axis="x", rotation=20)
    _save_or_show(fig, save_path)


# ---------------------------------------------------------------------------
# Plot 6: Cohort retention heatmap
# ---------------------------------------------------------------------------

def plot_retention_heatmap(retention: pd.DataFrame, save_path: str | None = None):
    fig, ax = plt.subplots(figsize=(11, 7))
    sns.heatmap(
        retention,
        annot=True,
        fmt=".0%",
        cmap="Blues",
        linewidths=0.4,
        linecolor="#EEEEEE",
        ax=ax,
        vmin=0, vmax=0.15,
        cbar_kws={"label": "Retention Rate"},
    )
    ax.set_title("Monthly Cohort Retention Heatmap (6-Month Window)")
    ax.set_xlabel("Period (months since first purchase)")
    ax.set_ylabel("Cohort Month")
    ax.tick_params(axis="y", rotation=0)
    _save_or_show(fig, save_path)


# ---------------------------------------------------------------------------
# Plot 7: CLV distribution
# ---------------------------------------------------------------------------

def plot_clv_distribution(clv_df: pd.DataFrame, save_path: str | None = None):
    cap = clv_df["clv"].quantile(0.95)
    data = clv_df[clv_df["clv"] <= cap]["clv"]

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.hist(data, bins=50, color=PALETTE_PRIMARY, edgecolor="white", linewidth=0.4)
    ax.axvline(data.median(), color=PALETTE_ACCENT, linestyle="--",
               linewidth=1.5, label=f"Median CLV: R${data.median():,.2f}")
    ax.set_xlabel("Customer Lifetime Value (BRL)")
    ax.set_ylabel("Number of Customers")
    ax.set_title("CLV Distribution (capped at 95th percentile)")
    ax.legend()
    ax.xaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f"R${x:,.0f}"))
    _save_or_show(fig, save_path)


# ---------------------------------------------------------------------------
# Plot 8: Churn vs active (bar)
# ---------------------------------------------------------------------------

def plot_churn(churn_df: pd.DataFrame, save_path: str | None = None):
    summary = churn_df["is_churned"].value_counts().reset_index()
    summary.columns = ["is_churned", "count"]
    summary["label"] = summary["is_churned"].map({True: "Churned", False: "Active"})
    summary["color"] = summary["is_churned"].map({True: PALETTE_NEG, False: PALETTE_POS})

    fig, ax = plt.subplots(figsize=(5, 4))
    ax.bar(summary["label"], summary["count"], color=summary["color"], width=0.5)
    ax.set_ylabel("Number of Customers")
    ax.set_title("Customer Churn Status\n(No purchase in last 6 months = Churned)")
    ax.yaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f"{x:,.0f}"))
    _save_or_show(fig, save_path)


# ---------------------------------------------------------------------------
# Plot 9: Freight ratio vs review score scatter
# ---------------------------------------------------------------------------

def plot_freight_vs_review(df: pd.DataFrame, save_path: str | None = None):
    sample = df.sample(min(5000, len(df)), random_state=42)

    fig, ax = plt.subplots(figsize=(8, 5))
    sc = ax.scatter(
        sample["freight_ratio_capped"],
        sample["review_score"],
        alpha=0.25, s=14,
        c=sample["review_score"],
        cmap="RdYlGn", vmin=1, vmax=5
    )
    plt.colorbar(sc, ax=ax, label="Review Score")
    ax.set_xlabel("Freight-to-Product Value Ratio")
    ax.set_ylabel("Review Score")
    ax.set_title("Pricing Pressure vs Customer Satisfaction\n(Freight Ratio as Proxy)")
    _save_or_show(fig, save_path)
