import streamlit as st
import pandas as pd
import plotly.express as px

# ---------------------------------------------------------
# 1. Page Configuration
# ---------------------------------------------------------
st.set_page_config(
    page_title="Executive BI Dashboard | Superstore",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------------------------------------------------
# 2. Data Loading (Relative Path + @st.cache_data)
# ---------------------------------------------------------
@st.cache_data
def load_data(filepath: str) -> pd.DataFrame:
    try:
        df = pd.read_csv(filepath, encoding="utf-8")
    except UnicodeDecodeError:
        df = pd.read_csv(filepath, encoding="latin1")
    
    # Data Cleaning & Feature Engineering
    df.drop_duplicates(inplace=True)
    df["Order Date"] = pd.to_datetime(df["Order Date"])
    df["Ship Date"] = pd.to_datetime(df["Ship Date"])
    df["Order Year"] = df["Order Date"].dt.year
    df["Order Month"] = df["Order Date"].dt.to_period("M").astype(str)
    df["Profit Margin (%)"] = (df["Profit"] / df["Sales"]) * 100
    return df

DATA_PATH = "data/Sample - Superstore.csv"
df = load_data(DATA_PATH)

# ---------------------------------------------------------
# 3. Sidebar Filters (4 Filters + Reset Option)
# ---------------------------------------------------------
st.sidebar.header("🔍 Dashboard Filters")

# Filter 1: Date Range
min_date = df["Order Date"].min().date()
max_date = df["Order Date"].max().date()
date_range = st.sidebar.date_input(
    "Order Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# Filter 2: Region
regions = sorted(df["Region"].unique().tolist())
selected_regions = st.sidebar.multiselect(
    "Select Region(s)",
    options=regions,
    default=regions
)

# Filter 3: Category
categories = sorted(df["Category"].unique().tolist())
selected_categories = st.sidebar.multiselect(
    "Select Product Category",
    options=categories,
    default=categories
)

# Filter 4: Customer Segment
segments = sorted(df["Segment"].unique().tolist())
selected_segments = st.sidebar.multiselect(
    "Select Customer Segment",
    options=segments,
    default=segments
)

# Apply Filters
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
else:
    start_date, end_date = pd.to_datetime(min_date), pd.to_datetime(max_date)

filtered_df = df[
    (df["Order Date"] >= start_date) &
    (df["Order Date"] <= end_date) &
    (df["Region"].isin(selected_regions)) &
    (df["Category"].isin(selected_categories)) &
    (df["Segment"].isin(selected_segments))
]

# ---------------------------------------------------------
# 4. Header & Empty-State Handling
# ---------------------------------------------------------
st.title("📊 Executive Sales & Profitability BI Dashboard")
st.markdown("Interactive business intelligence overview of **Superstore Retail Performance**.")

if filtered_df.empty:
    st.warning("⚠️ **No data matches your current filter selection.** Please adjust or reset the sidebar filters to view analytics.")
    st.stop()

# ---------------------------------------------------------
# 5. KPI Metric Cards (4 Cards with Deltas vs. Overall Benchmarks)
# ---------------------------------------------------------
total_sales = filtered_df["Sales"].sum()
total_profit = filtered_df["Profit"].sum()
profit_margin = (total_profit / total_sales * 100) if total_sales > 0 else 0.0
total_orders = filtered_df["Order ID"].nunique()
avg_order_value = total_sales / total_orders if total_orders > 0 else 0.0

# Overall Benchmarks for Deltas
overall_margin = (df["Profit"].sum() / df["Sales"].sum()) * 100
overall_aov = df["Sales"].sum() / df["Order ID"].nunique()

margin_delta = profit_margin - overall_margin
aov_delta = avg_order_value - overall_aov
sales_share = (total_sales / df["Sales"].sum()) * 100

col1, col2, col3, col4 = st.columns(4)
col1.metric(
    label="Total Revenue",
    value=f"${total_sales:,.0f}",
    delta=f"{sales_share:.1f}% of Total Store"
)
col2.metric(
    label="Total Net Profit",
    value=f"${total_profit:,.0f}",
    delta=f"{profit_margin:.1f}% Margin"
)
col3.metric(
    label="Profit Margin vs. Avg",
    value=f"{profit_margin:.2f}%",
    delta=f"{margin_delta:+.2f}% vs Benchmark"
)
col4.metric(
    label="Avg Order Value (AOV)",
    value=f"${avg_order_value:,.2f}",
    delta=f"${aov_delta:+.2f} vs Benchmark"
)

st.divider()

# ---------------------------------------------------------
# 6. Automated Insight Callout
# ---------------------------------------------------------
top_subcat = (
    filtered_df.groupby("Sub-Category")["Profit"]
    .sum()
    .sort_values(ascending=False)
)
best_subcat_name = top_subcat.index[0]
best_subcat_profit = top_subcat.iloc[0]

worst_subcat_name = top_subcat.index[-1]
worst_subcat_profit = top_subcat.iloc[-1]

top_region = (
    filtered_df.groupby("Region")["Sales"]
    .sum()
    .idxmax()
)

insight_text = (
    f"💡 **Automated Executive Insight:** Within the selected view (**{total_orders:,}** orders), "
    f"**{top_region}** leads in total revenue. **{best_subcat_name}** is the most profitable sub-category "
    f"(**${best_subcat_profit:,.0f}** profit), whereas **{worst_subcat_name}** records the lowest profit impact "
    f"(**${worst_subcat_profit:,.0f}**)."
)
st.info(insight_text)

# ---------------------------------------------------------
# 7. Interactive Plotly Visuals (Trend, Comparison, Relationship)
# ---------------------------------------------------------
# Visual 1: Trend (Monthly Sales & Profit Over Time)
monthly_trend = (
    filtered_df.groupby("Order Month", as_index=False)[["Sales", "Profit"]]
    .sum()
    .sort_values("Order Month")
)
fig_trend = px.line(
    monthly_trend,
    x="Order Month",
    y=["Sales", "Profit"],
    markers=True,
    title="1. Monthly Revenue & Profit Trend",
    labels={"value": "Amount ($ USD)", "Order Month": "Month", "variable": "Metric"},
    color_discrete_map={"Sales": "#38BDF8", "Profit": "#10B981"}
)
fig_trend.update_layout(hovermode="x unified", xaxis_tickangle=-45)
st.plotly_chart(fig_trend, use_container_width=True)

chart_col1, chart_col2 = st.columns(2)

# Visual 2: Comparison (Sub-Category Sales & Profit Comparison)
with chart_col1:
    subcat_comp = (
        filtered_df.groupby(["Category", "Sub-Category"], as_index=False)[["Sales", "Profit"]]
        .sum()
        .sort_values("Sales", ascending=True)
    )
    fig_comp = px.bar(
        subcat_comp,
        x="Sales",
        y="Sub-Category",
        color="Category",
        orientation="h",
        title="2. Sales Comparison by Sub-Category & Category",
        labels={"Sales": "Total Sales ($ USD)", "Sub-Category": ""},
        hover_data=["Profit"]
    )
    fig_comp.update_layout(height=480)
    st.plotly_chart(fig_comp, use_container_width=True)

# Visual 3: Relationship / Drilldown (Discount vs. Profit Impact by Category)
with chart_col2:
    fig_rel = px.scatter(
        filtered_df,
        x="Discount",
        y="Profit",
        color="Category",
        size="Sales",
        hover_data=["Sub-Category", "Product Name", "Region"],
        title="3. Relationship: Discount Rate vs. Order Profit",
        labels={"Discount": "Discount Rate", "Profit": "Profit ($ USD)"},
        opacity=0.65
    )
    fig_rel.add_hline(y=0, line_dash="dash", line_color="#EF4444", annotation_text="Break-even ($0)")
    fig_rel.update_layout(height=480)
    st.plotly_chart(fig_rel, use_container_width=True)

st.divider()

# ---------------------------------------------------------
# 8. Data Preview & Filtered CSV Download
# ---------------------------------------------------------
st.subheader("📥 Filtered Dataset Export")
col_dl1, col_dl2 = st.columns([3, 1])
with col_dl1:
    st.write(f"Showing **{len(filtered_df):,}** filtered records ready for export.")
with col_dl2:
    csv_data = filtered_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Download Filtered CSV",
        data=csv_data,
        file_name="filtered_superstore_data.csv",
        mime="text/csv",
        use_container_width=True
    )

with st.expander("Preview Filtered Records (Top 100 rows)"):
    st.dataframe(filtered_df.head(100), use_container_width=True)
