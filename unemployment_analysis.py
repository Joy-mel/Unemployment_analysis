"""
 Unemployment Analysis with Python

"""

import os
import warnings

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

warnings.filterwarnings("ignore")

# ----------------------------------------------------------------------
# 0. SETUP
# ----------------------------------------------------------------------
DATA_DIR = "data"
OUT_DIR = "outputs"
os.makedirs(OUT_DIR, exist_ok=True)

sns.set_theme(style="whitegrid")
plt.rcParams["figure.figsize"] = (12, 6)
plt.rcParams["axes.titlesize"] = 14
plt.rcParams["axes.titleweight"] = "bold" 

insights = []  # collect printable insights, also written to outputs/insights.txt


def log(msg):
    """Print to console and store for the final insights file."""
    print(msg)
    insights.append(msg)


# ----------------------------------------------------------------------
# 1. LOAD DATA
# ----------------------------------------------------------------------
df1 = pd.read_csv(os.path.join(DATA_DIR, "Unemployment in India.csv"))
df2 = pd.read_csv(os.path.join(DATA_DIR, "Unemployment_Rate_upto_11_2020.csv"))

# Strip whitespace from column names (source files have leading spaces)
df1.columns = df1.columns.str.strip()
df2.columns = df2.columns.str.strip()

# ----------------------------------------------------------------------
# 2. CLEAN DATA
# ----------------------------------------------------------------------
# --- df1: state x month, with Rural/Urban split ---
df1 = df1.dropna(how="all")  # drop fully blank rows
for col in ["Region", "Frequency", "Area"]:
    df1[col] = df1[col].astype(str).str.strip()

df1["Date"] = pd.to_datetime(df1["Date"].astype(str).str.strip(), format="%d-%m-%Y")
df1 = df1.rename(columns={
    "Estimated Unemployment Rate (%)": "UnemploymentRate",
    "Estimated Employed": "Employed",
    "Estimated Labour Participation Rate (%)": "LabourParticipationRate",
})
df1 = df1.drop_duplicates()

# --- df2: state x month, with Zone + coordinates, extends to Nov 2020 ---
df2["Region"] = df2["Region"].astype(str).str.strip()
df2["Date"] = pd.to_datetime(df2["Date"].astype(str).str.strip(), format="%d-%m-%Y")
df2 = df2.rename(columns={
    "Estimated Unemployment Rate (%)": "UnemploymentRate",
    "Estimated Employed": "Employed",
    "Estimated Labour Participation Rate (%)": "LabourParticipationRate",
    "Region.1": "Zone",
})
df2 = df2.drop_duplicates()

log("=" * 70)
log("DATA OVERVIEW")
log("=" * 70)
log(f"Dataset 1 (Rural/Urban, May 2019-Jun 2020): {df1.shape[0]} rows, "
    f"{df1['Region'].nunique()} states, range {df1['Date'].min().date()} to {df1['Date'].max().date()}")
log(f"Dataset 2 (Zone-level, Jan-Nov 2020): {df2.shape[0]} rows, "
    f"{df2['Region'].nunique()} states, range {df2['Date'].min().date()} to {df2['Date'].max().date()}")

# Add helper time columns
for df in (df1, df2):
    df["Year"] = df["Date"].dt.year
    df["Month"] = df["Date"].dt.month
    df["MonthName"] = df["Date"].dt.strftime("%b")
    df["YearMonth"] = df["Date"].dt.to_period("M")

# ----------------------------------------------------------------------
# 3. EXPLORATORY DATA ANALYSIS
# ----------------------------------------------------------------------
log("\n" + "=" * 70)
log("SUMMARY STATISTICS - Unemployment Rate (%)")
log("=" * 70)
log(str(df1["UnemploymentRate"].describe().round(2)))

# ----------------------------------------------------------------------
# 4. NATIONAL TREND OVER TIME (df1: captures pre-COVID -> lockdown)
# ----------------------------------------------------------------------
national_trend = df1.groupby("Date")["UnemploymentRate"].mean().reset_index()

plt.figure()
plt.plot(national_trend["Date"], national_trend["UnemploymentRate"],
         marker="o", color="#c0392b", linewidth=2)
plt.axvspan(pd.Timestamp("2020-03-25"), pd.Timestamp("2020-05-31"),
            color="grey", alpha=0.2, label="National Lockdown (Mar 25-May 31, 2020)")
plt.title("India: Average Unemployment Rate Over Time")
plt.xlabel("Date")
plt.ylabel("Unemployment Rate (%)")
plt.legend()
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, "01_national_trend.png"), dpi=150)
plt.close()

# ----------------------------------------------------------------------
# 5. COVID-19 IMPACT: PRE-LOCKDOWN vs LOCKDOWN
# ----------------------------------------------------------------------
pre_covid = df1[df1["Date"] < "2020-03-01"]["UnemploymentRate"].mean()
covid_peak = df1[(df1["Date"] >= "2020-03-01") & (df1["Date"] <= "2020-05-31")]["UnemploymentRate"].mean()
post_peak = df1[df1["Date"] > "2020-05-31"]["UnemploymentRate"].mean()

pct_change = ((covid_peak - pre_covid) / pre_covid) * 100

log("\n" + "=" * 70)
log("COVID-19 IMPACT SUMMARY")
log("=" * 70)
log(f"Average unemployment BEFORE lockdown (pre-Mar 2020): {pre_covid:.2f}%")
log(f"Average unemployment DURING lockdown (Mar-May 2020): {covid_peak:.2f}%")
log(f"Average unemployment AFTER peak (Jun 2020 onward, ds1): {post_peak:.2f}%")
log(f"Relative increase during lockdown vs pre-COVID: {pct_change:.1f}%")

plt.figure(figsize=(7, 6))
periods = ["Pre-COVID\n(before Mar 2020)", "Lockdown\n(Mar-May 2020)", "Post-peak\n(Jun 2020)"]
values = [pre_covid, covid_peak, post_peak]
bars = plt.bar(periods, values, color=["#2980b9", "#c0392b", "#27ae60"])
for bar, v in zip(bars, values):
    plt.text(bar.get_x() + bar.get_width() / 2, v + 0.5, f"{v:.1f}%", ha="center", fontweight="bold")
plt.title("Unemployment Rate: Before, During, and After COVID-19 Lockdown")
plt.ylabel("Average Unemployment Rate (%)")
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, "02_covid_impact_periods.png"), dpi=150)
plt.close()

# ----------------------------------------------------------------------
# 6. STATE-WISE COVID IMPACT (which states were hit hardest?)
# ----------------------------------------------------------------------
state_pre = df1[df1["Date"] < "2020-03-01"].groupby("Region")["UnemploymentRate"].mean()
state_covid = df1[(df1["Date"] >= "2020-03-01") & (df1["Date"] <= "2020-05-31")].groupby("Region")["UnemploymentRate"].mean()
state_impact = pd.DataFrame({"Pre_COVID": state_pre, "During_COVID": state_covid}).dropna()
state_impact["Increase_pct_points"] = state_impact["During_COVID"] - state_impact["Pre_COVID"]
state_impact = state_impact.sort_values("Increase_pct_points", ascending=False)

top10 = state_impact.head(10)
log("\nTop 10 states with the largest unemployment rate INCREASE during lockdown:")
log(str(top10.round(2)))

plt.figure(figsize=(10, 7))
sns.barplot(x="Increase_pct_points", y=top10.index, data=top10, palette="Reds_r")
plt.title("Top 10 States: Increase in Unemployment Rate During COVID-19 Lockdown")
plt.xlabel("Increase in Unemployment Rate (percentage points)")
plt.ylabel("State")
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, "03_state_covid_impact.png"), dpi=150)
plt.close()

# ----------------------------------------------------------------------
# 7. RURAL vs URBAN COMPARISON
# ----------------------------------------------------------------------
area_trend = df1.groupby(["Date", "Area"])["UnemploymentRate"].mean().reset_index()

plt.figure()
for area, grp in area_trend.groupby("Area"):
    plt.plot(grp["Date"], grp["UnemploymentRate"], marker="o", label=area)
plt.axvspan(pd.Timestamp("2020-03-25"), pd.Timestamp("2020-05-31"), color="grey", alpha=0.15)
plt.title("Rural vs Urban Unemployment Rate Over Time")
plt.xlabel("Date")
plt.ylabel("Unemployment Rate (%)")
plt.legend(title="Area")
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, "04_rural_vs_urban.png"), dpi=150)
plt.close()

rural_covid = df1[(df1["Area"] == "Rural") & (df1["Date"] >= "2020-03-01") & (df1["Date"] <= "2020-05-31")]["UnemploymentRate"].mean()
urban_covid = df1[(df1["Area"] == "Urban") & (df1["Date"] >= "2020-03-01") & (df1["Date"] <= "2020-05-31")]["UnemploymentRate"].mean()
log(f"\nDuring lockdown (Mar-May 2020): Rural avg = {rural_covid:.2f}%, Urban avg = {urban_covid:.2f}%")

# ----------------------------------------------------------------------
# 8. ZONE-WISE ANALYSIS (df2, extends through Nov 2020 - recovery phase)
# ----------------------------------------------------------------------
zone_trend = df2.groupby(["Date", "Zone"])["UnemploymentRate"].mean().reset_index()

plt.figure()
for zone, grp in zone_trend.groupby("Zone"):
    plt.plot(grp["Date"], grp["UnemploymentRate"], marker="o", label=zone)
plt.title("Unemployment Rate by Region/Zone (Jan-Nov 2020): Impact & Recovery")
plt.xlabel("Date")
plt.ylabel("Unemployment Rate (%)")
plt.legend(title="Zone")
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, "05_zone_trend_recovery.png"), dpi=150)
plt.close()

# ----------------------------------------------------------------------
# 9. SEASONAL / MONTHLY PATTERNS
# ----------------------------------------------------------------------
monthly_avg = df1.groupby("MonthName")["UnemploymentRate"].mean()
month_order = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
monthly_avg = monthly_avg.reindex([m for m in month_order if m in monthly_avg.index])

plt.figure()
sns.barplot(x=monthly_avg.index, y=monthly_avg.values, palette="Blues_d")
plt.title("Average Unemployment Rate by Calendar Month (all years combined)")
plt.xlabel("Month")
plt.ylabel("Average Unemployment Rate (%)")
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, "06_seasonal_pattern.png"), dpi=150)
plt.close()

log("\nAverage unemployment rate by month (seasonality, ds1):")
log(str(monthly_avg.round(2)))

# ----------------------------------------------------------------------
# 10. CORRELATION: Labour Participation vs Unemployment
# ----------------------------------------------------------------------
plt.figure()
sns.scatterplot(data=df1, x="LabourParticipationRate", y="UnemploymentRate", hue="Area", alpha=0.7)
plt.title("Labour Participation Rate vs Unemployment Rate")
plt.xlabel("Labour Participation Rate (%)")
plt.ylabel("Unemployment Rate (%)")
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, "07_participation_vs_unemployment.png"), dpi=150)
plt.close()

corr = df1[["UnemploymentRate", "LabourParticipationRate", "Employed"]].corr().round(2)
log("\nCorrelation matrix (Unemployment, Labour Participation, Employed):")
log(str(corr))

# ----------------------------------------------------------------------
# 11. STATE-LEVEL HEATMAP (state x month)
# ----------------------------------------------------------------------
pivot = df1.pivot_table(index="Region", columns="YearMonth", values="UnemploymentRate", aggfunc="mean")
pivot.columns = pivot.columns.astype(str)

plt.figure(figsize=(14, 10))
sns.heatmap(pivot, cmap="Reds", linewidths=0.3, cbar_kws={"label": "Unemployment Rate (%)"})
plt.title("Unemployment Rate Heatmap: State x Month")
plt.xlabel("Month")
plt.ylabel("State")
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, "08_state_month_heatmap.png"), dpi=150)
plt.close()

# ----------------------------------------------------------------------
# 12. WRITE INSIGHTS SUMMARY
# ----------------------------------------------------------------------
policy_notes = f"""
POLICY-RELEVANT INSIGHTS
=========================
1. COVID-19 shock: National unemployment jumped from {pre_covid:.1f}% pre-lockdown to
   {covid_peak:.1f}% during the Mar-May 2020 lockdown, a relative increase of
   {pct_change:.0f}%. This confirms the lockdown was the dominant driver of joblessness
   in this period, not a gradual trend.

2. Hardest-hit states: {', '.join(top10.index[:5])} saw the sharpest increases and are
   priority candidates for targeted relief (wage subsidies, MSME credit lines,
   public works programs like MGNREGA expansion).

3. Rural vs Urban: Rural avg during lockdown was {rural_covid:.1f}% vs Urban {urban_covid:.1f}%.
   {"Urban" if urban_covid > rural_covid else "Rural"} areas were relatively more affected,
   suggesting {"urban informal/service-sector workers" if urban_covid > rural_covid else "agriculture-dependent rural workers"}
   need the most immediate income-support attention.

4. Recovery pattern: The zone-level data (through Nov 2020) shows whether the spike was
   transient or persistent - zones that stayed elevated after mid-2020 need continued
   structural support, while sharply-recovering zones suggest the shock was largely
   lockdown-driven and self-correcting once mobility resumed.

5. Seasonality: Even outside COVID, unemployment shows month-to-month variation
   (see 06_seasonal_pattern.png) - useful for distinguishing a genuine crisis signal
   from normal seasonal labour-market cycles (e.g. agricultural harvest seasons).

6. Labour participation relationship: The correlation table shows how participation
   rates move with unemployment - a falling participation rate alongside rising
   unemployment can signal discouraged workers leaving the labour force entirely,
   which understates the true scale of the jobs crisis.
"""
log(policy_notes)

with open(os.path.join(OUT_DIR, "insights.txt"), "w") as f:
    f.write("\n".join(insights))

print(f"\nAll charts saved to '{OUT_DIR}/'. Full text summary saved to '{OUT_DIR}/insights.txt'.")
