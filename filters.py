from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd


DATA_DIR = Path(__file__).parent / "data"

RENEWABLE_FUELS = {
    "Solar",
    "Wind",
    "Hydro",
    "Geothermal",
    "Biomass",
    "Wave and Tidal",
    "Storage",
}
FOSSIL_FUELS = {"Coal", "Gas", "Oil", "Petcoke", "Cogeneration"}
NUCLEAR_FUELS = {"Nuclear"}


def list_available_datasets(data_dir: Path = DATA_DIR) -> List[Path]:
    """Return all CSV files found inside data/, prioritizing the primary dataset."""
    if not data_dir.exists():
        return []
    csv_files = sorted(data_dir.glob("*.csv"))
    csv_files.sort(key=lambda p: (p.name != "global_power_plant_database.csv", p.name))
    return csv_files


def _classify_fuel(fuel: Any) -> str:
    if pd.isna(fuel):
        return "Other"
    fuel_str = str(fuel).strip()
    if fuel_str in RENEWABLE_FUELS:
        return "Renewable"
    if fuel_str in FOSSIL_FUELS:
        return "Fossil Fuel"
    if fuel_str in NUCLEAR_FUELS:
        return "Nuclear"
    return "Other"


def load_and_clean_data(file_path: Path) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Load a CSV dataset, apply Pandas cleaning & preprocessing, and return
    both the cleaned DataFrame and a cleaning audit dictionary.
    Works for the Global Power Plant Database and generic drop-in CSVs.
    """
    raw_df = pd.read_csv(file_path, low_memory=False)
    raw_rows, raw_cols = raw_df.shape
    raw_nulls = int(raw_df.isna().sum().sum())

    df = raw_df.copy()
    df.columns = [str(c).strip() for c in df.columns]

    # Strip whitespace and standardize blank strings to NaN
    obj_cols = [c for c in df.columns if pd.api.types.is_string_dtype(df[c]) or df[c].dtype == "object"]
    for col in obj_cols:
        df[col] = df[col].where(df[col].isna(), df[col].astype(str).str.strip())
        df[col] = df[col].replace({"": np.nan, "nan": np.nan, "None": np.nan})

    # Deduplicate exact rows
    duplicates_removed = int(df.duplicated().sum())
    if duplicates_removed > 0:
        df = df.drop_duplicates().reset_index(drop=True)

    # Drop completely empty columns
    empty_cols = [c for c in df.columns if df[c].isna().all()]
    if empty_cols:
        df = df.drop(columns=empty_cols)

    is_power_plant = {"capacity_mw", "primary_fuel", "country_long"}.issubset(df.columns)
    domain_notes: List[str] = []

    if is_power_plant:
        # Ensure positive numerical capacity
        df["capacity_mw"] = pd.to_numeric(df["capacity_mw"], errors="coerce")
        invalid_cap = int((df["capacity_mw"].isna() | (df["capacity_mw"] <= 0)).sum())
        df = df[df["capacity_mw"] > 0].copy()
        if invalid_cap > 0:
            domain_notes.append(f"Removed {invalid_cap:,} rows with missing or non-positive capacity.")

        # Clean fractional commissioning_year and build commissioning_date
        if "commissioning_year" in df.columns:
            df["commissioning_year"] = pd.to_numeric(df["commissioning_year"], errors="coerce")
            valid_yr_mask = df["commissioning_year"].between(1890, 2026)
            invalid_yrs = int((df["commissioning_year"].notna() & ~valid_yr_mask).sum())
            df.loc[~valid_yr_mask, "commissioning_year"] = np.nan
            df["commissioning_year"] = df["commissioning_year"].round()

            df["commissioning_date"] = pd.to_datetime(
                pd.DataFrame({"year": df["commissioning_year"], "month": 1, "day": 1}),
                errors="coerce",
            )
            domain_notes.append(
                "Rounded fractional commissioning years and parsed `commissioning_date`"
                + (f" ({invalid_yrs} out-of-range years set to NaN)." if invalid_yrs else ".")
            )

        # Standardize text fields & engineer fuel_category
        if "owner" in df.columns:
            missing_owners = int(df["owner"].isna().sum())
            df["owner"] = df["owner"].fillna("Unknown Owner")
            domain_notes.append(f"Imputed {missing_owners:,} missing `owner` values as 'Unknown Owner'.")

        if "primary_fuel" in df.columns:
            df["primary_fuel"] = df["primary_fuel"].fillna("Other")
            df["fuel_category"] = df["primary_fuel"].apply(_classify_fuel)
            domain_notes.append("Engineered `fuel_category` (Renewable, Fossil Fuel, Nuclear, Other).")

        # Consolidate annual generation & nullify negative station-consumption readings
        gen_candidates = [
            c
            for c in [
                "estimated_generation_gwh_2017",
                "generation_gwh_2019",
                "generation_gwh_2018",
                "generation_gwh_2017",
                "estimated_generation_gwh_2016",
            ]
            if c in df.columns
        ]
        if gen_candidates:
            for c in gen_candidates:
                df[c] = pd.to_numeric(df[c], errors="coerce")
            df["annual_generation_gwh"] = df[gen_candidates].bfill(axis=1).iloc[:, 0]
            neg_gen = int((df["annual_generation_gwh"] < 0).sum())
            if neg_gen > 0:
                df.loc[df["annual_generation_gwh"] < 0, "annual_generation_gwh"] = np.nan
                domain_notes.append(
                    f"Nullified {neg_gen:,} negative generation readings (station consumption anomalies)."
                )
            df["capacity_factor_pct"] = (
                df["annual_generation_gwh"] / (df["capacity_mw"] * 8.76) * 100.0
            ).clip(lower=0, upper=100)
            domain_notes.append("Created consolidated `annual_generation_gwh` and `capacity_factor_pct`.")

        # Drop ultra-sparse auxiliary columns (>85% missing)
        sparse_cols = [
            c
            for c in ["other_fuel1", "other_fuel2", "other_fuel3", "wepp_id"]
            if c in df.columns and df[c].isna().mean() > 0.85
        ]
        if sparse_cols:
            df = df.drop(columns=sparse_cols)
            domain_notes.append(f"Dropped ultra-sparse columns (>85% missing): {', '.join(sparse_cols)}.")
    else:
        for col in [c for c in df.columns if pd.api.types.is_string_dtype(df[c]) or df[c].dtype == "object"]:
            if any(tok in col.lower() for tok in ("date", "time", "timestamp")):
                parsed = pd.to_datetime(df[col], errors="coerce")
                if parsed.notna().mean() > 0.5:
                    df[col] = parsed
                    domain_notes.append(f"Auto-parsed `{col}` as datetime.")

    clean_rows, clean_cols = df.shape
    clean_nulls = int(df.isna().sum().sum())

    audit = {
        "file_name": file_path.name,
        "raw_rows": raw_rows,
        "raw_cols": raw_cols,
        "clean_rows": clean_rows,
        "clean_cols": clean_cols,
        "duplicates_removed": duplicates_removed,
        "empty_cols_dropped": len(empty_cols),
        "raw_nulls": raw_nulls,
        "clean_nulls": clean_nulls,
        "is_power_plant": is_power_plant,
        "notes": domain_notes,
    }
    return df.reset_index(drop=True), audit


def detect_schema(df: pd.DataFrame) -> Dict[str, Any]:
    """Dynamically detect column roles across Pandas 2.x & 3.x."""
    numeric_cols = [
        c for c in df.columns
        if pd.api.types.is_numeric_dtype(df[c]) and not pd.api.types.is_bool_dtype(df[c])
    ]
    datetime_cols = [c for c in df.columns if pd.api.types.is_datetime64_any_dtype(df[c])]
    text_cols = [
        c
        for c in df.columns
        if c not in numeric_cols
        and c not in datetime_cols
        and (
            pd.api.types.is_string_dtype(df[c])
            or df[c].dtype == "object"
            or isinstance(df[c].dtype, pd.CategoricalDtype)
        )
    ]
    cat_cols = [c for c in text_cols if 2 <= df[c].nunique(dropna=True) <= 250]

    def pick(preferred: List[str], pool: List[str]) -> Optional[str]:
        for col in preferred:
            if col in pool:
                return col
        return pool[0] if pool else None

    date_col = pick(["commissioning_date"], datetime_cols)

    # Detect an integer/numeric year column directly (fallback to datetime column)
    year_candidates = [c for c in numeric_cols if "year" in c.lower()]
    year_col = pick(["commissioning_year"], year_candidates)

    primary_num = pick(["capacity_mw", "annual_generation_gwh"], numeric_cols)
    secondary_num = pick(
        ["annual_generation_gwh", "estimated_generation_gwh_2017", "commissioning_year"],
        [c for c in numeric_cols if c != primary_num],
    )
    dropdown_cat = pick(["fuel_category", "primary_fuel", "country_long"], cat_cols)
    multiselect_cat = pick(
        ["primary_fuel", "country_long"],
        [c for c in cat_cols if c != dropdown_cat] or cat_cols,
    )
    entity_cat = pick(["country_long", "owner", "primary_fuel"], cat_cols)
    violin_num = pick(["commissioning_year", "capacity_mw"], numeric_cols)

    return {
        "numeric_cols": numeric_cols,
        "datetime_cols": datetime_cols,
        "categorical_cols": cat_cols,
        "text_cols": text_cols,
        "date_col": date_col,
        "year_col": year_col,
        "primary_num": primary_num,
        "secondary_num": secondary_num,
        "dropdown_cat": dropdown_cat,
        "multiselect_cat": multiselect_cat,
        "entity_cat": entity_cat,
        "violin_num": violin_num,
    }


def extract_year_series(df: pd.DataFrame, schema: Dict[str, Any]) -> Optional[pd.Series]:
    """Return a clean numeric year Series from either a year column or a datetime column."""
    year_col = schema.get("year_col")
    if year_col and year_col in df.columns:
        return pd.to_numeric(df[year_col], errors="coerce")
    date_col = schema.get("date_col")
    if date_col and date_col in df.columns and pd.api.types.is_datetime64_any_dtype(df[date_col]):
        return df[date_col].dt.year.astype("float")
    return None


def get_filter_defaults(df: pd.DataFrame, schema: Dict[str, Any]) -> Dict[str, Any]:
    """Compute default boundaries for all linked filters."""
    defaults: Dict[str, Any] = {
        "year_range": None,
        "include_missing_years": True,
        "dropdown_value": "All",
        "num_range": None,
        "multiselect_values": [],
        "search_text": "",
    }

    yrs = extract_year_series(df, schema)
    if yrs is not None and yrs.notna().any():
        defaults["year_range"] = (int(yrs.min()), int(yrs.max()))

    num_col = schema["primary_num"]
    if num_col and df[num_col].notna().any():
        defaults["num_range"] = (float(np.floor(df[num_col].min())), float(np.ceil(df[num_col].max())))

    return defaults


def apply_filters(
    df: pd.DataFrame,
    schema: Dict[str, Any],
    defaults: Dict[str, Any],
    year_range: Optional[Tuple[int, int]] = None,
    include_missing_years: bool = True,
    dropdown_value: str = "All",
    num_range: Optional[Tuple[float, float]] = None,
    multiselect_values: Optional[List[str]] = None,
    search_text: str = "",
) -> pd.DataFrame:
    """Apply all active sidebar filters simultaneously."""
    mask = pd.Series(True, index=df.index)

    # 1. Year / Date Range Filter (From X to Y)
    yrs = extract_year_series(df, schema)
    if yrs is not None and year_range is not None:
        y_from, y_to = min(year_range), max(year_range)
        default_yr = defaults.get("year_range")
        is_narrowed = default_yr is not None and (y_from > default_yr[0] or y_to < default_yr[1])
        in_range = yrs.between(y_from, y_to)
        # When narrowed to a specific X–Y window, strictly keep records inside [X, Y]
        if is_narrowed or not include_missing_years:
            mask &= in_range
        else:
            mask &= in_range | yrs.isna()

    # 2. Category Dropdown Filter
    dd_col = schema["dropdown_cat"]
    if dd_col and dropdown_value and dropdown_value != "All":
        mask &= df[dd_col].astype(str) == str(dropdown_value)

    # 3. Numerical Range Slider
    num_col = schema["primary_num"]
    if num_col and num_range is not None:
        low, high = num_range
        mask &= df[num_col].between(low, high)

    # 4. Multi-Select Filter (empty = include all)
    ms_col = schema["multiselect_cat"]
    if ms_col and multiselect_values:
        mask &= df[ms_col].astype(str).isin(multiselect_values)

    # 5. Search / Keyword Text Filter
    query = (search_text or "").strip()
    if query:
        search_cols = [
            c for c in ["name", "country_long", "owner", "primary_fuel", "source"]
            if c in df.columns
        ] or schema["text_cols"][:6]
        if search_cols:
            text_match = pd.Series(False, index=df.index)
            for col in search_cols:
                text_match |= df[col].astype(str).str.contains(query, case=False, na=False, regex=False)
            mask &= text_match

    return df.loc[mask].copy()


def summarize_active_filters(
    defaults: Dict[str, Any],
    year_range: Optional[Tuple[int, int]],
    include_missing_years: bool,
    dropdown_value: str,
    num_range: Optional[Tuple[float, float]],
    multiselect_values: Optional[List[str]],
    search_text: str,
) -> List[str]:
    """Return concise labels describing currently active filters."""
    items: List[str] = []
    if year_range is not None and defaults["year_range"] is not None:
        if year_range != defaults["year_range"]:
            items.append(f"Years {year_range[0]}–{year_range[1]}")
        elif not include_missing_years:
            items.append("Dated records only")
    if (search_text or "").strip():
        items.append(f'Search "{search_text.strip()}"')
    if dropdown_value and dropdown_value != "All":
        items.append(f"{dropdown_value}")
    if multiselect_values:
        preview = ", ".join(multiselect_values[:3])
        if len(multiselect_values) > 3:
            preview += f" +{len(multiselect_values) - 3}"
        items.append(preview)
    if num_range is not None and defaults["num_range"] is not None:
        if num_range != defaults["num_range"]:
            items.append(f"{num_range[0]:,.0f}–{num_range[1]:,.0f}")
    return items


def compute_kpis(df: pd.DataFrame, total_raw_rows: int, schema: Dict[str, Any]) -> Dict[str, Any]:
    """Compute top-level KPI metrics: total records, averages, highs, lows, and renewable share."""
    num_col = schema["primary_num"]
    count = len(df)
    pct_of_total = (count / total_raw_rows * 100.0) if total_raw_rows else 0.0

    kpis: Dict[str, Any] = {
        "total_records": count,
        "pct_of_total": pct_of_total,
        "num_label": num_col or "Value",
        "avg_val": np.nan,
        "sum_val": np.nan,
        "max_val": np.nan,
        "max_detail": "No matching records",
        "min_val": np.nan,
        "min_detail": "No matching records",
        "renewable_share": None,
        "unique_countries": int(df["country_long"].nunique()) if "country_long" in df.columns else None,
    }

    if count == 0 or not num_col or df[num_col].dropna().empty:
        return kpis

    valid = df.dropna(subset=[num_col])
    kpis["avg_val"] = float(valid[num_col].mean())
    kpis["sum_val"] = float(valid[num_col].sum())

    max_idx = valid[num_col].idxmax()
    min_idx = valid[num_col].idxmin()
    kpis["max_val"] = float(valid.loc[max_idx, num_col])
    kpis["min_val"] = float(valid.loc[min_idx, num_col])

    if "name" in valid.columns and "country_long" in valid.columns:
        kpis["max_detail"] = f"{valid.loc[max_idx, 'name']} ({valid.loc[max_idx, 'country_long']})"
        kpis["min_detail"] = f"{valid.loc[min_idx, 'name']} ({valid.loc[min_idx, 'country_long']})"
    elif schema["entity_cat"]:
        ec = schema["entity_cat"]
        kpis["max_detail"] = str(valid.loc[max_idx, ec])
        kpis["min_detail"] = str(valid.loc[min_idx, ec])

    if "fuel_category" in valid.columns and kpis["sum_val"] > 0:
        ren_sum = valid.loc[valid["fuel_category"] == "Renewable", num_col].sum()
        kpis["renewable_share"] = float(ren_sum / kpis["sum_val"] * 100.0)

    return kpis