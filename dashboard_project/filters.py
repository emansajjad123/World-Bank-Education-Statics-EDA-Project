"""Data loading, cleaning, column detection, and linked filtering utilities.

Built to work out-of-the-box with World Bank Education Statistics data while
remaining flexible enough to accept any CSV dropped into the `data/` folder
with extra or different columns.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent / "data"


def find_dataset_path(data_dir: Path = DATA_DIR) -> Path:
    """Locate the primary CSV dataset in the data/ folder."""
    preferred = data_dir / "world_bank_education_statistics.csv"
    if preferred.exists():
        return preferred
    csv_files = sorted(data_dir.glob("*.csv"))
    if not csv_files:
        raise FileNotFoundError(
            f"No CSV files found in {data_dir}. Please place a dataset CSV inside the data/ folder."
        )
    return csv_files[0]


def load_raw_data(path: Optional[Path] = None) -> pd.DataFrame:
    """Load the raw CSV file as downloaded."""
    csv_path = path or find_dataset_path()
    return pd.read_csv(csv_path, encoding="utf-8", low_memory=False)


def clean_data(raw_df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """Clean and preprocess the raw dataset using Pandas.

    Returns:
        (cleaned_df, cleaning_report)
    """
    df = raw_df.copy()
    initial_rows, initial_cols = df.shape
    raw_missing_total = int(df.isna().sum().sum())
    missing_before_pct = round(raw_missing_total / max(initial_rows * initial_cols, 1) * 100, 2)

    # 1. Standardize column names (strip whitespace)
    df.columns = [str(c).strip() for c in df.columns]

    # 2. Replace common placeholder tokens with NaN across object/string columns
    placeholders = {"", "..", "...", "N/A", "n/a", "NA", "null", "NULL", "None", "-"}
    obj_cols = [c for c in df.columns if df[c].dtype == "object" or str(df[c].dtype).startswith("string")]
    for col in obj_cols:
        df[col] = df[col].astype("string").str.strip()
        df[col] = df[col].replace(list(placeholders), pd.NA)

    # 3. Remove exact duplicate rows
    duplicates_removed = int(df.duplicated().sum())
    if duplicates_removed > 0:
        df = df.drop_duplicates().reset_index(drop=True)

    # 4. Identify and coerce Year / numeric columns
    time_col = detect_time_column(df)
    if time_col:
        df[time_col] = pd.to_numeric(df[time_col], errors="coerce")
        df = df.dropna(subset=[time_col])
        df[time_col] = df[time_col].astype(int)

    # Try converting columns that are predominantly numeric
    for col in df.columns:
        if col == time_col:
            continue
        if col in {"Country Name", "Country Code", "Region", "Income Group", "Lending Type"}:
            continue
        if df[col].dtype == "object" or str(df[col].dtype).startswith("string"):
            converted = pd.to_numeric(df[col], errors="coerce")
            non_null_orig = df[col].notna().sum()
            if non_null_orig > 0 and converted.notna().sum() / non_null_orig >= 0.8:
                df[col] = converted

    numeric_cols = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c]) and c != time_col]

    # 5. Drop rows where ALL numeric indicator columns are missing
    all_null_rows_dropped = 0
    if numeric_cols:
        before = len(df)
        df = df.dropna(subset=numeric_cols, how="all").copy()
        all_null_rows_dropped = before - len(df)

    # 6. Data sanity checks: clip impossible negative values on rate/ratio/percentage indicators
    negatives_corrected = 0
    for col in numeric_cols:
        low_col = col.lower()
        if any(k in low_col for k in ("rate", "ratio", "literacy", "expenditure", "index", "%")):
            neg_mask = df[col] < 0
            count_neg = int(neg_mask.sum())
            if count_neg > 0:
                df.loc[neg_mask, col] = np.nan
                negatives_corrected += count_neg

    # 7. Standardize key categorical columns (fill missing labels explicitly)
    for col in ["Region", "Income Group", "Lending Type"]:
        if col in df.columns:
            df[col] = df[col].fillna("Not Classified").astype(str)

    if "Country Name" in df.columns:
        df["Country Name"] = df["Country Name"].fillna("Unknown Country").astype(str)
    if "Country Code" in df.columns:
        df["Country Code"] = df["Country Code"].fillna("UNK").astype(str)

    # 8. Feature engineering: add helpful derived categorical columns for deeper EDA
    if time_col:
        df["Decade"] = ((df[time_col] // 10) * 10).astype(str) + "s"

    # Derive Literacy Tier if Adult Literacy Rate exists
    lit_col = next((c for c in numeric_cols if "adult literacy" in c.lower()), None)
    if lit_col:
        df["Literacy Tier"] = pd.cut(
            df[lit_col],
            bins=[-0.1, 60, 80, 95, 100.1],
            labels=["Low (<60%)", "Moderate (60-80%)", "High (80-95%)", "Very High (95%+)"],
        ).astype("object").fillna("Not Reported")

    # Derive Spending Tier if Govt Education Expenditure (% GDP) exists
    exp_col = next((c for c in numeric_cols if "expenditure" in c.lower() and "gdp" in c.lower()), None)
    if exp_col:
        df["Spending Tier"] = pd.cut(
            df[exp_col],
            bins=[-0.1, 3.0, 4.5, 6.0, 100.0],
            labels=["Low (<3%)", "Moderate (3-4.5%)", "High (4.5-6%)", "Very High (6%+)"],
        ).astype("object").fillna("Not Reported")

    # Sort consistently
    sort_cols = [c for c in ["Country Name", time_col] if c and c in df.columns]
    if sort_cols:
        df = df.sort_values(sort_cols).reset_index(drop=True)

    # Compute per-column missing summary for reporting
    missing_summary = (
        raw_df.isna().sum()
        .to_frame(name="Missing Count")
        .assign(**{"Missing (%)": lambda x: (x["Missing Count"] / max(len(raw_df), 1) * 100).round(1)})
        .sort_values("Missing Count", ascending=False)
    )

    cleaned_missing_total = int(df[numeric_cols].isna().sum().sum()) if numeric_cols else int(df.isna().sum().sum())
    cleaned_rows, cleaned_cols = df.shape

    report: Dict[str, Any] = {
        "initial_rows": initial_rows,
        "initial_cols": initial_cols,
        "cleaned_rows": cleaned_rows,
        "cleaned_cols": cleaned_cols,
        "duplicates_removed": duplicates_removed,
        "all_null_rows_dropped": all_null_rows_dropped,
        "negatives_corrected": negatives_corrected,
        "raw_missing_total": raw_missing_total,
        "missing_before_pct": missing_before_pct,
        "cleaned_missing_total": cleaned_missing_total,
        "engineered_columns": [c for c in ["Decade", "Literacy Tier", "Spending Tier"] if c in df.columns],
        "missing_summary": missing_summary,
    }
    return df, report


def detect_time_column(df: pd.DataFrame) -> Optional[str]:
    """Detect the primary year/date column dynamically."""
    for candidate in df.columns:
        low = candidate.lower()
        if low == "year" or "year" in low:
            vals = pd.to_numeric(df[candidate], errors="coerce").dropna()
            if len(vals) > 0 and vals.between(1900, 2100).mean() > 0.8:
                return candidate
    return None


def detect_column_types(df: pd.DataFrame) -> Dict[str, Any]:
    """Classify columns into time, numeric indicators, and categorical columns."""
    time_col = detect_time_column(df)
    numeric_cols = [
        c for c in df.columns
        if pd.api.types.is_numeric_dtype(df[c]) and c != time_col
    ]
    categorical_cols = [
        c for c in df.columns
        if not pd.api.types.is_numeric_dtype(df[c]) and c != time_col
    ]
    # Preferred order for group-by dropdowns
    preferred_groups = [
        c for c in ["Region", "Income Group", "Lending Type", "Decade", "Literacy Tier", "Spending Tier"]
        if c in categorical_cols
    ]
    other_cats = [c for c in categorical_cols if c not in preferred_groups and c not in {"Country Code"}]
    group_cols = preferred_groups + other_cats

    return {
        "time_col": time_col,
        "numeric_cols": numeric_cols,
        "categorical_cols": categorical_cols,
        "group_cols": group_cols,
        "entity_col": "Country Name" if "Country Name" in df.columns else (categorical_cols[0] if categorical_cols else None),
    }


def apply_filters(
    df: pd.DataFrame,
    time_col: Optional[str] = None,
    year_range: Optional[Tuple[int, int]] = None,
    category_col: Optional[str] = None,
    category_value: str = "All",
    income_col: Optional[str] = None,
    income_values: Optional[List[str]] = None,
    entity_col: Optional[str] = None,
    selected_entities: Optional[List[str]] = None,
    numeric_col: Optional[str] = None,
    numeric_range: Optional[Tuple[float, float]] = None,
    include_missing_numeric: bool = True,
    search_query: str = "",
) -> pd.DataFrame:
    """Apply all linked dashboard filters consistently to the DataFrame."""
    filtered = df.copy()

    # 1. Date / Time Range Filter
    if time_col and year_range and time_col in filtered.columns:
        low_y, high_y = year_range
        filtered = filtered[(filtered[time_col] >= low_y) & (filtered[time_col] <= high_y)]

    # 2. Category Dropdown Filter (e.g., Region)
    if category_col and category_col in filtered.columns and category_value and category_value != "All":
        filtered = filtered[filtered[category_col] == category_value]

    # Secondary Category Filter (e.g., Income Group multi-select)
    if income_col and income_col in filtered.columns and income_values:
        filtered = filtered[filtered[income_col].isin(income_values)]

    # 3. Multi-Select Filter (e.g., Countries)
    if entity_col and entity_col in filtered.columns and selected_entities:
        filtered = filtered[filtered[entity_col].isin(selected_entities)]

    # 4. Numerical Range Slider Filter
    if numeric_col and numeric_range and numeric_col in filtered.columns:
        low_v, high_v = numeric_range
        in_range = filtered[numeric_col].between(low_v, high_v)
        if include_missing_numeric:
            filtered = filtered[in_range | filtered[numeric_col].isna()]
        else:
            filtered = filtered[in_range]

    # 5. Search / Text Filter (keyword across all text columns)
    query = (search_query or "").strip()
    if query:
        text_cols = [c for c in filtered.columns if not pd.api.types.is_numeric_dtype(filtered[c])]
        if text_cols:
            mask = pd.Series(False, index=filtered.index)
            for col in text_cols:
                mask = mask | filtered[col].astype(str).str.contains(query, case=False, na=False, regex=False)
            filtered = filtered[mask]

    return filtered


def get_kpis(df: pd.DataFrame, primary_metric: Optional[str], entity_col: Optional[str], time_col: Optional[str]) -> Dict[str, Any]:
    """Compute top-level KPI card metrics from the filtered DataFrame."""
    total_records = len(df)
    unique_entities = int(df[entity_col].nunique()) if entity_col and entity_col in df.columns else 0
    year_span = (
        f"{int(df[time_col].min())}–{int(df[time_col].max())}"
        if time_col and time_col in df.columns and len(df) > 0
        else "N/A"
    )

    if primary_metric and primary_metric in df.columns and df[primary_metric].notna().any():
        series = df[primary_metric].dropna()
        avg_val = float(series.mean())
        high_idx = df[primary_metric].idxmax()
        low_idx = df[primary_metric].idxmin()
        high_val = float(df.loc[high_idx, primary_metric])
        low_val = float(df.loc[low_idx, primary_metric])
        high_label = (
            f"{df.loc[high_idx, entity_col]} ({int(df.loc[high_idx, time_col])})"
            if entity_col in df.columns and time_col in df.columns
            else "Max observed"
        )
        low_label = (
            f"{df.loc[low_idx, entity_col]} ({int(df.loc[low_idx, time_col])})"
            if entity_col in df.columns and time_col in df.columns
            else "Min observed"
        )
    else:
        avg_val = high_val = low_val = None
        high_label = low_label = "No non-null data"

    return {
        "total_records": total_records,
        "unique_entities": unique_entities,
        "year_span": year_span,
        "avg_val": avg_val,
        "high_val": high_val,
        "high_label": high_label,
        "low_val": low_val,
        "low_label": low_label,
    }
