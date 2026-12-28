import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from shapely.geometry import Point
from collections import Counter

def generate_inspection_plot():
    print("[-] Loading datasets for visualization...")
    edges_path = "data/page2_compact_edges.geojson"
    stations_path = "data/page2_stations_bound.geojson"

    gdf_edges = gpd.read_file(edges_path)
    gdf_stations = gpd.read_file(stations_path)

    # -------------------------------------------------------------
    # 1. Derive Node Valence Directly from Compacted Edge Endpoints
    # -------------------------------------------------------------
    coord_counts = Counter()
    for geom in gdf_edges.geometry:
        p_start = (round(geom.coords[0][0], 2), round(geom.coords[0][1], 2))
        p_end = (round(geom.coords[-1][0], 2), round(geom.coords[-1][1], 2))
        coord_counts[p_start] += 1
        coord_counts[p_end] += 1

    node_records = []
    for coord, count in coord_counts.items():
        node_type = "dead_end" if count == 1 else ("through" if count == 2 else ("t_junction" if count == 3 else "cross_4way"))
        node_records.append({
            "valence": count,
            "node_type": node_type,
            "geometry": Point(coord[0], coord[1])
        })
    gdf_nodes = gpd.GeoDataFrame(node_records, crs=gdf_edges.crs)

    stubs = gdf_nodes[gdf_nodes["node_type"] == "dead_end"]
    t_juncs = gdf_nodes[gdf_nodes["node_type"] == "t_junction"]
    crosses = gdf_nodes[gdf_nodes["node_type"] == "cross_4way"]
    throughs = gdf_nodes[gdf_nodes["node_type"] == "through"]

    print(f"[-] Node Counts Derived:")
    print(f"    - 4-Way Crosses: {len(crosses)}")
    print(f"    - T-Junctions:   {len(t_juncs)}")
    print(f"    - Stubs/Ends:    {len(stubs)}")
    print(f"    - Protected Sta: {len(throughs)}")

    # -------------------------------------------------------------
    # 2. Render Multi-Layered Plot
    # -------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(18, 18), dpi=300)
    fig.patch.set_facecolor("#0f141c")
    ax.set_facecolor("#161d27")

    # Layer 1: Compacted Street Edges
    gdf_edges.plot(
        ax=ax, 
        color="#708090", 
        linewidth=1.4, 
        alpha=0.75, 
        zorder=2
    )

    # Layer 2: Dead-End / Boundary Stubs (Valence 1)
    stubs.plot(
        ax=ax, 
        color="#e67e22", 
        markersize=18, 
        marker="o", 
        alpha=0.85, 
        zorder=3
    )

    # Layer 3: T-Junctions (Valence 3)
    t_juncs.plot(
        ax=ax, 
        color="#00d2d3", 
        markersize=55, 
        marker="s", 
        edgecolor="#ffffff", 
        linewidth=0.6, 
        zorder=4
    )

    # Layer 4: 4-Way Cross Intersections (Valence 4+)
    crosses.plot(
        ax=ax, 
        color="#ff9f43", 
        markersize=120, 
        marker="D", 
        edgecolor="#ffffff", 
        linewidth=1.2, 
        zorder=5
    )

    # Layer 5: Bound 3D Grade Stations (Tilted Pluses / Z Anchors)
    gdf_stations.plot(
        ax=ax, 
        color="#ff3838", 
        markersize=45, 
        marker="P",  # Filled plus symbol
        edgecolor="#ffffff", 
        linewidth=0.5, 
        zorder=6
    )

    # -------------------------------------------------------------
    # 3. Key Station Annotations
    # -------------------------------------------------------------
    # Annotate key stations along the spine (>= 108.0 or <= 104.5, plus samples)
    annotated_count = 0
    for _, row in gdf_stations.iterrows():
        elev = row["elevation"]
        # Prioritize key gateway elevations: Kilbirnie/Elevation (108.40) & Cappamore terminus (104.50)
        is_key = elev in [108.40, 108.80, 104.50, 108.00, 107.50, 106.75, 105.75]
        if is_key or (annotated_count < 25 and elev >= 107.0):
            ax.annotate(
                f"{elev:.2f}m",
                xy=(row.geometry.x, row.geometry.y),
                xytext=(6, 6),
                textcoords="offset points",
                fontsize=7.5,
                color="#ffffff",
                weight="bold",
                bbox=dict(boxstyle="round,pad=0.18", fc="#ff3838", ec="none", alpha=0.85),
                zorder=7
            )
            annotated_count += 1

    # -------------------------------------------------------------
    # 4. Map Metadata, Grid & Custom Legend
    # -------------------------------------------------------------
    ax.set_aspect("equal")
    ax.grid(color="#2c3a4a", linestyle="--", linewidth=0.5, alpha=0.6)
    ax.tick_params(colors="#8892b0", labelsize=8)

    ax.set_title(
        "Barrhaven South (Phase 1) - Compacted 3D Routing Graph\n"
        f"445 Street Spans ({gdf_edges['length_2d_m'].sum()/1000:.2f} km) | {len(gdf_stations)} Verified 3D Grade Anchors",
        fontsize=14, 
        color="#ffffff", 
        weight="bold", 
        pad=18
    )
    ax.set_xlabel("Local Ground Easting (Meters - EPSG:32189)", color="#8892b0", fontsize=9, labelpad=8)
    ax.set_ylabel("Local Ground Northing (Meters - EPSG:32189)", color="#8892b0", fontsize=9, labelpad=8)

    legend_elements = [
        Line2D([0], [0], color="#708090", lw=2, label="Consolidated Street Edge (445 Spans)"),
        Line2D([0], [0], marker="D", color="w", markerfacecolor="#ff9f43", markersize=9, label="4-Way Cross Intersection (Valence 4)"),
        Line2D([0], [0], marker="s", color="w", markerfacecolor="#00d2d3", markersize=8, label="T-Junction (Valence 3)"),
        Line2D([0], [0], marker="P", color="w", markerfacecolor="#ff3838", markersize=8, label=f"3D Grade Anchor ({len(gdf_stations)} Verified)"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor="#e67e22", markersize=6, label="Boundary Stub / Dead-End (Valence 1)")
    ]
    ax.legend(
        handles=legend_elements, 
        loc="upper right", 
        facecolor="#161d27", 
        edgecolor="#2c3a4a", 
        labelcolor="#ffffff",
        fontsize=9
    )

    output_png = "data/page2_compact_graph_inspection.png"
    plt.savefig(output_png, bbox_inches="tight", facecolor=fig.get_facecolor(), edgecolor="none")
    plt.close()
    print(f"\n[✔] High-resolution inspection plot successfully written to: {output_png}")

if __name__ == "__main__":
    generate_inspection_plot()