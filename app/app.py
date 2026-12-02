import sys
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# Let Python find the project's main folder, so "utils" can be imported
ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT))

from utils.uhi_calculator import (
    calculate_uhi_intensity,
    classify_heat,
    get_contributing_factors,
)

st.set_page_config(page_title="UHI Intensity Analyzer", layout="wide")

URBAN_COLOR = "#f47230"  # orange = warm = city
RURAL_COLOR = "#257de0"  # blue = cool = countryside

# ----- Custom design (CSS only, no logic) -----
st.markdown(
    """
    <style>
    /* Page background */
    .stApp {
        background: linear-gradient(180deg, #f4f8fc 0%, #fdf3ec 100%);
        color: #1f2933;
    }
    #MainMenu, footer {visibility: hidden;}

    /* Main title: orange-to-blue gradient */
    h1 {
        background: linear-gradient(90deg, #f47230, #257de0);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800 !important;
        padding-bottom: 0.3rem;
        border-bottom: 3px solid #f47230;
        display: inline-block;
    }
    h2, h3 {
        color: #1b3a57 !important;
        font-weight: 700 !important;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #fff1e6 0%, #e8f1fc 100%);
        border-right: 2px solid #f4723033;
    }
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] label {
        color: #1b3a57 !important;
        font-weight: 600 !important;
    }

    /* Metric cards */
    [data-testid="stMetric"] {
        background-color: #ffffff;
        padding: 18px 20px;
        border-radius: 14px;
        border-top: 5px solid #f47230;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.08);
    }
    [data-testid="stMetricLabel"] p {
        color: #5b6b7a !important;
        font-weight: 600;
    }
    [data-testid="stMetricValue"] {
        color: #1f2933 !important;
        font-weight: 800;
    }
    /* Card 2 = blue, card 3 = purple (works in both rows of cards) */
    [data-testid="column"]:nth-of-type(2) [data-testid="stMetric"],
    [data-testid="stColumn"]:nth-of-type(2) [data-testid="stMetric"] {
        border-top-color: #257de0;
    }
    [data-testid="column"]:nth-of-type(3) [data-testid="stMetric"],
    [data-testid="stColumn"]:nth-of-type(3) [data-testid="stMetric"] {
        border-top-color: #8e44ad;
    }

    /* Heat classification banner */
    [data-testid="stAlert"] {
        border-radius: 12px;
        font-weight: 700;
        box-shadow: 0 3px 10px rgba(0, 0, 0, 0.08);
    }

    /* Table expander */
    [data-testid="stExpander"] {
        background-color: #ffffff;
        border-radius: 12px;
        border: 1px solid #d9e2ec;
    }

    /* Chart and contributing-factors table */
    [data-testid="stPlotlyChart"],
    [data-testid="stDataFrame"] {
        background-color: #ffffff;
        padding: 10px;
        border-radius: 14px;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.08);
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def load_data():
    """Read the CSV once and remember it."""
    df = pd.read_csv(ROOT / "data" / "uhi_dataset.csv")
    df["date"] = pd.to_datetime(df["date"])
    return df


df = load_data()

st.title("Urban Heat Island Intensity Analyzer")

# ----- Sidebar filters -----
st.sidebar.header("Choose a reading")
city = st.sidebar.selectbox("City", sorted(df["city"].unique()))

city_df = df[df["city"] == city]
selected_date = st.sidebar.date_input(
    "Date",
    value=city_df["date"].min().date(),
    min_value=city_df["date"].min().date(),
    max_value=city_df["date"].max().date(),
)

# Find that day's reading
row = city_df[city_df["date"] == pd.Timestamp(selected_date)].iloc[0]

# ----- Calculations (from utils/uhi_calculator.py) -----
uhi = calculate_uhi_intensity(row["urban_temp_c"], row["rural_temp_c"])
label = classify_heat(uhi)

# ----- Show results -----
st.subheader(f"{city} - {selected_date}")

col1, col2, col3 = st.columns(3)
col1.metric("Urban temperature", f"{row['urban_temp_c']} °C")
col2.metric("Rural temperature", f"{row['rural_temp_c']} °C")
col3.metric("UHI Intensity", f"{uhi} °C")

message = f"Heat Classification: {label}"
if label == "High":
    st.error(message)
elif label == "Moderate":
    st.warning(message)
else:
    st.success(message)

# ----- More values for this day -----
st.subheader("Conditions on this day")

col4, col5, col6 = st.columns(3)
col4.metric("Wind speed", f"{row['wind_speed_kmh']} km/h")
col5.metric("Green cover", f"{row['green_cover_pct']}%")
col6.metric("Built-up area", f"{row['built_up_area_pct']}%")

# ----- Temperature comparison chart -----
st.subheader("Temperature comparison: urban vs rural")

fig = go.Figure()
fig.add_trace(go.Scatter(
    x=city_df["date"], y=city_df["urban_temp_c"],
    name="Urban", mode="lines",
    line=dict(color=URBAN_COLOR, width=2),
    hovertemplate="%{y:.1f} °C",
))
fig.add_trace(go.Scatter(
    x=city_df["date"], y=city_df["rural_temp_c"],
    name="Rural", mode="lines",
    line=dict(color=RURAL_COLOR, width=2),
    hovertemplate="%{y:.1f} °C",
))

# Big dots on the date chosen in the sidebar
for column, color in [("urban_temp_c", URBAN_COLOR), ("rural_temp_c", RURAL_COLOR)]:
    fig.add_trace(go.Scatter(
        x=[row["date"]], y=[row[column]], mode="markers",
        marker=dict(size=10, color=color, line=dict(color="white", width=2)),
        showlegend=False, hoverinfo="skip",
    ))

fig.update_layout(
    height=420,
    margin=dict(l=10, r=10, t=30, b=10),
    hovermode="x unified",
    legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
    yaxis=dict(title="Temperature (°C)", gridcolor="rgba(128,128,128,0.2)",
               zeroline=False),
    xaxis=dict(showgrid=False),
)
st.plotly_chart(fig, width="stretch")

with st.expander("View the data as a table"):
    st.dataframe(city_df[["date", "urban_temp_c", "rural_temp_c"]])

# ----- Contributing factors -----
st.subheader("Contributing factors")

factors = get_contributing_factors(
    row["built_up_area_pct"], row["green_cover_pct"], row["wind_speed_kmh"]
)
factors_df = pd.DataFrame(factors)

# Add a symbol so the meaning doesn't depend on color alone
symbols = {"Increases heat": "▲ ", "Reduces heat": "▼ ", "Neutral": "● "}
factors_df["effect"] = factors_df["effect"].apply(lambda e: symbols[e] + e)

factors_df = factors_df.rename(columns={
    "factor": "Factor", "value": "Value", "effect": "Effect", "reason": "Why",
})
st.dataframe(factors_df, hide_index=True, width="stretch")