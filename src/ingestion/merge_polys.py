""" 
Polygon files exported using Overpass Turbo for the following landuse and natural features in the area of interest (AOI):
data/boundary-polygon/landuse_construction.geojson
data/boundary-polygon/natural_scrub.geojson
data/boundary-polygon/natural_water.geojson
data/boundary-polygon/natural_wood_1.geojson
data/boundary-polygon/natural_wood_2.geojson

To create a single merged polygon file, we can use the following steps:
1. Load each of the individual GeoJSON files into a GeoDataFrame using GeoPandas
2. Concatenate the GeoDataFrames into a single GeoDataFrame
3. Dissolve the geometries to create a single merged polygon
4. Save the merged polygon to a new GeoJSON file

"""

import pandas as pd
import geopandas as gpd

def merge_polygons(input_files, output_file):
    """
    Merge multiple polygon GeoJSON files into a single polygon GeoJSON file.
    
    Parameters:
    - input_files: List of input GeoJSON file paths
    - output_file: Output GeoJSON file path
    """
    # Load each GeoJSON file into a GeoDataFrame and store them in a list
    gdfs = [gpd.read_file(file) for file in input_files]
    
    # Concatenate all GeoDataFrames into a single GeoDataFrame
    merged_gdf = gpd.GeoDataFrame(pd.concat(gdfs, ignore_index=True))
    
    # Dissolve the geometries to create a single merged polygon
    dissolved_gdf = merged_gdf.dissolve()
    if dissolved_gdf.crs is None:
        dissolved_gdf.set_crs(epsg=4326, inplace=True)  # Set CRS to EPSG:4326 if not already set

    # Reproject to EPSG:32189 if needed
    dissolved_gdf.to_crs(epsg=32189, inplace=True)
    
    # Save the merged polygon to a new GeoJSON file
    dissolved_gdf.to_file(output_file, driver='GeoJSON')

    print(f"Merged polygon saved to {output_file}")

if __name__ == "__main__":
    # List of input GeoJSON files to merge
    input_files = [
        "data/boundary-polygon/landuse_construction.geojson",
        "data/boundary-polygon/natural_scrub.geojson",
        "data/boundary-polygon/natural_water.geojson",
        "data/boundary-polygon/natural_wood_1.geojson",
        "data/boundary-polygon/natural_wood_2.geojson"
    ]
    
    # Output file path for the merged polygon
    output_file = "data/boundary-polygon/site_area_polygon_32189.geojson"
    
    # Call the merge_polygons function
    merge_polygons(input_files, output_file)