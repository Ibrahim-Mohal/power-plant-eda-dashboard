# Global Power Plant Infrastructure — Interactive EDA Dashboard

![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B?logo=streamlit&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Data%20Cleaning-150458?logo=pandas&logoColor=white)
![Matplotlib & Seaborn](https://img.shields.io/badge/Visualizations-Matplotlib%20%26%20Seaborn-1D4ED8)
![Dataset License](https://img.shields.io/badge/Dataset%20License-CC%20BY%204.0-0F766E)

An interactive Exploratory Data Analysis (EDA) dashboard analyzing **34,936 grid-scale electricity generation facilities across 167 countries**, built with **Python, Pandas, NumPy, Matplotlib, Seaborn, and Streamlit**.

- **Live Deployed Dashboard:** [Open Interactive Dashboard](PASTE_YOUR_LIVE_STREAMLIT_URL_HERE)
- **GitHub Repository:** [Ibrahim-Mohal/power-plant-eda-dashboard](https://github.com/Ibrahim-Mohal/power-plant-eda-dashboard)
- **EDA & Cleaning Notebook:** [`notebooks/analysis.ipynb`](notebooks/analysis.ipynb)

---

## Project Metadata

| Field | Details |
| :--- | :--- |
| **Student** | Muhammad Ibrahim (Roll ID: `70182043`) |
| **Course** | Exploratory Data Analysis |
| **Instructor** | Ali Hassan Sherazi |
| **Submission Date** | 31 December 2026 |
| **Dataset** | World Resources Institute — Global Power Plant Database (v1.3.0) |
| **Dataset License** | Creative Commons Attribution 4.0 International (**CC BY 4.0**) |

---

## Dataset Source & Scope

- **Publisher:** World Resources Institute (WRI)
- **Official Source:** https://datasets.wri.org/dataset/globalpowerplantdatabase
- **Local File:** `data/global_power_plant_database.csv` (original unmodified CSV)
- **Coverage:** 34,936 power plants, 36 original attributes, 167 countries, spanning installed capacity (`capacity_mw`), primary fuel type, commissioning year, ownership, coordinates, and reported/estimated annual generation (`GWh`).
- **License:** CC BY 4.0 — open for academic, analytical, and public reuse with attribution.

---

## Data Cleaning & Feature Engineering (`filters.py` & `notebooks/analysis.ipynb`)

All raw records pass through a reproducible Pandas preprocessing pipeline on load (also documented step-by-step in `notebooks/analysis.ipynb`):

| Audit Metric | Raw Dataset | Cleaned Dataset | Action Taken |
| :--- | :---: | :---: | :--- |
| **Shape** | `34,936 × 36` | `34,936 × 37` | Validated positive `capacity_mw`, dropped 3 ultra-sparse columns, added 4 engineered columns |
| **Exact Duplicates** | `0` | `0` | Verified via `df.duplicated()` |
| **Total Missing Cells** | `455,857` | `359,910` | Reduced by `95,947` cells via targeted imputation & sparse-column pruning |
| **Missing Owners** | `14,068` | `0` | Imputed as `"Unknown Owner"` |
| **Negative Generation Anomalies** | `71` | `0` | Nullified negative net-generation readings (station consumption anomalies) |
| **Ultra-Sparse Columns (>85% null)** | `3` | Dropped | Removed `other_fuel1`, `other_fuel2`, and `other_fuel3` |

**Key Engineered Features:**
- `commissioning_date` — Parsed datetime derived after rounding fractional multi-unit `commissioning_year` values and filtering out-of-range years.
- `fuel_category` — Grouped primary fuels into `Renewable`, `Fossil Fuel`, `Nuclear`, and `Other`.
- `annual_generation_gwh` — Consolidated annual output across reported and estimated generation columns via backfill priority.
- `capacity_factor_pct` — Realized utilization ratio computed as `annual_generation_gwh / (capacity_mw * 8.76) * 100`, clipped to `[0, 100]`.

---

## Dashboard Features & Interactive Controls

### Top-Level KPI Strip
Updates live with every filter change:
1. **Total Records** (with live percentage of cleaned dataset)
2. **Average Plant Capacity** (with total installed gigawatts)
3. **Highest Single Record** (`22,500.0 MW` — Three Gorges Dam, China)
4. **Lowest Single Record** (`1.00 MW` — Ross Island)
5. **Renewable Capacity Share** (with active country count)

### Six Linked Sidebar Filters
All six sidebar controls synchronize simultaneously across the KPI strip, every chart, and the data table:
1. **Commissioning Year Range (`From X` to `To Y`)** — Synced numeric inputs and range slider with option to include/exclude unknown-year records.
2. **Category Dropdown** — Filter by `All`, `Renewable`, `Fossil Fuel`, `Nuclear`, or `Other`.
3. **Multi-Select Fuel Filter** — Narrow to any combination of primary fuels (`Solar`, `Wind`, `Hydro`, `Gas`, `Coal`, `Nuclear`, etc.).
4. **Numerical Capacity Range Slider** — Slice plants by `capacity_mw` from `1.00 MW` to `22,500.00 MW`.
5. **Keyword Search Filter** — Case-insensitive search across plant name, country, owner, fuel, and source (e.g., `Pakistan`, `Tarbela`, `Nuclear`).
6. **Reset All Filters** — One-click reset restoring all filters to their initial defaults.

### Drop-In Dataset Flexibility
`filters.py` dynamically inspects numeric, year/datetime, categorical, and text columns. Dropping any additional CSV into `data/` lets you select it in the sidebar and remap axes directly from the **Column mapping & data cleaning summary** drawer without editing source code.

---

## Visualizations Included (10 Required + 1 Bonus)

All visualizations are built with **Matplotlib** and **Seaborn** under a unified editorial light theme with consistent typography, labeled axes, and zero-crash empty-state handling:

| # | Chart Type | Tab | Analytical Purpose |
| :---: | :--- | :--- | :--- |
| 1 | **Pie Chart** | Overview | Proportional share of total installed capacity by primary fuel |
| 2 | **Histogram** | Distributions | Log-scale capacity distribution with KDE curve, mean & median reference lines |
| 3 | **Line Chart** | Timeline | Annual capacity additions over time with a 5-year moving average |
| 4 | **Bar Chart** | Overview | Top 10 countries ranked by cumulative installed capacity |
| 5 | **Scatter Plot** | Relationships | Log-log relationship between installed capacity (`MW`) and annual generation (`GWh`) |
| 6 | **Box Plot** | Distributions | Median, interquartile spread, and high-capacity outliers across fuel types |
| 7 | **Correlation Heatmap** | Relationships | Annotated Pearson correlation matrix across numerical attributes |
| 8 | **Area Chart** | Timeline | Cumulative global capacity build-out over time |
| 9 | **Count Plot** | Overview | Frequency of individual power plant installations by primary fuel |
| 10 | **Violin Plot** | Distributions | Probability density and quartile bands of commissioning years by fuel |
| 11 | **Bubble Chart (Bonus)** | Relationships | Multi-variable country footprint (plant count vs. total capacity; size = average scale) |

Additionally, the **Data Table** tab provides a live preview of filtered rows and a one-click **Download filtered CSV** export.

---

## Key Analytical Insights

1. **Facility Count vs. Installed Capacity Divergence:** Renewables lead in raw number of installations — **Solar (`10,665` plants)**, **Hydro (`7,156`)**, and **Wind (`5,344`)** — yet fossil thermal stations still provide the largest share of global capacity (`5.71M MW` / ~5,710 GW total), led by **Coal (`34.4%`)**, **Gas (`26.2%`)**, **Hydro (`18.5%`)**, and **Nuclear (`7.1%`)**, because thermal plants have far higher average unit capacity.
2. **Extreme Right Skew in Plant Scale:** Mean plant capacity (**`163.4 MW`**) is nearly **10× higher** than the median (**`16.7 MW`**), stretching across four orders of magnitude from `1.00 MW` installations up to the `22,500.0 MW` Three Gorges Dam — making log-scaled histograms and box plots essential for accurate interpretation.
3. **Clear Post-2005 Renewable Commissioning Surge:** Commissioning-year violin densities reveal legacy **Hydro** and **Coal** fleets spanning decades, while **Solar** and **Wind** installations concentrate sharply in recent years.
4. **Tight Capacity–Generation Coupling:** Installed `capacity_mw` correlates strongly with consolidated `annual_generation_gwh` (**`r = 0.95`**) and `estimated_generation_gwh_2016` (**`r = 0.98`**), while vertical spread in the log-log scatter plot captures differences in real-world capacity factors between baseload and intermittent sources.
5. **Concentration Among Leading Grids:** Global capacity is heavily concentrated in top national grids led by **China** and the **United States**, with starkly different fleet profiles (China combining massive hydro/coal plant scale vs. a higher count of smaller distributed installations in the U.S.).

---

## Project Structure

```text
power-plant-eda-dashboard/
├── .streamlit/
│   └── config.toml                       # Light editorial Streamlit theme
├── data/
│   └── global_power_plant_database.csv   # Original WRI v1.3.0 CSV dataset
├── notebooks/
│   └── analysis.ipynb                    # Data audit, cleaning pipeline & static EDA
├── app.py                                # Main Streamlit web application & UI layout
├── charts.py                             # All 11 Matplotlib/Seaborn visualization functions
├── filters.py                            # Data cleaning, schema detection & filter logic
├── requirements.txt                      # Python package dependencies
├── .gitignore                            # Excludes .venv, cache files & archives
└── README.md                             # Project documentation & analytical summary
```

---

## Tech Stack

- **Language:** Python 3.12+
- **Data Processing:** Pandas, NumPy
- **Visualization:** Matplotlib, Seaborn
- **Web Interface & Deployment:** Streamlit, Streamlit Community Cloud

---

## Installation & Local Setup

```bash
# 1. Clone the repository
git clone [https://github.com/Ibrahim-Mohal/power-plant-eda-dashboard.git](https://github.com/Ibrahim-Mohal/power-plant-eda-dashboard.git)
cd power-plant-eda-dashboard

# 2. Create and activate a virtual environment
python -m venv .venv

# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS / Linux:
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Launch the interactive dashboard
streamlit run app.py
```

The dashboard opens locally at `http://localhost:8501`. *(On Windows PowerShell, if activation is restricted, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` before activating `.venv`.)*

To explore the step-by-step data audit and preprocessing workflow offline, open `notebooks/analysis.ipynb` in Jupyter Notebook or VS Code.