""" 
This module provides a diagnostic script to inspect CAD layers in a DXF file using the ezdxf library. It extracts information about available layers, geometry counts, and spatial coordinate bounds.
Run this diagnostic script using ezdxf to inspect the available layers, geometry counts, and spatial coordinate bounds across
"""
import ezdxf
import glob
import os
import pandas as pd

def basic_dxf_layer_inspection(dxf_path: str):
    print(f"\n=======================================================")
    print(f"Inspecting: {os.path.basename(dxf_path)}")
    print(f"=======================================================")
    
    try:
        doc = ezdxf.readfile(dxf_path) # type: ignore
    except Exception as e:
        print(f"Failed to read {dxf_path}: {e}")
        return

    msp = doc.modelspace()
    
    layer_stats = {}
    
    for entity in msp:
        layer = entity.dxf.layer
        dxftype = entity.dxftype()
        
        if layer not in layer_stats:
            layer_stats[layer] = {"LINES": 0, "LWPOLYLINE": 0, "POLYLINE": 0, "OTHER": 0}
            
        if dxftype in ["LINE"]:
            layer_stats[layer]["LINES"] += 1
        elif dxftype in ["LWPOLYLINE"]:
            layer_stats[layer]["LWPOLYLINE"] += 1
        elif dxftype in ["POLYLINE"]:
            layer_stats[layer]["POLYLINE"] += 1
        else:
            layer_stats[layer]["OTHER"] += 1

    df = pd.DataFrame.from_dict(layer_stats, orient="index")
    # Show layers with line geometries
    linear_df = df[(df["LINES"] > 0) | (df["LWPOLYLINE"] > 0) | (df["POLYLINE"] > 0)]
    print("\nTop linear layers found:")
    print(linear_df.head(20).to_string())


def audit_dxf_layers(dxf_path: str):
    print(f"\n=======================================================")
    print(f"Auditing: {os.path.basename(dxf_path)}")
    print(f"=======================================================")
    
    try:
        doc = ezdxf.readfile(dxf_path) # type: ignore
    except Exception as e:
        print(f"Failed to read {dxf_path}: {e}")
        return

    msp = doc.modelspace()
    
    layer_stats = {}
    
    min_x, min_y = float("inf"), float("inf")
    max_x, max_y = float("-inf"), float("-inf")
    
    for entity in msp:
        layer = entity.dxf.layer
        dxftype = entity.dxftype()
        
        if layer not in layer_stats:
            layer_stats[layer] = {"LINES": 0, "LWPOLYLINE": 0, "POLYLINE": 0, "OTHER": 0}
            
        if dxftype in ["LINE"]:
            layer_stats[layer]["LINES"] += 1
        elif dxftype in ["LWPOLYLINE"]:
            layer_stats[layer]["LWPOLYLINE"] += 1
        elif dxftype in ["POLYLINE"]:
            layer_stats[layer]["POLYLINE"] += 1
        else:
            layer_stats[layer]["OTHER"] += 1

        # Track spatial bounds of polyline/line entities
        if dxftype in ["LINE", "LWPOLYLINE", "POLYLINE"]:
            try:
                bbox = entity.bbox()
                if bbox is not None:
                    p1, p2 = bbox
                    min_x = min(min_x, p1.x, p2.x)
                    min_y = min(min_y, p1.y, p2.y)
                    max_x = max(max_x, p1.x, p2.x)
                    max_y = max(max_y, p1.y, p2.y)
            except Exception:
                pass

    df = pd.DataFrame.from_dict(layer_stats, orient="index")
    # Show layers with line geometries
    linear_df = df[(df["LINES"] > 0) | (df["LWPOLYLINE"] > 0) | (df["POLYLINE"] > 0)]
    print("\nTop linear layers found:")
    print(linear_df.head(20).to_string())
    
    print("\nCoordinate Extents in ModelSpace:")
    print(f"  X: [{min_x:.2f}, {max_x:.2f}]")
    print(f"  Y: [{min_y:.2f}, {max_y:.2f}]")
    
    # Validation against EPSG:32189 site bounds
    # Site Area bounds: X ~ [363500, 364700], Y ~ [5010000, 5011200]
    if 360000 <= min_x <= 370000 and 5000000 <= min_y <= 5020000:
        print(">> [VALIDATION PASS]: DXF coordinates match EPSG:32189 MTM Zone 9!")
    else:
        print(">> [VALIDATION WARNING]: DXF appears to be in local/unprojected coordinates. Affine transform required.")

def main():
    # dxf_files = glob.glob("*.dxf") + glob.glob("data/*.dxf")
    dxf_files_path = "data/drawing-files"
    dxf_files = glob.glob(os.path.join(dxf_files_path, "*.dxf"))
    if not dxf_files:
        print("No DXF files found in current directory or data/ folder.")
    for f in dxf_files:
        # audit_dxf_layers(f)
        basic_dxf_layer_inspection(f)

if __name__ == "__main__":
    main()