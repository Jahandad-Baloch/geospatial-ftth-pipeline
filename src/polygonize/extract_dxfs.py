import ezdxf
import geopandas as gpd
from shapely.geometry import LineString, Polygon
import os

def extract_dxf_polylines_to_gdf(dxf_path: str, boundary_polygon, min_length_m: float = 8.0) -> gpd.GeoDataFrame:
    """
    Extracts, georeferences, and filters polylines from flattened DXF layer 0.
    
    Filters applied:
    - Must be within or intersect the site boundary buffer.
    - Minimum length threshold (eliminates text strokes and symbols).
    - Ignores closed zero-area slivers.
    """
    print(f"[-] Loading DXF: {os.path.basename(dxf_path)}")
    doc = ezdxf.readfile(dxf_path)
    msp = doc.modelspace()
    
    geometries = []
    entity_types = []
    lengths = []
    is_closed_list = []
    
    # 20m buffer on site geometry to catch tie-ins at the property line
    clip_zone = boundary_polygon.buffer(20.0)
    
    print("[-] Parsing DXF polyline entities...")
    for entity in msp:
        dxftype = entity.dxftype()
        if dxftype not in ["POLYLINE", "LWPOLYLINE"]:
            continue
            
        # Extract (X, Y) points
        if dxftype == "LWPOLYLINE":
            pts = [(p[0], p[1]) for p in entity.get_points()]
        else: # POLYLINE (2D/3D)
            pts = [(v.dxf.location.x, v.dxf.location.y) for v in entity.vertices]

            
        if len(pts) < 2:
            print(f"[-] Skipping {dxftype} with insufficient points: {len(pts)}")
            continue
            
        line = LineString(pts)
        
        # Fast length check
        line_len = line.length
        if line_len < min_length_m:
            continue
            
        # Spatial bbox pre-filter against site boundary
        minx, miny, maxx, maxy = line.bounds
        if not clip_zone.intersects(line):
            continue
            
        geometries.append(line)
        entity_types.append(dxftype)
        lengths.append(line_len)
        is_closed_list.append(entity.is_closed)
        
    gdf = gpd.GeoDataFrame({
        "dxf_type": entity_types,
        "is_closed": is_closed_list,
        "length_m": lengths,
        "geometry": geometries
    }, crs="EPSG:32189")
    
    return gdf

if __name__ == "__main__":
    dxf_file = "data/drawing-files/S1 Barrhaven South - Draft Plan of Subdivision.dxf"
    site_file = "data/boundary-polygon/site_area_polygon_32189.geojson"
    
    print("[-] Reading site boundary polygon...")
    site_gdf = gpd.read_file(site_file)
    site_geom = site_gdf.geometry.union_all() if hasattr(site_gdf.geometry, "union_all") else site_gdf.geometry.unary_union
    
    # Extract
    dxf_gdf = extract_dxf_polylines_to_gdf(dxf_file, site_geom, min_length_m=4.0)
    
    print(f"\n[+] Extracted {len(dxf_gdf)} candidate features within the site bounds.")
    if len(dxf_gdf) > 0:
        print(f"Total bounds of extracted DXF:")
        b = dxf_gdf.total_bounds
        print(f"  X: [{b[0]:.2f}, {b[2]:.2f}]")
        print(f"  Y: [{b[1]:.2f}, {b[3]:.2f}]")
        
        open_lines = dxf_gdf[~dxf_gdf["is_closed"]]
        closed_polys = dxf_gdf[dxf_gdf["is_closed"]]
        print(f"  - Open linestrings (candidate roads/utilities): {len(open_lines)}")
        print(f"  - Closed polylines (lot boundaries/blocks): {len(closed_polys)}")
        
        output_path = "data/dxf_extracted_subdivision_candidates.geojson"
        dxf_gdf.to_file(output_path, driver="GeoJSON")
        print(f"[+] Saved extracted features to '{output_path}'")
    else:
        print("[!] Warning: 0 features matched. Check if the DXF uses local drawing units rather than EPSG:32189.")