"""Matplotlib & Seaborn visualization functions for the World Bank Education Dashboard.

Implements all 10 required chart types plus 2 bonus charts using one cohesive
teal-and-slate design system.
"""
from __future__ import annotations

from typing import List, Optional

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
import pandas as pd
import seaborn as sns

# ---------------------------------------------------------------------------
# Consistent Design Theme (Plum, Berry Rose, Lavender & Rose Gold)
# ---------------------------------------------------------------------------
PALETTE = [
    "#5B2C6F",  # Deep Plum
    "#9B3D6A",  # Berry Rose
    "#C86D8E",  # Dusty Rose
    "#8E7CC3",  # Soft Lavender
    "#E29578",  # Rose Gold Peach
    "#B56576",  # Mauve Rose
    "#6D597A",  # Muted Grape
    "#D99B82",  # Warm Apricot
    "#A682B5",  # Orchid Mist
    "#E56B6F",  # Coral Blush
]

PRIMARY_COLOR = "#5B2C6F"
SECONDARY_COLOR = "#9B3D6A"
ACCENT_COLOR = "#E56B6F"
GOLD_COLOR = "#E29578"
TEXT_COLOR = "#2D1F33"
MUTED_TEXT = "#66526E"
GRID_COLOR = "#EFE4EC"
BG_COLOR = "#FFFFFF"

sns.set_theme(style="whitegrid")
plt.rcParams.update({
    "figure.facecolor": BG_COLOR,
    "axes.facecolor": BG_COLOR,
    "axes.edgecolor": "#CBD5E1",
    "axes.linewidth": 0.8,
    "axes.titlesize": 12.5,
    "axes.titleweight": "bold",
    "axes.titlecolor": TEXT_COLOR,
    "axes.labelsize": 10,
    "axes.labelcolor": TEXT_COLOR,
    "xtick.color": MUTED_TEXT,
    "ytick.color": MUTED_TEXT,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "grid.color": GRID_COLOR,
    "grid.linestyle": "--",
    "grid.linewidth": 0.6,
    "legend.frameon": True,
    "legend.facecolor": "#FFFFFF",
    "legend.edgecolor": "#E2E8F0",
    "legend.fontsize": 8.5,
    "font.family": "sans-serif",
})


def _empty_figure(title: str, message: str = "No data available for the current filter selection.") -> plt.Figure:
    """Return a clean placeholder figure instead of crashing on empty filters."""
    fig, ax = plt.subplots(figsize=(7, 4), dpi=110)
    ax.axis("off")
    ax.text(0.5, 0.56, title, ha="center", va="center", fontsize=12, fontweight="bold", color=TEXT_COLOR)
    ax.text(0.5, 0.42, message, ha="center", va="center", fontsize=10, color=MUTED_TEXT)
    fig.tight_layout()
    return fig


def _clean_spines(ax: plt.Axes) -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


# ---------------------------------------------------------------------------
# 1. PIE CHART — Proportional distribution of a category
# ---------------------------------------------------------------------------
def make_pie_chart(df: pd.DataFrame, cat_col: str, max_slices: int = 7) -> plt.Figure:
    if df.empty or cat_col not in df.columns:
        return _empty_figure(f"Distribution by {cat_col}")

    counts = df[cat_col].dropna().astype(str).value_counts()
    if counts.empty:
        return _empty_figure(f"Distribution by {cat_col}")

    if len(counts) > max_slices:
        top = counts.iloc[: max_slices - 1]
        other = counts.iloc[max_slices - 1 :].sum()
        counts = pd.concat([top, pd.Series({"Other": other})])

    fig, ax = plt.subplots(figsize=(6.8, 4.6), dpi=110)
    colors = PALETTE[: len(counts)]
    wedges, texts, autotexts = ax.pie(
        counts.values,
        labels=None,
        autopct=lambda pct: f"{pct:.1f}%" if pct >= 4 else "",
        startangle=140,
        colors=colors,
        pctdistance=0.76,
        wedgeprops={"width": 0.48, "edgecolor": "white", "linewidth": 1.6},
    )
    for at in autotexts:
        at.set_color("white")
        at.set_fontweight("bold")
        at.set_fontsize(8.5)

    # Center total label
    ax.text(0, 0.04, f"{counts.sum():,}", ha="center", va="center", fontsize=14, fontweight="bold", color=TEXT_COLOR)
    ax.text(0, -0.11, "Records", ha="center", va="center", fontsize=8.5, color=MUTED_TEXT)

    ax.legend(
        wedges,
        [f"{k} ({v:,})" for k, v in counts.items()],
        title=cat_col,
        loc="center left",
        bbox_to_anchor=(0.98, 0.5),
        frameon=True,
    )
    ax.set_title(f"Proportional Share by {cat_col}", pad=12)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# 2. HISTOGRAM — Frequency distribution of a numerical column
# ---------------------------------------------------------------------------
def make_histogram(df: pd.DataFrame, num_col: str, bins: int = 25) -> plt.Figure:
    if df.empty or num_col not in df.columns:
        return _empty_figure(f"Distribution of {num_col}")

    series = df[num_col].dropna()
    if len(series) < 2:
        return _empty_figure(f"Distribution of {num_col}", "Need at least 2 non-null values to plot histogram.")

    fig, ax = plt.subplots(figsize=(6.8, 4.4), dpi=110)
    sns.histplot(
        series,
        bins=bins,
        kde=True,
        color=SECONDARY_COLOR,
        edgecolor="white",
        linewidth=0.6,
        alpha=0.78,
        ax=ax,
        line_kws={"color": PRIMARY_COLOR, "linewidth": 2.0},
    )
    mean_v = series.mean()
    med_v = series.median()
    ax.axvline(mean_v, color=ACCENT_COLOR, linestyle="--", linewidth=1.8, label=f"Mean: {mean_v:.2f}")
    ax.axvline(med_v, color=PRIMARY_COLOR, linestyle=":", linewidth=2.0, label=f"Median: {med_v:.2f}")

    ax.set_title(f"Frequency Distribution: {num_col}", pad=10)
    ax.set_xlabel(num_col)
    ax.set_ylabel("Number of Observations")
    ax.legend(loc="upper right")
    _clean_spines(ax)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# 3. LINE CHART — Trend over time or sequence
# ---------------------------------------------------------------------------
def make_line_chart(df: pd.DataFrame, time_col: str, num_col: str, group_col: Optional[str] = None) -> plt.Figure:
    if df.empty or time_col not in df.columns or num_col not in df.columns:
        return _empty_figure(f"Trend of {num_col} Over Time")

    sub = df[[time_col, num_col] + ([group_col] if group_col and group_col in df.columns else [])].dropna(subset=[time_col, num_col])
    if sub.empty:
        return _empty_figure(f"Trend of {num_col} Over Time")

    fig, ax = plt.subplots(figsize=(7.6, 4.4), dpi=110)

    if group_col and group_col in sub.columns:
        top_groups = sub[group_col].value_counts().head(6).index.tolist()
        plot_df = sub[sub[group_col].isin(top_groups)]
        agg = plot_df.groupby([time_col, group_col], as_index=False)[num_col].mean().sort_values(time_col)
        for idx, grp in enumerate(top_groups):
            g = agg[agg[group_col] == grp]
            if not g.empty:
                ax.plot(
                    g[time_col],
                    g[num_col],
                    marker="o",
                    markersize=3.8,
                    linewidth=2.1,
                    color=PALETTE[idx % len(PALETTE)],
                    label=str(grp),
                )
        ax.legend(title=group_col, bbox_to_anchor=(1.02, 1), loc="upper left", borderaxespad=0)
    else:
        agg = sub.groupby(time_col, as_index=False)[num_col].mean().sort_values(time_col)
        ax.plot(agg[time_col], agg[num_col], marker="o", markersize=4.5, linewidth=2.4, color=PRIMARY_COLOR, label="Global Average")
        ax.fill_between(agg[time_col], agg[num_col], alpha=0.12, color=SECONDARY_COLOR)
        ax.legend(loc="best")

    ax.set_title(f"{num_col} Over Time" + (f" by {group_col}" if group_col else ""), pad=10)
    ax.set_xlabel(time_col)
    ax.set_ylabel(f"Average {num_col}")
    ax.xaxis.set_major_locator(mtick.MaxNLocator(integer=True))
    _clean_spines(ax)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# 4. BAR CHART — Comparison of values across categories
# ---------------------------------------------------------------------------
def make_bar_chart(df: pd.DataFrame, cat_col: str, num_col: str, top_n: int = 12, horizontal: bool = True) -> plt.Figure:
    if df.empty or cat_col not in df.columns or num_col not in df.columns:
        return _empty_figure(f"Average {num_col} by {cat_col}")

    grouped = (
        df.groupby(cat_col, as_index=False)[num_col]
        .mean()
        .dropna(subset=[num_col])
        .sort_values(num_col, ascending=False)
        .head(top_n)
    )
    if grouped.empty:
        return _empty_figure(f"Average {num_col} by {cat_col}")

    fig, ax = plt.subplots(figsize=(7.2, 4.6), dpi=110)
    if horizontal:
        grouped = grouped.sort_values(num_col, ascending=True)
        colors = [PRIMARY_COLOR if i == len(grouped) - 1 else SECONDARY_COLOR for i in range(len(grouped))]
        bars = ax.barh(grouped[cat_col].astype(str), grouped[num_col], color=colors, edgecolor="white", height=0.68)
        for bar, val in zip(bars, grouped[num_col]):
            ax.text(val, bar.get_y() + bar.get_height() / 2, f" {val:.1f}", va="center", ha="left", fontsize=8.5, color=TEXT_COLOR, fontweight="bold")
        ax.set_xlabel(f"Average {num_col}")
        ax.set_ylabel(cat_col)
        ax.set_xlim(0, grouped[num_col].max() * 1.16)
    else:
        colors = [PRIMARY_COLOR if i == 0 else SECONDARY_COLOR for i in range(len(grouped))]
        bars = ax.bar(grouped[cat_col].astype(str), grouped[num_col], color=colors, edgecolor="white")
        for bar, val in zip(bars, grouped[num_col]):
            ax.text(bar.get_x() + bar.get_width() / 2, val, f"{val:.1f}", ha="center", va="bottom", fontsize=8.5, color=TEXT_COLOR, fontweight="bold")
        ax.set_ylabel(f"Average {num_col}")
        ax.set_xlabel(cat_col)
        plt.setp(ax.get_xticklabels(), rotation=28, ha="right")
        ax.set_ylim(0, grouped[num_col].max() * 1.16)

    ax.set_title(f"Top {len(grouped)} {cat_col} by Average {num_col}", pad=10)
    _clean_spines(ax)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# 5. SCATTER PLOT — Relationship between two numerical variables
# ---------------------------------------------------------------------------
def make_scatter_plot(df: pd.DataFrame, x_col: str, y_col: str, hue_col: Optional[str] = None) -> plt.Figure:
    if df.empty or x_col not in df.columns or y_col not in df.columns:
        return _empty_figure(f"{x_col} vs {y_col}")

    cols = [x_col, y_col] + ([hue_col] if hue_col and hue_col in df.columns else [])
    sub = df[cols].dropna(subset=[x_col, y_col])
    if len(sub) < 3:
        return _empty_figure(f"{x_col} vs {y_col}", "Need at least 3 paired non-null observations.")

    corr = sub[x_col].corr(sub[y_col])

    fig, ax = plt.subplots(figsize=(7.2, 4.6), dpi=110)
    if hue_col and hue_col in sub.columns:
        top_cats = sub[hue_col].value_counts().head(7).index.tolist()
        plot_df = sub[sub[hue_col].isin(top_cats)]
        sns.scatterplot(
            data=plot_df,
            x=x_col,
            y=y_col,
            hue=hue_col,
            palette=PALETTE[: len(top_cats)],
            alpha=0.72,
            s=42,
            edgecolor="white",
            linewidth=0.35,
            ax=ax,
        )
        ax.legend(title=hue_col, bbox_to_anchor=(1.02, 1), loc="upper left", borderaxespad=0)
    else:
        ax.scatter(sub[x_col], sub[y_col], color=SECONDARY_COLOR, alpha=0.68, s=38, edgecolor="white", linewidth=0.35)

    # Trendline
    if sub[x_col].nunique() > 1:
        coeffs = np.polyfit(sub[x_col], sub[y_col], 1)
        x_line = np.linspace(sub[x_col].min(), sub[x_col].max(), 100)
        ax.plot(x_line, np.polyval(coeffs, x_line), color=ACCENT_COLOR, linestyle="--", linewidth=2.0, label=f"Trend (r = {corr:.2f})")
        if not (hue_col and hue_col in sub.columns):
            ax.legend(loc="best")

    ax.set_title(f"{y_col} vs {x_col}  (Pearson r = {corr:.2f})", pad=10)
    ax.set_xlabel(x_col)
    ax.set_ylabel(y_col)
    _clean_spines(ax)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# 6. BOX PLOT — Spread, median, and outliers
# ---------------------------------------------------------------------------
def make_box_plot(df: pd.DataFrame, cat_col: str, num_col: str) -> plt.Figure:
    if df.empty or cat_col not in df.columns or num_col not in df.columns:
        return _empty_figure(f"Spread of {num_col} by {cat_col}")

    sub = df[[cat_col, num_col]].dropna()
    if sub.empty:
        return _empty_figure(f"Spread of {num_col} by {cat_col}")

    order = sub.groupby(cat_col)[num_col].median().sort_values(ascending=False).head(8).index.tolist()
    plot_df = sub[sub[cat_col].isin(order)]

    fig, ax = plt.subplots(figsize=(7.2, 4.6), dpi=110)
    sns.boxplot(
        data=plot_df,
        x=cat_col,
        y=num_col,
        order=order,
        hue=cat_col,
        palette=PALETTE[: len(order)],
        legend=False,
        linewidth=1.1,
        flierprops={"marker": "o", "markersize": 3.5, "alpha": 0.55, "markerfacecolor": ACCENT_COLOR, "markeredgecolor": "none"},
        ax=ax,
    )
    ax.set_title(f"Spread, Median & Outliers: {num_col} by {cat_col}", pad=10)
    ax.set_xlabel(cat_col)
    ax.set_ylabel(num_col)
    plt.setp(ax.get_xticklabels(), rotation=22, ha="right")
    _clean_spines(ax)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# 7. HEATMAP — Correlation matrix of numerical features
# ---------------------------------------------------------------------------
def make_heatmap(df: pd.DataFrame, numeric_cols: List[str]) -> plt.Figure:
    valid_cols = [c for c in numeric_cols if c in df.columns and df[c].notna().sum() >= 3]
    if df.empty or len(valid_cols) < 2:
        return _empty_figure("Correlation Matrix Heatmap", "Need at least 2 numeric columns with data.")

    corr = df[valid_cols].corr()
    short_labels = [c.replace(" (%)", "").replace("Govt Education ", "Edu. ").replace("Rate", "Rt.").replace("Ratio", "Rat.") for c in corr.columns]
    corr.index = short_labels
    corr.columns = short_labels

    fig, ax = plt.subplots(figsize=(9.2, 6.4), dpi=110)
    cmap = sns.diverging_palette(15, 305, s=75, l=45, as_cmap=True)
    mask = np.triu(np.ones_like(corr, dtype=bool), k=1)

    sns.heatmap(
        corr,
        mask=mask,
        annot=True,
        fmt=".2f",
        cmap=cmap,
        vmin=-1,
        vmax=1,
        center=0,
        square=False,
        linewidths=0.6,
        linecolor="white",
        annot_kws={"size": 7.8},
        cbar_kws={"shrink": 0.82, "label": "Pearson Correlation (r)"},
        ax=ax,
    )
    ax.set_title("Correlation Matrix of Education Indicators", pad=12)
    plt.setp(ax.get_xticklabels(), rotation=35, ha="right", fontsize=8.5)
    plt.setp(ax.get_yticklabels(), rotation=0, fontsize=8.5)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# 8. AREA CHART — Cumulative trend over time
# ---------------------------------------------------------------------------
def make_area_chart(df: pd.DataFrame, time_col: str, num_col: str, group_col: Optional[str] = None) -> plt.Figure:
    if df.empty or time_col not in df.columns or num_col not in df.columns:
        return _empty_figure(f"Cumulative Trend of {num_col}")

    sub = df[[time_col, num_col] + ([group_col] if group_col and group_col in df.columns else [])].dropna(subset=[time_col, num_col])
    if sub.empty:
        return _empty_figure(f"Cumulative Trend of {num_col}")

    fig, ax = plt.subplots(figsize=(7.6, 4.4), dpi=110)

    if group_col and group_col in sub.columns:
        top_groups = sub[group_col].value_counts().head(5).index.tolist()
        pivot = (
            sub[sub[group_col].isin(top_groups)]
            .groupby([time_col, group_col])[num_col]
            .mean()
            .unstack(fill_value=0)
            .sort_index()
        )
        cum_pivot = pivot.cumsum()
        ax.stackplot(
            cum_pivot.index,
            [cum_pivot[c] for c in cum_pivot.columns],
            labels=[str(c) for c in cum_pivot.columns],
            colors=PALETTE[: len(cum_pivot.columns)],
            alpha=0.82,
            edgecolor="white",
            linewidth=0.6,
        )
        ax.legend(title=group_col, loc="upper left", bbox_to_anchor=(1.02, 1), borderaxespad=0)
        ylabel = f"Cumulative Mean {num_col}"
    else:
        agg = sub.groupby(time_col)[num_col].mean().sort_index().cumsum()
        ax.fill_between(agg.index, agg.values, color=SECONDARY_COLOR, alpha=0.38)
        ax.plot(agg.index, agg.values, color=PRIMARY_COLOR, linewidth=2.2)
        ylabel = f"Cumulative Mean {num_col}"

    ax.set_title(f"Cumulative Trend Over Time: {num_col}", pad=10)
    ax.set_xlabel(time_col)
    ax.set_ylabel(ylabel)
    ax.xaxis.set_major_locator(mtick.MaxNLocator(integer=True))
    _clean_spines(ax)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# 9. COUNT PLOT — Frequency of categorical values
# ---------------------------------------------------------------------------
def make_count_plot(df: pd.DataFrame, cat_col: str, hue_col: Optional[str] = None) -> plt.Figure:
    if df.empty or cat_col not in df.columns:
        return _empty_figure(f"Record Count by {cat_col}")

    order = df[cat_col].dropna().astype(str).value_counts().head(10).index.tolist()
    if not order:
        return _empty_figure(f"Record Count by {cat_col}")

    plot_df = df[df[cat_col].astype(str).isin(order)].copy()
    plot_df[cat_col] = plot_df[cat_col].astype(str)

    fig, ax = plt.subplots(figsize=(7.2, 4.5), dpi=110)
    if hue_col and hue_col in plot_df.columns and hue_col != cat_col:
        top_hue = plot_df[hue_col].astype(str).value_counts().head(5).index.tolist()
        plot_df = plot_df[plot_df[hue_col].astype(str).isin(top_hue)]
        sns.countplot(
            data=plot_df,
            y=cat_col,
            order=order,
            hue=hue_col,
            palette=PALETTE[: len(top_hue)],
            edgecolor="white",
            ax=ax,
        )
        ax.legend(title=hue_col, loc="lower right")
    else:
        sns.countplot(
            data=plot_df,
            y=cat_col,
            order=order,
            hue=cat_col,
            palette=PALETTE[: len(order)],
            legend=False,
            edgecolor="white",
            ax=ax,
        )
        for container in ax.containers:
            ax.bar_label(container, fmt="%d", padding=3, fontsize=8.5, color=TEXT_COLOR, fontweight="bold")

    ax.set_title(f"Observation Frequency by {cat_col}", pad=10)
    ax.set_xlabel("Number of Records")
    ax.set_ylabel(cat_col)
    _clean_spines(ax)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# 10. VIOLIN PLOT — Distribution and probability density
# ---------------------------------------------------------------------------
def make_violin_plot(df: pd.DataFrame, cat_col: str, num_col: str) -> plt.Figure:
    if df.empty or cat_col not in df.columns or num_col not in df.columns:
        return _empty_figure(f"Density Distribution of {num_col} by {cat_col}")

    sub = df[[cat_col, num_col]].dropna()
    if sub.empty:
        return _empty_figure(f"Density Distribution of {num_col} by {cat_col}")

    # Keep categories with at least 3 data points so KDE renders cleanly
    counts = sub[cat_col].value_counts()
    valid_cats = counts[counts >= 3].head(7).index.tolist()
    if not valid_cats:
        return _empty_figure(f"Density Distribution of {num_col} by {cat_col}", "Need ≥3 observations per category for density plot.")

    order = sub[sub[cat_col].isin(valid_cats)].groupby(cat_col)[num_col].median().sort_values(ascending=False).index.tolist()
    plot_df = sub[sub[cat_col].isin(order)]

    fig, ax = plt.subplots(figsize=(7.2, 4.6), dpi=110)
    sns.violinplot(
        data=plot_df,
        x=cat_col,
        y=num_col,
        order=order,
        hue=cat_col,
        palette=PALETTE[: len(order)],
        legend=False,
        inner="quartile",
        cut=0,
        linewidth=1.0,
        ax=ax,
    )
    ax.set_title(f"Probability Density: {num_col} by {cat_col}", pad=10)
    ax.set_xlabel(cat_col)
    ax.set_ylabel(num_col)
    plt.setp(ax.get_xticklabels(), rotation=22, ha="right")
    _clean_spines(ax)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# BONUS 1: BUBBLE CHART — 3-variable relationship
# ---------------------------------------------------------------------------
def make_bubble_chart(df: pd.DataFrame, x_col: str, y_col: str, size_col: str, hue_col: Optional[str] = None) -> plt.Figure:
    needed = [x_col, y_col, size_col]
    if df.empty or any(c not in df.columns for c in needed):
        return _empty_figure("Multi-Variable Bubble Chart")

    extra = [hue_col] if hue_col and hue_col in df.columns else []
    sub = df[needed + extra].dropna()
    if len(sub) < 5:
        return _empty_figure("Multi-Variable Bubble Chart", "Need at least 5 complete observations for bubble chart.")

    # Scale bubble sizes sensibly
    s_min, s_max = sub[size_col].min(), sub[size_col].max()
    if s_max > s_min:
        sizes = 35 + ((sub[size_col] - s_min) / (s_max - s_min)) * 380
    else:
        sizes = np.full(len(sub), 120)

    fig, ax = plt.subplots(figsize=(7.8, 4.8), dpi=110)
    if hue_col and hue_col in sub.columns:
        cats = sub[hue_col].value_counts().head(7).index.tolist()
        for idx, cat in enumerate(cats):
            mask = sub[hue_col] == cat
            ax.scatter(
                sub.loc[mask, x_col],
                sub.loc[mask, y_col],
                s=sizes[mask],
                color=PALETTE[idx % len(PALETTE)],
                alpha=0.62,
                edgecolor="white",
                linewidth=0.6,
                label=str(cat),
            )
        ax.legend(title=hue_col, bbox_to_anchor=(1.02, 1), loc="upper left", borderaxespad=0, markerscale=0.7)
    else:
        ax.scatter(sub[x_col], sub[y_col], s=sizes, color=SECONDARY_COLOR, alpha=0.62, edgecolor="white", linewidth=0.6)

    ax.set_title(f"Bubble Chart: {y_col} vs {x_col}\n(Bubble size = {size_col})", pad=10)
    ax.set_xlabel(x_col)
    ax.set_ylabel(y_col)
    _clean_spines(ax)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# BONUS 2: PAIR PLOT — Pairwise distributions & relationships
# ---------------------------------------------------------------------------
def make_pair_plot(df: pd.DataFrame, cols: List[str], hue_col: Optional[str] = None) -> plt.Figure:
    valid_cols = [c for c in cols if c in df.columns][:4]
    if df.empty or len(valid_cols) < 2:
        return _empty_figure("Pair Plot", "Select at least 2 numeric indicators for the pair plot.")

    extra = [hue_col] if hue_col and hue_col in df.columns else []
    sub = df[valid_cols + extra].dropna()
    if len(sub) < 10:
        return _empty_figure("Pair Plot", "Need at least 10 complete rows for pairwise relationships.")

    # Sample gently for crisp performance on large filtered views
    if len(sub) > 600:
        sub = sub.sample(600, random_state=42)

    rename_map = {c: c.replace(" (%)", "").replace("Govt Education ", "Edu. ") for c in valid_cols}
    plot_df = sub.rename(columns=rename_map)

    hue_use = None
    palette_use = None
    if hue_col and hue_col in plot_df.columns:
        top_h = plot_df[hue_col].value_counts().head(4).index.tolist()
        plot_df = plot_df[plot_df[hue_col].isin(top_h)]
        hue_use = hue_col
        palette_use = PALETTE[: len(top_h)]

    grid = sns.pairplot(
        plot_df,
        hue=hue_use,
        palette=palette_use,
        diag_kind="kde",
        plot_kws={"alpha": 0.55, "s": 22, "edgecolor": "none"},
        corner=True,
        height=2.1,
    )
    grid.figure.suptitle("Pairwise Relationships of Key Education Indicators", y=1.02, fontsize=12, fontweight="bold", color=TEXT_COLOR)
    return grid.figure
