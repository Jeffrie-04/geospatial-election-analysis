"""
EAVS 2024 — National Election Administration Analysis
=======================================================
Analyzes the 2024 Election Administration and Voting Survey (EAVS), a federal
dataset published by the U.S. Election Assistance Commission (EAC). The EAVS
covers all 50 states and thousands of local jurisdictions, providing standardized
data on voter registration, ballot types, provisional voting, and military/overseas
(UOCAVA) ballots.

Sentinel value handling:
  The EAVS dataset encodes non-responses and special cases with negative values:
    -99 = Data Not Available
    -88 = Does Not Apply
    -77 = Responded (skip logic)
    -66 = Not Applicable
  All sentinel values are replaced with NaN before any calculations.

Analyses performed:
  1.  National total registered voters
  2.  National voter turnout rate (ballots cast / registered voters)
  3.  State-by-state turnout — highest turnout state
  4.  National mail ballot rate
  5.  State with highest mail voting share
  6.  State with highest provisional ballot volume
  7.  State with highest provisional ballot rejection rate
  8.  Total UOCAVA ballots transmitted nationwide
  9.  State with highest UOCAVA ballot return rate
  10. State with highest mail ballot rejection rate

Data source:
  U.S. Election Assistance Commission — 2024 EAVS Public Release
  https://www.eac.gov/research-and-data/election-administration-and-voting-survey
  Note: Raw CSV not included due to file size. Download directly from the EAC.

Key column reference:
  A1a  = Total Registered Voters (jurisdiction level)
  F1a  = Total Ballots Cast
  C1b  = Mail Ballots Returned by Voters
  C9a  = Mail Ballots Rejected
  E1a  = Total Provisional Ballots Cast
  E1d  = Provisional Ballots Rejected
  B5a  = UOCAVA Ballots Transmitted
  B11a = UOCAVA Ballots Returned

Dependencies: pandas, numpy
"""

import pandas as pd
import numpy as np

# ---------------------------------------------------------------------------
# Load EAVS dataset and replace sentinel values with NaN
# ---------------------------------------------------------------------------
df = pd.read_csv(
    "ISE369_Data/2024_EAVS_for_Public_Release_nolabel_V2.csv",
    low_memory=False
)

SENTINELS = [-99, -88, -77, -66]
numeric_cols = df.select_dtypes(include="number").columns
df[numeric_cols] = df[numeric_cols].replace(SENTINELS, pd.NA)

# Ensure key analysis columns are numeric
KEY_COLS = ["A1a", "F1a", "C1b", "E1a", "E1d", "B5a", "B11a", "C9a"]
for col in KEY_COLS:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# ---------------------------------------------------------------------------
# Q1: National total registered voters
# ---------------------------------------------------------------------------
total_registered = df["A1a"].sum()
print(f"Q1: National Total Registered Voters: {total_registered:,.0f}")

# ---------------------------------------------------------------------------
# Q2: National voter turnout rate
# ---------------------------------------------------------------------------
turnout_rate = (df["F1a"].sum() / total_registered) * 100
print(f"Q2: National Turnout Rate: {turnout_rate:.2f}%")

# ---------------------------------------------------------------------------
# Q3: State-by-state turnout — identify highest-turnout state
# ---------------------------------------------------------------------------
state_data = df.groupby("State_Full")[["A1a", "F1a"]].sum()
state_data = state_data[state_data["A1a"] > 0]
state_data["Turnout_Rate"] = (state_data["F1a"] / state_data["A1a"]) * 100

top_state     = state_data["Turnout_Rate"].idxmax()
top_turnout   = state_data["Turnout_Rate"].max()
print(f"Q3: Highest turnout — {top_state} at {top_turnout:.2f}%")

# ---------------------------------------------------------------------------
# Q4: National mail ballot rate (mail returned / total ballots cast)
# ---------------------------------------------------------------------------
mail_rate = (df["C1b"].sum() / df["F1a"].sum()) * 100
print(f"Q4: National Mail Ballot Rate: {mail_rate:.2f}%")

# ---------------------------------------------------------------------------
# Q5: State with highest mail voting share
# ---------------------------------------------------------------------------
state_mail = df.groupby("State_Full")[["C1b", "F1a"]].sum()
state_mail = state_mail[state_mail["F1a"] > 0]
state_mail["Mail_Vote_Share"] = state_mail["C1b"] / state_mail["F1a"]

top_mail_state = state_mail["Mail_Vote_Share"].idxmax()
print(f"Q5: Highest mail voting share — {top_mail_state}")

# ---------------------------------------------------------------------------
# Q6: State with highest provisional ballot volume
# ---------------------------------------------------------------------------
prov_by_state  = df.groupby("State_Full")["E1a"].sum()
top_prov_state = prov_by_state.idxmax()
top_prov_count = prov_by_state.max()
print(f"Q6: Most provisional ballots — {top_prov_state} ({top_prov_count:,.0f})")

# ---------------------------------------------------------------------------
# Q7: State with highest provisional ballot rejection rate
# ---------------------------------------------------------------------------
state_prov = df.groupby("State_Full")[["E1d", "E1a"]].sum()
state_prov = state_prov[state_prov["E1a"] > 0]
state_prov["Provisional_Rejection_Rate"] = (state_prov["E1d"] / state_prov["E1a"]) * 100

top_rej_state = state_prov["Provisional_Rejection_Rate"].idxmax()
top_rej_rate  = state_prov["Provisional_Rejection_Rate"].max()
print(f"Q7: Highest provisional rejection rate — {top_rej_state} ({top_rej_rate:.2f}%)")

# ---------------------------------------------------------------------------
# Q8: Total UOCAVA ballots transmitted nationwide
# UOCAVA covers overseas citizens and military personnel
# ---------------------------------------------------------------------------
total_uocava = df["B5a"].sum()
print(f"Q8: Total UOCAVA Ballots Transmitted: {total_uocava:,.0f}")

# ---------------------------------------------------------------------------
# Q9: State with highest UOCAVA ballot return rate
# ---------------------------------------------------------------------------
state_uocava = df.groupby("State_Full")[["B11a", "B5a"]].sum()
state_uocava = state_uocava[state_uocava["B5a"] > 0]
state_uocava["UOCAVA_Return_Rate"] = (state_uocava["B11a"] / state_uocava["B5a"]) * 100

top_uocava_state = state_uocava["UOCAVA_Return_Rate"].idxmax()
top_uocava_rate  = state_uocava["UOCAVA_Return_Rate"].max()
print(f"Q9: Highest UOCAVA return rate — {top_uocava_state} ({top_uocava_rate:.2f}%)")

# ---------------------------------------------------------------------------
# Q10: State with highest mail ballot rejection rate
# ---------------------------------------------------------------------------
state_mail_rej = df.groupby("State_Full")[["C9a", "C1b"]].sum()
state_mail_rej = state_mail_rej[state_mail_rej["C1b"] > 0]
state_mail_rej["Mail_Rejection_Rate"] = (state_mail_rej["C9a"] / state_mail_rej["C1b"]) * 100

top_mail_rej_state = state_mail_rej["Mail_Rejection_Rate"].idxmax()
top_mail_rej_rate  = state_mail_rej["Mail_Rejection_Rate"].max()
print(f"Q10: Highest mail ballot rejection rate — {top_mail_rej_state} ({top_mail_rej_rate:.2f}%)")
