"""World Bank Education Statistics — Interactive EDA Dashboard.

Course: Exploratory Data Analysis
Instructor: Ali Hassan Sherazi
Source: World Bank DataBank — Education Statistics (All Indicators)
URL: https://databank.worldbank.org/source/education-statistics-%5e-all-indicators
License: Creative Commons Attribution 4.0 (CC BY-4.0)
"""
from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

import charts
import filters

# ---------------------------------------------------------------------------
# Page Configuration & Styling
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="World Bank Education Statistics Dashboard",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,600;0,700;1,500&family=Poppins:wght@400;500;600;700&display=swap');

    /* Luminous layered pink & lavender mesh background */
    html, body, [class*="css"], .stApp {
        font-family: 'Poppins', sans-serif !important;
        background:
            radial-gradient(circle at 12% 18%, rgba(255, 255, 255, 0.55) 0%, transparent 42%),
            radial-gradient(circle at 88% 12%, rgba(232, 180, 218, 0.55) 0%, transparent 38%),
            radial-gradient(circle at 80% 85%, rgba(244, 168, 198, 0.45) 0%, transparent 45%),
            linear-gradient(155deg, #FFE6F0 0%, #FAD4E4 48%, #F4C2DA 100%) !important;
        background-attachment: fixed !important;
        color: #2D1F33;
    }
    [data-testid="stAppViewContainer"],
    [data-testid="stHeader"] {
        background: transparent !important;
    }
    .main .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2.8rem;
        max-width: 1420px;
    }

    /* Pill-style tab navigation */
    div[data-baseweb="tab-list"] {
        gap: 0.5rem;
        background: rgba(255, 255, 255, 0.55);
        backdrop-filter: blur(8px);
        padding: 0.4rem;
        border-radius: 14px;
        border: 1px solid rgba(255, 255, 255, 0.8);
        box-shadow: 0 4px 14px rgba(155, 61, 106, 0.08);
    }
    button[data-baseweb="tab"] {
        border-radius: 10px !important;
        padding: 0.55rem 1.15rem !important;
        transition: all 0.22s ease !important;
        border: none !important;
    }
    button[data-baseweb="tab"] p {
        font-family: 'Poppins', sans-serif !important;
        color: #5B3C63 !important;
        font-weight: 600 !important;
        font-size: 0.9rem !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        background: linear-gradient(100deg, #5B2C6F 0%, #AD1457 100%) !important;
        box-shadow: 0 4px 12px rgba(173, 20, 87, 0.28) !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] p {
        color: #FFFFFF !important;
    }
    div[data-baseweb="tab-highlight"] {
        display: none !important;
    }

    /* Header banner — Deep Plum to Berry Rose with luminous accent */
    .hero-banner {
        background:
            radial-gradient(circle at 85% 20%, rgba(255, 224, 240, 0.28) 0%, transparent 45%),
            linear-gradient(125deg, #4A1F5E 0%, #9B2C63 52%, #D16BA5 100%);
        color: #FFFFFF;
        padding: 2rem 2.4rem;
        border-radius: 22px;
        margin-bottom: 1.4rem;
        border: 1px solid rgba(255, 255, 255, 0.28);
        box-shadow: 0 12px 32px rgba(91, 44, 111, 0.25);
    }
    .hero-banner h1 {
        font-family: 'Playfair Display', Georgia, serif !important;
        color: #FFFFFF !important;
        margin: 0 0 0.45rem 0 !important;
        font-size: 2.25rem !important;
        font-weight: 700 !important;
        letter-spacing: 0.01em;
        text-shadow: 0 2px 8px rgba(45, 18, 56, 0.25);
    }
    .hero-banner p {
        font-family: 'Poppins', sans-serif !important;
        color: #FFF0F6 !important;
        margin: 0;
        font-size: 0.98rem;
        line-height: 1.55;
        max-width: 900px;
    }
    .hero-meta {
        margin-top: 1rem;
        display: flex;
        flex-wrap: wrap;
        gap: 0.65rem;
    }
    .hero-pill {
        background: rgba(255, 255, 255, 0.22);
        backdrop-filter: blur(6px);
        border: 1px solid rgba(255, 255, 255, 0.38);
        color: #FFFFFF;
        padding: 0.28rem 0.85rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 500;
        font-family: 'Poppins', sans-serif !important;
    }

    /* Floating glassmorphic KPI cards with hover lift */
    .kpi-card {
        background: rgba(255, 255, 255, 0.92);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.95);
        border-top: 5px solid #5B2C6F;
        border-radius: 16px;
        padding: 1.1rem 1.2rem;
        box-shadow: 0 8px 20px rgba(155, 61, 106, 0.11);
        min-height: 120px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        transition: transform 0.22s ease, box-shadow 0.22s ease;
    }
    .kpi-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 14px 28px rgba(155, 61, 106, 0.18);
    }
    .kpi-card.teal { border-top-color: #AD1457; }
    .kpi-card.gold { border-top-color: #E29578; }
    .kpi-card.coral { border-top-color: #C86D8E; }
    .kpi-label {
        font-family: 'Poppins', sans-serif !important;
        font-size: 0.71rem;
        text-transform: uppercase;
        letter-spacing: 0.07em;
        color: #824B74;
        font-weight: 700;
        margin-bottom: 0.2rem;
        white-space: nowrap;
    }
    .kpi-value {
        font-family: 'Playfair Display', Georgia, serif !important;
        font-size: 1.8rem;
        font-weight: 700;
        color: #3D1E4D;
        line-height: 1.15;
    }
    .kpi-sub {
        font-family: 'Poppins', sans-serif !important;
        font-size: 0.75rem;
        color: #66526E;
        margin-top: 0.28rem;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }

    /* Section headers */
    .section-title {
        font-family: 'Playfair Display', Georgia, serif !important;
        font-size: 1.38rem;
        font-weight: 700;
        color: #5B2C6F;
        border-bottom: 2px solid rgba(173, 20, 87, 0.35);
        padding-bottom: 0.35rem;
        margin: 1.6rem 0 0.95rem 0;
    }

    /* Framed gallery cards for every Matplotlib / Seaborn chart */
    div[data-testid="stImage"],
    div[data-testid="stPyplot"],
    div[data-testid="stImage"] img {
        border-radius: 16px !important;
    }
    div[data-testid="stPyplot"] {
        background: rgba(255, 255, 255, 0.96);
        padding: 0.55rem;
        border: 1px solid rgba(255, 255, 255, 0.95);
        box-shadow: 0 8px 22px rgba(155, 61, 106, 0.11);
        margin-bottom: 0.6rem;
    }

    /* Sidebar polish — soft rose glass with crisp dark plum text */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #FFE8F1 0%, #F7C7DC 100%) !important;
        border-right: 1px solid rgba(200, 109, 142, 0.38);
        box-shadow: 4px 0 18px rgba(155, 61, 106, 0.08);
    }
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 {
        font-family: 'Playfair Display', Georgia, serif !important;
        color: #5B2C6F !important;
    }
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] label p,
    section[data-testid="stSidebar"] .stMarkdown p,
    section[data-testid="stSidebar"] .stCheckbox span,
    section[data-testid="stSidebar"] div[data-testid="stCaptionContainer"] p,
    section[data-testid="stSidebar"] small {
        font-family: 'Poppins', sans-serif !important;
        color: #2D1F33 !important;
    }
    section[data-testid="stSidebar"] div[data-testid="stCaptionContainer"] p {
        color: #5E4368 !important;
    }
    section[data-testid="stSidebar"] button[kind="primary"] {
        background: linear-gradient(100deg, #5B2C6F 0%, #AD1457 100%) !important;
        border: none !important;
        border-radius: 12px !important;
        color: #FFFFFF !important;
        font-family: 'Poppins', sans-serif !important;
        font-weight: 600 !important;
        padding: 0.55rem 1rem !important;
        box-shadow: 0 5px 14px rgba(173, 20, 87, 0.28) !important;
        transition: transform 0.18s ease, box-shadow 0.18s ease !important;
    }
    section[data-testid="stSidebar"] button[kind="primary"]:hover {
        transform: translateY(-1px);
        box-shadow: 0 8px 18px rgba(173, 20, 87, 0.36) !important;
    }

    /* Crisp white inputs on pink sidebar */
    section[data-testid="stSidebar"] input,
    section[data-testid="stSidebar"] div[data-baseweb="select"] > div {
        background-color: rgba(255, 255, 255, 0.94) !important;
        color: #2D1F33 !important;
        border-color: #E2B4CA !important;
        border-radius: 10px !important;
    }
    section[data-testid="stSidebar"] input::placeholder {
        color: #9A7CA3 !important;
    }
    section[data-testid="stSidebar"] div[data-baseweb="select"] span,
    section[data-testid="stSidebar"] div[data-baseweb="select"] svg {
        color: #2D1F33 !important;
        fill: #5B2C6F !important;
    }
    section[data-testid="stSidebar"] a {
        color: #AD1457 !important;
        font-weight: 600;
    }

    /* Insight callout */
    .insight-box {
        background: rgba(255, 255, 255, 0.78);
        backdrop-filter: blur(8px);
        border: 1px solid rgba(255, 255, 255, 0.95);
        border-left: 5px solid #AD1457;
        padding: 0.9rem 1.15rem;
        border-radius: 12px;
        color: #2D1F33;
        font-family: 'Poppins', sans-serif !important;
        font-size: 0.91rem;
        box-shadow: 0 4px 12px rgba(155, 61, 106, 0.08);
        margin-bottom: 1.05rem;
    }

    /* Elegant footer */
    .dashboard-footer {
        text-align: center;
        margin-top: 2.2rem;
        padding: 1rem;
        border-radius: 14px;
        background: rgba(255, 255, 255, 0.52);
        border: 1px solid rgba(255, 255, 255, 0.85);
        color: #5B3C63;
        font-size: 0.82rem;
        font-family: 'Poppins', sans-serif !important;
    }
    .dashboard-footer em {
        font-family: 'Playfair Display', Georgia, serif !important;
        font-style: italic;
        color: #AD1457;
        font-size: 0.9rem;
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Cached Data Loading & Cleaning
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner="Loading and cleaning World Bank Education Statistics...")
def load_dataset():
    csv_path = filters.find_dataset_path()
    raw_df = filters.load_raw_data(csv_path)
    clean_df, report = filters.clean_data(raw_df)
    col_types = filters.detect_column_types(clean_df)
    return raw_df, clean_df, report, col_types, csv_path.name


def render_plot(fig: plt.Figure) -> None:
    """Display a Matplotlib figure and close it immediately to save memory."""
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)


def kpi_card(label: str, value: str, sub: str, accent: str = "") -> str:
    return (
        f'<div class="kpi-card {accent}">'
        f'  <div class="kpi-label">{label}</div>'
        f'  <div class="kpi-value">{value}</div>'
        f'  <div class="kpi-sub" title="{sub}">{sub}</div>'
        f'</div>'
    )


def pick_default_index(options: list[str], keywords: list[str], fallback: int = 0) -> int:
    for kw in keywords:
        for i, opt in enumerate(options):
            if kw.lower() in opt.lower():
                return i
    return min(fallback, max(len(options) - 1, 0))


# ---------------------------------------------------------------------------
# Load Data
# ---------------------------------------------------------------------------
try:
    raw_df, df, cleaning_report, col_types, dataset_filename = load_dataset()
except FileNotFoundError as exc:
    st.error(str(exc))
    st.stop()

time_col = col_types["time_col"]
numeric_cols = col_types["numeric_cols"]
group_cols = col_types["group_cols"]
entity_col = col_types["entity_col"]

if not numeric_cols:
    st.error("No numerical columns were detected in the dataset.")
    st.stop()

# Sensible defaults
default_primary_idx = pick_default_index(numeric_cols, ["primary enrollment", "adult literacy", "completion"])
default_secondary_idx = pick_default_index(numeric_cols, ["adult literacy", "secondary enrollment", "youth literacy"], fallback=min(1, len(numeric_cols) - 1))
default_exp_idx = pick_default_index(numeric_cols, ["expenditure (% gdp)", "expenditure"], fallback=min(2, len(numeric_cols) - 1))

region_col = "Region" if "Region" in df.columns else (group_cols[0] if group_cols else None)
income_col = "Income Group" if "Income Group" in df.columns else (group_cols[1] if len(group_cols) > 1 else None)

min_year = int(df[time_col].min()) if time_col else 2000
max_year = int(df[time_col].max()) if time_col else 2023

all_regions = ["All"] + sorted(df[region_col].dropna().astype(str).unique().tolist()) if region_col else ["All"]
all_incomes = sorted(df[income_col].dropna().astype(str).unique().tolist()) if income_col else []
all_entities = sorted(df[entity_col].dropna().astype(str).unique().tolist()) if entity_col else []


# ---------------------------------------------------------------------------
# Sidebar Filter State & Reset Callback
# ---------------------------------------------------------------------------
def reset_all_filters() -> None:
    st.session_state["f_year_range"] = (min_year, max_year)
    st.session_state["f_region"] = "All"
    st.session_state["f_income"] = []
    st.session_state["f_entities"] = []
    st.session_state["f_search"] = ""
    st.session_state["f_include_missing"] = True
    st.session_state["f_num_col"] = numeric_cols[default_primary_idx]
    series = df[numeric_cols[default_primary_idx]].dropna()
    if not series.empty:
        st.session_state["f_num_range"] = (float(series.min()), float(series.max()))


if "f_num_col" not in st.session_state:
    st.session_state["f_num_col"] = numeric_cols[default_primary_idx]

# ---------------------------------------------------------------------------
# Sidebar Controls (All 6 Required Filters + Reset Button)
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## Dashboard Filters")
    st.caption("All charts and KPI cards update simultaneously when filters change.")

    st.button("↺ Reset / Clear All Filters", on_click=reset_all_filters, use_container_width=True, type="primary")
    st.divider()

    # 1. Search / Text Filter
    search_query = st.text_input(
        "🔍 Search Keyword",
        value=st.session_state.get("f_search", ""),
        placeholder="e.g. Pakistan, South Asia, High...",
        key="f_search",
        help="Searches across country, region, income group, and other text columns.",
    )

    # 2. Date / Time Range Filter
    if time_col:
        year_range = st.slider(
            f"📅 {time_col} Range",
            min_value=min_year,
            max_value=max_year,
            value=st.session_state.get("f_year_range", (min_year, max_year)),
            key="f_year_range",
        )
    else:
        year_range = None

    # 3. Category Filter (Dropdown)
    if region_col:
        selected_region = st.selectbox(
            f"🌍 {region_col} (Category)",
            options=all_regions,
            index=all_regions.index(st.session_state.get("f_region", "All"))
            if st.session_state.get("f_region", "All") in all_regions else 0,
            key="f_region",
        )
    else:
        selected_region = "All"

    # Secondary Category Filter (Income Group)
    if income_col:
        selected_incomes = st.multiselect(
            f"💰 {income_col}",
            options=all_incomes,
            default=st.session_state.get("f_income", []),
            key="f_income",
            placeholder="All income groups",
        )
    else:
        selected_incomes = []

    # 4. Multi-Select Filter (Countries)
    if entity_col:
        selected_entities = st.multiselect(
            f"🏳️ Select {entity_col}(s)",
            options=all_entities,
            default=st.session_state.get("f_entities", []),
            key="f_entities",
            placeholder="All countries (or pick multiple)",
        )
    else:
        selected_entities = []

    st.divider()

    # 5. Numerical Range Slider
    st.markdown("### 📊 Indicator Range Filter")
    filter_num_col = st.selectbox(
        "Indicator for Range Slider & KPIs",
        options=numeric_cols,
        index=numeric_cols.index(st.session_state["f_num_col"])
        if st.session_state["f_num_col"] in numeric_cols else default_primary_idx,
        key="f_num_col",
    )

    num_series = df[filter_num_col].dropna()
    n_min = float(num_series.min()) if not num_series.empty else 0.0
    n_max = float(num_series.max()) if not num_series.empty else 100.0
    if n_min == n_max:
        n_max = n_min + 1.0

    # Safely initialize or clamp range if user switched indicator
    r_min, r_max = round(n_min, 2), round(n_max, 2)
    prev_range = st.session_state.get("f_num_range")
    if (
        prev_range is None
        or prev_range[0] < r_min
        or prev_range[1] > r_max
        or prev_range[0] > prev_range[1]
    ):
        st.session_state["f_num_range"] = (r_min, r_max)

    num_range = st.slider(
        f"{filter_num_col} Range",
        min_value=r_min,
        max_value=r_max,
        key="f_num_range",
    )

    include_missing = st.checkbox(
        "Keep rows with missing values for this indicator",
        value=st.session_state.get("f_include_missing", True),
        key="f_include_missing",
        help="Recommended so other indicators aren't accidentally hidden by World Bank reporting gaps.",
    )

    st.divider()
    st.caption(
        f"**Dataset:** `{dataset_filename}`  \n"
        f"**Source:** [World Bank EdStats](https://databank.worldbank.org/source/education-statistics-%5e-all-indicators)  \n"
        f"**License:** CC BY-4.0 (Open Data)"
    )


# ---------------------------------------------------------------------------
# Apply Linked Filters Globally
# ---------------------------------------------------------------------------
filtered_df = filters.apply_filters(
    df=df,
    time_col=time_col,
    year_range=year_range,
    category_col=region_col,
    category_value=selected_region,
    income_col=income_col,
    income_values=selected_incomes,
    entity_col=entity_col,
    selected_entities=selected_entities,
    numeric_col=filter_num_col,
    numeric_range=num_range,
    include_missing_numeric=include_missing,
    search_query=search_query,
)


# ---------------------------------------------------------------------------
# Top Header Banner
# ---------------------------------------------------------------------------
st.markdown(
    f"""
    <div class="hero-banner">
        <h1>🎓 World Bank Education Statistics Dashboard</h1>
        <p>
            Interactive exploratory data analysis of global literacy, enrollment, completion,
            gender parity, pupil-teacher ratios, and public education spending across
            {df[entity_col].nunique() if entity_col else 0} economies ({min_year}–{max_year}).
        </p>
        <div class="hero-meta">
            <span class="hero-pill">📊 {len(df):,} Cleaned Records</span>
            <span class="hero-pill">📈 {len(numeric_cols)} Education Indicators</span>
            <span class="hero-pill">🔗 6 Linked Filters</span>
            <span class="hero-pill">✅ 10 Required + 2 Bonus Charts</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Top KPI Cards
# ---------------------------------------------------------------------------
kpis = filters.get_kpis(filtered_df, filter_num_col, entity_col, time_col)

c1, c2, c3, c4, c5 = st.columns(5)
with c1:
    pct_shown = len(filtered_df) / max(len(df), 1) * 100
    st.markdown(kpi_card("Filtered Records", f"{kpis['total_records']:,}", f"{pct_shown:.1f}% of {len(df):,} total rows"), unsafe_allow_html=True)
with c2:
    st.markdown(kpi_card("Countries Shown", f"{kpis['unique_entities']:,}", f"Period: {kpis['year_span']}", "teal"), unsafe_allow_html=True)
with c3:
    avg_txt = f"{kpis['avg_val']:.2f}" if kpis["avg_val"] is not None else "N/A"
    st.markdown(kpi_card("Key Average", avg_txt, filter_num_col, "teal"), unsafe_allow_html=True)
with c4:
    hi_txt = f"{kpis['high_val']:.2f}" if kpis["high_val"] is not None else "N/A"
    st.markdown(kpi_card("Notable High", hi_txt, kpis["high_label"], "gold"), unsafe_allow_html=True)
with c5:
    lo_txt = f"{kpis['low_val']:.2f}" if kpis["low_val"] is not None else "N/A"
    st.markdown(kpi_card("Notable Low", lo_txt, kpis["low_label"], "coral"), unsafe_allow_html=True)

if filtered_df.empty:
    st.warning("No rows match your current filters. Click **Reset / Clear All Filters** in the sidebar to restore the full view.")
    st.stop()

st.write("")


# ---------------------------------------------------------------------------
# Main Dashboard Tabs
# ---------------------------------------------------------------------------
tab_main, tab_bonus, tab_clean = st.tabs([
    "📊 Main Dashboard (10 Core Charts)",
    "✨ Bonus Visuals & Deep Dive",
    "🧹 Data Cleaning & Explorer",
])

# ===========================================================================
# TAB 1: ALL 10 REQUIRED CHART TYPES
# ===========================================================================
with tab_main:
    st.markdown(
        f'<div class="insight-box">Showing <strong>{len(filtered_df):,}</strong> filtered observations '
        f'across <strong>{kpis["unique_entities"]}</strong> countries ({kpis["year_span"]}). '
        f'Every chart below is dynamically linked to the sidebar filters.</div>',
        unsafe_allow_html=True,
    )

    # --- SECTION 1: Composition & Frequency (Charts 1 & 9) ---
    st.markdown('<div class="section-title">1. Composition & Categorical Frequency</div>', unsafe_allow_html=True)
    s1_ctrl1, s1_ctrl2 = st.columns(2)
    with s1_ctrl1:
        pie_cat = st.selectbox("Pie Chart Category", group_cols, index=0, key="c_pie_cat")
    with s1_ctrl2:
        count_cat = st.selectbox("Count Plot Category", group_cols, index=min(1, len(group_cols) - 1), key="c_cnt_cat")

    col_a, col_b = st.columns(2)
    with col_a:
        st.caption("**Chart 1 · Pie Chart** — Proportional distribution of records")
        render_plot(charts.make_pie_chart(filtered_df, pie_cat))
    with col_b:
        st.caption("**Chart 9 · Count Plot** — Frequency of categorical observations")
        hue_opt = region_col if region_col and region_col != count_cat else None
        render_plot(charts.make_count_plot(filtered_df, count_cat, hue_col=hue_opt))

    # --- SECTION 2: Trends Over Time (Charts 3 & 8) ---
    st.markdown('<div class="section-title">2. Temporal Trends (Over Time)</div>', unsafe_allow_html=True)
    s2_c1, s2_c2 = st.columns([2, 1])
    with s2_c1:
        trend_metric = st.selectbox("Indicator for Time-Series Charts", numeric_cols, index=numeric_cols.index(filter_num_col), key="c_trend_num")
    with s2_c2:
        trend_group = st.selectbox("Group Series By", ["None"] + group_cols, index=1 if group_cols else 0, key="c_trend_grp")
    trend_grp_val = None if trend_group == "None" else trend_group

    col_c, col_d = st.columns(2)
    with col_c:
        st.caption("**Chart 3 · Line Chart** — Average trend over time")
        render_plot(charts.make_line_chart(filtered_df, time_col, trend_metric, trend_grp_val))
    with col_d:
        st.caption("**Chart 8 · Area Chart** — Cumulative trend over time")
        render_plot(charts.make_area_chart(filtered_df, time_col, trend_metric, trend_grp_val))

    # --- SECTION 3: Category Comparisons & Distributions (Charts 4, 2, 6, 10) ---
    st.markdown('<div class="section-title">3. Category Comparisons & Statistical Distributions</div>', unsafe_allow_html=True)
    s3_c1, s3_c2, s3_c3 = st.columns([2, 1.3, 1])
    with s3_c1:
        dist_metric = st.selectbox("Indicator for Distribution & Bar Charts", numeric_cols, index=numeric_cols.index(filter_num_col), key="c_dist_num")
    with s3_c2:
        bar_choices = ([entity_col] if entity_col else []) + group_cols
        bar_cat = st.selectbox("Bar Chart Comparison Level", bar_choices, index=0, key="c_bar_cat")
    with s3_c3:
        dist_cat = st.selectbox("Group By (Box / Violin)", group_cols, index=min(1, len(group_cols) - 1), key="c_dist_cat")

    col_e, col_f = st.columns(2)
    with col_e:
        st.caption("**Chart 4 · Bar Chart** — Top categories/countries comparison")
        render_plot(charts.make_bar_chart(filtered_df, bar_cat, dist_metric, top_n=12, horizontal=True))
    with col_f:
        st.caption("**Chart 2 · Histogram** — Frequency distribution with KDE, mean & median")
        render_plot(charts.make_histogram(filtered_df, dist_metric, bins=25))

    col_g, col_h = st.columns(2)
    with col_g:
        st.caption("**Chart 6 · Box Plot** — Spread, median, IQR & outliers")
        render_plot(charts.make_box_plot(filtered_df, dist_cat, dist_metric))
    with col_h:
        st.caption("**Chart 10 · Violin Plot** — Distribution & probability density")
        render_plot(charts.make_violin_plot(filtered_df, dist_cat, dist_metric))

    # --- SECTION 4: Relationships & Correlations (Charts 5 & 7) ---
    st.markdown('<div class="section-title">4. Relationships & Feature Correlations</div>', unsafe_allow_html=True)
    s4_c1, s4_c2, s4_c3 = st.columns(3)
    with s4_c1:
        sc_x = st.selectbox("Scatter X-Axis", numeric_cols, index=default_exp_idx, key="c_sc_x")
    with s4_c2:
        sc_y = st.selectbox("Scatter Y-Axis", numeric_cols, index=default_secondary_idx, key="c_sc_y")
    with s4_c3:
        sc_hue = st.selectbox("Scatter Color By", ["None"] + group_cols, index=1 if group_cols else 0, key="c_sc_hue")

    col_i, col_j = st.columns([1.05, 1.2])
    with col_i:
        st.caption("**Chart 5 · Scatter Plot** — Bivariate relationship & linear trend")
        render_plot(charts.make_scatter_plot(filtered_df, sc_x, sc_y, None if sc_hue == "None" else sc_hue))
    with col_j:
        st.caption("**Chart 7 · Heatmap** — Correlation matrix of all education indicators")
        render_plot(charts.make_heatmap(filtered_df, numeric_cols))


# ===========================================================================
# TAB 2: BONUS VISUALS (BUBBLE CHART & PAIR PLOT)
# ===========================================================================
with tab_bonus:
    st.markdown('<div class="section-title">Bonus Chart 1 · Multi-Variable Bubble Chart</div>', unsafe_allow_html=True)
    b1, b2, b3, b4 = st.columns(4)
    with b1:
        bub_x = st.selectbox("X-Axis", numeric_cols, index=default_exp_idx, key="b_x")
    with b2:
        bub_y = st.selectbox("Y-Axis", numeric_cols, index=default_secondary_idx, key="b_y")
    with b3:
        bub_size = st.selectbox("Bubble Size", numeric_cols, index=default_primary_idx, key="b_size")
    with b4:
        bub_hue = st.selectbox("Color Group", ["None"] + group_cols, index=1 if group_cols else 0, key="b_hue")

    render_plot(charts.make_bubble_chart(filtered_df, bub_x, bub_y, bub_size, None if bub_hue == "None" else bub_hue))

    st.markdown('<div class="section-title">Bonus Chart 2 · Pair Plot (Up to 4 Key Indicators)</div>', unsafe_allow_html=True)
    default_pair = [numeric_cols[i] for i in dict.fromkeys([default_primary_idx, default_secondary_idx, default_exp_idx])][:4]
    if len(default_pair) < 3 and len(numeric_cols) >= 3:
        for col in numeric_cols:
            if col not in default_pair:
                default_pair.append(col)
            if len(default_pair) == 3:
                break

    pair_cols = st.multiselect(
        "Select 2 to 4 Indicators for Pair Plot",
        options=numeric_cols,
        default=default_pair,
        max_selections=4,
    )
    pair_hue = st.selectbox("Pair Plot Color Group", ["None"] + group_cols, index=2 if len(group_cols) > 1 else 0, key="p_hue")
    if len(pair_cols) >= 2:
        render_plot(charts.make_pair_plot(filtered_df, pair_cols, None if pair_hue == "None" else pair_hue))
    else:
        st.info("Please select at least 2 numeric indicators to render the Pair Plot.")


# ===========================================================================
# TAB 3: DATA CLEANING REPORT & FILTERED DATA EXPLORER
# ===========================================================================
with tab_clean:
    st.markdown('<div class="section-title">Pandas Data Cleaning & Preprocessing Report</div>', unsafe_allow_html=True)
    r1, r2, r3, r4 = st.columns(4)
    r1.metric("Raw Rows × Cols", f"{cleaning_report['initial_rows']:,} × {cleaning_report['initial_cols']}")
    r2.metric("Cleaned Rows × Cols", f"{cleaning_report['cleaned_rows']:,} × {cleaning_report['cleaned_cols']}")
    r3.metric("Duplicates Removed", f"{cleaning_report['duplicates_removed']:,}")
    r4.metric("Raw Missing Cells", f"{cleaning_report['raw_missing_total']:,} ({cleaning_report['missing_before_pct']}%)")

    st.markdown(
        f"""
        **Cleaning Steps Applied Automatically in `filters.py`:**
        - Standardized column names and stripped leading/trailing whitespace from all text fields.
        - Converted placeholder strings (`""`, `".."`, `"N/A"`, `"null"`, `"-"`) to proper `NaN` values.
        - Removed **{cleaning_report['duplicates_removed']:,}** exact duplicate rows and **{cleaning_report['all_null_rows_dropped']:,}** empty indicator rows.
        - Verified numeric data types and coerced `Year` to integer; flagged **{cleaning_report['negatives_corrected']:,}** invalid negative rate/ratio values.
        - Preserved genuine World Bank missing values as `NaN` so correlations and distributions remain statistically honest (no artificial global-mean spikes).
        - Engineered categorical columns for richer EDA: `{", ".join(cleaning_report["engineered_columns"])}`.
        """
    )

    col_m1, col_m2 = st.columns([1.2, 1])
    with col_m1:
        st.markdown("#### Missing Values by Column (Raw Dataset)")
        st.dataframe(cleaning_report["missing_summary"], use_container_width=True, height=340)
    with col_m2:
        st.markdown("#### Summary Statistics (Filtered Data)")
        st.dataframe(filtered_df[numeric_cols].describe().round(2).T[["count", "mean", "std", "min", "50%", "max"]], use_container_width=True, height=340)

    st.markdown('<div class="section-title">Filtered Dataset Preview & Export</div>', unsafe_allow_html=True)
    st.dataframe(filtered_df.head(500), use_container_width=True, height=360)

    csv_bytes = filtered_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Download Filtered Data as CSV",
        data=csv_bytes,
        file_name="world_bank_education_filtered.csv",
        mime="text/csv",
    )

# ---------------------------------------------------------------------------
# Elegant Footer
# ---------------------------------------------------------------------------
st.markdown(
    """
    <div class="dashboard-footer">
        <em>World Bank Education Statistics</em> · Exploratory Data Analysis Dashboard ·
        Built with Python, Pandas, Matplotlib, Seaborn &amp; Streamlit
    </div>
    """,
    unsafe_allow_html=True,
)
