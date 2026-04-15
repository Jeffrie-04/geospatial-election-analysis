# ISE 369 — Geospatial & Election Data Analysis

A collection of geospatial and electoral data analysis projects completed as part of ISE/POL 369 (Spring 2026) at Stony Brook University. Each script demonstrates applied skills in working with real-world government datasets: U.S. Census shapefiles, state voter files, and national election administration data.

All analysis is strictly nonpartisan. The goal of each project is to understand and visualize how electoral data is structured — not to advocate for any political outcome.

---

## Projects

### 1. Michigan Congressional Districts — Spatial Query & Choropleth (`mi_congressional_districts.py`)
Loads Michigan's adopted 2024 congressional district shapefiles, performs a point-in-polygon spatial query to identify which district contains a given coordinate (Detroit, MI), and produces:
- A static Matplotlib map highlighting the matched district
- An interactive Folium choropleth map of minority population by congressional district

**Data source:** Michigan adopted SLDL shapefiles (2024); minority population figures derived from U.S. Census Bureau data.  
**Output:** `outputs/world_mi.html`

---

### 2. New York Voter Turnout — Interactive Choropleth (`ny_voter_turnout_choropleth.py`)
Ingests New York county geometries from a public GeoJSON source, merges in voter turnout estimates for select counties, performs a spatial query to identify which county contains a given point, and renders an interactive Folium choropleth with a custom color scale, interactive markers, and layer controls.

**Data source:** CodeForGermany NY counties GeoJSON; turnout data sourced from published 2024 election results.  
**Output:** `outputs/ny_voter_turnout_map.html`

---

### 3. Ohio CD-4 Voter Registration Analysis (`ohio_cd4_voter_registration.py`)
Analyzes a full Ohio Congressional District 4 voter file containing hundreds of thousands of records. Covers:
- Active vs. inactive voter status breakdown
- Party affiliation distribution
- Age statistics and bracket analysis
- Top cities and registration year trends
- County-level party lean (D vs. R percentages)
- Precinct-level summary statistics
- Pearson correlation between voter age and registration tenure

**Data source:** Ohio Secretary of State voter file (Congressional District 4).  
**Note:** Raw voter file not included in this repository due to file size and data sensitivity. Contact your state's Secretary of State office to obtain voter file data.

---

### 4. EAVS 2024 — National Election Administration Analysis (`eavs_2024_national_analysis.py`)
Analyzes the 2024 Election Administration and Voting Survey (EAVS), a federal dataset covering all 50 states and thousands of local jurisdictions. Covers:
- National registered voter totals and turnout rates
- State-by-state turnout ranking
- Mail ballot usage and rejection rates by state
- Provisional ballot volume and rejection rates
- UOCAVA (overseas/military) ballot transmission and return rates

**Data source:** U.S. Election Assistance Commission — [2024 EAVS Public Release](https://www.eac.gov/research-and-data/election-administration-and-voting-survey)  
**Note:** Raw EAVS CSV not included due to file size. Download directly from the EAC link above.

---

## Tech Stack

| Tool | Purpose |
|---|---|
| Python 3 | Core language |
| GeoPandas | Geospatial data loading, CRS transformation, spatial joins |
| Pandas | Tabular data cleaning, groupby aggregation, ETL |
| Folium | Interactive choropleth maps |
| Matplotlib | Static district maps |
| Shapely | Point-in-polygon spatial queries |
| NumPy | Numerical operations |

---

## Repository Structure

```
ise369-geospatial-election-analysis/
│
├── README.md
│
├── analysis/
│   ├── mi_congressional_districts.py
│   ├── ny_voter_turnout_choropleth.py
│   ├── ohio_cd4_voter_registration.py
│   └── eavs_2024_national_analysis.py
│
├── outputs/
│   ├── world_mi.html          # MI minority population choropleth
│   └── ny_voter_turnout_map.html  # NY voter turnout choropleth
│
├── data/
│   └── mi_geo                 # Michigan congressional district GeoJSON
│
└── .gitignore
```

---

## Setup

```bash
pip install geopandas pandas folium matplotlib shapely numpy openpyxl
```

For geospatial dependencies on some systems:
```bash
conda install -c conda-forge geopandas
```

---

## Notes on Data Sensitivity
Raw voter files and large Census CSVs are excluded from this repository via `.gitignore`. These datasets often contain personally identifiable information (PII) or are too large for GitHub. Instructions for obtaining each dataset are included in the relevant script's docstring.
