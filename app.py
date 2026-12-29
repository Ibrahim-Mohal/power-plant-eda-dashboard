from __future__ import annotations

import html
from pathlib import Path
from typing import List, Optional

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

import charts
import filters


st.set_page_config(
    page_title="Global Power Plant Analysis",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

charts.configure_theme()

# Minimal Editorial UI (Clean Inter typography, hairline surfaces, restrained transitions)
st.markdown(
    """<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

@keyframes subtleFade {
    from { opacity: 0; transform: translateY(6px); }
    to { opacity: 1; transform: translateY(0); }
}

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    color: #111827;
}
.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2.5rem;
    max-width: 1420px;
}

/* Clean Sidebar */
section[data-testid="stSidebar"] {
    background-color: #FFFFFF;
    border-right: 1px solid #E5E7EB;
}
.sidebar-heading {
    font-size: 0.95rem;
    font-weight: 700;
    color: #111827;
    letter-spacing: -0.01em;
    padding-bottom: 0.65rem;
    border-bottom: 1px solid #E5E7EB;
    margin-bottom: 0.85rem;
}
.sidebar-group {
    font-size: 0.75rem;
    font-weight: 600;
    color: #6B7280;
    margin: 0.7rem 0 0.25rem 0;
}

/* Editorial Masthead — directly on canvas, no box behind text */
.masthead {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: flex-end;
    gap: 1rem;
    padding-bottom: 1.1rem;
    border-bottom: 1px solid #E5E7EB;
    margin-bottom: 1.2rem;
    animation: subtleFade 0.35s ease both;
}
.masthead h1 {
    margin: 0 0 0.3rem 0;
    font-size: clamp(1.55rem, 2.2vw, 2.0rem);
    font-weight: 700;
    letter-spacing: -0.025em;
    color: #111827;
    line-height: 1.15;
}
.masthead p {
    margin: 0;
    max-width: 760px;
    font-size: 0.93rem;
    line-height: 1.5;
    color: #4B5563;
}
.masthead-meta {
    font-size: 0.8rem;
    color: #6B7280;
    text-align: right;
    white-space: nowrap;
}
.masthead-meta strong {
    color: #111827;
    font-weight: 600;
}

/* Quiet Active Filter Line (plain text, no neon pills) */
.scope-line {
    font-size: 0.82rem;
    color: #6B7280;
    margin-bottom: 1rem;
}
.scope-line strong {
    color: #1D4ED8;
    font-weight: 600;
}

/* Unified Horizontal KPI Strip with Hairline Dividers */
.kpi-strip {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(195px, 1fr));
    background: #FFFFFF;
    border: 1px solid #E5E7EB;
    border-radius: 10px;
    overflow: hidden;
    margin-bottom: 1.25rem;
    animation: subtleFade 0.4s ease both;
}
.kpi-cell {
    padding: 1.05rem 1.2rem;
    border-right: 1px solid #E5E7EB;
    transition: background-color 0.18s ease;
}
.kpi-cell:last-child {
    border-right: none;
}
.kpi-cell:hover {
    background-color: #F9FAFB;
}
.kpi-label {
    font-size: 0.78rem;
    font-weight: 500;
    color: #6B7280;
    margin-bottom: 0.35rem;
}
.kpi-value {
    font-size: 1.48rem;
    font-weight: 700;
    letter-spacing: -0.02em;
    font-variant-numeric: tabular-nums;
    color: #111827;
    line-height: 1.2;
    margin-bottom: 0.28rem;
}
.kpi-sub {
    font-size: 0.78rem;
    color: #6B7280;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

/* Single Clean Frame per Chart */
div[data-testid="stImage"], div[data-testid="stPyplot"] {
    background: #FFFFFF;
    border: 1px solid #E5E7EB;
    border-radius: 10px;
    padding: 0.75rem 0.75rem 0.55rem 0.75rem;
    margin-bottom: 1rem;
    animation: subtleFade 0.4s ease both;
    transition: border-color 0.2s ease, box-shadow 0.2s ease;
}
div[data-testid="stImage"]:hover, div[data-testid="stPyplot"]:hover {
    border-color: #CBD5E1;
    box-shadow: 0 4px 14px -4px rgba(17, 24, 39, 0.08);
}

/* Clean Editorial Underline Tabs */
.stTabs [data-baseweb="tab-list"] {
    gap: 1.4rem;
    background: transparent;
    border-bottom: 1px solid #E5E7EB;
    padding: 0;
    margin-bottom: 0.85rem;
}
.stTabs [data-baseweb="tab"] {
    background: transparent !important;
    padding: 0.6rem 0.1rem;
    font-weight: 500;
    font-size: 0.9rem;
    color: #6B7280;
    border-bottom: 2px solid transparent;
    transition: color 0.15s ease, border-color 0.15s ease;
}
.stTabs [data-baseweb="tab"]:hover {
    color: #111827;
}
.stTabs [aria-selected="true"] {
    color: #1D4ED8 !important;
    font-weight: 600 !important;
    border-bottom: 2px solid #1D4ED8 !important;
}
.stTabs [data-baseweb="tab-highlight"] {
    display: none;
}

@media (max-width: 900px) {
    .kpi-cell {
        border-right: none;
        border-bottom: 1px solid #E5E7EB;
    }
    .kpi-cell:last-child {
        border-bottom: none;
    }
}
</style>""",
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner="Loading dataset...")
def get_clean_dataset(file_path_str: str):
    return filters.load_and_clean_data(Path(file_path_str))


def render_chart(fig: plt.Figure) -> None:
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)


def render_kpi_strip(kpis: dict, audit: dict, filtered_cols: int) -> None:
    unit = " MW" if kpis["num_label"] == "capacity_mw" else ""
    avg_label = (
        "Average plant capacity"
        if kpis["num_label"] == "capacity_mw"
        else f"Average {kpis['num_label'].replace('_', ' ')}"
    )
    avg_str = f"{kpis['avg_val']:,.1f}{unit}" if pd.notna(kpis["avg_val"]) else "—"
    sum_sub = (
        f"Total installed: {kpis['sum_val'] / 1000:,.1f} GW"
        if unit == " MW" and pd.notna(kpis["sum_val"])
        else f"Total: {kpis['sum_val']:,.1f}" if pd.notna(kpis["sum_val"]) else "No numeric data"
    )
    max_str = f"{kpis['max_val']:,.1f}{unit}" if pd.notna(kpis["max_val"]) else "—"
    min_str = f"{kpis['min_val']:,.2f}{unit}" if pd.notna(kpis["min_val"]) else "—"

    if kpis["renewable_share"] is not None:
        fifth_label = "Renewable capacity share"
        fifth_val = f"{kpis['renewable_share']:.1f}%"
        fifth_sub = (
            f"Across {kpis['unique_countries']:,} countries"
            if kpis["unique_countries"] is not None
            else "Share of filtered capacity"
        )
    else:
        fifth_label = "Columns"
        fifth_val = f"{filtered_cols}"
        fifth_sub = f"{audit['duplicates_removed']:,} duplicates removed"

    cells = [
        ("Total records", f"{kpis['total_records']:,}", f"{kpis['pct_of_total']:.1f}% of cleaned dataset"),
        (avg_label, avg_str, sum_sub),
        ("Highest single record", max_str, kpis["max_detail"]),
        ("Lowest single record", min_str, kpis["min_detail"]),
        (fifth_label, fifth_val, fifth_sub),
    ]

    html_cells: List[str] = []
    for label, value, sub in cells:
        html_cells.append(
            f'<div class="kpi-cell">'
            f'<div class="kpi-label">{html.escape(label)}</div>'
            f'<div class="kpi-value">{html.escape(value)}</div>'
            f'<div class="kpi-sub" title="{html.escape(sub)}">{html.escape(sub)}</div>'
            f'</div>'
        )
    st.markdown(f'<div class="kpi-strip">{"".join(html_cells)}</div>', unsafe_allow_html=True)


def init_or_reset_state(defaults: dict, dataset_key: str, force: bool = False) -> None:
    if (
        force
        or st.session_state.get("active_dataset") != dataset_key
        or "filter_year_range" not in st.session_state
    ):
        st.session_state["active_dataset"] = dataset_key
        yr_def = defaults["year_range"]
        st.session_state["filter_year_range"] = yr_def
        if yr_def is not None:
            st.session_state["filter_year_from"] = yr_def[0]
            st.session_state["filter_year_to"] = yr_def[1]
        st.session_state["filter_include_missing_years"] = defaults["include_missing_years"]
        st.session_state["filter_dropdown"] = defaults["dropdown_value"]
        st.session_state["filter_num_range"] = defaults["num_range"]
        st.session_state["filter_multiselect"] = list(defaults["multiselect_values"])
        st.session_state["filter_search"] = defaults["search_text"]


def _sync_from_year_slider() -> None:
    y1, y2 = st.session_state["filter_year_range"]
    st.session_state["filter_year_from"] = int(y1)
    st.session_state["filter_year_to"] = int(y2)


def _sync_from_year_inputs() -> None:
    y1 = int(st.session_state["filter_year_from"])
    y2 = int(st.session_state["filter_year_to"])
    low, high = (y1, y2) if y1 <= y2 else (y2, y1)
    st.session_state["filter_year_from"] = low
    st.session_state["filter_year_to"] = high
    st.session_state["filter_year_range"] = (low, high)


def main() -> None:
    datasets = filters.list_available_datasets()
    if not datasets:
        st.error(
            "No CSV dataset found inside `data/`. Place `global_power_plant_database.csv` "
            "inside `E:\\dashboard_project\\data\\` and refresh."
        )
        return

    with st.sidebar:
        st.markdown('<div class="sidebar-heading">Filters & Data</div>', unsafe_allow_html=True)
        st.markdown('<div class="sidebar-group">Dataset file</div>', unsafe_allow_html=True)
        selected_path = st.selectbox(
            "Dataset",
            options=datasets,
            format_func=lambda p: p.name,
            label_visibility="collapsed",
            help="Drop any CSV into data/ to explore it without editing code.",
        )

    df, audit = get_clean_dataset(str(selected_path))
    schema = filters.detect_schema(df)
    defaults = filters.get_filter_defaults(df, schema)
    init_or_reset_state(defaults, selected_path.name, force=False)

    # Sidebar: All 6 Required Linked Filters
    with st.sidebar:
        # 1. Year Range Filter (From X to Y) — both exact inputs & slider synced
        if defaults["year_range"] is not None:
            min_y, max_y = defaults["year_range"]
            if min_y < max_y:
                st.markdown('<div class="sidebar-group">Commissioning Year Range (X to Y)</div>', unsafe_allow_html=True)
                yc1, yc2 = st.columns(2)
                yc1.number_input(
                    "From year",
                    min_value=min_y,
                    max_value=max_y,
                    step=1,
                    key="filter_year_from",
                    on_change=_sync_from_year_inputs,
                )
                yc2.number_input(
                    "To year",
                    min_value=min_y,
                    max_value=max_y,
                    step=1,
                    key="filter_year_to",
                    on_change=_sync_from_year_inputs,
                )
                year_range = st.slider(
                    "Slide year range",
                    min_value=min_y,
                    max_value=max_y,
                    step=1,
                    key="filter_year_range",
                    on_change=_sync_from_year_slider,
                    label_visibility="collapsed",
                )
                include_missing_years = st.checkbox(
                    "Include records with unknown year",
                    key="filter_include_missing_years",
                    help="Automatically excluded whenever you narrow the X–Y year range.",
                )
            else:
                year_range = (min_y, max_y)
                include_missing_years = True
        else:
            year_range = None
            include_missing_years = True

        st.divider()

        # 5. Search / Keyword Text Filter
        search_text = st.text_input(
            "Search keyword",
            key="filter_search",
            placeholder="Pakistan, Tarbela, Solar, Nuclear...",
        )

        # 2. Category Dropdown Filter
        dd_col = schema["dropdown_cat"]
        if dd_col:
            dd_options = ["All"] + sorted(df[dd_col].dropna().astype(str).unique().tolist())
            dropdown_val = st.selectbox(
                f"Category ({dd_col.replace('_', ' ').title()})",
                options=dd_options,
                key="filter_dropdown",
            )
        else:
            dropdown_val = "All"

        # 4. Multi-Select Filter
        ms_col = schema["multiselect_cat"]
        if ms_col:
            ms_options = sorted(df[ms_col].dropna().astype(str).unique().tolist())
            multiselect_vals = st.multiselect(
                f"Filter {ms_col.replace('_', ' ').title()}",
                options=ms_options,
                key="filter_multiselect",
                placeholder="All selected by default",
            )
        else:
            multiselect_vals = None

        # 3. Numerical Range Slider
        num_col = schema["primary_num"]
        if num_col and defaults["num_range"] is not None:
            min_v, max_v = defaults["num_range"]
            if min_v < max_v:
                num_range = st.slider(
                    f"Range ({num_col.replace('_', ' ').title()})",
                    min_value=float(min_v),
                    max_value=float(max_v),
                    key="filter_num_range",
                )
            else:
                num_range = (min_v, max_v)
        else:
            num_range = None

        st.divider()

        # 6. Reset / Clear All Filters Button
        st.button(
            "Reset All Filters",
            type="primary",
            use_container_width=True,
            on_click=init_or_reset_state,
            args=(defaults, selected_path.name, True),
        )

    filtered_df = filters.apply_filters(
        df=df,
        schema=schema,
        defaults=defaults,
        year_range=year_range,
        include_missing_years=include_missing_years,
        dropdown_value=dropdown_val,
        num_range=num_range,
        multiselect_values=multiselect_vals,
        search_text=search_text,
    )

    # Clean Editorial Masthead (no background box)
    if audit["is_power_plant"]:
        title_text = "Global Power Plant Infrastructure"
        desc_text = (
            "Exploratory analysis of grid-scale power generation across 167 countries. "
            "Filter by commissioning years, fuel mix, capacity, or keyword in the sidebar."
        )
        meta_html = "Source: <strong>World Resources Institute (v1.3.0)</strong><br>License: CC BY 4.0"
    else:
        title_text = f"Data Explorer — {audit['file_name']}"
        desc_text = "Interactive exploratory dashboard powered by Pandas, Matplotlib, Seaborn, and Streamlit."
        meta_html = f"File: <strong>{html.escape(audit['file_name'])}</strong><br>{audit['clean_rows']:,} cleaned rows"

    st.markdown(
        f'<div class="masthead">'
        f'<div><h1>{html.escape(title_text)}</h1><p>{html.escape(desc_text)}</p></div>'
        f'<div class="masthead-meta">{meta_html}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    # Quiet Active Scope Line
    active_list = filters.summarize_active_filters(
        defaults=defaults,
        year_range=year_range,
        include_missing_years=include_missing_years,
        dropdown_value=dropdown_val,
        num_range=num_range,
        multiselect_values=multiselect_vals,
        search_text=search_text,
    )
    if active_list:
        scope_text = " · ".join(html.escape(x) for x in active_list)
        st.markdown(
            f'<div class="scope-line">Active filters: <strong>{scope_text}</strong></div>',
            unsafe_allow_html=True,
        )

    # Unified KPI Strip
    kpis = filters.compute_kpis(filtered_df, len(df), schema)
    render_kpi_strip(kpis, audit, filtered_df.shape[1])

    # Column Overrides & Cleaning Audit Drawer
    with st.expander("Column mapping & data cleaning summary", expanded=False):
        c_left, c_right = st.columns([1.35, 1], gap="large")
        with c_left:
            st.markdown("**Chart column mapping** *(auto-adapts for any CSV dropped into data/)*")
            num_choices = schema["numeric_cols"] or [None]
            cat_choices = schema["categorical_cols"] or [None]

            def _fmt_col(c: Optional[str]) -> str:
                return charts._fmt_label(c) if c else "None"

            def _reset_mapping() -> None:
                st.session_state["map_num"] = schema["primary_num"]
                st.session_state["map_num2"] = schema["secondary_num"]
                st.session_state["map_cat"] = schema["multiselect_cat"]
                st.session_state["map_entity"] = schema["entity_cat"]
                st.session_state["map_violin"] = schema["violin_num"]
                st.session_state["map_log"] = True

            if (
                st.session_state.get("map_dataset") != selected_path.name
                or st.session_state.get("map_num") not in num_choices
                or st.session_state.get("map_num2") not in num_choices
                or st.session_state.get("map_violin") not in num_choices
                or st.session_state.get("map_cat") not in cat_choices
                or st.session_state.get("map_entity") not in cat_choices
            ):
                st.session_state["map_dataset"] = selected_path.name
                _reset_mapping()

            m1, m2 = st.columns(2)
            chosen_num = m1.selectbox(
                "Primary numeric",
                options=num_choices,
                format_func=_fmt_col,
                key="map_num",
            )
            chosen_num2 = m2.selectbox(
                "Secondary numeric (Scatter Y)",
                options=num_choices,
                format_func=_fmt_col,
                key="map_num2",
            )

            m3, m4 = st.columns(2)
            chosen_cat = m3.selectbox(
                "Primary category",
                options=cat_choices,
                format_func=_fmt_col,
                key="map_cat",
            )
            chosen_entity = m4.selectbox(
                "Comparison entity (Bar / Bubble)",
                options=cat_choices,
                format_func=_fmt_col,
                key="map_entity",
            )

            m5, m6 = st.columns(2)
            chosen_violin_num = m5.selectbox(
                "Violin density metric",
                options=num_choices,
                format_func=_fmt_col,
                key="map_violin",
            )
            with m6:
                st.markdown("<div style='height: 1.75rem;'></div>", unsafe_allow_html=True)
                use_log = st.checkbox("Use log scale", key="map_log")

            st.button("Reset column mapping", on_click=_reset_mapping)

        with c_right:
            st.markdown("**Data cleaning summary** *(full CSV, runs once on load)*")
            pct = (len(filtered_df) / len(df) * 100.0) if len(df) else 0.0
            st.info(
                f"Active view: **{len(filtered_df):,}** of **{len(df):,}** cleaned rows ({pct:.1f}%). "
                "The steps below ran once on the full file and stay fixed while you filter."
            )
            st.markdown(
                f"- **Raw size:** {audit['raw_rows']:,} rows × {audit['raw_cols']} columns\n"
                f"- **After cleaning:** {audit['clean_rows']:,} rows × {audit['clean_cols']} columns\n"
                f"- **Duplicates removed:** {audit['duplicates_removed']:,}\n"
                f"- **Missing cells reduced:** {audit['raw_nulls']:,} to {audit['clean_nulls']:,}"
            )
            st.caption("Cleaning steps applied:")
            for note in audit["notes"]:
                plain_note = note.replace("`", "")
                st.caption(f"• {plain_note}")

    if filtered_df.empty:
        st.warning(
            "No records match your active filter combination. "
            "Click **Reset All Filters** in the sidebar to restore the dataset."
        )
        return

    # Clean Editorial Tabs (All 10 Mandatory Charts + Bonus Bubble Chart)
    tab1, tab2, tab3, tab4, tab5 = st.tabs(
        [
            "Overview",
            "Timeline",
            "Distributions",
            "Relationships",
            "Data Table",
        ]
    )

    with tab1:
        col1, col2 = st.columns(2)
        with col1:
            if chosen_cat:
                render_chart(charts.plot_pie_chart(filtered_df, chosen_cat, chosen_num))
        with col2:
            if chosen_cat:
                render_chart(charts.plot_count_plot(filtered_df, chosen_cat))
        if chosen_entity and chosen_num:
            render_chart(charts.plot_bar_chart(filtered_df, chosen_entity, chosen_num, top_n=10))

    with tab2:
        if (schema["year_col"] or schema["date_col"]) and chosen_num:
            col1, col2 = st.columns(2)
            with col1:
                render_chart(charts.plot_line_chart(filtered_df, schema["year_col"], schema["date_col"], chosen_num))
            with col2:
                render_chart(charts.plot_area_chart(filtered_df, schema["year_col"], schema["date_col"], chosen_num))
        else:
            st.info("No year or date column detected in this dataset.")

    with tab3:
        col1, col2 = st.columns(2)
        with col1:
            if chosen_num:
                render_chart(charts.plot_histogram(filtered_df, chosen_num, log_scale=use_log))
        with col2:
            if chosen_cat and chosen_num:
                render_chart(charts.plot_box_plot(filtered_df, chosen_cat, chosen_num, log_scale=use_log))
        if chosen_cat and chosen_violin_num:
            render_chart(charts.plot_violin_plot(filtered_df, chosen_cat, chosen_violin_num))

    with tab4:
        col1, col2 = st.columns(2)
        with col1:
            if chosen_num and chosen_num2:
                render_chart(
                    charts.plot_scatter_plot(
                        filtered_df,
                        chosen_num,
                        chosen_num2,
                        hue_col=chosen_cat,
                        log_axes=use_log,
                    )
                )
        with col2:
            render_chart(charts.plot_heatmap(filtered_df, schema["numeric_cols"]))
        if chosen_entity and chosen_num:
            render_chart(charts.plot_bubble_chart(filtered_df, chosen_entity, chosen_num, hue_col=chosen_cat))

    with tab5:
        st.caption(f"Showing up to 500 of {len(filtered_df):,} matched rows")
        st.dataframe(filtered_df.head(500), use_container_width=True, height=460)
        csv_bytes = filtered_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            "Download filtered CSV",
            data=csv_bytes,
            file_name=f"filtered_{audit['file_name']}",
            mime="text/csv",
        )


if __name__ == "__main__":
    main()