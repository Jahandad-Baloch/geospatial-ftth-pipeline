import geopandas as gpd
from shapely.geometry import Polygon, MultiPolygon
import pandas as pd

def extract_boundary_edges(
    road_gdf: gpd.GeoDataFrame, 
    boundary_geom, 
    buffer_distance_m: float = 60.0
) -> gpd.GeoDataFrame:
    """
    Extract boundary and feeder edges by buffering the site boundary
    to encompass the road right-of-way (ROW) and perimeter intersections.
    
    Parameters:
    - road_gdf: Full municipal road centerline GeoDataFrame (EPSG:32189)
    - boundary_geom: Shapely Polygon or MultiPolygon representing site limits
    - buffer_distance_m: Search buffer in meters (default 60m for arterial ROW + tie-ins)
    
    Returns:
    - GeoDataFrame of candidate boundary road edges with spatial index intact
    """
    if road_gdf.empty or road_gdf.geometry.is_empty.all():
        raise ValueError("Input road GeoDataFrame is empty or contains no valid geometries.")

    # 1. Expand boundary by search buffer to capture centerlines offset from parcel edges
    expanded_boundary = boundary_geom.buffer(buffer_distance_m)

    # 2. Leverage R-tree spatial index for fast candidate pre-filtering
    possible_matches_idx = road_gdf.sindex.query(expanded_boundary, predicate="intersects")
    candidate_edges = road_gdf.iloc[possible_matches_idx].copy()

    # 3. Filter to road classes suitable for telecom rights-of-way
    # Exclude grade-separated transitway or footpaths if present
    excluded_subtypes = {"PEDESTRIAN", "BUS_ONLY", "PRIVATE_ROADWAY"}
    if "SUBTYPE_TEXT" in candidate_edges.columns:
        candidate_edges = candidate_edges[
            ~candidate_edges["SUBTYPE_TEXT"].str.upper().isin(excluded_subtypes)
        ]

    # 4. Compute explicit edge lengths in meters (EPSG:32189 is metric)
    candidate_edges["edge_len_m"] = candidate_edges.geometry.length

    return candidate_edges

def boundary_boxes(road_gdf: gpd.GeoDataFrame, boundary_geom) -> pd.DataFrame:
    """
    Compute bounding boxes for road segments that intersect the site boundary.
    
    Parameters:
    - road_gdf: Full municipal road centerline GeoDataFrame (EPSG:32189)
    - boundary_geom: Shapely Polygon or MultiPolygon representing site limits
    
    Returns:
    - DataFrame with OBJECTID, FULL_ROADNAME_EN, and bounding box coordinates
    """
    if road_gdf.empty or road_gdf.geometry.is_empty.all():
        raise ValueError("Input road GeoDataFrame is empty or contains no valid geometries.")

    # Filter roads that intersect the boundary
    intersecting_roads = road_gdf[road_gdf.geometry.intersects(boundary_geom)].copy()

    # Compute bounding boxes
    intersecting_roads["bbox"] = intersecting_roads.geometry.apply(lambda geom: geom.bounds)
    
    # Create a DataFrame with relevant information
    bbox_df = pd.DataFrame({
        "OBJECTID": intersecting_roads["OBJECTID"],
        "FULL_ROADNAME_EN": intersecting_roads["FULL_ROADNAME_EN"],
        "min_x": intersecting_roads["bbox"].apply(lambda b: b[0]),
        "min_y": intersecting_roads["bbox"].apply(lambda b: b[1]),
        "max_x": intersecting_roads["bbox"].apply(lambda b: b[2]),
        "max_y": intersecting_roads["bbox"].apply(lambda b: b[3])
    })

    return bbox_df

if __name__ == "__main__":
    print("[-] Loading spatial layers...")
    roads = gpd.read_file("data/Road_Centrelines_32189.geojson")
    site = gpd.read_file("data/boundary-polygon/site_area_polygon_32189.geojson")

    # Ensure identical CRS
    assert roads.crs == site.crs, f"CRS mismatch: {roads.crs} vs {site.crs}"

    site_geom = site.geometry.union_all() if hasattr(site.geometry, "union_all") else site.geometry.union_all

    buffer_distance = 60.0  # meters
    print(f"[-] Extracting boundary network with {buffer_distance}m ROW corridor buffer...")
    boundary_edges = extract_boundary_edges(roads, site_geom, buffer_distance_m=buffer_distance)

    print(f"\n[+] Identified {len(boundary_edges)} boundary/tie-in road segments.")
    print("[+] Harvested road segments breakdown:")
    summary = boundary_edges.groupby("FULL_ROADNAME_EN").agg(
        segment_count=("OBJECTID", "count"),
        total_length_m=("edge_len_m", "sum")
    ).reset_index()
    print("Total Bounds")
    bounds = boundary_edges.total_bounds
    print(f"  X: [{bounds[0]:.2f}, {bounds[2]:.2f}]")
    print(f"  Y: [{bounds[1]:.2f}, {bounds[3]:.2f}]")
    print("\nSegment Summary:")
    
    print(summary.to_string(index=False))

    output_filename = f"data/staging_boundary_edges_{int(buffer_distance)}m_buffer.geojson"
    boundary_edges.to_file(output_filename, driver="GeoJSON")
    print(f"\n[+] Saved to '{output_filename}'")
