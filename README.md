\# Global Power Plant Infrastructure — EDA Dashboard



Interactive exploratory data analysis dashboard built with Python, Pandas, NumPy, Matplotlib, Seaborn, and Streamlit using the World Resources Institute Global Power Plant Database (v1.3.0).



> \*\*Live Dashboard URL:\*\* \*(Will be added once deployed on Streamlit Community Cloud)\*



\## Project Details

\- \*\*Student:\*\* Muhammad Ibrahim (`70182043`)

\- \*\*Course:\*\* Exploratory Data Analysis

\- \*\*Instructor:\*\* Ali Hassan Sherazi

\- \*\*Submission Date:\*\* 31 December 2026



\## Dataset Source \& License

\- \*\*Dataset:\*\* Global Power Plant Database (Version 1.3.0)

\- \*\*Publisher:\*\* World Resources Institute (WRI)

\- \*\*Source Link:\*\* https://datasets.wri.org/dataset/globalpowerplantdatabase

\- \*\*File Location:\*\* `data/global\_power\_plant\_database.csv` (34,936 rows × 36 columns)

\- \*\*License:\*\* Creative Commons Attribution 4.0 International (\*\*CC BY 4.0\*\*) — free to use and share with attribution.



\## How to Install \& Run Locally



```bash

\# 1. Open the project folder

cd dashboard\_project



\# 2. Create and activate a virtual environment

python -m venv .venv

\# Windows PowerShell:

.\\.venv\\Scripts\\Activate.ps1



\# 3. Install required packages

pip install -r requirements.txt



\# 4. Launch the dashboard

streamlit run app.py

```



\*(On Windows PowerShell, if script activation is blocked, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` first.)\*



\## Project Structure

\- `data/global\_power\_plant\_database.csv` — Original dataset as downloaded

\- `notebooks/analysis.ipynb` — Exploratory Data Analysis and Pandas cleaning workflow

\- `app.py` — Main Streamlit dashboard application

\- `charts.py` — All 10 required Matplotlib/Seaborn charts + bonus bubble chart

\- `filters.py` — Data cleaning, dynamic schema detection, and linked filter logic

\- `requirements.txt` — Python dependencies

\- `README.md` — Project documentation and insights



\## Data Cleaning Summary (Pandas)

\- Verified `34,936` power plant records (`0` exact duplicates removed) and reduced total missing cells from `455,857` to `359,910`.

\- Rounded fractional multi-unit `commissioning\_year` values and parsed `commissioning\_date`.

\- Imputed `14,068` missing `owner` entries as `"Unknown Owner"` and engineered `fuel\_category` (`Renewable`, `Fossil Fuel`, `Nuclear`, `Other`).

\- Consolidated `annual\_generation\_gwh`, nullified `71` negative net-generation readings, and computed `capacity\_factor\_pct`.

\- Dropped ultra-sparse columns (`>85%` missing): `other\_fuel1`, `other\_fuel2`, and `other\_fuel3`.



\## Main Insights

\- \*\*Installed Capacity vs. Plant Count:\*\* Solar (`10,665` plants), Hydro (`7,156`), and Wind (`5,344`) make up the largest numbers of individual facilities, whereas Coal (`34.4%`) and Gas (`26.2%`) still provide the largest shares of total global capacity (`5.71M MW` / \~5,710 GW) because thermal plants are much larger per facility.

\- \*\*Heavily Right-Skewed Plant Scale:\*\* Mean plant capacity (`163.4 MW`) is nearly 10× higher than the median (`16.7 MW`), spanning from `1.00 MW` installations up to the `22,500.0 MW` Three Gorges Dam.

\- \*\*Generational Shift to Renewables:\*\* Commissioning-year density plots show Hydro and Coal spanning earlier decades, while Solar and Wind installations cluster sharply after 2005.

\- \*\*Strong Capacity-Output Relationship:\*\* Installed capacity (`capacity\_mw`) correlates strongly with annual generation (`annual\_generation\_gwh`), with vertical spread reflecting differences in capacity factors across fuel types.

