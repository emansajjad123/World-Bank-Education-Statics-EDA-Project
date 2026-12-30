# World Bank Education Statistics — Interactive EDA Dashboard

An interactive Exploratory Data Analysis (EDA) and data visualization dashboard built with **Python, Pandas, NumPy, Matplotlib, Seaborn, and Streamlit**. Developed in full accordance with the *Data Visualization Dashboard Project* specification.

- **Course:** Exploratory Data Analysis  
- **Instructor:** Ali Hassan Sherazi  
- **Submission Date:** 31 December 2026  

---

## Dataset Source & License

- **Source:** [World Bank DataBank — Education Statistics (All Indicators)](https://databank.worldbank.org/source/education-statistics-%5e-all-indicators)
- **Downloaded File:** `data/world_bank_education_statistics.csv` (retrieved via the official World Bank Open Data bulk CSV API v2)
- **License:** [Creative Commons Attribution 4.0 International (CC BY-4.0)](https://datacatalog.worldbank.org/public-licenses#cc-by) — free to use, share, and adapt with attribution.
- **Dimensions:** `4,625` rows × `20` raw columns (`23` after feature engineering) covering **206 countries**, **7 regions**, and **4 income groups** across **2000–2023**.
- **Indicators Included (14 numerical features):**
  1. Adult Literacy Rate (%) — `SE.ADT.LITR.ZS`
  2. Youth Literacy Rate (%) — `SE.ADT.1524.LT.ZS`
  3. Primary Enrollment Ratio (%) — `SE.PRM.ENRR`
  4. Secondary Enrollment Ratio (%) — `SE.SEC.ENRR`
  5. Tertiary Enrollment Ratio (%) — `SE.TER.ENRR`
  6. Primary Completion Rate (%) — `SE.PRM.CMPT.ZS`
  7. Lower Secondary Completion Rate (%) — `SE.SEC.CMPT.LO.ZS`
  8. Govt Education Expenditure (% GDP) — `SE.XPD.TOTL.GD.ZS`
  9. Govt Education Expenditure (% Budget) — `SE.XPD.TOTL.GB.ZS`
  10. Primary Pupil-Teacher Ratio — `SE.PRM.ENRL.TC.ZS`
  11. Secondary Pupil-Teacher Ratio — `SE.SEC.ENRL.TC.ZS`
  12. Gender Parity Index (Primary & Secondary) — `SE.ENR.PRSC.FM.ZS`
  13. Out-of-School Rate Primary (%) — `SE.PRM.UNER.ZS`
  14. Pre-Primary Enrollment Ratio (%) — `SE.PRE.ENRR`

> **Flexible Schema:** `filters.py` dynamically detects numeric, categorical, and year columns, so another CSV with extra columns can be dropped into `data/` without rewriting the dashboard.

---

## Project Folder Structure

```text
dashboard_project/
├── data/
│   └── world_bank_education_statistics.csv   # Real World Bank EdStats dataset
├── notebooks/
│   └── analysis.ipynb                        # Full EDA & preprocessing notebook
├── app.py                                    # Main Streamlit dashboard application
├── charts.py                                 # All 10 required + 2 bonus Matplotlib/Seaborn charts
├── filters.py                                # Data loading, Pandas cleaning, & linked filtering
├── requirements.txt                          # Python package dependencies
└── README.md                                 # Project documentation
```

---

## Installation & How to Run

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Launch the interactive dashboard:**
   ```bash
   cd dashboard_project
   streamlit run app.py
   ```
   Your browser will open automatically at `http://localhost:8501`.

3. **Run the Exploratory Data Analysis notebook (optional):**
   ```bash
   jupyter notebook notebooks/analysis.ipynb
   ```

---

## Charts & Features Implemented

### All 10 Required Chart Types (+ 2 Bonus)
1. **Pie / Donut Chart** — Proportional share of observations by category
2. **Histogram** — Frequency distribution with KDE curve, mean & median lines
3. **Line Chart** — Average trend over time (2000–2023)
4. **Bar Chart** — Top categories/countries comparison with value labels
5. **Scatter Plot** — Bivariate relationship with linear trend line & Pearson *r*
6. **Box Plot** — Spread, median, IQR, and outliers across categories
7. **Heatmap** — Lower-triangle correlation matrix across all education indicators
8. **Area Chart** — Cumulative trend over time stacked by group
9. **Count Plot** — Frequency of categorical values with optional regional hue
10. **Violin Plot** — Distribution and probability density with inner quartiles
11. *(Bonus)* **Bubble Chart** — 3-variable relationship (X, Y, bubble size, and color group)
12. *(Bonus)* **Pair Plot** — Pairwise distributions and relationships for up to 4 indicators

### All 6 Required Interactive Filters (Linked to ALL Charts & KPIs)
- **Date / Time Range Filter:** `Year` slider (`2000`–`2023`)
- **Category Filter:** `Region` dropdown (+ `Income Group` selector)
- **Numerical Range Slider:** Filter by range on any selected indicator (with option to keep missing values)
- **Multi-Select Filter:** Select multiple countries simultaneously
- **Search / Text Filter:** Keyword search across country, region, and categorical columns
- **Reset / Clear Filters:** One-click button in the sidebar returning everything to defaults

---

## Summary of Main Insights

1. **Stark Income Divide in Higher Education:** Tertiary enrollment averages **59.3%** in High-income economies vs. **39.5%** (Upper middle), **16.6%** (Lower middle), and just **6.0%** in Low-income economies — nearly a **10× gap**.
2. **Regional Primary Completion Gaps:** While North America (**100.5%**), Europe & Central Asia (**97.9%**), East Asia & Pacific (**96.4%**), and Latin America & Caribbean (**96.2%**) are near universal completion, **Sub-Saharan Africa** averages **67.1%**.
3. **Adult Literacy Range:** Across reported country-years, Adult Literacy Rate averages **83.16%**, ranging from **14.38%** (Niger, 2001) to **100.0%** (Korea, Dem. People's Rep., 2008).
4. **Authentic Data Sparsity (26.63% Missing):** Survey-driven indicators such as Adult Literacy and Youth Literacy have higher missingness because national censuses are conducted periodically rather than annually. Missing values are preserved as `NaN` during cleaning to avoid distorting correlations or distributions.
5. **Derived Tiers for Deeper EDA:** Engineered categorical features (`Decade`, `Literacy Tier`, and `Spending Tier`) enable easy grouping and filtering directly inside the dashboard.
