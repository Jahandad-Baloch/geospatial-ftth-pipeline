import pymupdf
import re
import numpy as np
import geopandas as gpd
import pandas as pd
from shapely.geometry import Point, LineString
from shapely.ops import unary_union, snap, linemerge

def bezier_to_points(p0, p1, p2, p3, num_pts=10):
    t = np.linspace(0, 1, num_pts)[:, None]
    p0, p1, p2, p3 = np.array([p0.x, p0.y]), np.array([p1.x, p1.y]), np.array([p2.x, p2.y]), np.array([p3.x, p3.y])
    curve = (1-t)**3 * p0 + 3*(1-t)**2 * t * p1 + 3*(1-t) * t**2 * p2 + t**3 * p3
    return [(pt[0], pt[1]) for pt in curve]

def build_routable_network_3d(pdf_path: str):
    doc = pymupdf.open(pdf_path)
    page = doc[1]
    h_page = page.rect.height
    scale = (25.4 * 1.5) / 72.0  # Scale 1:1500 = 0.529167 m/pt

    def to_ground(x, y):
        return (x * scale, (h_page - y) * scale)

    print("[-] Step 1: Extracting Elevation Text Callouts...")
    words = page.get_text("words")
    elev_pattern = re.compile(r'^\d{3}\.\d{2}$')
    elev_nodes = []
    for w in words:
        if elev_pattern.match(w[4]):
            gx, gy = to_ground((w[0] + w[2]) / 2.0, (w[1] + w[3]) / 2.0)
            elev_nodes.append({"elevation": float(w[4]), "geometry": Point(gx, gy)})
    gdf_elev = gpd.GeoDataFrame(elev_nodes, crs="EPSG:32189")

    print("[-] Step 2: Extracting Red Stations and Road Linework...")
    drawings = page.get_drawings()
    red_lines = []
    road_lines = []

    for path in drawings:
        color = path.get("color")
        if not color:
            continue
        r, g, b = round(color[0], 2), round(color[1], 2), round(color[2], 2)
        width = round(path.get("width", 0.0), 2)

        for item in path.get("items", []):
            if item[0] == "l":
                p1, p2 = item[1], item[2]
                geom = LineString([to_ground(p1.x, p1.y), to_ground(p2.x, p2.y)])
            elif item[0] == "c":
                pts = bezier_to_points(item[1], item[2], item[3], item[4])
                geom = LineString([to_ground(px, py) for px, py in pts])
            else:
                continue

            if geom.length < 0.15:
                continue

            # Red Tilted Pluses
            if r >= 0.85 and g <= 0.15 and b <= 0.15:
                red_lines.append(geom)
            # Road Network / Corridors ((0.0, 0.0, 0.0), 0.72)
            elif (r, g, b) == (0.0, 0.0, 0.0) and width == 0.72:
                road_lines.append(geom)

    # Cluster red ticks into distinct station points
    red_clusters = unary_union(unary_union(red_lines).buffer(1.5))
    stations = []
    for idx, cluster in enumerate(red_clusters.geoms if hasattr(red_clusters, "geoms") else [red_clusters]):
        stations.append({"station_id": idx, "geometry": cluster.centroid})
    gdf_stations = gpd.GeoDataFrame(stations, crs="EPSG:32189")

    # Bind elevations using the calibrated 10.60m offset (threshold = 12.5m)
    stations_bound = gpd.sjoin_nearest(
        gdf_stations, 
        gdf_elev, 
        max_distance=12.5, 
        distance_col="snap_dist_m"
    ).drop_duplicates(subset=["station_id"])
    print(f"[✔] Successfully bound {len(stations_bound)} of {len(gdf_stations)} stations to design grade elevations.")

    print("\n[-] Step 3: Performing Snap-Rounding and Planar Noding...")
    # Unify raw road segments
    raw_network = unary_union(road_lines)

    # 1. Snap network to itself with 0.5m tolerance to close undershoot air gaps
    snapped_network = snap(raw_network, raw_network, tolerance=0.50)

    # 2. Planar noding: slice all lines at intersection points
    noded_geom = unary_union(snapped_network)
    # 3. Explode into individual LineStrings, pruning micro-stubs (< 1.5m)
    raw_edges = []
    if hasattr(noded_geom, "geoms"):
        for geom in noded_geom.geoms:
            if isinstance(geom, LineString) and geom.length >= 1.5:
                raw_edges.append(geom)
    else:
        raw_edges.append(noded_geom)

    print(f"[-] Noded geometry produced {len(raw_edges):,} valid edge segments.")

    print("\n[-] Step 4: Building Topological Graph (Source / Target Nodes)...")
    # Identify unique endpoint coordinates
    coord_to_node = {}
    edges_data = []

    for line in raw_edges:
        start_pt = (round(line.coords[0][0], 3), round(line.coords[0][1], 3))
        end_pt = (round(line.coords[-1][0], 3), round(line.coords[-1][1], 3))

        if start_pt not in coord_to_node:
            coord_to_node[start_pt] = len(coord_to_node)
        if end_pt not in coord_to_node:
            coord_to_node[end_pt] = len(coord_to_node)

        edges_data.append({
            "source": coord_to_node[start_pt],
            "target": coord_to_node[end_pt],
            "length_2d_m": round(line.length, 2),
            "geometry": line
        })

    gdf_edges = gpd.GeoDataFrame(edges_data, crs="EPSG:32189")

    # Generate Node GeoDataFrame & Calculate Valence
    node_records = []
    for coord, node_id in coord_to_node.items():
        # Count connecting edges (Valence)
        valence = len(gdf_edges[(gdf_edges["source"] == node_id) | (gdf_edges["target"] == node_id)])
        node_records.append({
            "node_id": node_id,
            "valence": valence,
            "node_type": "dead_end/stub" if valence == 1 else ("through" if valence == 2 else ("t_junction" if valence == 3 else "4way_cross")),
            "geometry": Point(coord[0], coord[1])
        })
    gdf_nodes = gpd.GeoDataFrame(node_records, crs="EPSG:32189")

    print("\n================ TOPOLOGY VERIFICATION ================")
    print(f"Total Routable Edges: {len(gdf_edges):,}")
    print(f"Total Network Length: {gdf_edges['length_2d_m'].sum():,.2f} meters")
    print(f"Total Graph Nodes:    {len(gdf_nodes):,}")
    print("\nNode Valence Classification:")
    print(gdf_nodes["node_type"].value_counts().to_string())
    print("=======================================================\n")

    # Save outputs ready for PostGIS / pgRouting
    gdf_edges.to_file("data/page2_routable_edges.geojson", driver="GeoJSON")
    gdf_nodes.to_file("data/page2_routable_nodes.geojson", driver="GeoJSON")
    stations_bound.to_file("data/page2_stations_bound.geojson", driver="GeoJSON")
    print("[✔] Saved to disk:")
    print("    - data/page2_routable_edges.geojson")
    print("    - data/page2_routable_nodes.geojson")
    print("    - data/page2_stations_bound.geojson")

if __name__ == "__main__":
    build_routable_network_3d("data/vector-pdfs/Conceptual_Civil_Plan_Set.PDF")