import pymupdf
import re
import numpy as np
import geopandas as gpd
import matplotlib.pyplot as plt
from shapely.geometry import Point, LineString
from shapely.ops import unary_union, linemerge

def bezier_to_points(p0, p1, p2, p3, num_pts=10):
    t = np.linspace(0, 1, num_pts)[:, None]
    p0, p1, p2, p3 = np.array([p0.x, p0.y]), np.array([p1.x, p1.y]), np.array([p2.x, p2.y]), np.array([p3.x, p3.y])
    curve = (1-t)**3 * p0 + 3*(1-t)**2 * t * p1 + 3*(1-t) * t**2 * p2 + t**3 * p3
    return [(pt[0], pt[1]) for pt in curve]

def run_calibration(pdf_path: str):
    doc = pymupdf.open(pdf_path)
    page = doc[1]
    h_page = page.rect.height
    scale = 25.4 / 72.0  # Points to ground meters

    def to_ground(x, y):
        return (x * scale, (h_page - y) * scale)

    # 1. Extract Elevations
    words = page.get_text("words")
    elev_pattern = re.compile(r'^\d{3}\.\d{2}$')
    elev_list = []
    for w in words:
        if elev_pattern.match(w[4]):
            gx, gy = to_ground((w[0] + w[2]) / 2.0, (w[1] + w[3]) / 2.0)
            elev_list.append({"elevation": float(w[4]), "geometry": Point(gx, gy)})
    gdf_elev = gpd.GeoDataFrame(elev_list, crs="EPSG:32189")
    print(f"[-] Extracted {len(gdf_elev)} elevation text callouts.")

    # 2. Extract Red Stations & Primary Road Linework
    drawings = page.get_drawings()
    red_segments = []
    road_spine_segments = []

    for path in drawings:
        color = path.get("color")
        if not color:
            continue
        rgb = (round(color[0], 2), round(color[1], 2), round(color[2], 2))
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

            # Red Beacons
            if rgb == (1.0, 0.0, 0.0):
                red_segments.append(geom)
            # Road Spine / ROW signature: ((0.0, 0.0, 0.0), 0.72)
            elif rgb == (0.0, 0.0, 0.0) and width == 0.72:
                road_spine_segments.append(geom)

    # 3. Cluster Red Crosshairs into Distinct Station Points
    merged_red = unary_union(red_segments)
    station_points = []
    if hasattr(merged_red, "geoms"):
        for geom in merged_red.geoms:
            station_points.append(geom.centroid)
    else:
        station_points.append(merged_red.centroid)

    gdf_stations = gpd.GeoDataFrame(
        [{"station_id": i, "geometry": pt} for i, pt in enumerate(station_points)],
        crs="EPSG:32189"
    )
    print(f"[-] Reconstructed {len(gdf_stations)} distinct red cross station centroids.")

    # 4. Bind Text to Stations with Realistic 6.0m Radius
    matched_stations = gpd.sjoin_nearest(
        gdf_stations, 
        gdf_elev, 
        max_distance=6.0, 
        distance_col="snap_dist"
    )
    # Deduplicate in case multiple stations match the same text
    matched_stations = matched_stations.drop_duplicates(subset=["station_id"])
    print(f"[✔] Successfully associated {len(matched_stations)} stations with elevations (mean snap dist: {matched_stations['snap_dist'].mean():.2f}m).")

    # 5. Build and Clean the Road Spine
    merged_spine = linemerge(unary_union(road_spine_segments))
    spine_geoms = list(merged_spine.geoms) if hasattr(merged_spine, "geoms") else [merged_spine]
    gdf_spine = gpd.GeoDataFrame(
        [{"edge_id": i, "length_m": g.length, "geometry": g} for i, g in enumerate(spine_geoms)],
        crs="EPSG:32189"
    )
    # Filter out small tick marks, keeping real street spans (> 5.0m)
    gdf_spine_clean = gdf_spine[gdf_spine["length_m"] >= 5.0].copy()
    print(f"[✔] Cleaned road corridor network: {len(gdf_spine_clean)} edges totaling {gdf_spine_clean['length_m'].sum():,.2f} meters.")

    # Save to disk
    matched_stations.to_file("data/page2_calibrated_stations.geojson", driver="GeoJSON")
    gdf_spine_clean.to_file("data/page2_road_network.geojson", driver="GeoJSON")
    print("[-] Datasets written to data/page2_calibrated_stations.geojson and data/page2_road_network.geojson")

    # 6. Generate High-Res Calibration Verification Plot
    fig, ax = plt.subplots(figsize=(14, 14))
    gdf_spine_clean.plot(ax=ax, color="black", linewidth=1.2, label="Road Corridors (0.72)")
    matched_stations.plot(ax=ax, color="red", markersize=25, label="Grade Stations", zorder=5)
    
    # Annotate first 20 stations to inspect visually
    for _, row in matched_stations.head(25).iterrows():
        ax.annotate(
            f"{row['elevation']:.2f}",
            xy=(row.geometry.x, row.geometry.y),
            xytext=(3, 3),
            textcoords="offset points",
            fontsize=8,
            color="darkred",
            weight="bold"
        )

    ax.set_aspect("equal")
    ax.set_title("Calibrated Road Corridors and Design Grade Stations", fontsize=14)
    ax.legend(loc="upper right")
    plt.savefig("data/page2_network_calibration.png", dpi=300, bbox_inches="tight")
    print("[✔] Visual verification map saved to data/page2_network_calibration.png")

if __name__ == "__main__":
    run_calibration("data/vector-pdfs/Conceptual_Civil_Plan_Set.PDF")