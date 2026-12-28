import geopandas as gpd
import numpy as np
from pyproj import Transformer
from shapely.geometry import Point, Polygon, box
from shapely.ops import nearest_points

def generate_study_polygon(
        road_network_path: str, 
        boundary_vertices: list, 
        output_polygon_path: str,
        map_layer: str = "s1_rectangle"
        ):
    print("[-] Loading City of Ottawa Road Network (EPSG:32189)...")
    roads_gdf = gpd.read_file(road_network_path)
    if roads_gdf.crs is None:
        roads_gdf = roads_gdf.set_crs("EPSG:4326")

    # Reproject to the target CRS
    gdf_target = roads_gdf.to_crs("EPSG:32189")

    # 1. Setup coordinate transformer: WGS84 (Lat, Lon) -> EPSG:32189 (Easting, Northing)
    # pyproj Transformer with always_xy=True expects (lon, lat)
    transformer = Transformer.from_crs("EPSG:4326", "EPSG:32189", always_xy=True)



    # Transform seeds to EPSG:32189 [X, Y]
    projected_seeds = [
        Point(transformer.transform(lon, lat)) for lon, lat in boundary_vertices
    ]

    # 3. Create a local bounding box to isolate candidate local roads
    seed_multipoint = gpd.GeoSeries(projected_seeds)
    bounds = seed_multipoint.total_bounds  # [minx, miny, maxx, maxy]
    search_bbox = box(bounds[0] - 200, bounds[1] - 200, bounds[2] + 200, bounds[3] + 200)

    local_roads = gdf_target[gdf_target.intersects(search_bbox)].copy()
    print(f"[-] Isolated {len(local_roads)} local road segments for vertex snapping.")

    # 4. Snap seed points to nearest road feature nodes to prevent slivers
    snapped_points = []
    # road_union = local_roads.unary_union
    # use method union_all
    local_roads_union = local_roads.union_all()

    for pt in projected_seeds:
        # Finds the closest coordinate on the road centerline geometry
        p1, p2 = nearest_points(pt, local_roads_union)
        snapped_points.append(p2)

    # 5. Assemble closed boundary polygon
    ring_coords = [(p.x, p.y) for p in snapped_points]
    ring_coords.append(ring_coords[0])  # Close ring

    poly = Polygon(ring_coords)
    
    # Ensure winding order is valid and resolve any self-intersections
    if not poly.is_valid:
        poly = poly.buffer(0)

    area_ha = poly.area / 10000.0
    perimeter_m = poly.length

    print(f"\n[+] Successfully synthesized study area polygon:")
    print(f"    - Surface Area: {area_ha:.2f} ha (Planning target: ~47.3 ha to ~69.45 ha)")
    print(f"    - Perimeter:    {perimeter_m:.2f} m")

    # 6. Export to GeoPackage
    out_gdf = gpd.GeoDataFrame(
        [{
            "study_area": "Barrhaven South S1 - 3882 Barnsdale",
            "source": "City of Ottawa Centrelines + DevApps D02-02-26-0053",
            "crs": "EPSG:32189",
            "area_ha": round(area_ha, 3),
            "perimeter_m": round(perimeter_m, 2)
        }],
        geometry=[poly],
        crs="EPSG:32189"
    )

    out_gdf.to_file(output_polygon_path, layer=map_layer, driver="GPKG")
    print(f"[+] Output written to: {output_polygon_path}")
    # Saving as GeoJSON for visualization in QGIS
    out_gdf.to_file(output_polygon_path.replace(".gpkg", ".geojson"), driver="GeoJSON")
    print(f"[+] Output also written to: {output_polygon_path.replace('.gpkg', '.geojson')}")
    # For native PostGIS support, consider exporting to a PostGIS database using SQLAlchemy or GeoAlchemy2.
    


def verify_study_polygon(gpkg_path, map_layer):
    # bnd = gpd.read_file("data/s1_rectangle.gpkg", layer="s1_rectangle")
    bnd = gpd.read_file(gpkg_path, layer=map_layer)

    # Assertion 1: Must be in MTM Zone 9
    assert bnd.crs == 32189, f"Unexpected CRS: {bnd.crs}"

    # Assertion 2: Must be topologically valid
    # assert bnd.geometry.iloc[0].is_valid, "Polygon has invalid topology (self-intersection or bowtie)!"
    # Cannot access attribute "is_valid" for class "str*"
    # Assertion 2: Must be topologically valid
    assert bnd.is_valid.all(), "Polygon has invalid topology (self-intersection or bowtie)!"

    # Assertion 3: Must be a single closed polygon
    # assert bnd.geometry.iloc[0].geom_type in ['Polygon', 'MultiPolygon'], "Geometry is not polygonal!"
    # Assertion 3: Must be a single closed polygon
    assert bnd.geom_type.isin(['Polygon', 'MultiPolygon']).all(), "Geometry is not polygonal!"

    print("Phase 1 verification successful. Ready for Phase 2 Road Graph construction.")

if __name__ == "__main__":
    # Replace with your local reprojected road centrelines path
    # 2. Key seed boundary vertices based on planning bounds (Lon, Lat order)
    # Adjusted to eliminate the duplicate Lynn Coulter coordinate and form an enclosed ring:
    # Barnsdale/Borrisokane -> Barnsdale/Inver -> Inver/Cappamore -> 
    # Kilbernie/Lynn Coulter -> Kilbernie North-West -> Borrisokane/West Edge
    seed_wgs84_coords_polygon = [
        (-75.745643, 45.227796),  # SW: Barnsdale Rd / Borrisokane Rd
        (-75.737390, 45.231164),  # SE: Barnsdale Rd / Inver Ln interface
        (-75.739006, 45.233112),  # E:  Cappamore Dr / Inver Ln
        (-75.738240, 45.235850),  # NE: Kilbernie Dr / Lynn Coulter St interface
        (-75.742147, 45.237725),  # N:  Kilbernie Dr (Ridge interface East)
        (-75.748302, 45.235408),  # NW: Kilbernie Dr (Ridge interface West)
        (-75.747100, 45.231500),  # W:  Industrial buffer / Borrisokane corridor
    ]

    ## Rectangle bounding box coordinates (Lon, Lat) for the study area
    seed_wgs84_coords_rectangle = [
        (-75.745702, 45.227829),  # SW: Barnsdale Rd / Borrisokane Rd
        (-75.737387, 45.231108),  # SE: Barnsdale Rd / Inver Ln interface
        (-75.741978, 45.237731),  # NE: Kilbernie Dr / Lynn Coulter St interface
        (-75.748409, 45.235333),  # NW: Kilbernie Dr (Ridge interface West)
    ]
    generate_study_polygon(
        road_network_path="data/Road_Centrelines_32189.geojson",
        boundary_vertices=seed_wgs84_coords_rectangle,
        output_polygon_path="data/s1_rectangle.gpkg",
        map_layer="s1_rectangle"
    )
    verify_study_polygon("data/s1_rectangle.gpkg", "s1_rectangle")

    generate_study_polygon(
        road_network_path="data/Road_Centrelines_32189.geojson",
        boundary_vertices=seed_wgs84_coords_polygon,
        output_polygon_path="data/s1_polygon.gpkg",
        map_layer="s1_polygon"
    )
    verify_study_polygon("data/s1_polygon.gpkg", "s1_polygon")
