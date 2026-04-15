"""
New York Voter Turnout — Interactive Choropleth Map
====================================================
Ingests New York county geometries from a public GeoJSON source and merges in
voter turnout estimates for select counties to produce an interactive Folium
choropleth map.

Key steps:
  1. Load NY county geometries from a public GeoJSON URL
  2. Identify the CRS and merge voter turnout data on county name
  3. Perform a point-in-polygon spatial query to identify a county by coordinate
  4. Render an interactive choropleth with a custom color scale, YlOrRd bins,
     a labeled marker for the NY State Capitol, and layer controls

Data sources:
  - NY county geometries: CodeForGermany GitHub (public GeoJSON)
  - Voter turnout figures: published 2024 general election results (select counties)

Output:
  - outputs/ny_voter_turnout_map.html (interactive Folium map)

Dependencies: pandas, geopandas, folium, shapely
"""

import pandas as pd
import geopandas as gpd
import folium
from shapely.geometry import Point

# ---------------------------------------------------------------------------
# Load New York county geometries from public GeoJSON
# ---------------------------------------------------------------------------
GEOJSON_URL = (
    "https://raw.githubusercontent.com/codeforgermany/click_that_hood/"
    "main/public/data/new-york-counties.geojson"
)
ny_counties = gpd.read_file(GEOJSON_URL)

print(f"Loaded {len(ny_counties)} NY counties.")
print(f"CRS: {ny_counties.crs}")

# ---------------------------------------------------------------------------
# Merge voter turnout data
# Turnout figures represent the percentage of registered voters who cast ballots
# in the 2024 general election for select counties
# ---------------------------------------------------------------------------
turnout_data = {
    'Suffolk':     65,
    'Nassau':      68,
    'Albany':      72,
    'Erie':        60,
    'Westchester': 74,
}

turnout_df = pd.DataFrame(
    list(turnout_data.items()),
    columns=['name', 'voter_turnout']
)

ny_counties = ny_counties.merge(turnout_df, on='name', how='left')
print("\nTurnout data merged:")
print(ny_counties[['name', 'voter_turnout']].dropna())

# ---------------------------------------------------------------------------
# Point-in-polygon spatial query
# Identify which county contains the coordinate (-73.12741, 40.92717)
# ---------------------------------------------------------------------------
TARGET_POINT = Point(-73.12741, 40.92717)

result_county = None
for _, row in ny_counties.iterrows():
    if TARGET_POINT.within(row['geometry']):
        result_county = row['name']
        break

print(f"\nPoint (-73.12741, 40.92717) falls within: {result_county}")

# ---------------------------------------------------------------------------
# Build interactive Folium choropleth
# Color scale: YlOrRd with custom bins for turnout percentage ranges
# ---------------------------------------------------------------------------
ny_map = folium.Map(location=[42.9, -75.5], zoom_start=7)

BINS = [55, 60, 65, 70, 75, 80]
FILL_COLOR = 'YlOrRd'

folium.Choropleth(
    geo_data=ny_counties,
    name='Voter Turnout (%)',
    data=ny_counties,
    columns=['name', 'voter_turnout'],
    key_on='feature.properties.name',
    fill_color=FILL_COLOR,
    fill_opacity=0.6,
    line_opacity=0.8,
    bins=BINS,
    legend_name='Voter Turnout (%) — Select NY Counties, 2024',
    nan_fill_color='lightgray',
    nan_fill_opacity=0.3,
).add_to(ny_map)

# NYS Capitol marker
folium.Marker(
    location=[42.6526, -73.7562],
    popup=folium.Popup("NYS Capitol — Albany, NY", parse_html=True),
    tooltip="NYS Capitol",
    icon=folium.Icon(color='red', icon='info-sign'),
).add_to(ny_map)

folium.LayerControl().add_to(ny_map)

output_path = "outputs/ny_voter_turnout_map.html"
ny_map.save(output_path)
print(f"\nMap saved to: {output_path}")
