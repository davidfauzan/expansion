
from pathlib import Path
import html
import json
import re
import unicodedata

import pandas as pd
import streamlit as st
import plotly.express as px


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Rollout Simulation Dashboard",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="collapsed",
)

BASE_DIR = Path(__file__).parent

GREEN = "#16834A"
DARK_GREEN = "#174B35"
LIME = "#A8CF27"
YELLOW = "#E9BD35"
TEXT = "#263D31"
MUTED = "#718176"
BORDER = "#DFE9DC"
PALE = "#F3F8F0"
WHITE = "#FFFFFF"

MONTHS = pd.date_range("2027-05-01", "2028-12-01", freq="MS")
SCENARIOS = ["Agresif", "Phasing"]

PIECES_PER_CARTON = {
    "3s": 180,
    "5s": 200,
    "35s": 210,
    "5kg": 250,
}


# ============================================================
# GLOBAL CSS — LIGHT THEME
# ============================================================

st.html("""
<style>

/* =========================================================
   GLOBAL LIGHT MODE
   ========================================================= */

:root {
    color-scheme: light !important;
}

html,
body,
[data-testid="stApp"],
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
.main {
    background-color: #FFFFFF !important;
    color: #263D31 !important;
}

/* Hide Streamlit toolbar */
[data-testid="stHeader"],
[data-testid="stToolbar"],
[data-testid="stDeployButton"],
[data-testid="stMainMenu"],
[data-testid="stDecoration"],
[data-testid="stStatusWidget"],
footer {
    display: none !important;
}

/* Main container */
.block-container {
    max-width: 1800px !important;
    width: 100% !important;
    padding: 0.8rem 1.1rem 0.5rem !important;
    margin: auto !important;
}

/* Typography */
h1, h2, h3, h4, p, label {
    color: #263D31;
}

[data-testid="stWidgetLabel"] p {
    color: #263D31 !important;
    font-weight: 650 !important;
    font-size: 0.85rem !important;
    margin-bottom: 0.2rem !important;
}


/* =========================================================
   SELECTBOX — FORCE WHITE INCLUDING ARROW BUTTON
   ========================================================= */

/* Apply light color scheme to the complete widget */
[data-testid="stSelectbox"],
[data-testid="stSelectbox"] * {
    color-scheme: light !important;
}

/* Main selectbox container */
[data-testid="stSelectbox"] [data-baseweb="select"] {
    background-color: #FFFFFF !important;
    border-radius: 9px !important;
}

/* Control itself */
[data-testid="stSelectbox"] [data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    border: 1px solid #D7E5D3 !important;
    border-radius: 9px !important;
    box-shadow: none !important;
}

/* All internal elements */
[data-testid="stSelectbox"] [data-baseweb="select"] > div > * {
    background-color: #FFFFFF !important;
    color: #263D31 !important;
    -webkit-text-fill-color: #263D31 !important;
}

/* Selected value */
[data-testid="stSelectbox"] [role="combobox"],
[data-testid="stSelectbox"] [role="combobox"] * {
    background-color: #FFFFFF !important;
    color: #263D31 !important;
    -webkit-text-fill-color: #263D31 !important;
}

/* Arrow container — important */
[data-testid="stSelectbox"] [data-baseweb="select"] > div > div:last-child,
[data-testid="stSelectbox"] [data-baseweb="select"] > div > div:last-child * {
    background-color: #FFFFFF !important;
    color: #263D31 !important;
    fill: #263D31 !important;
    -webkit-text-fill-color: #263D31 !important;
    border-radius: 0 8px 8px 0 !important;
}

/* Arrow icon */
[data-testid="stSelectbox"] svg {
    background-color: transparent !important;
    fill: #263D31 !important;
    color: #263D31 !important;
}

/* Remove dark focus/hover backgrounds */
[data-testid="stSelectbox"] [data-baseweb="select"] > div:hover {
    background-color: #FFFFFF !important;
    border-color: #A9C9A4 !important;
}

[data-testid="stSelectbox"] [data-baseweb="select"] > div:focus-within {
    background-color: #FFFFFF !important;
    border-color: #16834A !important;
    box-shadow: 0 0 0 1px #16834A !important;
}


/* =========================================================
   DROPDOWN POPUP
   ========================================================= */

[data-baseweb="popover"],
[data-baseweb="popover"] > div,
[data-baseweb="menu"],
[data-baseweb="menu"] ul,
[data-baseweb="popover"] ul {
    background-color: #FFFFFF !important;
    color: #263D31 !important;
}

[data-baseweb="popover"] li,
[data-baseweb="popover"] [role="option"],
[data-baseweb="menu"] [role="option"] {
    background-color: #FFFFFF !important;
    color: #263D31 !important;
    -webkit-text-fill-color: #263D31 !important;
}

[data-baseweb="popover"] [role="option"]:hover,
[data-baseweb="menu"] [role="option"]:hover {
    background-color: #F3F8F0 !important;
    color: #174B35 !important;
}

[data-baseweb="popover"] [aria-selected="true"],
[data-baseweb="menu"] [aria-selected="true"] {
    background-color: #F3F8F0 !important;
    color: #174B35 !important;
}


/* =========================================================
   NUMBER INPUT
   ========================================================= */

[data-testid="stNumberInput"] input {
    background-color: #FFFFFF !important;
    color: #263D31 !important;
    -webkit-text-fill-color: #263D31 !important;
    border-color: #D7E5D3 !important;
}

[data-testid="stNumberInput"] button {
    background-color: #F3F8F0 !important;
    color: #263D31 !important;
    border-color: #D7E5D3 !important;
}

[data-testid="stNumberInput"] button:hover {
    background-color: #E7F1E3 !important;
}


/* =========================================================
   CHECKBOX AND SLIDER
   ========================================================= */

[data-testid="stCheckbox"] label,
[data-testid="stCheckbox"] label p {
    color: #263D31 !important;
}

[data-testid="stSlider"] {
    color: #16834A !important;
}

[data-testid="stSlider"] [role="slider"] {
    background-color: #16834A !important;
    border-color: #16834A !important;
}


/* =========================================================
   CAPTIONS AND SPACING
   ========================================================= */

[data-testid="stCaptionContainer"] p {
    color: #718176 !important;
    font-size: 0.78rem !important;
}

[data-testid="stVerticalBlock"] {
    gap: 0.55rem !important;
}


/* =========================================================
   HEADER
   ========================================================= */

.top-header {
    background: linear-gradient(
        105deg,
        #174B35 0%,
        #16834A 72%,
        #91BD32 100%
    );
    border-radius: 12px;
    padding: 13px 20px;
    margin-bottom: 14px;
    min-height: 76px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    box-sizing: border-box;
}

.top-kicker {
    color: #E3F2BC;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 2px;
    margin-bottom: 4px;
}

.top-title {
    color: #FFFFFF;
    font-size: 23px;
    line-height: 1.2;
    font-weight: 800;
}

.top-subtitle {
    color: #E5F0E6;
    font-size: 11px;
    margin-top: 3px;
}

.header-tag {
    color: #E3F2BC;
    font-size: 11px;
    font-weight: 700;
    border: 1px solid rgba(255,255,255,.35);
    border-radius: 22px;
    padding: 8px 13px;
    white-space: nowrap;
}


/* =========================================================
   SECTION TITLES
   ========================================================= */

.section-title {
    color: #174B35 !important;
    font-size: 15px;
    font-weight: 800;
    margin: 8px 0 5px 2px;
}


/* =========================================================
   KPI CARDS
   ========================================================= */

.kpi-card {
    background: #F3F8F0;
    border: 1px solid #DFE9DC;
    border-top: 4px solid var(--accent);
    border-radius: 12px;
    padding: 12px 15px;
    min-height: 108px;
    box-sizing: border-box;
}

.kpi-name {
    color: #174B35;
    font-size: 14px;
    font-weight: 800;
    margin-bottom: 7px;
}

.kpi-label {
    color: #718176;
    font-size: 10px;
    font-weight: 700;
}

.kpi-value {
    color: #16834A;
    font-size: 23px;
    line-height: 1.2;
    font-weight: 800;
    margin: 3px 0 7px;
}

.kpi-foot {
    color: #718176;
    font-size: 11px;
    line-height: 1.5;
}


/* =========================================================
   PLOTLY CHARTS
   ========================================================= */

[data-testid="stPlotlyChart"] {
    background: #FFFFFF !important;
    border: 1px solid #DFE9DC;
    border-radius: 12px;
    padding: 5px;
}


/* =========================================================
   RESPONSIVE
   ========================================================= */

@media (max-width: 900px) {
    .top-title {
        font-size: 19px;
    }

    .header-tag {
        font-size: 9px;
    }
}

</style>
""")


# ============================================================
# LOAD DATA
# ============================================================

@st.cache_data
def load_data():

    source = pd.read_csv(BASE_DIR / "source_data.csv")
    schedule = pd.read_csv(BASE_DIR / "scenario_schedule.csv")

    source["month"] = pd.to_datetime(source["month"])

    schedule["opening_month"] = pd.to_datetime(
        schedule["opening_month"]
    )

    source["sku"] = (
        source["sku"].astype(str).str.strip().str.lower()
    )

    return source, schedule


@st.cache_data
def load_boundaries():

    with open(
        BASE_DIR / "rollout_boundaries.geojson",
        "r",
        encoding="utf-8"
    ) as f:
        return json.load(f)


try:

    df, df_schedule = load_data()

except Exception as error:

    st.error(f"Gagal membaca file data: {error}")
    st.stop()


# ============================================================
# HEADER
# ============================================================

st.html("""
<div class="top-header">
    <div>
        <div class="top-kicker">REGIONAL EXPANSION</div>
        <div class="top-title">Rollout Simulation Dashboard</div>
        <div class="top-subtitle">
            Jawa Barat · Jawa Timur · Jawa Tengah &amp; DIY
        </div>
    </div>

    <div class="header-tag">
        MAY 2027 — DEC 2028
    </div>
</div>
""")


# ============================================================
# FILTERS
# ============================================================

regions = ["Semua"] + sorted(
    df["region"].dropna().unique().tolist()
)

skus = ["Semua"] + sorted(
    df["sku"].dropna().unique().tolist()
)

f1, f2, f3, f4, f5 = st.columns(
    [1.15, 1.05, 1.0, 1.0, 2.2],
    gap="small"
)

with f1:

    selected_region = st.selectbox(
        "Region",
        regions,
        key="region_filter"
    )

with f2:

    selected_sku = st.selectbox(
        "SKU",
        skus,
        key="sku_filter"
    )

with f3:

    unit = st.selectbox(
        "Satuan",
        ["Revenue (Rp)", "Karton", "Pieces"],
        key="unit_filter"
    )

with f4:

    price = st.number_input(
        "Harga / pcs",
        min_value=1,
        value=850,
        step=50,
        key="price_input"
    )

with f5:

    selected_month = st.select_slider(
        "Bulan simulasi",
        options=MONTHS,
        value=MONTHS[0],
        format_func=lambda x: x.strftime("%b %Y"),
        key="month_slider"
    )


c_check, c_note = st.columns(
    [1.7, 4.3],
    gap="small"
)

with c_check:

    match_aggressive = st.checkbox(
        "Samakan volume Agresif dengan Phasing",
        value=False,
        key="match_volume"
    )

with c_note:

    st.caption(
        f"Menampilkan performa sampai "
        f"{selected_month.strftime('%B %Y')} · "
        f"Geser slider untuk mengubah periode simulasi."
    )


# ============================================================
# SIMULATION ENGINE
# ============================================================

def simulate(scenario, cutoff=False):

    if scenario == "Agresif":

        start_col = (
            "phasing"
            if match_aggressive
            else "aggressive"
        )

    else:

        start_col = "phasing"


    schedule = df_schedule[
        df_schedule["scenario"] == scenario
    ].copy()

    data = df.copy()


    # Region filter
    if selected_region != "Semua":

        data = data[
            data["region"] == selected_region
        ]

        schedule = schedule[
            schedule["region"] == selected_region
        ]


    # SKU filter
    if selected_sku != "Semua":

        data = data[
            data["sku"] == selected_sku
        ]


    # Attach opening schedule
    data = data.merge(
        schedule[
            ["region", "city", "opening_month"]
        ],
        on=["region", "city"],
        how="inner"
    )


    # First positive month for each city and SKU
    first_positive = (
        data[data[start_col] > 0]
        .groupby(
            ["region", "city", "sku"]
        )["month"]
        .min()
        .rename("profile_start")
    )

    data = data.join(
        first_positive,
        on=["region", "city", "sku"]
    )

    data = data.dropna(
        subset=["profile_start"]
    ).copy()

    data = data[
        data["month"] >= data["profile_start"]
    ].copy()


    # Calculate month offset
    offset = (
        data["month"].dt.to_period("M").astype("int64")
        - data["profile_start"].dt.to_period("M").astype("int64")
    )


    # Shift profile to city opening month
    shifted_month = (
        data["opening_month"].dt.to_period("M")
        + offset
    )

    data["simulation_month"] = (
        shifted_month.dt.to_timestamp()
    )


    # Simulation horizon
    data = data[
        data["simulation_month"].between(
            MONTHS[0],
            MONTHS[-1]
        )
    ].copy()


    if cutoff:

        data = data[
            data["simulation_month"] <= selected_month
        ].copy()


    data["volume"] = data[start_col]


    # Revenue
    if unit == "Revenue (Rp)":

        data["value"] = (
            data["volume"]
            * data["conversion_factor"]
            * price
        )


    # Pieces
    elif unit == "Pieces":

        data["pieces_per_carton"] = (
            data["sku"].map(PIECES_PER_CARTON)
        )

        if data["pieces_per_carton"].isna().any():

            unknown = sorted(
                data.loc[
                    data["pieces_per_carton"].isna(),
                    "sku"
                ].astype(str).unique()
            )

            raise ValueError(
                "Konversi Pieces belum tersedia untuk SKU: "
                + ", ".join(unknown)
            )

        data["value"] = (
            data["volume"]
            * data["pieces_per_carton"]
        )


    # Carton
    else:

        data["value"] = data["volume"]


    return data, schedule


try:

    results = {
        scenario: simulate(scenario, cutoff=True)
        for scenario in SCENARIOS
    }

except Exception as error:

    st.error(f"Gagal menjalankan simulasi: {error}")
    st.stop()


# ============================================================
# KPI CARDS
# ============================================================

summary = {}

for scenario in SCENARIOS:

    data, schedule = results[scenario]

    opened = (
        schedule[
            schedule["opening_month"] <= selected_month
        ][["region", "city"]]
        .drop_duplicates()
        .shape[0]
    )

    monthly_value = data.loc[
        data["simulation_month"] == selected_month,
        "value"
    ].sum()

    cumulative_value = data["value"].sum()

    summary[scenario] = {
        "opened": opened,
        "monthly": monthly_value,
        "cumulative": cumulative_value
    }


st.markdown(
    '<div class="section-title">Scenario Comparison</div>',
    unsafe_allow_html=True
)

kpi_cols = st.columns(2, gap="medium")

accents = [GREEN, LIME]

for i, scenario in enumerate(SCENARIOS):

    item = summary[scenario]

    if unit == "Revenue (Rp)":

        monthly_display = f"Rp {item['monthly']:,.0f}"
        cumulative_display = f"Rp {item['cumulative']:,.0f}"

    elif unit == "Pieces":

        monthly_display = f"{item['monthly']:,.0f} pieces"
        cumulative_display = f"{item['cumulative']:,.0f} pieces"

    else:

        monthly_display = f"{item['monthly']:,.0f} karton"
        cumulative_display = f"{item['cumulative']:,.0f} karton"


    with kpi_cols[i]:

        st.html(f"""
        <div class="kpi-card" style="--accent:{accents[i]}">

            <div class="kpi-name">
                {html.escape(scenario)}
            </div>

            <div class="kpi-label">
                KOTA DIBUKA
            </div>

            <div class="kpi-value">
                {item['opened']:,}
                <span style="
                    font-size:13px;
                    color:#718176;
                    font-weight:600
                ">
                    / 102
                </span>
            </div>

            <div class="kpi-foot">
                Bulanan:
                <b style="color:#174B35">
                    {monthly_display}
                </b>

                &nbsp;·&nbsp;

                Kumulatif:
                <b style="color:#174B35">
                    {cumulative_display}
                </b>
            </div>

        </div>
        """)


# ============================================================
# MAP HELPERS
# ============================================================

def normalize_map_name(value):

    value = str(value).strip().upper()

    value = unicodedata.normalize(
        "NFKD",
        value
    )

    value = "".join(
        ch for ch in value
        if not unicodedata.combining(ch)
    )

    value = value.replace("/", " ")

    value = re.sub(
        r"[^A-Z0-9 ]+",
        " ",
        value
    )

    value = re.sub(
        r"\b(KABUPATEN|KAB|KOTA|KOT)\b",
        " ",
        value
    )

    return " ".join(value.split())


def map_region_name(value):

    return {
        "JABAR": "Jabar",
        "JATIM": "Jatim",
        "JATENG": "Jateng+DIY",
        "JABARAT": "Jabar"
    }.get(
        str(value).strip().upper(),
        str(value).strip()
    )


def map_city_alias(value):

    key = normalize_map_name(value)

    aliases = {
        "KAWARANG": "KARAWANG",
        "JOGJAKARTA": "YOGYAKARTA",
        "GUNUNG KIDUL": "GUNUNGKIDUL",
        "PURWOKERTO": "BANYUMAS",
        "SOLO SURAKARTA": "SURAKARTA",
    }

    return aliases.get(key, key)


# ============================================================
# MAP AND CHART LAYOUT
# ============================================================

left, right = st.columns(
    [1.35, 1],
    gap="medium"
)


# ============================================================
# GEOGRAPHIC ROLLOUT MAP
# ============================================================

with left:

    st.markdown(
        '<div class="section-title">Geographic Rollout Map</div>',
        unsafe_allow_html=True
    )

    map_scenario = st.selectbox(
        "Skenario peta",
        SCENARIOS,
        key="map_scenario",
        label_visibility="collapsed"
    )

    try:

        boundary_geojson = load_boundaries()

        _, map_schedule = results[map_scenario]

        map_schedule = map_schedule[
            ["region", "city", "opening_month"]
        ].drop_duplicates().copy()


        map_schedule["map_region"] = (
            map_schedule["region"].apply(map_region_name)
        )

        map_schedule["map_city"] = (
            map_schedule["city"].apply(map_city_alias)
        )


        map_schedule.loc[
            map_schedule["city"]
            .astype(str)
            .str.upper()
            .str.contains("KUNINGAN KOTA"),
            "map_city"
        ] = "KUNINGAN KOTA"


        opened_lookup = {
            (row.map_region, row.map_city): row.opening_month
            for row in map_schedule.itertuples(index=False)
        }


        map_rows = []
        map_features = []


        for feature in boundary_geojson["features"]:

            props = feature["properties"]

            region_name = props["region"]
            admin_name = props["admin_area"]


            if (
                selected_region != "Semua"
                and region_name != map_region_name(selected_region)
            ):
                continue


            map_features.append(feature)

            opening = opened_lookup.get(
                (
                    region_name,
                    map_city_alias(admin_name)
                )
            )


            if opening is None:

                status = "Belum terpetakan"
                opening_label = "Belum terpetakan"

            elif opening > selected_month:

                status = "Belum dibuka"
                opening_label = opening.strftime("%b %Y")

            elif opening == selected_month:

                status = "Baru dibuka"
                opening_label = opening.strftime("%b %Y")

            else:

                status = "Sudah dibuka"
                opening_label = opening.strftime("%b %Y")


            map_rows.append({
                "map_key": props["map_key"],
                "region": region_name,
                "Wilayah": admin_name,
                "Bulan pembukaan": opening_label,
                "Status": status
            })


        map_df = pd.DataFrame(map_rows)

        map_geojson = {
            "type": "FeatureCollection",
            "features": map_features
        }


        if not map_df.empty:

            map_fig = px.choropleth(
                map_df,
                geojson=map_geojson,
                locations="map_key",
                featureidkey="properties.map_key",
                color="Status",
                hover_name="Wilayah",
                hover_data={
                    "region": True,
                    "Bulan pembukaan": True,
                    "Status": True,
                    "map_key": False
                },
                category_orders={
                    "Status": [
                        "Sudah dibuka",
                        "Baru dibuka",
                        "Belum dibuka",
                        "Belum terpetakan"
                    ]
                },
                color_discrete_map={
                    "Sudah dibuka": GREEN,
                    "Baru dibuka": YELLOW,
                    "Belum dibuka": "#DCE5DE",
                    "Belum terpetakan": "#F1F3F1"
                }
            )


            map_fig.update_geos(
                fitbounds="locations",
                visible=False,
                showcountries=False,
                showcoastlines=False,
                showframe=False,
                bgcolor=WHITE
            )


            map_fig.update_traces(
                marker_line_color=WHITE,
                marker_line_width=0.65
            )


            map_fig.update_layout(
                height=390,
                margin=dict(
                    l=0,
                    r=0,
                    t=5,
                    b=5
                ),
                paper_bgcolor=WHITE,
                plot_bgcolor=WHITE,
                font=dict(
                    family="Arial",
                    color=TEXT,
                    size=11
                ),
                legend=dict(
                    title="Status rollout",
                    font=dict(
                        size=10,
                        color=TEXT
                    ),
                    orientation="h",
                    yanchor="bottom",
                    y=0,
                    xanchor="center",
                    x=0.5,
                    bgcolor="rgba(255,255,255,0.95)"
                )
            )


            st.plotly_chart(
                map_fig,
                use_container_width=True,
                config={
                    "displayModeBar": False
                },
                key="rollout_map"
            )


            matched_count = int(
                (
                    map_df["Status"] != "Belum terpetakan"
                ).sum()
            )

            st.caption(
                f"{matched_count}/{len(map_df)} wilayah terpetakan."
            )


        else:

            st.info(
                "Tidak ada polygon untuk filter wilayah ini."
            )


    except FileNotFoundError:

        st.warning(
            "File rollout_boundaries.geojson tidak ditemukan."
        )


    except Exception as error:

        st.error(
            f"Peta gagal dimuat: {error}"
        )


# ============================================================
# CUMULATIVE PERFORMANCE CHART
# ============================================================

with right:

    st.markdown(
        '<div class="section-title">Cumulative Performance</div>',
        unsafe_allow_html=True
    )

    chart_parts = []


    for scenario in SCENARIOS:

        data, _ = simulate(
            scenario,
            cutoff=False
        )

        monthly = (
            data.groupby("simulation_month")["value"]
            .sum()
            .reindex(MONTHS, fill_value=0)
            .cumsum()
            .reset_index()
        )

        monthly.columns = [
            "Bulan",
            "Nilai"
        ]

        monthly["Skenario"] = scenario

        chart_parts.append(monthly)


    chart_df = pd.concat(
        chart_parts,
        ignore_index=True
    )


    fig = px.line(
        chart_df,
        x="Bulan",
        y="Nilai",
        color="Skenario",
        markers=False,
        template="plotly_white",
        color_discrete_map={
            "Agresif": GREEN,
            "Phasing": LIME
        }
    )


    fig.update_traces(
        line=dict(width=3)
    )


    fig.update_layout(
        height=390,
        margin=dict(
            l=8,
            r=8,
            t=10,
            b=5
        ),
        paper_bgcolor=WHITE,
        plot_bgcolor=WHITE,
        font=dict(
            family="Arial",
            size=11,
            color=TEXT
        ),
        legend=dict(
            title=None,
            font=dict(
                color=TEXT,
                size=10
            ),
            orientation="h",
            yanchor="bottom",
            y=1.0,
            xanchor="right",
            x=1
        ),
        xaxis=dict(
            title=None,
            tickfont=dict(
                color=MUTED,
                size=10
            ),
            showgrid=False,
            linecolor=BORDER,
            nticks=6
        ),
        yaxis=dict(
            title=None,
            tickfont=dict(
                color=MUTED,
                size=10
            ),
            gridcolor="#E8EEE5",
            zeroline=False,
            tickformat="~s"
        ),
        hovermode="x unified"
    )


    st.plotly_chart(
        fig,
        use_container_width=True,
        config={
            "displayModeBar": False
        },
        key="cumulative_chart"
    )


# ============================================================
# FOOTER
# ============================================================

st.html("""
<div style="
    text-align:center;
    padding:8px 0 4px;
    color:#9AA79D;
    font-size:10px;
    letter-spacing:1.1px;
    font-weight:650;
">
    ROLLOUT SIMULATION · REGIONAL EXPANSION
</div>
""")
