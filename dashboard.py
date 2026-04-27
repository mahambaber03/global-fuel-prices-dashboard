import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="Global Fuel Prices Dashboard",
    page_icon="⛽",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for cleaner design
st.markdown("""
<style>
    .metric-card {
        background: #f8f9fa;
        border-radius: 8px;
        padding: 1rem;
        border-left: 4px solid #1f77b4;
    }
    .stTabs [data-baseweb="tab-list"] { gap: 8px; }
    .stTabs [data-baseweb="tab"] { padding: 8px 20px; border-radius: 6px 6px 0 0; }
    section[data-testid="stSidebar"] { background: #f0f2f6; }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_data():
    file_path = "data/fuel_prices.xlsx"

    sheets = {
        "Reg Gasoline (below RON 95) USD": "Regular Gasoline",
        "Diesel USD": "Diesel",
        "LPG USD": "LPG",
    }

    all_data = []
    for sheet, fuel_name in sheets.items():
        df = pd.read_excel(file_path, sheet_name=sheet)
        df.columns = df.columns.astype(str)

        id_vars = ["Country", "Country Code"]
        date_cols = [c for c in df.columns if c.startswith("20")]

        df_m = df[id_vars + date_cols].melt(
            id_vars=id_vars, value_vars=date_cols,
            var_name="Date", value_name="Price (USD)"
        )
        df_m["Date"] = pd.to_datetime(df_m["Date"].str[:10], errors="coerce")
        df_m["Fuel Type"] = fuel_name
        df_m = df_m.dropna(subset=["Price (USD)"])
        all_data.append(df_m)

    return pd.concat(all_data, ignore_index=True)


df = load_data()

# --- SIDEBAR ---
st.sidebar.image("https://upload.wikimedia.org/wikipedia/commons/thumb/e/e6/Oil_drop.svg/200px-Oil_drop.svg.png", width=60)
st.sidebar.title("Dashboard Controls")
st.sidebar.markdown("---")

available_countries = sorted(df["Country"].dropna().unique())
default_countries = ["United Kingdom", "Germany", "United States", "Japan"]
safe_defaults = [c for c in default_countries if c in available_countries] or available_countries[:4]

selected_countries = st.sidebar.multiselect(
    "🌍 Countries",
    options=available_countries,
    default=safe_defaults,
    help="Select one or more countries to compare."
)

available_fuels = list(df["Fuel Type"].dropna().unique())
selected_fuels = st.sidebar.multiselect(
    "⛽ Fuel Types",
    options=available_fuels,
    default=available_fuels,
    help="Select fuel types to include."
)

min_date = df["Date"].min().to_pydatetime()
max_date = df["Date"].max().to_pydatetime()

date_range = st.sidebar.slider(
    "📅 Date Range",
    min_value=min_date,
    max_value=max_date,
    value=(min_date, max_date),
    format="MMM YYYY"
)

st.sidebar.markdown("---")
st.sidebar.markdown("**Data Source:** Global Fuel Prices Database")
st.sidebar.markdown("*Prices shown in USD per litre*")

# --- FILTER ---
filtered_df = df[
    df["Country"].isin(selected_countries) &
    df["Fuel Type"].isin(selected_fuels) &
    df["Date"].between(pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1]))
]

# --- HEADER ---
st.title("⛽ Global Fuel Prices Sustainability Dashboard")
st.markdown(
    "Tracking the economic cost of fossil fuels worldwide to support analysis of sustainable energy transition. "
    "All prices are in **USD per litre**."
)
st.markdown("---")

if filtered_df.empty:
    st.warning("⚠️ No data matches your current filters. Adjust the selections in the sidebar.")
    st.stop()

# --- KPI METRICS ---
latest_date = filtered_df["Date"].max()
latest_df = filtered_df[filtered_df["Date"] == latest_date]
prev_period = filtered_df[filtered_df["Date"] == filtered_df["Date"].unique()[-2]] if len(filtered_df["Date"].unique()) > 1 else latest_df

avg_now = latest_df["Price (USD)"].mean()
avg_prev = prev_period["Price (USD)"].mean()
delta = round(avg_now - avg_prev, 4)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Latest Data Point", latest_date.strftime("%b %Y"))
col2.metric("Average Price (Latest)", f"${avg_now:.3f}", delta=f"${delta:+.3f} vs prior period")
col3.metric("Countries Analysed", len(selected_countries))
col4.metric("Data Points Loaded", f"{len(filtered_df):,}")

st.markdown("---")

# --- TABS ---
tab1, tab2, tab3, tab4 = st.tabs(["📈 Trends", "🗺️ World Map", "📊 Comparisons", "📉 Volatility"])

# ===================== TAB 1: TRENDS =====================
with tab1:
    st.subheader("Fuel Price Trends Over Time")
    st.markdown("Track how prices have evolved across selected countries and fuel types.")

    fig_line = px.line(
        filtered_df.sort_values("Date"),
        x="Date",
        y="Price (USD)",
        color="Country",
        line_dash="Fuel Type",
        title="Historical Price Tracking by Country and Fuel Type",
        template="plotly_white",
        labels={"Price (USD)": "Price (USD/litre)"},
    )
    fig_line.update_traces(mode="lines+markers", marker=dict(size=3))
    fig_line.update_layout(
        legend=dict(orientation="h", yanchor="bottom", y=-0.4, xanchor="center", x=0.5),
        hovermode="x unified",
        height=480
    )
    st.plotly_chart(fig_line, use_container_width=True)

    st.markdown("---")
    st.subheader("Year-on-Year Price Change (%)")
    st.markdown("Showing how annual price growth varies across countries and fuel types.")

    yoy = (
        filtered_df.sort_values("Date")
        .assign(Year=lambda x: x["Date"].dt.year)
        .groupby(["Country", "Fuel Type", "Year"])["Price (USD)"].mean()
        .reset_index()
    )
    yoy["YoY Change (%)"] = yoy.groupby(["Country", "Fuel Type"])["Price (USD)"].pct_change() * 100
    yoy = yoy.dropna(subset=["YoY Change (%)"])

    fig_yoy = px.bar(
        yoy,
        x="Year",
        y="YoY Change (%)",
        color="Country",
        facet_col="Fuel Type",
        barmode="group",
        template="plotly_white",
        title="Annual Price Change (%) by Country and Fuel Type",
        height=420,
    )
    fig_yoy.update_layout(legend=dict(orientation="h", yanchor="bottom", y=-0.5, xanchor="center", x=0.5))
    st.plotly_chart(fig_yoy, use_container_width=True)


# ===================== TAB 2: WORLD MAP =====================
with tab2:
    st.subheader("Global Price Distribution")
    st.markdown("Choropleth map showing the average price per country for the selected period.")

    map_fuel = st.selectbox("Select Fuel Type for Map", options=selected_fuels, key="map_fuel")

    map_df = (
        filtered_df[filtered_df["Fuel Type"] == map_fuel]
        .groupby(["Country", "Country Code"])["Price (USD)"]
        .mean()
        .reset_index()
        .rename(columns={"Price (USD)": "Avg Price (USD)"})
    )

    fig_map = px.choropleth(
        map_df,
        locations="Country Code",
        color="Avg Price (USD)",
        hover_name="Country",
        color_continuous_scale="RdYlGn_r",
        title=f"Average {map_fuel} Price (USD/litre) — {date_range[0].strftime('%b %Y')} to {date_range[1].strftime('%b %Y')}",
        template="plotly_white",
        labels={"Avg Price (USD)": "Avg Price (USD/L)"},
    )
    fig_map.update_layout(
        geo=dict(showframe=False, showcoastlines=True, projection_type="equirectangular"),
        coloraxis_colorbar=dict(title="USD/L"),
        height=520,
        margin=dict(l=0, r=0, t=60, b=0)
    )
    st.plotly_chart(fig_map, use_container_width=True)

    top10 = map_df.nlargest(10, "Avg Price (USD)")
    bot10 = map_df.nsmallest(10, "Avg Price (USD)")

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Top 10 Most Expensive Countries**")
        st.dataframe(top10.set_index("Country")[["Avg Price (USD)"]].style.format("${:.3f}"), use_container_width=True)
    with c2:
        st.markdown("**Top 10 Cheapest Countries**")
        st.dataframe(bot10.set_index("Country")[["Avg Price (USD)"]].style.format("${:.3f}"), use_container_width=True)


# ===================== TAB 3: COMPARISONS =====================
with tab3:
    st.subheader("Current Price Comparison")
    st.markdown(f"Grouped bar chart of the most recent prices as of **{latest_date.strftime('%B %Y')}**.")

    if not latest_df.empty:
        fig_bar = px.bar(
            latest_df.sort_values("Price (USD)", ascending=False),
            x="Country",
            y="Price (USD)",
            color="Fuel Type",
            barmode="group",
            text_auto=".3f",
            template="plotly_white",
            title=f"Current Prices by Country — {latest_date.strftime('%B %Y')}",
            labels={"Price (USD)": "Price (USD/litre)"},
            height=450,
        )
        fig_bar.update_layout(xaxis_tickangle=-35, legend_title="Fuel Type")
        st.plotly_chart(fig_bar, use_container_width=True)

    st.markdown("---")
    st.subheader("Price Distribution by Fuel Type")
    st.markdown("Box plots reveal the spread and outliers across all countries and the full date range selected.")

    fig_box = px.box(
        filtered_df,
        x="Fuel Type",
        y="Price (USD)",
        color="Fuel Type",
        points="outliers",
        template="plotly_white",
        title="Price Distribution per Fuel Type (all selected countries and dates)",
        labels={"Price (USD)": "Price (USD/litre)"},
        height=420,
    )
    fig_box.update_layout(showlegend=False)
    st.plotly_chart(fig_box, use_container_width=True)

    st.markdown("---")
    st.subheader("Fuel Type Price Correlation")
    st.markdown("Scatter plot exploring how Diesel and Regular Gasoline prices move in relation to each other.")

    pivot_corr = (
        filtered_df[filtered_df["Fuel Type"].isin(["Diesel", "Regular Gasoline"])]
        .groupby(["Country", "Date", "Fuel Type"])["Price (USD)"].mean()
        .unstack("Fuel Type")
        .dropna()
        .reset_index()
    )

    if "Diesel" in pivot_corr.columns and "Regular Gasoline" in pivot_corr.columns:
        fig_scatter = px.scatter(
            pivot_corr,
            x="Regular Gasoline",
            y="Diesel",
            color="Country",
            trendline="ols",
            template="plotly_white",
            title="Diesel vs Regular Gasoline Prices (USD/litre)",
            labels={
                "Regular Gasoline": "Regular Gasoline (USD/L)",
                "Diesel": "Diesel (USD/L)"
            },
            height=450,
        )
        st.plotly_chart(fig_scatter, use_container_width=True)
    else:
        st.info("Select both Diesel and Regular Gasoline to view this chart.")


# ===================== TAB 4: VOLATILITY =====================
with tab4:
    st.subheader("Price Volatility Analysis")
    st.markdown(
        "Standard deviation of monthly prices per country. High volatility suggests greater exposure "
        "to global oil market shocks and energy insecurity."
    )

    vol_df = (
        filtered_df.groupby(["Country", "Fuel Type"])["Price (USD)"]
        .std()
        .reset_index()
        .rename(columns={"Price (USD)": "Std Dev (USD)"})
        .sort_values("Std Dev (USD)", ascending=False)
    )

    vol_fuel = st.selectbox("Select Fuel Type for Volatility Chart", options=selected_fuels, key="vol_fuel")
    vol_filtered = vol_df[vol_df["Fuel Type"] == vol_fuel].head(20)

    fig_vol = px.bar(
        vol_filtered.sort_values("Std Dev (USD)"),
        x="Std Dev (USD)",
        y="Country",
        orientation="h",
        template="plotly_white",
        title=f"Top 20 Most Volatile Countries — {vol_fuel} Prices",
        labels={"Std Dev (USD)": "Price Std Dev (USD/litre)"},
        color="Std Dev (USD)",
        color_continuous_scale="Reds",
        height=500,
    )
    fig_vol.update_layout(coloraxis_showscale=False)
    st.plotly_chart(fig_vol, use_container_width=True)

    st.markdown("---")
    st.subheader("Price Heatmap (Country × Year)")
    st.markdown("Annual average prices per country to identify pricing patterns over time.")

    heat_fuel = st.selectbox("Select Fuel Type for Heatmap", options=selected_fuels, key="heat_fuel")

    heat_df = (
        filtered_df[filtered_df["Fuel Type"] == heat_fuel]
        .assign(Year=lambda x: x["Date"].dt.year)
        .groupby(["Country", "Year"])["Price (USD)"]
        .mean()
        .reset_index()
        .pivot(index="Country", columns="Year", values="Price (USD)")
    )

    if not heat_df.empty:
        fig_heat = go.Figure(
            data=go.Heatmap(
                z=heat_df.values,
                x=heat_df.columns.astype(str).tolist(),
                y=heat_df.index.tolist(),
                colorscale="RdYlGn_r",
                colorbar=dict(title="USD/L"),
                hoverongaps=False,
            )
        )
        fig_heat.update_layout(
            title=f"{heat_fuel} — Annual Average Price Heatmap (USD/litre)",
            xaxis_title="Year",
            yaxis_title="Country",
            template="plotly_white",
            height=max(350, len(heat_df) * 22),
            margin=dict(l=150),
        )
        st.plotly_chart(fig_heat, use_container_width=True)

# --- DOWNLOAD ---
st.markdown("---")
st.subheader("📥 Export Filtered Data")
csv = filtered_df.to_csv(index=False).encode("utf-8")
st.download_button(
    label="Download filtered dataset as CSV",
    data=csv,
    file_name="fuel_prices_filtered.csv",
    mime="text/csv",
)