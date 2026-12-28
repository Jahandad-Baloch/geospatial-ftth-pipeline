import pymupdf
import re
import geopandas as gpd
from shapely.geometry import Point, LineString
from shapely.ops import unary_union

def diagnose_distances(pdf_path: str):
    doc = pymupdf.open(pdf_path)
    page = doc[1]  # Page 2
    h_page = page.rect.height
    scale = (25.4 * 1.5) / 72.0  # 1:1500 scale = 0.529167 m/pt

    def to_ground(x, y):
        return (x * scale, (h_page - y) * scale)

    # 1. Extract 2-Decimal Elevation Text
    words = page.get_text("words")
    elev_pattern = re.compile(r'^\d{3}\.\d{2}$')
    elev_nodes = []
    for w in words:
        if elev_pattern.match(w[4]):
            gx, gy = to_ground((w[0] + w[2]) / 2.0, (w[1] + w[3]) / 2.0)
            elev_nodes.append({
                "elevation": float(w[4]),
                "text": w[4],
                "geometry": Point(gx, gy)
            })
    gdf_elev = gpd.GeoDataFrame(elev_nodes, crs="EPSG:32189")

    # 2. Extract the 69 Red Tilted Pluses
    drawings = page.get_drawings()
    red_lines = []
    for path in drawings:
        color = path.get("color")
        if not color:
            continue
        r, g, b = round(color[0], 2), round(color[1], 2), round(color[2], 2)
        if r >= 0.85 and g <= 0.15 and b <= 0.15:
            for item in path.get("items", []):
                if item[0] == "l":
                    p1, p2 = item[1], item[2]
                    geom = LineString([to_ground(p1.x, p1.y), to_ground(p2.x, p2.y)])
                    if 0.10 <= geom.length <= 25.0:
                        red_lines.append(geom)

    # Cluster crossed ticks into 69 centroids
    red_clusters = unary_union(unary_union(red_lines).buffer(1.5))
    stations = []
    for idx, cluster in enumerate(red_clusters.geoms if hasattr(red_clusters, "geoms") else [red_clusters]):
        stations.append({"station_id": idx, "geometry": cluster.centroid})
    gdf_stations = gpd.GeoDataFrame(stations, crs="EPSG:32189")

    # 3. Unconstrained Nearest Spatial Join
    nearest = gpd.sjoin_nearest(
        gdf_stations,
        gdf_elev,
        distance_col="dist_m"
    ).drop_duplicates(subset=["station_id"])

    print("\n================ DISTANCE METRICS ================")
    print(f"Total Stations: {len(gdf_stations)}")
    print(f"Nearest Distance Min:    {nearest['dist_m'].min():.2f} m")
    print(f"Nearest Distance 25%:    {nearest['dist_m'].quantile(0.25):.2f} m")
    print(f"Nearest Distance Median: {nearest['dist_m'].median():.2f} m")
    print(f"Nearest Distance 75%:    {nearest['dist_m'].quantile(0.75):.2f} m")
    print(f"Nearest Distance Max:    {nearest['dist_m'].max():.2f} m")
    print("==================================================\n")

    print("First 15 Matched Stations:")
    for _, row in nearest.head(15).iterrows():
        print(f"  Station #{row['station_id']:<2} ──► Text: {row['elevation']:.2f} m | Dist: {row['dist_m']:.2f} m")

if __name__ == "__main__":
    diagnose_distances("data/vector-pdfs/Conceptual_Civil_Plan_Set.PDF")