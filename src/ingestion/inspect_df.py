import geopandas as gpd
import json

from pandas import col

def inspect_geojson_metadata(path):
    """
    Inspect CRS, geometry types, bounds, column types, and validity
    for a GeoJSON dataset using GeoPandas.
    """

    gdf = gpd.read_file(path)

    report = {}

    # CRS
    report["crs"] = str(gdf.crs)

    # Geometry types
    report["geometry_types"] = gdf.geometry.geom_type.unique().tolist()

    # Bounds (minx, miny, maxx, maxy)
    bounds = gdf.total_bounds
    report["bounds"] = {
        "min_x": bounds[0],
        "min_y": bounds[1],
        "max_x": bounds[2],
        "max_y": bounds[3]
    }

    # Column names + data types
    # report["columns"] = {col: str(dtype) for col, dtype in gdf.dtypes.items()}

    # Column names + data types + nunique values
    report["columns"] = {
        col: {
            "dtype": str(dtype),
            "nunique": int(gdf[col].nunique())
        }
        for col, dtype in gdf.dtypes.items()
    }

    # Record count
    report["record_count"] = len(gdf)

    # Geometry validity
    report["invalid_geometries"] = int((~gdf.geometry.is_valid).sum())

    # Empty geometries
    report["empty_geometries"] = int(gdf.geometry.is_empty.sum())

    return report

#  Extract boundary edges from a GeoDataFrame using bounding polygon and inspect the tie-in points
def extract_boundary_edges(gdf, boundary_polygon):
    """
    Extract boundary edges from a GeoDataFrame using a bounding polygon.
    
    Parameters:
    - gdf: Input GeoDataFrame containing geometries
    - boundary_polygon: A shapely Polygon or MultiPolygon defining the boundary
    
    Returns:
    - boundary_edges_gdf: GeoDataFrame containing only the geometries that intersect with the boundary polygon
    """
    # Ensure the input GeoDataFrame has a valid geometry column
    if gdf.empty or gdf.geometry.is_empty.all():
        print("Input GeoDataFrame is empty or has no valid geometries.")
        return gpd.GeoDataFrame(columns=gdf.columns, crs=gdf.crs)

    # Filter geometries that intersect with the boundary polygon
    boundary_edges_gdf = gdf[gdf.geometry.intersects(boundary_polygon)]

    return boundary_edges_gdf

def print_unique_values(gdf, column_name):
    """
    Print unique values for a specified column in a GeoDataFrame.
    """
    if column_name in gdf.columns:
        unique_values = gdf[column_name].unique()
        print(f"Unique values in column '{column_name}':")
        for value in unique_values:
            print(value)
    else:
        print(f"Column '{column_name}' does not exist in the GeoDataFrame.")


def reproject_to_crs(input_path, output_path, target_crs="EPSG:32189"):
    """
    Load a GeoJSON in EPSG:4326 and reproject it to the target CRS.
    """

    # Load the dataset
    gdf = gpd.read_file(input_path)

    # Ensure the source CRS is correctly set
    if gdf.crs is None:
        gdf = gdf.set_crs("EPSG:4326")

    # Reproject to the target CRS
    gdf_target = gdf.to_crs(target_crs)

    # Save to GeoJSON, GeoPackage, or Shapefile
    gdf_target.to_file(output_path, driver="GeoJSON")

    return gdf_target

# Example usage:
if __name__ == "__main__":
    # meta = inspect_geojson_metadata("data/Road_Centrelines.geojson")
    # print(json.dumps(meta, indent=2))
    # reprojected_gdf = reproject_to_crs("data/Road_Centrelines.geojson", "data/Road_Centrelines_32189.geojson")
    # reprojected_meta = inspect_geojson_metadata("data/Road_Centrelines_32189.geojson")
    # print(json.dumps(reprojected_meta, indent=2))
    # site_area_meta = inspect_geojson_metadata("data/boundary-polygon/site_area_polygon_32189.geojson")
    # print(json.dumps(site_area_meta, indent=2))

    road_centreline_gdf = gpd.read_file("data/Road_Centrelines_32189.geojson")
    boundary_polygon_gdf = gpd.read_file("data/boundary-polygon/site_area_polygon_32189.geojson")
    boundary_edges_gdf = extract_boundary_edges(road_centreline_gdf, boundary_polygon_gdf.geometry.iloc[0])
    print(f"Number of boundary edges: {len(boundary_edges_gdf)}")
    
