import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

MONTH_ORDER = [
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
]

# --------------------------------------------------
# Page Config
# --------------------------------------------------
st.set_page_config(
    page_title="P&L Performance Dashboard",
    layout="wide",
)

# --------------------------------------------------
# Data Load & Metrics
# --------------------------------------------------
@st.cache_data
def load_data():
    df = pd.read_excel("Sheet_P&L.xlsx")
    df["Month"] = pd.Categorical(df["Month"], categories=MONTH_ORDER, ordered=True)
    return df.sort_values("Month").reset_index(drop=True)


def add_metrics(df):
    df = df.copy()

    df["Revenue Variance (₹)"] = df["Actual Revenue"] - df["Budget Revenue"]
    df["Revenue Variance (%)"] = df["Revenue Variance (₹)"] / df["Budget Revenue"] * 100

    df["COGS Variance (₹)"] = df["Actual COGS"] - df["Budget COGS"]
    df["COGS Variance (%)"] = df["COGS Variance (₹)"] / df["Budget COGS"] * 100

    df["Budget Gross Margin"] = df["Budget Revenue"] - df["Budget COGS"]
    df["Actual Gross Margin"] = df["Actual Revenue"] - df["Actual COGS"]

    df["GM Variance (₹)"] = df["Actual Gross Margin"] - df["Budget Gross Margin"]
    df["GM Variance (%)"] = df["GM Variance (₹)"] / df["Budget Gross Margin"] * 100

    df["Budget GM %"] = df["Budget Gross Margin"] / df["Budget Revenue"] * 100
    df["Actual GM %"] = df["Actual Gross Margin"] / df["Actual Revenue"] * 100
    df["GM % Gap (bps)"] = (df["Actual GM %"] - df["Budget GM %"]) * 100

    df["Budget COGS %"] = df["Budget COGS"] / df["Budget Revenue"] * 100
    df["Actual COGS %"] = df["Actual COGS"] / df["Actual Revenue"] * 100
    df["Cost Efficiency Gap (%)"] = df["Actual COGS %"] - df["Budget COGS %"]

    df["Revenue Beat/Miss"] = np.where(
        df["Actual Revenue"] >= df["Budget Revenue"], "Beat", "Miss"
    )
    df["Margin Beat/Miss"] = np.where(
        df["Actual GM %"] >= df["Budget GM %"], "Beat", "Miss"
    )
    df["Double Miss"] = (df["Revenue Beat/Miss"] == "Miss") & (
        df["Margin Beat/Miss"] == "Miss"
    )

    df["YTD Budget Revenue"] = df["Budget Revenue"].cumsum()
    df["YTD Actual Revenue"] = df["Actual Revenue"].cumsum()
    df["YTD Revenue Variance (₹)"] = df["YTD Actual Revenue"] - df["YTD Budget Revenue"]
    df["YTD Achievement %"] = df["YTD Actual Revenue"] / df["YTD Budget Revenue"] * 100

    return df


df = add_metrics(load_data())

# --------------------------------------------------
# Sidebar Filters
# --------------------------------------------------
st.sidebar.title("Filters")
selected_months = st.sidebar.multiselect(
    "Select Month(s)",
    MONTH_ORDER,
    default=MONTH_ORDER,
)

df = df[df["Month"].isin(selected_months)].copy()
df = df.sort_values("Month").reset_index(drop=True)

if df.empty:
    st.warning("No data for the selected months.")
    st.stop()

# Recalculate YTD on filtered selection
df["YTD Budget Revenue"] = df["Budget Revenue"].cumsum()
df["YTD Actual Revenue"] = df["Actual Revenue"].cumsum()
df["YTD Revenue Variance (₹)"] = df["YTD Actual Revenue"] - df["YTD Budget Revenue"]
df["YTD Achievement %"] = df["YTD Actual Revenue"] / df["YTD Budget Revenue"] * 100

months_elapsed = len(df)
annual_budget = df["Budget Revenue"].sum()
projected_revenue = (df["Actual Revenue"].sum() / months_elapsed) * 12
gap_to_budget = annual_budget - projected_revenue
latest_ytd_achievement = df["YTD Achievement %"].iloc[-1]

# --------------------------------------------------
# Title
# --------------------------------------------------
st.title("📊 Performance vs Budget Dashboard")
st.caption("P&L variance, gross margin, and YTD performance analysis")

# --------------------------------------------------
# KPI Section — Row 1
# --------------------------------------------------
st.subheader("Key Metrics")
kpi1, kpi2, kpi3 = st.columns(3)

kpi1.metric(
    "Total Revenue Variance (₹)",
    f"{df['Revenue Variance (₹)'].sum():,.0f}",
)
kpi2.metric(
    "Avg Revenue Variance (%)",
    f"{df['Revenue Variance (%)'].mean():.2f}%",
)
kpi3.metric(
    "Avg Actual Gross Margin %",
    f"{df['Actual GM %'].mean():.2f}%",
)

# --------------------------------------------------
# KPI Section — Row 2
# --------------------------------------------------
kpi4, kpi5, kpi6, kpi7, kpi8 = st.columns(5)

kpi4.metric(
    "Total COGS Variance (₹)",
    f"{df['COGS Variance (₹)'].sum():,.0f}",
)
kpi5.metric(
    "Total GM Variance (₹)",
    f"{df['GM Variance (₹)'].sum():,.0f}",
)
kpi6.metric(
    "YTD Budget Achievement %",
    f"{latest_ytd_achievement:.2f}%",
)
kpi7.metric(
    "Months Beat Budget",
    f"{(df['Revenue Beat/Miss'] == 'Beat').sum()} / {months_elapsed}",
)
kpi8.metric(
    "Avg GM % Gap (bps)",
    f"{df['GM % Gap (bps)'].mean():.0f}",
)

# --------------------------------------------------
# KPI Section — Row 3 (Run-rate)
# --------------------------------------------------
kpi9, kpi10, kpi11 = st.columns(3)

kpi9.metric(
    "Revenue Run Rate (₹)",
    f"{df['Actual Revenue'].mean() * 12:,.0f}",
)
kpi10.metric(
    "Projected Full-Year Revenue (₹)",
    f"{projected_revenue:,.0f}",
)
kpi11.metric(
    "Gap to Annual Budget (₹)",
    f"{gap_to_budget:,.0f}",
)

st.divider()

# --------------------------------------------------
# Performance Flags
# --------------------------------------------------
st.subheader("🚦 Performance Flags")
flag1, flag2, flag3 = st.columns(3)

flag1.metric(
    "Revenue Beats",
    f"{(df['Revenue Beat/Miss'] == 'Beat').sum()}",
)
flag2.metric(
    "Margin Beats",
    f"{(df['Margin Beat/Miss'] == 'Beat').sum()}",
)
flag3.metric(
    "Double Miss Months",
    f"{df['Double Miss'].sum()}",
)

if df["Double Miss"].any():
    double_miss_months = df.loc[df["Double Miss"], "Month"].astype(str).tolist()
    st.warning(f"Double miss on revenue and margin: {', '.join(double_miss_months)}")

st.divider()

# --------------------------------------------------
# Charts Section
# --------------------------------------------------
st.subheader("📈 Performance Overview")

col1, col2 = st.columns(2)

with col1:
    fig, ax = plt.subplots(figsize=(4.5, 3))
    ax.plot(df["Month"].astype(str), df["Budget Revenue"], marker="o", label="Budget")
    ax.plot(df["Month"].astype(str), df["Actual Revenue"], marker="o", label="Actual")
    ax.set_title("Revenue: Budget vs Actual")
    ax.set_ylabel("₹")
    ax.legend()
    plt.xticks(rotation=45)
    st.pyplot(fig)
    plt.close(fig)

with col2:
    fig, ax = plt.subplots(figsize=(4.5, 3))
    ax.plot(df["Month"].astype(str), df["Budget COGS"], marker="o", label="Budget")
    ax.plot(df["Month"].astype(str), df["Actual COGS"], marker="o", label="Actual")
    ax.set_title("COGS: Budget vs Actual")
    ax.set_ylabel("₹")
    ax.legend()
    plt.xticks(rotation=45)
    st.pyplot(fig)
    plt.close(fig)

col3, col4 = st.columns(2)

with col3:
    fig, ax = plt.subplots(figsize=(4.5, 3))
    colors = ["#2ecc71" if v >= 0 else "#e74c3c" for v in df["Revenue Variance (₹)"]]
    ax.bar(df["Month"].astype(str), df["Revenue Variance (₹)"], color=colors)
    ax.set_title("Revenue Variance (₹)")
    ax.set_ylabel("₹")
    ax.axhline(0, color="black", linewidth=0.8)
    plt.xticks(rotation=45)
    st.pyplot(fig)
    plt.close(fig)

with col4:
    fig, ax = plt.subplots(figsize=(4.5, 3))
    ax.plot(df["Month"].astype(str), df["Budget GM %"], marker="o", label="Budget %")
    ax.plot(df["Month"].astype(str), df["Actual GM %"], marker="o", label="Actual %")
    ax.set_title("Gross Margin %")
    ax.set_ylabel("%")
    ax.legend()
    plt.xticks(rotation=45)
    st.pyplot(fig)
    plt.close(fig)

st.subheader("📉 Variance & Efficiency")

col5, col6 = st.columns(2)

with col5:
    fig, ax = plt.subplots(figsize=(4.5, 3))
    colors = ["#2ecc71" if v <= 0 else "#e74c3c" for v in df["COGS Variance (₹)"]]
    ax.bar(df["Month"].astype(str), df["COGS Variance (₹)"], color=colors)
    ax.set_title("COGS Variance (₹)")
    ax.set_ylabel("₹")
    ax.axhline(0, color="black", linewidth=0.8)
    plt.xticks(rotation=45)
    st.pyplot(fig)
    plt.close(fig)

with col6:
    fig, ax = plt.subplots(figsize=(4.5, 3))
    colors = ["#2ecc71" if v >= 0 else "#e74c3c" for v in df["GM % Gap (bps)"]]
    ax.bar(df["Month"].astype(str), df["GM % Gap (bps)"], color=colors)
    ax.set_title("GM % Gap (bps)")
    ax.set_ylabel("bps")
    ax.axhline(0, color="black", linewidth=0.8)
    plt.xticks(rotation=45)
    st.pyplot(fig)
    plt.close(fig)

col7, col8 = st.columns(2)

with col7:
    fig, ax1 = plt.subplots(figsize=(4.5, 3))
    months = df["Month"].astype(str)
    colors = ["#2ecc71" if v >= 0 else "#e74c3c" for v in df["Revenue Variance (₹)"]]
    ax1.bar(months, df["Revenue Variance (₹)"], color=colors, alpha=0.7, label="Revenue Var (₹)")
    ax1.set_ylabel("Revenue Variance (₹)")
    ax1.axhline(0, color="black", linewidth=0.8)

    ax2 = ax1.twinx()
    ax2.plot(months, df["GM % Gap (bps)"], color="#3498db", marker="o", label="GM % Gap (bps)")
    ax2.set_ylabel("GM % Gap (bps)")

    ax1.set_title("Revenue Variance vs GM % Gap")
    plt.xticks(rotation=45)
    st.pyplot(fig)
    plt.close(fig)

with col8:
    fig, ax = plt.subplots(figsize=(4.5, 3))
    ax.plot(df["Month"].astype(str), df["YTD Budget Revenue"], marker="o", label="YTD Budget")
    ax.plot(df["Month"].astype(str), df["YTD Actual Revenue"], marker="o", label="YTD Actual")
    ax.set_title("Cumulative YTD Revenue")
    ax.set_ylabel("₹")
    ax.legend()
    plt.xticks(rotation=45)
    st.pyplot(fig)
    plt.close(fig)

col9, col10 = st.columns(2)

with col9:
    fig, ax = plt.subplots(figsize=(4.5, 3))
    ax.plot(df["Month"].astype(str), df["Budget COGS %"], marker="o", label="Budget COGS %")
    ax.plot(df["Month"].astype(str), df["Actual COGS %"], marker="o", label="Actual COGS %")
    ax.set_title("COGS as % of Revenue")
    ax.set_ylabel("%")
    ax.legend()
    plt.xticks(rotation=45)
    st.pyplot(fig)
    plt.close(fig)

with col10:
    heatmap_metrics = ["Revenue Variance (%)", "COGS Variance (%)", "GM Variance (%)"]
    heatmap_data = df[heatmap_metrics].T.values
    fig, ax = plt.subplots(figsize=(4.5, 3))
    im = ax.imshow(heatmap_data, aspect="auto", cmap="RdYlGn")
    ax.set_xticks(range(len(df)))
    ax.set_xticklabels(df["Month"].astype(str), rotation=45)
    ax.set_yticks(range(len(heatmap_metrics)))
    ax.set_yticklabels(heatmap_metrics)
    ax.set_title("Variance Heatmap (%)")
    fig.colorbar(im, ax=ax, shrink=0.8)
    st.pyplot(fig)
    plt.close(fig)

st.divider()

# --------------------------------------------------
# Data Table
# --------------------------------------------------
st.subheader("📋 Detailed P&L Table")

display_cols = [
    "Month",
    "Budget Revenue",
    "Actual Revenue",
    "Revenue Variance (₹)",
    "Revenue Variance (%)",
    "Budget COGS",
    "Actual COGS",
    "COGS Variance (₹)",
    "COGS Variance (%)",
    "Budget Gross Margin",
    "Actual Gross Margin",
    "GM Variance (₹)",
    "GM Variance (%)",
    "Budget GM %",
    "Actual GM %",
    "GM % Gap (bps)",
    "Budget COGS %",
    "Actual COGS %",
    "Cost Efficiency Gap (%)",
    "YTD Achievement %",
    "Revenue Beat/Miss",
    "Margin Beat/Miss",
    "Double Miss",
]

st.dataframe(df[display_cols].round(2), use_container_width=True)
