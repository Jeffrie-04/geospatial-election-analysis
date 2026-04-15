"""
Ohio Congressional District 4 — Voter Registration Analysis
=============================================================
Analyzes a full Ohio Congressional District 4 voter file obtained from the
Ohio Secretary of State's office. The dataset contains hundreds of thousands
of individual voter records with fields including registration status, party
affiliation, date of birth, registration date, county, and precinct.

Analyses performed:
  - Active vs. inactive (confirmation) voter status breakdown
  - Party affiliation distribution among active voters
  - Age statistics and bracket analysis (18-24 through 75+)
  - Top 5 cities by active voter count
  - Top registration years and recent vs. long-tenured registration trends
  - County-level active voter counts and party lean (D vs. R percentages)
  - Precinct-level summary: distinct precincts, average size, largest/smallest
  - County summary table: total active voters, mean age, % Democrat
  - Pearson correlation between voter age and registration tenure

Data source:
  Ohio Secretary of State — Voter Registration File, Congressional District 4
  https://www.ohiosos.gov/elections/election-results-and-data/voter-registration-file-download/
  Note: Raw voter file not included in this repo due to file size and data
  sensitivity. Download directly from the Ohio SOS link above.

Dependencies: pandas, numpy
"""

import pandas as pd
import numpy as np

# ---------------------------------------------------------------------------
# Load and preprocess voter file
# ---------------------------------------------------------------------------
df = pd.read_csv(
    "ISE369_Data/Congressional_District_04_Voter_File.txt",
    low_memory=False,
    dtype=str
)

# Strip whitespace from column names
df.columns = df.columns.str.strip()

# Parse date columns
df["DATE_OF_BIRTH"]    = pd.to_datetime(df["DATE_OF_BIRTH"],    format="%Y-%m-%d", errors="coerce")
df["REGISTRATION_DATE"] = pd.to_datetime(df["REGISTRATION_DATE"], format="%Y-%m-%d", errors="coerce")

# Derive age and registration tenure in years
today = pd.Timestamp("today")
df["AGE"]         = (today - df["DATE_OF_BIRTH"]).dt.days    // 365
df["REG_TENURE"]  = (today - df["REGISTRATION_DATE"]).dt.days // 365

# Normalize party affiliation and voter status
df["PARTY_AFFILIATION"] = df["PARTY_AFFILIATION"].fillna("NONE").str.strip()
df.loc[df["PARTY_AFFILIATION"] == "", "PARTY_AFFILIATION"] = "NONE"
df["VOTER_STATUS"] = df["VOTER_STATUS"].str.strip().str.upper()

# Convert district columns to numeric
for col in ["CONGRESSIONAL_DISTRICT", "STATE_SENATE_DISTRICT", "STATE_REPRESENTATIVE_DISTRICT"]:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

# Subset of active voters used throughout most analyses
active = df[df["VOTER_STATUS"] == "ACTIVE"].copy()

# ---------------------------------------------------------------------------
# Q1: Total registered voters — active vs. inactive (confirmation) counts
# ---------------------------------------------------------------------------
total_voters   = len(df)
active_count   = (df["VOTER_STATUS"] == "ACTIVE").sum()
inactive_count = (df["VOTER_STATUS"] == "CONFIRMATION").sum()
active_pct     = active_count / total_voters * 100

print("Q1: Voter Status Breakdown")
print(f"  Total registered voters : {total_voters:,}")
print(f"  Active                  : {active_count:,} ({active_pct:.2f}%)")
print(f"  Confirmation            : {inactive_count:,} ({100 - active_pct:.2f}%)")

# ---------------------------------------------------------------------------
# Q2: Party affiliation breakdown — active voters only
# ---------------------------------------------------------------------------
party_counts = active["PARTY_AFFILIATION"].value_counts(dropna=False)
party_pcts   = party_counts / len(active) * 100

print("\nQ2: Party Affiliation (Active Voters)")
for party, count in party_counts.items():
    label = party if party != "NONE" else "Unaffiliated"
    print(f"  {label}: {count:,} ({party_pcts[party]:.2f}%)")

# ---------------------------------------------------------------------------
# Q3: Age statistics — active voters
# ---------------------------------------------------------------------------
ages = active["AGE"].dropna()

print("\nQ3: Age Statistics (Active Voters)")
print(f"  Mean   : {ages.mean():.2f}")
print(f"  Median : {ages.median():.0f}")
print(f"  Min    : {ages.min():.0f}")
print(f"  Max    : {ages.max():.0f}")

# ---------------------------------------------------------------------------
# Q4: Age bracket distribution
# ---------------------------------------------------------------------------
bins   = [17, 24, 34, 44, 54, 64, 74, 200]
labels = ["18-24", "25-34", "35-44", "45-54", "55-64", "65-74", "75+"]
active["AGE_BRACKET"] = pd.cut(active["AGE"], bins=bins, labels=labels)
bracket_counts = active["AGE_BRACKET"].value_counts().sort_index()

print("\nQ4: Active Voters by Age Bracket")
for bracket, count in bracket_counts.items():
    print(f"  {bracket}: {count:,}")
print(f"  Largest bracket: {bracket_counts.idxmax()} ({bracket_counts.max():,} voters)")

# ---------------------------------------------------------------------------
# Q5: Top 5 cities by active voter count
# ---------------------------------------------------------------------------
top_cities = active["RESIDENTIAL_CITY"].str.strip().value_counts().head(5)

print("\nQ5: Top 5 Cities by Active Voter Count")
for rank, (city, count) in enumerate(top_cities.items(), 1):
    print(f"  {rank}. {city}: {count:,}")

# ---------------------------------------------------------------------------
# Q6: Top 5 registration years
# ---------------------------------------------------------------------------
active["REG_YEAR"] = active["REGISTRATION_DATE"].dt.year
reg_year_counts = active["REG_YEAR"].value_counts().head(5).sort_values(ascending=False)

print("\nQ6: Top 5 Registration Years")
for rank, (year, count) in enumerate(reg_year_counts.items(), 1):
    print(f"  {rank}. {int(year)}: {count:,}")

# ---------------------------------------------------------------------------
# Q7: Recent (2022–2026) vs. long-tenured (pre-2006) registrations
# ---------------------------------------------------------------------------
recent     = (active["REG_YEAR"] >= 2022).sum()
old        = (active["REG_YEAR"] < 2006).sum()
recent_pct = recent / len(active) * 100
old_pct    = old    / len(active) * 100

print("\nQ7: Registration Tenure Segments")
print(f"  Registered 2022-2026 (recent)       : {recent:,} ({recent_pct:.2f}%)")
print(f"  Registered before 2006 (20+ years)  : {old:,} ({old_pct:.2f}%)")

# ---------------------------------------------------------------------------
# Q8: County breakdown — distinct counties, largest and smallest
# ---------------------------------------------------------------------------
county_counts = active["COUNTY_NUMBER"].value_counts()

print("\nQ8: County Summary")
print(f"  Distinct counties     : {county_counts.nunique()}")
print(f"  Most active voters    : County {county_counts.idxmax()} ({county_counts.max():,})")
print(f"  Fewest active voters  : County {county_counts.idxmin()} ({county_counts.min():,})")

# ---------------------------------------------------------------------------
# Q9: Party lean by county — most Democratic and most Republican county
# ---------------------------------------------------------------------------
party_by_county = (
    active.groupby("COUNTY_NUMBER")["PARTY_AFFILIATION"]
    .value_counts(normalize=True)
    .unstack(fill_value=0)
    .mul(100)
)
party_by_county.columns.name = None
for col in ["D", "R"]:
    if col not in party_by_county.columns:
        party_by_county[col] = 0.0
party_by_county = party_by_county.rename(columns={"D": "D_PCT", "R": "R_PCT"})

most_dem = party_by_county["D_PCT"].idxmax()
most_rep = party_by_county["R_PCT"].idxmax()

print("\nQ9: Party Lean by County")
print(f"  Most Democratic: County {most_dem} (D: {party_by_county.loc[most_dem, 'D_PCT']:.2f}%)")
print(f"  Most Republican: County {most_rep} (R: {party_by_county.loc[most_rep, 'R_PCT']:.2f}%)")

# ---------------------------------------------------------------------------
# Q10: Precinct analysis
# ---------------------------------------------------------------------------
precinct_counts   = active["PRECINCT_NAME"].value_counts()
avg_per_precinct  = precinct_counts.mean()

print("\nQ10: Precinct Analysis")
print(f"  Distinct precincts         : {precinct_counts.nunique():,}")
print(f"  Average voters/precinct    : {avg_per_precinct:.2f}")
print(f"  Largest precinct           : {precinct_counts.idxmax()} ({precinct_counts.max():,} voters)")
print(f"  Smallest precinct          : {precinct_counts.idxmin()} ({precinct_counts.min():,} voters)")

# ---------------------------------------------------------------------------
# Q11: County summary table — total active voters, mean age, % Democrat
# ---------------------------------------------------------------------------
county_summary = (
    active.groupby("COUNTY_NUMBER")
    .agg(
        Total_Active_Voters=("VOTER_STATUS", "count"),
        Mean_Age=("AGE", "mean"),
        Pct_Democrat=("PARTY_AFFILIATION", lambda x: (x == "D").sum() / len(x) * 100)
    )
    .reset_index()
    .rename(columns={"COUNTY_NUMBER": "County"})
    .sort_values("Total_Active_Voters", ascending=False)
)
county_summary["Mean_Age"]    = county_summary["Mean_Age"].round(2)
county_summary["Pct_Democrat"] = county_summary["Pct_Democrat"].round(2)

print("\nQ11: County Summary Table")
print(county_summary.to_string(index=False))

# ---------------------------------------------------------------------------
# Q12: Pearson correlation — voter age vs. registration tenure
# ---------------------------------------------------------------------------
corr = active[["AGE", "REG_TENURE"]].dropna().corr().loc["AGE", "REG_TENURE"]

print("\nQ12: Correlation — Age vs. Registration Tenure")
print(f"  Pearson r: {corr:.4f}")
