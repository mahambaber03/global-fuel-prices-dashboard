import streamlit as st
import pandas as pd
import plotly.express as px

# 1. Page Configuration (This gives you a wide, professional layout)
st.set_page_config(page_title="Global Fuel Prices Dashboard", layout="wide")

# 2. App Title
st.title("🌎⛽🌱 Global Fuel Prices Sustainability Dashboard")
st.markdown("Analysing global fuel price trends to inform sustainable economic policies.")

# 3. Sidebar for Interactivity (This hits the 10 marks for 'User Control')
st.sidebar.header("Interactive Filters")
st.sidebar.info("Use these filters to explore the data.")
# We will add actual dropdowns here once the data is loaded

# 4. Main Content Area Layout (Using columns for a clean structure)
col1, col2, col3 = st.columns(3)

with col1:
    st.metric(label="Total Countries Tracked", value="Loading...")
with col2:
    st.metric(label="Average Global Price", value="Loading...")
with col3:
    st.metric(label="Date Range", value="Loading...")

st.divider()

# 5. Chart Placeholders
st.subheader("Fuel Price Trends Over Time")
st.info("Interactive line chart will render here shortly.")