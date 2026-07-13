# Unemployment Analysis (India, COVID-19 Impact)

## What's inside
```
project/
├── unemployment_analysis.py   <- main script 
├── requirements.txt
├── data/
│   ├── Unemployment in India.csv
│   └── Unemployment_Rate_upto_11_2020.csv
└── outputs/                   
    ├── 01_national_trend.png
    ├── 02_covid_impact_periods.png
    ├── 03_state_covid_impact.png
    ├── 04_rural_vs_urban.png
    ├── 05_zone_trend_recovery.png
    ├── 06_seasonal_pattern.png
    ├── 07_participation_vs_unemployment.png
    ├── 08_state_month_heatmap.png
    └── insights.txt
```

## How to run in VS Code

1. **Unzip the project** anywhere on your computer, then open that folder in VS Code:
   `File > Open Folder...` → select the `project` folder.

2. **Make sure Python is installed.** In the VS Code terminal (`` Ctrl+` `` / `` Cmd+` ``), check:
   ```
   python --version
   ```
   If that fails, try `python3 --version`. You need Python 3.9+.

3. **(Recommended) Create a virtual environment** so packages don't clash with anything else on your machine:
   ```
   python -m venv venv
   ```
   Activate it:
   - Windows: `venv\Scripts\activate`
   - Mac/Linux: `source venv/bin/activate`

   VS Code may pop up a prompt asking "Select Interpreter" — choose the one inside `venv`.

4. **Install the required libraries:**
   ```
   pip install -r requirements.txt
   ```

5. **Run the script:**
   ```
   python unemployment_analysis.py
   ```
   (use `python3` instead of `python` if needed)

6. **Check the results:**
   - All console output (summary stats, COVID comparison, top-affected states, insights) prints directly to the terminal.
   - All 8 charts are saved as PNG files inside the `outputs/` folder.
   - A plain-text copy of every printed insight is saved to `outputs/insights.txt`.
   - Double-click any PNG in the VS Code file explorer to preview it, or open the whole `outputs/` folder in your file manager.

## Data source
Two CSVs from a Kaggle "Unemployment in India" dataset:
- `Unemployment in India.csv` — state-level, Rural/Urban split, May 2019–Jun 2020
- `Unemployment_Rate_upto_11_2020.csv` — state-level with region/zone + coordinates, Jan–Nov 2020

Both are already included in `data/`, so the script works out of the box.

## What the script does
1. **Cleans** the data: strips whitespace from headers/values, drops fully-blank rows, parses dates, standardizes column names.
2. **Explores** the data: summary statistics, missing-value check, unique states/zones.
3. **Visualizes trends**: national unemployment rate over time, with the COVID-19 lockdown period (Mar 25–May 31, 2020) shaded.
4. **Quantifies COVID-19 impact**: compares pre-lockdown vs lockdown vs post-peak averages, and ranks the 10 hardest-hit states.
5. **Compares Rural vs Urban** unemployment through the pandemic.
6. **Tracks zone-level recovery** (South/North/East/West/Northeast) through November 2020.
7. **Identifies seasonality**: average unemployment by calendar month, independent of the pandemic.
8. **Checks relationships**: correlation between unemployment, labour participation rate, and employed population.
9. **Heatmaps** state x month unemployment for a full at-a-glance view.
10. **Prints policy-relevant insights** based on all of the above, and saves them to `outputs/insights.txt`.

## Customizing
- If you get a new/updated version of the CSVs, just replace the files in `data/` (keep the same filenames) and re-run.
- To change the lockdown date range used for comparisons, edit the `"2020-03-01"` / `"2020-05-31"` strings in `unemployment_analysis.py` (search for "COVID-19 IMPACT").
