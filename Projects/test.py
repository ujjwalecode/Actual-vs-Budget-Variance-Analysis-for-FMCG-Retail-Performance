import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# --------------------------------------------------
# Page Config
# --------------------------------------------------
st.set_page_config(
    page_title="P&L Performance Dashboard",
    layout="wide"
)

# --------------------------------------------------
# Data Load
# --------------------------------------------------
@st.cache_data
def load_data():
    return pd.read_excel("Sheet_P&L.xlsx")

df = load_data()

# --------------------------------------------------
# Calculations
# --------------------------------------------------
df["Revenue Variance (₹)"] = df["Actual Revenue"] - df["Budget Revenue"]
df["Revenue Variance (%)"] = df["Revenue Variance (₹)"] / df["Budget Revenue"] * 100

df["Budget Gross Margin"] = df["Budget Revenue"] - df["Budget COGS"]
df["Actual Gross Margin"] = df["Actual Revenue"] - df["Actual COGS"]

df["Budget GM %"] = df["Budget Gross Margin"] / df["Budget Revenue"] * 100
df["Actual GM %"] = df["Actual Gross Margin"] / df["Actual Revenue"] * 100

# --------------------------------------------------
# Sidebar Filters
# --------------------------------------------------
st.sidebar.title("Filters")
selected_months = st.sidebar.multiselect(
    "Select Month(s)",
    df["Month"].unique(),
    default=df["Month"].unique()
)

df = df[df["Month"].isin(selected_months)]

# --------------------------------------------------
# Title
# --------------------------------------------------
st.title("📊 Performance vs Budget Dashboard")
st.caption("P&L variance and gross margin analysis")

# --------------------------------------------------
# KPI Section
# --------------------------------------------------
kpi1, kpi2, kpi3 = st.columns(3)

kpi1.metric(
    "Total Revenue Variance (₹)",
    f"{df['Revenue Variance (₹)'].sum():.2f}"
)

kpi2.metric(
    "Avg Revenue Variance (%)",
    f"{df['Revenue Variance (%)'].mean():.2f}%"
)

kpi3.metric(
    "Avg Actual Gross Margin %",
    f"{df['Actual GM %'].mean():.2f}%"
)

st.divider()

# --------------------------------------------------
# Charts Section
# --------------------------------------------------
st.subheader("📈 Performance Overview")

# ---- Row 1 ----
col1, col2 = st.columns(2)

with col1:
    fig, ax = plt.subplots(figsize=(4.5, 3))
    ax.plot(df["Month"], df["Budget Revenue"], marker="o", label="Budget")
    ax.plot(df["Month"], df["Actual Revenue"], marker="o", label="Actual")
    ax.set_title("Revenue: Budget vs Actual")
    ax.set_ylabel("₹")
    ax.legend()
    st.pyplot(fig)

with col2:
    fig, ax = plt.subplots(figsize=(4.5, 3))
    ax.plot(df["Month"], df["Budget COGS"], marker="o", label="Budget")
    ax.plot(df["Month"], df["Actual COGS"], marker="o", label="Actual")
    ax.set_title("COGS: Budget vs Actual")
    ax.set_ylabel("₹")
    ax.legend()
    st.pyplot(fig)

# ---- Row 2 ----
col3, col4 = st.columns(2)

with col3:
    fig, ax = plt.subplots(figsize=(4.5, 3))
    ax.bar(df["Month"], df["Revenue Variance (₹)"])
    ax.set_title("Revenue Variance (₹)")
    ax.set_ylabel("₹")
    st.pyplot(fig)

with col4:
    fig, ax = plt.subplots(figsize=(4.5, 3))
    ax.plot(df["Month"], df["Budget GM %"], marker="o", label="Budget %")
    ax.plot(df["Month"], df["Actual GM %"], marker="o", label="Actual %")
    ax.set_title("Gross Margin %")
    ax.set_ylabel("%")
    ax.legend()
    st.pyplot(fig)

st.divider()

# --------------------------------------------------
# Data Table
# --------------------------------------------------
st.subheader("📋 Detailed P&L Table")
st.dataframe(df.round(2), use_container_width=True)
