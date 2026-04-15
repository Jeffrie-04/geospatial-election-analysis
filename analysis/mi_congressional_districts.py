"""
Michigan Congressional Districts — Spatial Query & Minority Population Choropleth
==================================================================================
Loads Michigan's adopted 2024 congressional district shapefiles and performs two
main tasks:

  1. Point-in-polygon query: identifies which congressional district contains a
     given coordinate (Detroit, MI) and highlights it on a static Matplotlib map.

  2. Choropleth visualization: maps minority population figures across all 13
     Michigan congressional districts using an interactive Folium map, exported
     as an HTML file.

Data sources:
  - Michigan Adopted SLDL 2024 shapefiles (state redistricting commission)
  - Minority population figures derived from U.S. Census Bureau data

Outputs:
  - Static Matplotlib plot (displayed inline)
  - outputs/world_mi.html (interactive Folium choropleth)
  - data/mi_geo (GeoJSON export of district geometries)

Dependencies: geopandas, pandas, matplotlib, shapely, folium
"""

import geopandas as gpd
import pandas as pd
import matplotlib.pyplot as plt
from shapely.geometry import Point
import folium

# ---------------------------------------------------------------------------
# Load Michigan congressional district shapefiles
# Update path to match your local directory structure
# ---------------------------------------------------------------------------
mi_cd = gpd.read_file(
    'Adopted_SLDL_2024/Motown_Sound_FC_E1_Shape_Files/91b9440a853443918ad4c8dfdf52e495.shp'
)

# ---------------------------------------------------------------------------
# Point-in-polygon spatial query
# Identify which congressional district contains Detroit, MI
# ---------------------------------------------------------------------------
DETROIT_LAT = 42.3314
DETROIT_LON = -83.0458
point = Point(DETROIT_LON, DETROIT_LAT)

# Reproject point to match shapefile CRS if necessary
if mi_cd.crs and mi_cd.crs.to_epsg() != 4326:
    point_gdf = gpd.GeoDataFrame(geometry=[point], crs="EPSG:4326")
    point_gdf = point_gdf.to_crs(mi_cd.crs)
    point = point_gdf.geometry[0]

match = mi_cd[mi_cd.geometry.apply(lambda geom: point.within(geom))]

if not match.empty:
    district_name = match.iloc[0]['DISTRICTNO']
    print(f"({DETROIT_LAT}, {DETROIT_LON}) is in congressional district: {district_name}")
else:
    print("Point not found in any district.")

# ---------------------------------------------------------------------------
# Static Matplotlib map
# All districts in blue; matched district highlighted in orange
# ---------------------------------------------------------------------------
plt.style.use('dark_background')
fig, ax = plt.subplots(figsize=(10, 8))

mi_cd.plot(ax=ax, color='steelblue', edgecolor='white', linewidth=0.5)

if not match.empty:
    match.plot(ax=ax, color='orange', edgecolor='white')

ax.plot(
    DETROIT_LON, DETROIT_LAT,
    marker='*', color='red', markersize=14,
    label=f'Detroit ({DETROIT_LAT}, {DETROIT_LON})'
)
ax.set_title('Michigan Congressional Districts — Detroit Point Query', fontsize=14)
ax.legend()
plt.tight_layout()
plt.show()

# ---------------------------------------------------------------------------
# Export district geometries to GeoJSON for use in Folium choropleth
# ---------------------------------------------------------------------------
mi_cd.to_file('data/mi_geo', driver='GeoJSON')

# ---------------------------------------------------------------------------
# Minority population by congressional district
# Source: U.S. Census Bureau (derived figures for MI congressional districts)
# Districts 12 and 13 are excluded from this dataset (value = 0)
# ---------------------------------------------------------------------------
minority_pop = pd.DataFrame.from_dict(
    {
        '1':  81546,
        '2':  89604,
        '3':  221254,
        '4':  183120,
        '5':  114113,
        '6':  242794,
        '7':  153672,
        '8':  187224,
        '9':  91477,
        '10': 233389,
        '11': 257154,
        '12': 0,
        '13': 0,
    },
    orient='index'
).reset_index()
minority_pop.columns = ['DISTRICTNO', 'Minority Population']

# ---------------------------------------------------------------------------
# Interactive Folium choropleth — minority population by district
# ---------------------------------------------------------------------------
world_mi = folium.Map(location=(DETROIT_LAT, DETROIT_LON), zoom_start=7)

folium.Choropleth(
    geo_data='data/mi_geo',
    data=minority_pop,
    columns=['DISTRICTNO', 'Minority Population'],
    key_on='feature.properties.DISTRICTNO',
    fill_color='YlOrRd',
    fill_opacity=0.7,
    line_opacity=0.5,
    legend_name='Minority Population by MI Congressional District',
    highlight=True,
).add_to(world_mi)

folium.LayerControl().add_to(world_mi)
world_mi.save("outputs/world_mi.html")
print("Choropleth saved to outputs/world_mi.html")
