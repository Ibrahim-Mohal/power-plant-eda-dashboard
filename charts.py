from __future__ import annotations

from typing import List, Optional

from matplotlib.lines import Line2D
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
import pandas as pd
import seaborn as sns


# Swiss Editorial Palette (Restrained Cobalt, Slate, Ochre, Sage)
CARD_BG = "#FFFFFF"
PLOT_BG = "#FFFFFF"
SPINE_COLOR = "#D1D5DB"
GRID_COLOR = "#ECEFF3"
TEXT_PRIMARY = "#111827"
TEXT_MUTED = "#6B7280"

COBALT = "#1D4ED8"
SLATE_BLUE = "#3B82F6"
TEAL = "#0F766E"
OCHRE = "#C2410C"
AMBER = "#B45309"
INDIGO = "#4338CA"
ROSE = "#BE123C"
SAGE = "#15803D"
STEEL = "#475569"
SILVER = "#9CA3AF"

PALETTE = [COBALT, TEAL, OCHRE, SLATE_BLUE, SAGE, INDIGO, AMBER, ROSE, STEEL, SILVER]

LABEL_OVERRIDES = {
    "country_long": "Country",
    "capacity_mw": "Capacity (MW)",
    "annual_generation_gwh": "Annual Generation (GWh)",
    "capacity_factor_pct": "Capacity Factor (%)",
    "commissioning_year": "Commissioning Year",
    "commissioning_date": "Commissioning Date",
    "primary_fuel": "Primary Fuel",
    "fuel_category": "Fuel Category",
}


def _get_palette(n: int) -> List[str]:
    if n <= 0:
        return []
    return [PALETTE[i % len(PALETTE)] for i in range(n)]


def _remove_legend(ax: plt.Axes) -> None:
    leg = ax.get_legend()
    if leg is not None:
        leg.remove()


def _style_legend(leg) -> None:
    if leg is None:
        return
    frame = leg.get_frame()
    frame.set_facecolor("#FFFFFF")
    frame.set_edgecolor("#E5E7EB")
    frame.set_linewidth(0.8)
    for txt in leg.get_texts():
        txt.set_color(TEXT_PRIMARY)
    if leg.get_title() is not None:
        leg.get_title().set_color(TEXT_MUTED)
        leg.get_title().set_fontsize(8.3)
        leg.get_title().set_fontweight("semibold")


def _set_editorial_title(fig: plt.Figure, title: str, subtitle: str) -> None:
    fig.suptitle(
        title,
        x=0.02,
        y=0.98,
        ha="left",
        fontsize=12.2,
        fontweight="bold",
        color=TEXT_PRIMARY,
    )
    fig.text(
        0.02,
        0.925,
        subtitle,
        ha="left",
        fontsize=8.8,
        color=TEXT_MUTED,
    )


def configure_theme() -> None:
    """Apply a clean publication-grade Matplotlib/Seaborn theme."""
    sns.set_theme(
        style="whitegrid",
        rc={
            "figure.dpi": 150,
            "figure.facecolor": CARD_BG,
            "axes.facecolor": PLOT_BG,
            "axes.edgecolor": SPINE_COLOR,
            "axes.linewidth": 0.8,
            "axes.labelcolor": TEXT_MUTED,
            "axes.titlecolor": TEXT_PRIMARY,
            "axes.labelsize": 9.2,
            "axes.labelpad": 7,
            "xtick.color": TEXT_MUTED,
            "ytick.color": TEXT_MUTED,
            "xtick.labelsize": 8.6,
            "ytick.labelsize": 8.6,
            "grid.color": GRID_COLOR,
            "grid.linestyle": "-",
            "grid.linewidth": 0.7,
            "grid.alpha": 1.0,
            "text.color": TEXT_PRIMARY,
            "legend.frameon": True,
            "legend.facecolor": "#FFFFFF",
            "legend.edgecolor": "#E5E7EB",
            "legend.fontsize": 8.3,
            "font.sans-serif": ["DejaVu Sans", "Segoe UI", "Arial"],
        },
    )


def _fmt_label(col_name: str) -> str:
    if col_name in LABEL_OVERRIDES:
        return LABEL_OVERRIDES[col_name]
    return (
        col_name.replace("_", " ")
        .title()
        .replace(" Mw", " (MW)")
        .replace(" Gwh", " (GWh)")
        .replace(" Pct", " (%)")
    )


def _empty_figure(title: str, message: str = "No records match the current filter selection.") -> plt.Figure:
    fig, ax = plt.subplots(figsize=(7.2, 4.3))
    fig.patch.set_facecolor(CARD_BG)
    ax.set_facecolor(CARD_BG)
    _set_editorial_title(fig, title, message)
    ax.axis("off")
    return fig


def _finalize(fig: plt.Figure, ax: plt.Axes, top: float = 0.84) -> plt.Figure:
    fig.patch.set_facecolor(CARD_BG)
    ax.set_facecolor(PLOT_BG)
    sns.despine(ax=ax, top=True, right=True)
    ax.spines["bottom"].set_color(SPINE_COLOR)
    ax.spines["left"].set_color(SPINE_COLOR)
    fig.tight_layout(rect=[0.0, 0.0, 1.0, top])
    return fig


def _extract_year_df(df: pd.DataFrame, year_col: Optional[str], date_col: Optional[str], val_col: str) -> pd.DataFrame:
    if year_col and year_col in df.columns:
        sub = df[[year_col, val_col]].dropna()
        if sub.empty:
            return pd.DataFrame()
        return (
            sub.assign(year=pd.to_numeric(sub[year_col], errors="coerce").round())
            .dropna(subset=["year"])
            .assign(year=lambda d: d["year"].astype(int))
            .groupby("year", as_index=False)[val_col]
            .sum()
            .sort_values("year")
        )
    if date_col and date_col in df.columns and pd.api.types.is_datetime64_any_dtype(df[date_col]):
        sub = df[[date_col, val_col]].dropna()
        if sub.empty:
            return pd.DataFrame()
        return (
            sub.assign(year=sub[date_col].dt.year)
            .groupby("year", as_index=False)[val_col]
            .sum()
            .sort_values("year")
        )
    return pd.DataFrame()


# 1. PIE CHART — Proportional distribution of a category
def plot_pie_chart(df: pd.DataFrame, cat_col: str, val_col: Optional[str] = None, top_n: int = 6) -> plt.Figure:
    title = (
        f"Share of Total {_fmt_label(val_col)} by {_fmt_label(cat_col)}"
        if val_col
        else f"Proportional Share by {_fmt_label(cat_col)}"
    )
    subtitle = "Pie chart · Top categories grouped with remaining share in Other"
    if df.empty or cat_col not in df.columns:
        return _empty_figure(title)

    if val_col and val_col in df.columns:
        grouped = df.groupby(cat_col, dropna=True)[val_col].sum().sort_values(ascending=False)
    else:
        grouped = df[cat_col].value_counts()

    grouped = grouped[grouped > 0]
    if grouped.empty:
        return _empty_figure(title)

    if len(grouped) > top_n:
        top = grouped.iloc[:top_n]
        grouped = pd.concat([top, pd.Series({"Other": grouped.iloc[top_n:].sum()})])

    fig, ax = plt.subplots(figsize=(7.2, 4.9))
    fig.patch.set_facecolor(CARD_BG)
    ax.set_facecolor(CARD_BG)

    colors = _get_palette(len(grouped))
    wedges, _, autotexts = ax.pie(
        grouped.values,
        autopct=lambda pct: f"{pct:.1f}%" if pct >= 4.0 else "",
        startangle=135,
        colors=colors,
        pctdistance=0.77,
        wedgeprops={"edgecolor": CARD_BG, "linewidth": 2.0, "width": 0.48},
    )
    for txt in autotexts:
        txt.set_color("#FFFFFF")
        txt.set_fontweight("bold")
        txt.set_fontsize(8.2)

    total_sum = grouped.sum()
    center_val = f"{total_sum / 1e6:.2f}M" if total_sum >= 1e6 else f"{total_sum:,.0f}"
    ax.text(0, 0.06, center_val, ha="center", va="center", fontsize=13.5, fontweight="bold", color=TEXT_PRIMARY)
    ax.text(0, -0.14, "Total", ha="center", va="center", fontsize=8.2, color=TEXT_MUTED)

    leg = ax.legend(
        wedges,
        [f"{k} ({v / total_sum * 100:.1f}%)" for k, v in grouped.items()],
        title=_fmt_label(cat_col),
        loc="center left",
        bbox_to_anchor=(0.96, 0.5),
    )
    _style_legend(leg)
    ax.set_ylabel("")
    _set_editorial_title(fig, title, subtitle)
    fig.tight_layout(rect=[0.0, 0.0, 0.98, 0.87])
    return fig


# 2. HISTOGRAM — Frequency distribution of a numerical column
def plot_histogram(df: pd.DataFrame, num_col: str, log_scale: bool = True) -> plt.Figure:
    title = f"Distribution of {_fmt_label(num_col)}"
    subtitle = "Histogram with density curve, median, and mean reference lines" + (" (log scale)" if log_scale else "")
    if df.empty or num_col not in df.columns:
        return _empty_figure(title)

    series = df[num_col].dropna()
    if log_scale:
        series = series[series > 0]
    if series.empty:
        return _empty_figure(title)

    fig, ax = plt.subplots(figsize=(7.2, 4.9))
    use_kde = series.nunique() > 3
    bins = min(34, max(8, int(series.nunique())))

    sns.histplot(
        series,
        bins=bins,
        kde=use_kde,
        log_scale=log_scale,
        color=COBALT,
        edgecolor=CARD_BG,
        linewidth=0.6,
        alpha=0.78,
        line_kws={"linewidth": 1.9, "color": TEXT_PRIMARY} if use_kde else None,
        ax=ax,
    )

    median_val = series.median()
    mean_val = series.mean()
    ax.axvline(median_val, color=TEAL, linestyle="--", linewidth=1.7, label=f"Median: {median_val:,.1f}")
    ax.axvline(mean_val, color=OCHRE, linestyle=":", linewidth=1.9, label=f"Mean: {mean_val:,.1f}")

    ax.set_xlabel(_fmt_label(num_col))
    ax.set_ylabel("Number of Plants")
    ax.grid(axis="x", visible=False)
    leg = ax.legend(loc="upper right")
    _style_legend(leg)
    _set_editorial_title(fig, title, subtitle)
    return _finalize(fig, ax, top=0.86)


# 3. LINE CHART — Trend over time or sequence
def plot_line_chart(
    df: pd.DataFrame,
    year_col: Optional[str],
    date_col: Optional[str],
    val_col: str,
) -> plt.Figure:
    title = f"Annual {_fmt_label(val_col)} Added by Year"
    subtitle = "Line chart · Yearly commissioning volume with 5-year moving average"
    if df.empty or val_col not in df.columns:
        return _empty_figure(title)

    yearly = _extract_year_df(df, year_col, date_col, val_col)
    if yearly.empty:
        return _empty_figure(title, "No dated records match the current filters.")

    fig, ax = plt.subplots(figsize=(7.4, 4.9))
    ax.plot(
        yearly["year"],
        yearly[val_col],
        color=COBALT,
        linewidth=2.0,
        marker="o" if len(yearly) <= 45 else None,
        markersize=3.8,
        alpha=0.9,
        label="Annual additions",
    )
    ax.fill_between(yearly["year"], yearly[val_col], color=COBALT, alpha=0.07)

    if len(yearly) >= 5:
        rolling = yearly[val_col].rolling(5, min_periods=1).mean()
        ax.plot(
            yearly["year"],
            rolling,
            color=OCHRE,
            linestyle="--",
            linewidth=2.0,
            label="5-year moving avg",
        )

    ax.set_xlabel("Year")
    ax.set_ylabel(f"Total {_fmt_label(val_col)}")
    ax.yaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))
    ax.grid(axis="x", visible=False)
    leg = ax.legend(loc="upper left")
    _style_legend(leg)
    _set_editorial_title(fig, title, subtitle)
    return _finalize(fig, ax, top=0.86)


# 4. BAR CHART — Comparison of values across categories
def plot_bar_chart(df: pd.DataFrame, cat_col: str, val_col: str, top_n: int = 10) -> plt.Figure:
    title = (
        f"Top {top_n} Countries by Total {_fmt_label(val_col)}"
        if cat_col == "country_long"
        else f"Top {top_n} {_fmt_label(cat_col)} by Total {_fmt_label(val_col)}"
    )
    subtitle = "Bar chart · Ranked cumulative capacity across leading entities"
    if df.empty or cat_col not in df.columns or val_col not in df.columns:
        return _empty_figure(title)

    grouped = (
        df.groupby(cat_col, dropna=True)[val_col]
        .sum()
        .sort_values(ascending=False)
        .head(top_n)
        .reset_index()
    )
    if grouped.empty:
        return _empty_figure(title)

    fig, ax = plt.subplots(figsize=(13.2, 4.9))
    bar_colors = [COBALT if i == 0 else "#4B6CB7" if i < 3 else "#94A3B8" for i in range(len(grouped))]
    sns.barplot(
        data=grouped,
        x=val_col,
        y=cat_col,
        hue=cat_col,
        palette=bar_colors,
        dodge=False,
        edgecolor=CARD_BG,
        linewidth=0.5,
        ax=ax,
    )
    _remove_legend(ax)

    max_x = grouped[val_col].max()
    for i, val in enumerate(grouped[val_col]):
        ax.text(
            val + max_x * 0.012,
            i,
            f"{val:,.0f}",
            va="center",
            ha="left",
            fontsize=8.6,
            fontweight="semibold" if i < 3 else "normal",
            color=TEXT_PRIMARY if i < 3 else TEXT_MUTED,
        )

    ax.set_xlim(0, max_x * 1.14 if max_x > 0 else 1)
    ax.xaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))
    ax.set_xlabel(f"Total {_fmt_label(val_col)}")
    ax.set_ylabel("")
    ax.grid(axis="y", visible=False)
    _set_editorial_title(fig, title, subtitle)
    return _finalize(fig, ax, top=0.86)


# 5. SCATTER PLOT — Relationship between two numerical variables
def plot_scatter_plot(
    df: pd.DataFrame,
    x_col: str,
    y_col: str,
    hue_col: Optional[str] = None,
    log_axes: bool = True,
) -> plt.Figure:
    title = f"{_fmt_label(x_col)} vs. {_fmt_label(y_col)}"
    subtitle = "Scatter plot · Plant scale compared against annual generation output" + (" (log-log)" if log_axes else "")
    if df.empty or x_col not in df.columns or y_col not in df.columns:
        return _empty_figure(title)

    cols = [x_col, y_col] + ([hue_col] if hue_col and hue_col in df.columns else [])
    sub = df[cols].dropna()
    if log_axes:
        sub = sub[(sub[x_col] > 0) & (sub[y_col] > 0)]
    if sub.empty:
        return _empty_figure(title, "Not enough positive paired points to plot.")

    if hue_col and hue_col in sub.columns:
        top_cats = sub[hue_col].value_counts().head(6).index
        sub = sub.copy()
        sub[hue_col] = sub[hue_col].where(sub[hue_col].isin(top_cats), "Other")

    if len(sub) > 5000:
        sub = sub.sample(5000, random_state=42)

    fig, ax = plt.subplots(figsize=(7.5, 5.0))
    n_hue = sub[hue_col].nunique() if hue_col and hue_col in sub.columns else 1
    sns.scatterplot(
        data=sub,
        x=x_col,
        y=y_col,
        hue=hue_col if hue_col in sub.columns else None,
        palette=_get_palette(n_hue) if hue_col in sub.columns else None,
        color=COBALT if hue_col not in sub.columns else None,
        alpha=0.58,
        s=24,
        linewidth=0,
        ax=ax,
    )

    if log_axes:
        ax.set_xscale("log")
        ax.set_yscale("log")

    ax.set_xlabel(_fmt_label(x_col))
    ax.set_ylabel(_fmt_label(y_col))
    if hue_col and hue_col in sub.columns:
        leg = ax.legend(title=_fmt_label(hue_col), bbox_to_anchor=(1.01, 1), loc="upper left")
        _style_legend(leg)
    _set_editorial_title(fig, title, subtitle)
    return _finalize(fig, ax, top=0.86)


# 6. BOX PLOT — Spread, median, and outliers
def plot_box_plot(df: pd.DataFrame, cat_col: str, num_col: str, top_n: int = 8, log_scale: bool = True) -> plt.Figure:
    title = f"{_fmt_label(num_col)} Spread by {_fmt_label(cat_col)}"
    subtitle = "Box plot · Median, interquartile range, and high-capacity outliers" + (" (log scale)" if log_scale else "")
    if df.empty or cat_col not in df.columns or num_col not in df.columns:
        return _empty_figure(title)

    sub = df[[cat_col, num_col]].dropna()
    if log_scale:
        sub = sub[sub[num_col] > 0]
    if sub.empty:
        return _empty_figure(title)

    top_cats = sub[cat_col].value_counts().head(top_n).index.tolist()
    sub = sub[sub[cat_col].isin(top_cats)]
    order = sub.groupby(cat_col)[num_col].median().sort_values(ascending=False).index.tolist()

    fig, ax = plt.subplots(figsize=(7.5, 4.9))
    sns.boxplot(
        data=sub,
        x=cat_col,
        y=num_col,
        hue=cat_col,
        order=order,
        palette=_get_palette(len(order)),
        dodge=False,
        linewidth=1.1,
        flierprops={
            "marker": "o",
            "markersize": 2.6,
            "alpha": 0.4,
            "markerfacecolor": STEEL,
            "markeredgecolor": "none",
        },
        boxprops={"alpha": 0.85},
        medianprops={"color": "#FFFFFF", "linewidth": 1.6},
        whiskerprops={"color": TEXT_MUTED},
        capprops={"color": TEXT_MUTED},
        ax=ax,
    )
    _remove_legend(ax)

    if log_scale:
        ax.set_yscale("log")

    ax.set_xlabel("")
    ax.set_ylabel(_fmt_label(num_col))
    ax.grid(axis="x", visible=False)
    plt.setp(ax.get_xticklabels(), rotation=24, ha="right")
    _set_editorial_title(fig, title, subtitle)
    return _finalize(fig, ax, top=0.86)


# 7. HEATMAP — Feature correlation matrix
def plot_heatmap(df: pd.DataFrame, numeric_cols: Optional[List[str]] = None) -> plt.Figure:
    title = "Feature Correlation Matrix"
    subtitle = "Heatmap · Pairwise Pearson correlation (r) across numerical columns"
    if df.empty:
        return _empty_figure(title)

    if numeric_cols is None:
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()

    usable = [
        c
        for c in numeric_cols
        if c in df.columns and df[c].notna().sum() >= 5 and df[c].nunique(dropna=True) > 1
    ]
    preferred = [
        "capacity_mw",
        "commissioning_year",
        "annual_generation_gwh",
        "capacity_factor_pct",
        "latitude",
        "longitude",
        "estimated_generation_gwh_2017",
        "estimated_generation_gwh_2016",
    ]
    selected = [c for c in preferred if c in usable]
    for c in usable:
        if c not in selected and len(selected) < 8:
            selected.append(c)

    if len(selected) < 2:
        return _empty_figure(title, "Need at least 2 numeric features with variance to correlate.")

    corr = df[selected].corr()
    labels = [
        c.replace("estimated_generation_gwh_", "Est Gen ")
        .replace("annual_generation_gwh", "Annual Gen")
        .replace("capacity_factor_pct", "Cap Factor %")
        .replace("commissioning_year", "Comm. Year")
        .replace("capacity_mw", "Capacity MW")
        .replace("_", " ")
        .title()
        for c in corr.columns
    ]

    fig, ax = plt.subplots(figsize=(7.6, 5.2))
    fig.patch.set_facecolor(CARD_BG)
    ax.set_facecolor(CARD_BG)

    cmap = sns.diverging_palette(20, 235, s=75, l=48, as_cmap=True)
    hm = sns.heatmap(
        corr,
        annot=True,
        fmt=".2f",
        cmap=cmap,
        center=0,
        vmin=-1,
        vmax=1,
        linewidths=1.0,
        linecolor=CARD_BG,
        cbar_kws={"shrink": 0.84, "label": "Pearson r"},
        xticklabels=labels,
        yticklabels=labels,
        annot_kws={"size": 8.2, "weight": "semibold"},
        ax=ax,
    )
    cbar = hm.collections[0].colorbar
    cbar.ax.yaxis.label.set_color(TEXT_MUTED)
    cbar.ax.tick_params(colors=TEXT_MUTED, labelsize=8.3)
    cbar.outline.set_edgecolor(SPINE_COLOR)

    plt.setp(ax.get_xticklabels(), rotation=28, ha="right")
    plt.setp(ax.get_yticklabels(), rotation=0)
    _set_editorial_title(fig, title, subtitle)
    fig.tight_layout(rect=[0.0, 0.0, 1.0, 0.88])
    return fig


# 8. AREA CHART — Cumulative trend over time
def plot_area_chart(
    df: pd.DataFrame,
    year_col: Optional[str],
    date_col: Optional[str],
    val_col: str,
) -> plt.Figure:
    title = f"Cumulative {_fmt_label(val_col)} Growth"
    subtitle = "Area chart · Running total of commissioned capacity over time"
    if df.empty or val_col not in df.columns:
        return _empty_figure(title)

    yearly = _extract_year_df(df, year_col, date_col, val_col)
    if yearly.empty:
        return _empty_figure(title, "No dated records match the current filters.")

    yearly["cumulative"] = yearly[val_col].cumsum()

    fig, ax = plt.subplots(figsize=(7.4, 4.9))
    ax.fill_between(yearly["year"], yearly["cumulative"], color=TEAL, alpha=0.14, label="Cumulative total")
    ax.plot(yearly["year"], yearly["cumulative"], color=TEAL, linewidth=2.2)

    last_yr = yearly["year"].iloc[-1]
    last_val = yearly["cumulative"].iloc[-1]
    ax.scatter([last_yr], [last_val], color=COBALT, s=42, zorder=5, edgecolor=CARD_BG, linewidth=1.2)

    ax.set_xlabel("Year")
    ax.set_ylabel(f"Cumulative {_fmt_label(val_col)}")
    ax.yaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))
    ax.grid(axis="x", visible=False)
    leg = ax.legend(loc="upper left")
    _style_legend(leg)
    _set_editorial_title(fig, title, subtitle)
    return _finalize(fig, ax, top=0.86)


# 9. COUNT PLOT — Frequency of categorical values
def plot_count_plot(df: pd.DataFrame, cat_col: str, top_n: int = 10) -> plt.Figure:
    title = f"Number of Plants by {_fmt_label(cat_col)}"
    subtitle = "Count plot · Frequency of individual facilities per category"
    if df.empty or cat_col not in df.columns:
        return _empty_figure(title)

    sub = df.dropna(subset=[cat_col])
    if sub.empty:
        return _empty_figure(title)

    order = sub[cat_col].value_counts().head(top_n).index.tolist()
    sub = sub[sub[cat_col].isin(order)]

    fig, ax = plt.subplots(figsize=(7.4, 4.9))
    sns.countplot(
        data=sub,
        y=cat_col,
        hue=cat_col,
        order=order,
        palette=_get_palette(len(order)),
        dodge=False,
        edgecolor=CARD_BG,
        linewidth=0.5,
        ax=ax,
    )
    _remove_legend(ax)

    counts = sub[cat_col].value_counts()
    max_c = counts.max()
    for i, cat in enumerate(order):
        val = int(counts[cat])
        ax.text(
            val + max_c * 0.015,
            i,
            f"{val:,}",
            va="center",
            ha="left",
            fontsize=8.4,
            color=TEXT_PRIMARY,
        )

    ax.set_xlim(0, max_c * 1.16 if max_c > 0 else 1)
    ax.xaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))
    ax.set_xlabel("Facility Count")
    ax.set_ylabel("")
    ax.grid(axis="y", visible=False)
    _set_editorial_title(fig, title, subtitle)
    return _finalize(fig, ax, top=0.86)


# 10. VIOLIN PLOT — Distribution and probability density
def plot_violin_plot(df: pd.DataFrame, cat_col: str, num_col: str, top_n: int = 7) -> plt.Figure:
    title = f"Density of {_fmt_label(num_col)} by {_fmt_label(cat_col)}"
    subtitle = "Violin plot · Probability density and quartile lines comparing eras across categories"
    if df.empty or cat_col not in df.columns or num_col not in df.columns:
        return _empty_figure(title)

    sub = df[[cat_col, num_col]].dropna()
    if sub.empty:
        return _empty_figure(title)

    stats = sub.groupby(cat_col)[num_col].agg(["count", "nunique"])
    valid_cats = (
        stats[(stats["count"] >= 3) & (stats["nunique"] >= 2)]
        .sort_values("count", ascending=False)
        .head(top_n)
        .index.tolist()
    )
    sub = sub[sub[cat_col].isin(valid_cats)]
    if sub.empty:
        return _empty_figure(title, "Not enough varied observations per category for density estimation.")

    order = sub.groupby(cat_col)[num_col].median().sort_values(ascending=False).index.tolist()

    fig, ax = plt.subplots(figsize=(13.2, 4.9))
    sns.violinplot(
        data=sub,
        x=cat_col,
        y=num_col,
        hue=cat_col,
        order=order,
        palette=_get_palette(len(order)),
        dodge=False,
        inner="quartile",
        cut=0,
        linewidth=1.0,
        ax=ax,
    )
    _remove_legend(ax)

    ax.set_xlabel("")
    ax.set_ylabel(_fmt_label(num_col))
    ax.grid(axis="x", visible=False)
    plt.setp(ax.get_xticklabels(), rotation=16, ha="right")
    _set_editorial_title(fig, title, subtitle)
    return _finalize(fig, ax, top=0.86)


# 11. BONUS BUBBLE CHART — Multi-variable footprint
def plot_bubble_chart(
    df: pd.DataFrame,
    entity_col: str,
    val_col: str,
    hue_col: Optional[str] = None,
    top_n: int = 18,
) -> plt.Figure:
    entity_label = "Countries" if entity_col == "country_long" else _fmt_label(entity_col)
    title = f"Plant Count vs. Total {_fmt_label(val_col)} Across Top {top_n} {entity_label}"
    subtitle = f"Bubble chart (Bonus) · Bubble size represents average {_fmt_label(val_col)}; color shows dominant fuel"
    if df.empty or entity_col not in df.columns or val_col not in df.columns:
        return _empty_figure(title)

    agg = (
        df.groupby(entity_col, dropna=True)
        .agg(total_val=(val_col, "sum"), record_count=(val_col, "count"), avg_val=(val_col, "mean"))
        .sort_values("total_val", ascending=False)
        .head(top_n)
        .reset_index()
    )
    if agg.empty:
        return _empty_figure(title)

    if hue_col and hue_col in df.columns:
        dominant = df.groupby(entity_col)[hue_col].agg(
            lambda s: s.value_counts().index[0] if not s.dropna().empty else "Other"
        )
        agg["dominant"] = agg[entity_col].map(dominant)
    else:
        agg["dominant"] = "All"

    fig, ax = plt.subplots(figsize=(13.2, 5.1))
    cats = agg["dominant"].unique().tolist()
    color_map = {c: PALETTE[i % len(PALETTE)] for i, c in enumerate(cats)}

    avgs = agg["avg_val"].values
    if avgs.max() > avgs.min():
        sizes = 110 + (avgs - avgs.min()) / (avgs.max() - avgs.min()) * 880
    else:
        sizes = np.full(len(agg), 300.0)

    for cat in cats:
        m = (agg["dominant"] == cat).values
        ax.scatter(
            agg.loc[m, "record_count"],
            agg.loc[m, "total_val"],
            s=sizes[m],
            color=color_map[cat],
            alpha=0.76,
            edgecolors=CARD_BG,
            linewidths=1.1,
        )

    x_max = float(agg["record_count"].max())
    y_max = float(agg["total_val"].max())
    ax.set_xlim(-x_max * 0.04, x_max * 1.12 if x_max > 0 else 1)
    ax.set_ylim(-y_max * 0.06, y_max * 1.16 if y_max > 0 else 1)

    for _, row in agg.head(7).iterrows():
        near_right = x_max > 0 and row["record_count"] > x_max * 0.72
        ax.annotate(
            str(row[entity_col])[:22],
            (row["record_count"], row["total_val"]),
            xytext=(-10 if near_right else 9, 6),
            textcoords="offset points",
            ha="right" if near_right else "left",
            fontsize=8.5,
            fontweight="semibold",
            color=TEXT_PRIMARY,
        )

    handles = [
        Line2D(
            [0],
            [0],
            marker="o",
            color="none",
            markerfacecolor=color_map[cat],
            markeredgecolor=CARD_BG,
            markeredgewidth=0.9,
            markersize=7.5,
            label=cat,
        )
        for cat in cats
    ]
    leg = ax.legend(
        handles=handles,
        title=f"Dominant {_fmt_label(hue_col)}" if hue_col else "Group",
        bbox_to_anchor=(1.01, 1),
        loc="upper left",
        borderpad=0.75,
        labelspacing=0.55,
    )
    _style_legend(leg)

    ax.xaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))
    ax.yaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))
    ax.set_xlabel("Number of Power Plants")
    ax.set_ylabel(f"Total {_fmt_label(val_col)}")
    _set_editorial_title(fig, title, subtitle)
    return _finalize(fig, ax, top=0.86)