import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="Global Fuel Prices Dashboard",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Design tokens — Midnight Jewel ───────────────────────────────────────────
BG       = "#0B0A10"
SURFACE  = "#13111C"
SURFACE2 = "#1C192B"
ACCENT   = "#D946EF"
ACCENT2  = "#8B5CF6"
CYAN     = "#22D3EE"
TEXT     = "#F3F0F8"
MUTED    = "#948FAD"
BORDER   = "#2D2844"
RED      = "#F43F5E"
GREEN    = "#2DD4BF"

PALETTE = [
    ACCENT, CYAN, ACCENT2, "#3B82F6", "#F472B6",
    "#0EA5E9", "#C084FC", GREEN, "#6366F1", "#E879F9",
]

AXIS = dict(
    gridcolor=BORDER, linecolor=BORDER, zerolinecolor=BORDER,
    tickcolor=MUTED, tickfont=dict(color=MUTED, size=11),
)
BASE_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    colorway=PALETTE,
    font=dict(family="DM Sans, sans-serif", color=TEXT, size=12),
    hoverlabel=dict(bgcolor=SURFACE2, bordercolor=BORDER, font=dict(color=TEXT, size=12)),
    legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=MUTED, size=11)),
    margin=dict(l=0, r=0, t=40, b=0),
    xaxis=AXIS,
    yaxis=AXIS,
)

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,300;0,9..144,600;1,9..144,400&family=DM+Sans:wght@300;400;500&display=swap');

html, body, [class*="css"], .stApp, .stApp > header {{
    font-family: 'DM Sans', sans-serif;
    background-color: {BG} !important;
    color: {TEXT} !important;
}}
#MainMenu, footer, header {{ visibility: hidden; }}
.block-container {{ padding: 2.5rem 3rem 5rem 3rem; max-width: 1400px; }}
section[data-testid="stSidebar"] {{ background: {SURFACE}; border-right: 1px solid {BORDER}; }}

h1, h2, h3 {{
    font-family: 'Fraunces', serif !important;
    font-weight: 300 !important;
    letter-spacing: -0.02em;
    color: {TEXT} !important;
}}
.eyebrow {{
    font-size: 0.68rem;
    font-weight: 500;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: {ACCENT};
    margin-bottom: 0.4rem;
    display: block;
}}
hr {{ border-color: {BORDER} !important; }}

/* Metric tiles */
div[data-testid="stMetric"] {{
    background: {SURFACE};
    border: 1px solid {BORDER};
    border-left: 3px solid {ACCENT};
    padding: 1rem 1.25rem;
    border-radius: 4px;
    box-shadow: 0 4px 20px rgba(0,0,0,0.4);
}}
div[data-testid="stMetricLabel"] {{ color: {MUTED} !important; font-size: 0.75rem !important; }}
div[data-testid="stMetricValue"] {{
    font-family: 'Fraunces', serif !important;
    font-size: 1.9rem !important;
    font-weight: 300 !important;
    color: {TEXT} !important;
}}
div[data-testid="stMetricDelta"] {{ font-size: 0.78rem !important; }}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {{
    gap: 4px;
    background: transparent;
    border-bottom: 1px solid {BORDER};
}}
.stTabs [data-baseweb="tab"] {{
    background: transparent;
    color: {MUTED};
    border: none;
    padding: 0.5rem 1.25rem;
    font-size: 0.85rem;
    font-weight: 400;
    letter-spacing: 0.03em;
    border-radius: 4px 4px 0 0;
}}
.stTabs [aria-selected="true"] {{
    background: {SURFACE} !important;
    color: {TEXT} !important;
    border-bottom: 2px solid {ACCENT} !important;
}}

/* Selectbox / multiselect */
div[data-baseweb="select"] > div {{
    background: {SURFACE2} !important;
    border-color: {BORDER} !important;
    color: {TEXT} !important;
}}
.stMultiSelect [data-baseweb="tag"] {{
    background-color: {ACCENT2} !important;
    color: {TEXT} !important;
}}

/* Dataframe */
.stDataFrame {{ background: {SURFACE} !important; }}

/* Download button */
.stDownloadButton>button {{
    background: transparent !important;
    border: 1px solid {BORDER} !important;
    color: {MUTED} !important;
    font-size: 0.78rem !important;
    padding: 0.35rem 1rem !important;
    border-radius: 4px !important;
    transition: all 0.25s ease;
}}
.stDownloadButton>button:hover {{
    border-color: {CYAN} !important;
    color: {CYAN} !important;
    box-shadow: 0 0 10px rgba(34,211,238,0.1);
}}

/* Slider */
div[data-testid="stSlider"] [data-baseweb="slider"] [role="slider"] {{
    background: {ACCENT} !important;
}}
</style>
""", unsafe_allow_html=True)


# ── Data ──────────────────────────────────────────────────────────────────────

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
        df_m = df_m.dropna(subset=["Price (USD)", "Country"])
        df_m = df_m[df_m["Price (USD)"].between(0.01, 5.0)]  # remove implausible outliers
        all_data.append(df_m)
    return pd.concat(all_data, ignore_index=True)


df = load_data()

# ── Sidebar ───────────────────────────────────────────────────────────────────

st.sidebar.markdown(f'<span class="eyebrow">Global Fuel Prices</span>', unsafe_allow_html=True)
st.sidebar.markdown(f'<p style="font-size:0.8rem;color:{MUTED};margin-bottom:1rem;">Dashboard Controls</p>', unsafe_allow_html=True)

available_countries = sorted(df["Country"].dropna().unique())
default_countries = ["United Kingdom", "Germany", "United States", "China"]
safe_defaults = [c for c in default_countries if c in available_countries] or available_countries[:4]

selected_countries = st.sidebar.multiselect(
    "Countries",
    options=available_countries,
    default=safe_defaults,
)

available_fuels = list(df["Fuel Type"].dropna().unique())
selected_fuels = st.sidebar.multiselect(
    "Fuel Types",
    options=available_fuels,
    default=available_fuels,
)

min_date = df["Date"].min().to_pydatetime()
max_date = df["Date"].max().to_pydatetime()

date_range = st.sidebar.slider(
    "Date Range",
    min_value=min_date,
    max_value=max_date,
    value=(min_date, max_date),
    format="MMM YYYY",
)

st.sidebar.markdown(f'<hr style="border-color:{BORDER};margin:1.25rem 0;">', unsafe_allow_html=True)
st.sidebar.markdown(
    f'<p style="font-size:0.73rem;color:{MUTED};line-height:1.7;">'
    f'Source: GlobalPetrolPrices.com<br>'
    f'120+ countries · Dec 2015 – Apr 2025<br>'
    f'Prices in USD per litre</p>',
    unsafe_allow_html=True,
)

# ── Filter ────────────────────────────────────────────────────────────────────

filtered_df = df[
    df["Country"].isin(selected_countries) &
    df["Fuel Type"].isin(selected_fuels) &
    df["Date"].between(pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1]))
]

# ── Header ────────────────────────────────────────────────────────────────────

st.markdown('<span class="eyebrow">Sustainability Dashboard</span>', unsafe_allow_html=True)
st.title("Global Fuel Prices")
st.markdown(
    f'<p style="color:{MUTED};font-size:0.95rem;font-weight:300;max-width:700px;line-height:1.7;margin-bottom:1.5rem;">'
    f'Tracking the economic cost of fossil fuels worldwide to support analysis of the sustainable energy transition. '
    f'All prices are in USD per litre.'
    f'</p>',
    unsafe_allow_html=True,
)
st.markdown('<hr>', unsafe_allow_html=True)

if filtered_df.empty:
    st.warning("No data matches your current filters. Adjust the selections in the sidebar.")
    st.stop()

# ── KPI Metrics ───────────────────────────────────────────────────────────────

latest_date = filtered_df["Date"].max()
latest_df = filtered_df[filtered_df["Date"] == latest_date]
prev_period = (
    filtered_df[filtered_df["Date"] == filtered_df["Date"].unique()[-2]]
    if len(filtered_df["Date"].unique()) > 1 else latest_df
)

avg_now = latest_df["Price (USD)"].mean()
avg_prev = prev_period["Price (USD)"].mean()
delta = round(avg_now - avg_prev, 4)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Latest Data Point", latest_date.strftime("%b %Y"))
col2.metric("Average Price (Latest)", f"${avg_now:.3f}", delta=f"${delta:+.3f} vs prior period")
col3.metric("Countries Analysed", len(selected_countries))
col4.metric("Data Points Loaded", f"{len(filtered_df):,}")

st.markdown('<hr>', unsafe_allow_html=True)

# ── Tabs ──────────────────────────────────────────────────────────────────────

tab1, tab2, tab3, tab4 = st.tabs(["Trends", "World Map", "Comparisons", "Volatility"])


# ── TAB 1: Trends ─────────────────────────────────────────────────────────────

with tab1:
    st.subheader("Fuel Price Trends Over Time")
    st.markdown(
        f'<p style="color:{MUTED};font-size:0.88rem;margin-bottom:1.25rem;">'
        f'Track how prices have evolved across selected countries and fuel types.</p>',
        unsafe_allow_html=True,
    )

    fig_line = px.line(
        filtered_df.sort_values("Date"),
        x="Date", y="Price (USD)",
        color="Country", line_dash="Fuel Type",
        title="Historical Price Tracking by Country and Fuel Type",
        labels={"Price (USD)": "Price (USD/litre)"},
        color_discrete_sequence=PALETTE,
    )
    fig_line.update_traces(mode="lines+markers", marker=dict(size=3))
    fig_line.update_layout(
        BASE_LAYOUT,
        hovermode="x unified",
        height=480,
        legend=dict(
            orientation="h", yanchor="bottom", y=-0.35,
            xanchor="center", x=0.5, bgcolor="rgba(0,0,0,0)",
            font=dict(color=MUTED, size=11),
        ),
        margin=dict(l=0, r=0, t=48, b=80),
    )
    fig_line.update_xaxes(**AXIS)
    fig_line.update_yaxes(**AXIS)
    st.plotly_chart(fig_line, use_container_width=True)

    st.markdown('<hr>', unsafe_allow_html=True)
    st.subheader("Year-on-Year Price Change (%)")
    st.markdown(
        f'<p style="color:{MUTED};font-size:0.88rem;margin-bottom:1.25rem;">'
        f'Annual price growth by country and fuel type, highlighting the 2022 energy crisis spike.</p>',
        unsafe_allow_html=True,
    )

    yoy = (
        filtered_df.sort_values("Date")
        .assign(Year=lambda x: x["Date"].dt.year)
        .groupby(["Country", "Fuel Type", "Year"])["Price (USD)"].mean()
        .reset_index()
    )
    yoy["YoY Change (%)"] = (
        yoy.groupby(["Country", "Fuel Type"])["Price (USD)"].pct_change() * 100
    )
    yoy = yoy.dropna(subset=["YoY Change (%)"])

    fig_yoy = px.bar(
        yoy, x="Year", y="YoY Change (%)",
        color="Country", facet_col="Fuel Type", barmode="group",
        title="Annual Price Change (%) by Country and Fuel Type",
        height=420,
        color_discrete_sequence=PALETTE,
    )
    fig_yoy.update_layout(
        BASE_LAYOUT,
        legend=dict(
            orientation="h", yanchor="bottom", y=-0.45,
            xanchor="center", x=0.5, bgcolor="rgba(0,0,0,0)",
            font=dict(color=MUTED, size=11),
        ),
        margin=dict(l=0, r=0, t=48, b=100),
    )
    fig_yoy.update_xaxes(**AXIS, title_font=dict(color=MUTED))
    fig_yoy.update_yaxes(**AXIS, title_font=dict(color=MUTED))
    # Style facet labels
    fig_yoy.for_each_annotation(lambda a: a.update(
        font=dict(color=MUTED, size=11), bgcolor="rgba(0,0,0,0)"
    ))
    st.plotly_chart(fig_yoy, use_container_width=True)


# ── TAB 2: World Map ──────────────────────────────────────────────────────────

with tab2:
    st.subheader("Global Price Distribution")
    st.markdown(
        f'<p style="color:{MUTED};font-size:0.88rem;margin-bottom:1.25rem;">'
        f'Average price per country over the selected period. Darker colours indicate higher prices.</p>',
        unsafe_allow_html=True,
    )

    map_fuel = st.selectbox("Fuel type", options=selected_fuels, key="map_fuel")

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
        color_continuous_scale=[
            [0.0, "#1a0d2e"],
            [0.3, "#3b1f6e"],
            [0.6, ACCENT2],
            [1.0, ACCENT],
        ],
        title=f"{map_fuel} — Average Price (USD/litre)  ·  {date_range[0].strftime('%b %Y')} to {date_range[1].strftime('%b %Y')}",
        labels={"Avg Price (USD)": "USD/L"},
    )
    fig_map.update_layout(
        BASE_LAYOUT,
        geo=dict(
            showframe=False,
            showcoastlines=True, coastlinecolor=BORDER,
            showland=True, landcolor=SURFACE2,
            showocean=True, oceancolor=BG,
            showcountries=True, countrycolor=BORDER,
            bgcolor="rgba(0,0,0,0)",
            projection_type="natural earth",
        ),
        coloraxis_colorbar=dict(
            title=dict(text="USD/L", font=dict(color=MUTED, size=10)),
            tickfont=dict(color=MUTED, size=10),
            bgcolor="rgba(0,0,0,0)", bordercolor=BORDER,
            thickness=12,
        ),
        height=520,
        margin=dict(l=0, r=0, t=55, b=0),
    )
    st.plotly_chart(fig_map, use_container_width=True)

    top10 = map_df.nlargest(10, "Avg Price (USD)")
    bot10 = map_df.nsmallest(10, "Avg Price (USD)")

    c1, c2 = st.columns(2)
    with c1:
        st.markdown(
            f'<span class="eyebrow" style="margin-top:0.5rem;display:block;">Top 10 Most Expensive</span>',
            unsafe_allow_html=True,
        )
        st.dataframe(
            top10.set_index("Country")[["Avg Price (USD)"]].style
                .format("${:.3f}")
                .set_properties(**{"color": TEXT, "background-color": SURFACE}),
            use_container_width=True,
        )
    with c2:
        st.markdown(
            f'<span class="eyebrow" style="margin-top:0.5rem;display:block;">Top 10 Cheapest</span>',
            unsafe_allow_html=True,
        )
        st.dataframe(
            bot10.set_index("Country")[["Avg Price (USD)"]].style
                .format("${:.3f}")
                .set_properties(**{"color": TEXT, "background-color": SURFACE}),
            use_container_width=True,
        )


# ── TAB 3: Comparisons ────────────────────────────────────────────────────────

with tab3:
    st.subheader("Current Price Comparison")
    st.markdown(
        f'<p style="color:{MUTED};font-size:0.88rem;margin-bottom:1.25rem;">'
        f'Most recent available prices as of <b style="color:{TEXT};">{latest_date.strftime("%B %Y")}</b>.</p>',
        unsafe_allow_html=True,
    )

    if not latest_df.empty:
        fig_bar = px.bar(
            latest_df.sort_values("Price (USD)", ascending=False),
            x="Country", y="Price (USD)",
            color="Fuel Type", barmode="group",
            text_auto=".3f",
            title=f"Current Prices by Country — {latest_date.strftime('%B %Y')}",
            labels={"Price (USD)": "Price (USD/litre)"},
            height=450,
            color_discrete_sequence=PALETTE,
        )
        fig_bar.update_layout(
            BASE_LAYOUT,
            xaxis_tickangle=-35,
            legend_title_text="Fuel Type",
            margin=dict(l=0, r=0, t=48, b=80),
        )
        fig_bar.update_xaxes(**AXIS)
        fig_bar.update_yaxes(**AXIS)
        fig_bar.update_traces(textfont_color=MUTED, textposition="outside")
        st.plotly_chart(fig_bar, use_container_width=True)

    st.markdown('<hr>', unsafe_allow_html=True)
    st.subheader("Price Distribution by Fuel Type")
    st.markdown(
        f'<p style="color:{MUTED};font-size:0.88rem;margin-bottom:1.25rem;">'
        f'Box plots show the spread and outliers across all selected countries and the chosen date range.</p>',
        unsafe_allow_html=True,
    )

    bp_colors = [ACCENT, CYAN, ACCENT2]
    fig_box = go.Figure()
    for i, fuel in enumerate(selected_fuels):
        sub = filtered_df[filtered_df["Fuel Type"] == fuel]["Price (USD)"]
        r, g, b = tuple(int(bp_colors[i % 3].lstrip("#")[j:j+2], 16) for j in (0, 2, 4))
        fig_box.add_trace(go.Box(
            y=sub, name=fuel,
            marker_color=bp_colors[i % 3],
            line_color=bp_colors[i % 3],
            fillcolor=f"rgba({r},{g},{b},0.12)",
            boxpoints="outliers",
            whiskerwidth=0.5,
            hovertemplate="<b>%{x}</b><br>$%{y:.3f}<extra></extra>",
        ))
    fig_box.update_layout(
        BASE_LAYOUT,
        title_text="Price Distribution per Fuel Type — all selected countries and dates",
        showlegend=False,
        height=420,
        yaxis=dict(**AXIS, title="Price (USD/litre)", tickprefix="$"),
        xaxis=dict(**AXIS, title=None),
        margin=dict(l=0, r=0, t=48, b=20),
    )
    st.plotly_chart(fig_box, use_container_width=True)

    st.markdown('<hr>', unsafe_allow_html=True)
    st.subheader("Fuel Type Price Correlation")
    st.markdown(
        f'<p style="color:{MUTED};font-size:0.88rem;margin-bottom:1.25rem;">'
        f'Relationship between diesel and regular gasoline prices — the near-perfect correlation '
        f'confirms that a supply shock hits both fuel types simultaneously.</p>',
        unsafe_allow_html=True,
    )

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
            x="Regular Gasoline", y="Diesel",
            color="Country",
            trendline="ols",
            title="Diesel vs Regular Gasoline Prices (USD/litre)",
            labels={
                "Regular Gasoline": "Regular Gasoline (USD/L)",
                "Diesel": "Diesel (USD/L)",
            },
            height=450,
            color_discrete_sequence=PALETTE,
        )
        fig_scatter.update_layout(
            BASE_LAYOUT,
            margin=dict(l=0, r=0, t=48, b=20),
        )
        fig_scatter.update_xaxes(**AXIS)
        fig_scatter.update_yaxes(**AXIS)
        st.plotly_chart(fig_scatter, use_container_width=True)
    else:
        st.info("Select both Diesel and Regular Gasoline to view this chart.")


# ── TAB 4: Volatility ─────────────────────────────────────────────────────────

with tab4:
    st.subheader("Price Volatility Analysis")
    st.markdown(
        f'<p style="color:{MUTED};font-size:0.88rem;margin-bottom:1.25rem;">'
        f'Standard deviation of monthly prices per country. High volatility signals greater exposure '
        f'to global oil market shocks and weaker energy security.</p>',
        unsafe_allow_html=True,
    )

    vol_df = (
        filtered_df.groupby(["Country", "Fuel Type"])["Price (USD)"]
        .std()
        .reset_index()
        .rename(columns={"Price (USD)": "Std Dev (USD)"})
        .sort_values("Std Dev (USD)", ascending=False)
    )

    vol_fuel = st.selectbox("Fuel type", options=selected_fuels, key="vol_fuel")
    vol_filtered = vol_df[vol_df["Fuel Type"] == vol_fuel].head(20)

    fig_vol = px.bar(
        vol_filtered.sort_values("Std Dev (USD)"),
        x="Std Dev (USD)", y="Country",
        orientation="h",
        title=f"Top 20 Most Volatile Countries — {vol_fuel}",
        labels={"Std Dev (USD)": "Price Std Dev (USD/litre)"},
        color="Std Dev (USD)",
        color_continuous_scale=[[0.0, ACCENT2], [0.5, ACCENT], [1.0, CYAN]],
        height=500,
    )
    fig_vol.update_layout(
        BASE_LAYOUT,
        coloraxis_showscale=False,
        margin=dict(l=0, r=0, t=48, b=20),
    )
    fig_vol.update_xaxes(**AXIS)
    fig_vol.update_yaxes(**AXIS)
    st.plotly_chart(fig_vol, use_container_width=True)

    st.markdown('<hr>', unsafe_allow_html=True)
    st.subheader("Price Heatmap — Country by Year")
    st.markdown(
        f'<p style="color:{MUTED};font-size:0.88rem;margin-bottom:1.25rem;">'
        f'Annual average prices per country. Read across a row to see whether prices are '
        f'rising, falling, or volatile over time. The 2022 column is typically the brightest.</p>',
        unsafe_allow_html=True,
    )

    heat_fuel = st.selectbox("Fuel type ", options=selected_fuels, key="heat_fuel")

    heat_df = (
        filtered_df[filtered_df["Fuel Type"] == heat_fuel]
        .assign(Year=lambda x: x["Date"].dt.year)
        .groupby(["Country", "Year"])["Price (USD)"]
        .mean()
        .reset_index()
        .pivot(index="Country", columns="Year", values="Price (USD)")
    )

    if not heat_df.empty:
        fig_heat = go.Figure(data=go.Heatmap(
            z=heat_df.values,
            x=heat_df.columns.astype(str).tolist(),
            y=heat_df.index.tolist(),
            colorscale=[
                [0.0, SURFACE2],
                [0.3, "#3b1f6e"],
                [0.65, ACCENT2],
                [1.0, ACCENT],
            ],
            colorbar=dict(
                title=dict(text="USD/L", font=dict(color=MUTED, size=10)),
                tickfont=dict(color=MUTED, size=10),
                bgcolor="rgba(0,0,0,0)", bordercolor=BORDER,
                thickness=10,
            ),
            hoverongaps=False,
            hovertemplate="<b>%{y}</b> · %{x}<br>$%{z:.3f} / litre<extra></extra>",
        ))
        fig_heat.update_layout(
            BASE_LAYOUT,
            title_text=f"{heat_fuel} — Annual Average Price Heatmap (USD/litre)",
            xaxis=dict(**AXIS, title="Year"),
            yaxis=dict(**AXIS, title=None, autorange="reversed"),
            height=max(350, len(heat_df) * 26),
            margin=dict(l=150, r=20, t=48, b=40),
        )
        st.plotly_chart(fig_heat, use_container_width=True)


# ── Download ──────────────────────────────────────────────────────────────────

st.markdown('<hr>', unsafe_allow_html=True)
st.markdown(
    f'<p style="font-size:0.76rem;color:{MUTED};margin-bottom:0.75rem;">'
    f'Data: GlobalPetrolPrices.com — Global Fuel Prices Database · '
    f'{df["Country"].nunique()} countries · December 2015 – April 2025 · USD per litre</p>',
    unsafe_allow_html=True,
)

csv = filtered_df.to_csv(index=False).encode("utf-8")
st.download_button(
    label="Download filtered dataset as CSV",
    data=csv,
    file_name="fuel_prices_filtered.csv",
    mime="text/csv",
)
