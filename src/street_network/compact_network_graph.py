import geopandas as gpd
import networkx as nx
from shapely.geometry import LineString, Point
from shapely.ops import linemerge

def compact_network():
    print("[-] Loading noded network and grade stations...")
    gdf_edges = gpd.read_file("data/page2_routable_edges.geojson")
    gdf_nodes = gpd.read_file("data/page2_routable_nodes.geojson")
    gdf_stations = gpd.read_file("data/page2_stations_bound.geojson")

    # 1. Identify "Protected" Nodes that MUST NOT be merged
    # Protected nodes = Intersections (Valence != 2) + Grade Station Anchors
    protected_node_ids = set(gdf_nodes[gdf_nodes["valence"] != 2]["node_id"])

    # Find the nearest network node for each of the 68 grade stations
    station_nodes = gpd.sjoin_nearest(
        gdf_stations[["station_id", "elevation", "geometry"]],
        gdf_nodes[["node_id", "geometry"]],
        max_distance=2.0,  # Crosshair sits right on the centerline vertex
        distance_col="snap_d"
    )["node_id"].dropna().astype(int)

    protected_node_ids.update(station_nodes)
    print(f"[-] Total Protected Decision/Station Nodes: {len(protected_node_ids)}")

    # 2. Build NetworkX Graph
    G = nx.MultiGraph()
    for _, row in gdf_edges.iterrows():
        G.add_edge(
            row["source"], 
            row["target"], 
            geometry=row.geometry, 
            length_m=row["length_2d_m"]
        )

    # 3. Contract Degree-2 Nodes
    nodes_to_contract = [n for n in G.nodes() if G.degree(n) == 2 and n not in protected_node_ids]
    print(f"[-] Compacting {len(nodes_to_contract)} redundant through-nodes...")

    for node in nodes_to_contract:
        neighbors = list(G.neighbors(node))
        if len(neighbors) == 2:
            u, v = neighbors[0], neighbors[1]
            # Retrieve geometries of both adjacent edges
            edge_uv1 = list(G.get_edge_data(u, node).values())[0]
            edge_uv2 = list(G.get_edge_data(node, v).values())[0]
            
            merged_geom = linemerge([edge_uv1["geometry"], edge_uv2["geometry"]])
            if isinstance(merged_geom, LineString):
                G.remove_node(node)
                G.add_edge(u, v, geometry=merged_geom, length_m=round(merged_geom.length, 2))

    # 4. Export Compacted Graph
    compact_records = []
    for u, v, data in G.edges(data=True):
        compact_records.append({
            "source": u,
            "target": v,
            "length_2d_m": data["length_m"],
            "geometry": data["geometry"]
        })

    gdf_compact = gpd.GeoDataFrame(compact_records, crs="EPSG:32189")
    print(f"\n[✔] Network compacted from {len(gdf_edges):,} edges ──► {len(gdf_compact):,} consolidated street spans!")
    print(f"    Total Network Length Preserved: {gdf_compact['length_2d_m'].sum():,.2f} meters")

    gdf_compact.to_file("data/page2_compact_edges.geojson", driver="GeoJSON")
    print("[-] Saved to data/page2_compact_edges.geojson")

if __name__ == "__main__":
    compact_network()