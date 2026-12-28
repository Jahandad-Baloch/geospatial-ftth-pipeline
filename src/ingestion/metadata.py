import requests
import json

BASE_URL = "https://maps.ottawa.ca/arcgis/rest/services/Road_Detail/MapServer/3/query"

def fetch_road_centreline(where="1=1", out_fields="*", out_sr=32189, return_geometry=True):
    """
    Fetch Road Centreline data from the City of Ottawa ArcGIS REST API.
    """

    params = {
        "where": where,
        "outFields": out_fields,
        "outSR": out_sr,
        "f": "json",
        "returnGeometry": "true" if return_geometry else "false"
    }

    response = requests.get(BASE_URL, params=params)
    response.raise_for_status()
    return response.json()


def save_geojson(data, filename="road_centreline.geojson"):
    """
    Save ArcGIS JSON features to a GeoJSON file.
    """
    geojson = {
        "type": "FeatureCollection",
        "features": []
    }

    for feat in data.get("features", []):
        geom = feat.get("geometry", {})
        attrs = feat.get("attributes", {})

        # ArcGIS returns geometry as { "paths": [...] }
        if "paths" in geom:
            geojson_geom = {
                "type": "MultiLineString",
                "coordinates": geom["paths"]
            }
        else:
            geojson_geom = None

        geojson["features"].append({
            "type": "Feature",
            "geometry": geojson_geom,
            "properties": attrs
        })

    with open(filename, "w", encoding="utf-8") as f:
        json.dump(geojson, f, indent=2)

    print(f"Saved GeoJSON → {filename}")


if __name__ == "__main__":
    # Example 1: Fetch ALL fields
    data = fetch_road_centreline()
    print("Total features:", len(data.get("features", [])))

    # Example 2: Fetch specific fields
    fields = "FULL_ROADNAME_EN,ROAD_NAME_ID_ODD,ROAD_NAME_ID_EVEN"
    filtered_data = fetch_road_centreline(out_fields=fields)
    print("Filtered fields fetched.")

    # Example 3: WHERE filter (e.g., only arterial roads)
    arterial_data = fetch_road_centreline(where="MAINTCLASS='ARTERIAL'")
    print("Arterial roads fetched.")

    # Save full dataset to GeoJSON
    save_geojson(data, "data/ottawa_road_centreline.geojson")
