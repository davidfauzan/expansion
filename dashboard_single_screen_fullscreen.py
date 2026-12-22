from pathlib import Path
import html
import json
import re
import unicodedata

import pandas as pd
import streamlit as st
import plotly.express as px


# ============================================================
# CONFIG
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

MONTHS = pd.date_range("2027-05-01", "2028-12-01", freq="MS")
SCENARIOS = ["Agresif", "Phasing"]


# ============================================================
# LOAD DATA
# ============================================================

@st.cache_data
def load_data():
    source = pd.read_csv(BASE_DIR / "source_data.csv")
    schedule = pd.read_csv(BASE_DIR / "scenario_schedule.csv")

    source["month"] = pd.to_datetime(source["month"])
    schedule["opening_month"] = pd.to_datetime(schedule["opening_month"])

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
# CSS — ULTRA COMPACT FULLSCREEN STYLE
# ============================================================

st.html("""
<style>
    /* Remove Streamlit chrome */
    [data-testid="stHeader"],
    [data-testid="stToolbar"],
    [data-testid="stDeployButton"],
    [data-testid="stMainMenu"],
    [data-testid="stDecoration"],
    [data-testid="stStatusWidget"] {
        display: none !important;
        visibility: hidden !important;
        height: 0 !important;
        min-height: 0 !important;
    }

    header[data-testid="stHeader"],
    #MainMenu,
    footer {
        display: none !important;
        visibility: hidden !important;
    }

    /* Page canvas */
    html, body,
    [data-testid="stApp"],
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"],
    .main {
        background: #FFFFFF !important;
        color: #263D31 !important;
    }

    [data-testid="stAppViewContainer"] {
        padding-top: 0 !important;
        margin-top: 0 !important;
    }

    [data-testid="stMain"] {
        padding-top: 0 !important;
    }

    .block-container {
        max-width: 1800px !important;
        width: 100% !important;
        padding: 0.75rem 1rem 0.35rem !important;
        margin: 0 auto !important;
    }

    /* Typography */
    h1, h2, h3, h4, p, label {
        color: #263D31;
    }

    [data-testid="stWidgetLabel"] p {
        color: #263D31 !important;
        font-weight: 650 !important;
        font-size: 0.78rem !important;
        margin-bottom: 0.15rem !important;
    }

    /* Inputs */
    [data-testid="stSelectbox"] [data-baseweb="select"] > div,
    [data-testid="stNumberInput"] input {
        background: #FFFFFF !important;
        border-color: #D7E5D3 !important;
        color: #263D31 !important;
        min-height: 2.25rem !important;
    }

    [data-testid="stSelectbox"] *,
    [data-testid="stNumberInput"] input {
        color: #263D31 !important;
        -webkit-text-fill-color: #263D31 !important;
    }

    [data-testid="stSlider"] {
        padding-top: 0 !important;
        padding-bottom: 0 !important;
    }

    [data-testid="stSelectbox"],
    [data-testid="stNumberInput"] {
        margin-bottom: 0 !important;
    }

    [data-testid="stSlider"] [role="slider"] {
        background: #16834A !important;
        border-color: #16834A !important;
    }

    [data-testid="stCheckbox"] label,
    [data-testid="stCheckbox"] label p {
        color: #263D31 !important;
        font-size: 0.75rem !important;
    }

    [data-testid="stCaptionContainer"] {
        color: #718176 !important;
    }

    [data-testid="stCaptionContainer"] p {
        font-size: 9px !important;
        margin-top: 0 !important;
        margin-bottom: 0 !important;
    }

    [data-testid="stMarkdownContainer"] {
        margin-bottom: 0 !important;
    }

    [data-testid="stPlotlyChart"] {
        margin-top: 0 !important;
        margin-bottom: 0 !important;
        background: #FFFFFF !important;
        border: 1px solid #DFE9DC;
        border-radius: 13px;
        padding: 4px;
    }

    hr {
        border-color: #DFE9DC !important;
        margin: 0.2rem 0 !important;
    }

    /* Header */
    .top-header {
        background: linear-gradient(
            105deg,
            #174B35 0%,
            #16834A 72%,
            #91BD32 100%
        );
        border-radius: 10px;
        padding: 9px 16px;
        margin: 0 0 7px 0;
        min-height: 58px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        box-sizing: border-box;
        overflow: visible;
    }

    .top-kicker {
        color: #E3F2BC;
        font-size: 9px;
        font-weight: 800;
        letter-spacing: 1.8px;
        margin-bottom: 3px;
    }

    .top-title {
        color: #FFFFFF;
        font-size: 19px;
        line-height: 1.15;
        font-weight: 800;
        letter-spacing: -0.35px;
    }

    .top-subtitle {
        color: #E5F0E6;
        font-size: 9px;
        margin-top: 2px;
    }

    .header-tag {
        color: #E3F2BC;
        font-size: 10px;
        font-weight: 700;
        border: 1px solid rgba(255,255,255,.3);
        border-radius: 20px;
        padding: 6px 11px;
        white-space: nowrap;
    }

    /* KPI cards */
    .kpi-card {
        background: #F3F8F0;
        border: 1px solid #DFE9DC;
        border-top: 3px solid var(--accent);
        border-radius: 10px;
        padding: 7px 10px 6px;
        min-height: 70px;
        box-sizing: border-box;
    }

    .kpi-name {
        color: #174B35;
        font-size: 11px;
        font-weight: 800;
        margin-bottom: 3px;
    }

    .kpi-label {
        color: #718176;
        font-size: 9px;
        font-weight: 650;
    }

    .kpi-value {
        color: #16834A;
        font-size: 16px;
        line-height: 1.1;
        font-weight: 800;
        margin: 1px 0 4px;
        overflow-wrap: anywhere;
    }

    .kpi-foot {
        color: #718176;
        font-size: 9px;
    }

    .section-title {
        color: #174B35;
        font-size: 12px;
        font-weight: 800;
        margin: 0 0 1px 2px;
    }

    .section-sub {
        color: #718176;
        font-size: 10px;
        margin: 0 0 5px 2px;
    }

    [data-testid="stVerticalBlock"] {
        gap: 0.35rem !important;
    }

    @media (max-height: 820px) {
        .block-container {
            padding-top: 0.55rem !important;
            padding-bottom: 0.2rem !important;
        }

        .top-header {
            min-height: 54px;
            padding-top: 7px;
            padding-bottom: 7px;
        }
    }
</style>
""")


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
  <div class="header-tag">MAY 2027 — DEC 2028</div>
</div>
""")


# ============================================================
# FILTERS + TIMELINE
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
        key="ss_region"
    )

with f2:
    selected_sku = st.selectbox(
        "SKU",
        skus,
        key="ss_sku"
    )

with f3:
    unit = st.selectbox(
        "Satuan",
        ["Revenue (Rp)", "Karton", "Pieces"],
        key="ss_unit"
    )

with f4:
    price = st.number_input(
        "Harga / pcs",
        min_value=1,
        value=850,
        step=50,
        key="ss_price"
    )

with f5:
    selected_month = st.select_slider(
        "Bulan simulasi",
        options=MONTHS,
        value=MONTHS[0],
        format_func=lambda x: x.strftime("%b %Y"),
        key="ss_month"
    )


c_check, c_note = st.columns(
    [1.55, 4.45],
    gap="small"
)

with c_check:
    match_aggressive = st.checkbox(
        "Samakan volume Agresif dengan Phasing",
        value=False,
        key="ss_match"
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

    if unit == "Revenue (Rp)":
        data["value"] = (
            data["volume"]
            * data["conversion_factor"]
            * price
        )

    elif unit == "Pieces":
        # Conversion from carton to pieces based on SKU
        pieces_per_carton = {
            "3s": 3 * 60,
            "5s": 5 * 40,
            "35s": 35 * 6,
            "5kg": 250,
        }

        sku_key = (
            data["sku"]
            .astype(str)
            .str.strip()
            .str.lower()
        )

        data["pieces_per_carton"] = sku_key.map(
            pieces_per_carton
        )

        # Stop rather than silently calculate incorrect pieces
        if data["pieces_per_carton"].isna().any():
            unknown_skus = sorted(
                data.loc[
                    data["pieces_per_carton"].isna(),
                    "sku"
                ].astype(str).unique().tolist()
            )
            raise ValueError(
                "Konversi pieces belum tersedia untuk SKU: "
                + ", ".join(unknown_skus)
            )

        data["value"] = (
            data["volume"] * data["pieces_per_carton"]
        )

    else:
        data["value"] = data["volume"]

    return data, schedule


results = {
    scenario: simulate(scenario, cutoff=True)
    for scenario in SCENARIOS
}


# ============================================================
# KPI CARDS — TWO SCENARIOS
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

kpi_cols = st.columns(2, gap="small")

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
          <div class="kpi-name">{html.escape(scenario)}</div>

          <div class="kpi-label">KOTA DIBUKA</div>

          <div class="kpi-value">
            {item['opened']:,}
            <span style="
                font-size:10px;
                font-weight:600;
                color:#718176
            ">/ 102</span>
          </div>

          <div class="kpi-foot">
            Bulanan:
            <b style="color:#174B35">{monthly_display}</b>
            &nbsp;·&nbsp;
            Kumulatif:
            <b style="color:#174B35">{cumulative_display}</b>
          </div>
        </div>
        """)


# ============================================================
# MAP HELPERS
# ============================================================

def normalize_map_name(value):

    value = str(value).strip().upper()
    value = unicodedata.normalize("NFKD", value)

    value = "".join(
        ch for ch in value
        if not unicodedata.combining(ch)
    )

    value = value.replace("/", " ")
    value = re.sub(r"[^A-Z0-9 ]+", " ", value)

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
# MAIN VISUALS — MAP + CUMULATIVE CHART
# ============================================================

left, right = st.columns(
    [1.38, 1],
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
        key="ss_map_scenario",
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

                status = "Belum ada jadwal / belum terpetakan"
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
                        "Belum ada jadwal / belum terpetakan"
                    ]
                },
                color_discrete_map={
                    "Sudah dibuka": GREEN,
                    "Baru dibuka": YELLOW,
                    "Belum dibuka": "#DCE5DE",
                    "Belum ada jadwal / belum terpetakan": "#F1F3F1"
                }
            )

            map_fig.update_geos(
                fitbounds="locations",
                visible=False,
                showcountries=False,
                showcoastlines=False,
                showframe=False,
                bgcolor="#FFFFFF"
            )

            map_fig.update_traces(
                marker_line_color="#FFFFFF",
                marker_line_width=0.65
            )

            map_fig.update_layout(
                height=270,
                margin=dict(l=0, r=0, t=0, b=0),
                paper_bgcolor="#FFFFFF",
                plot_bgcolor="#FFFFFF",
                legend=dict(
                    title=dict(
                        text="Status rollout",
                        font=dict(
                            family="Arial",
                            size=10,
                            color=TEXT
                        )
                    ),
                    font=dict(
                        family="Arial",
                        size=9,
                        color=TEXT
                    ),
                    orientation="h",
                    yanchor="bottom",
                    y=0.0,
                    xanchor="center",
                    x=0.5,
                    bgcolor="rgba(255,255,255,0.96)",
                    bordercolor=BORDER,
                    borderwidth=0
                ),
                font=dict(
                    family="Arial",
                    color=TEXT
                )
            )

            st.plotly_chart(
                map_fig,
                use_container_width=True,
                config={"displayModeBar": False},
                key="ss_map"
            )

            matched_count = int(
                (
                    map_df["Status"]
                    != "Belum ada jadwal / belum terpetakan"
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
            "File rollout_boundaries.geojson tidak ditemukan "
            "di folder dashboard."
        )

    except Exception as error:

        st.error(f"Peta gagal dimuat: {error}")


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

        monthly.columns = ["Bulan", "Nilai"]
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
        line=dict(width=2.5)
    )

    fig.update_layout(
        height=270,
        margin=dict(l=5, r=5, t=4, b=4),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(
            family="Arial",
            size=10,
            color=TEXT
        ),
        legend=dict(
            title=None,
            font=dict(
                color=TEXT,
                size=9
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
                size=9
            ),
            showgrid=False,
            linecolor=BORDER,
            nticks=6
        ),
        yaxis=dict(
            title=None,
            tickfont=dict(
                color=MUTED,
                size=9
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
        config={"displayModeBar": False},
        key="ss_cumulative"
    )


# ============================================================
# FOOTER
# ============================================================

st.html("""
<div style="
    text-align:center;
    padding:2px 0 0;
    color:#9AA79D;
    font-size:9px;
    letter-spacing:1.1px;
    font-weight:650;
">
    ROLLOUT SIMULATION · REGIONAL EXPANSION
</div>
""")
