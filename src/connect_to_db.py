import geopandas as gpd
from sqlalchemy import create_engine

def connect_to_postgis(db_url):
    """
    Connect to a PostGIS database using SQLAlchemy and GeoPandas.
    
    Parameters:
    - db_url: Database URL in the format 'postgresql://user:password@host:port/dbname'
    
    Returns:
    - engine: SQLAlchemy engine object for the database connection
    """
    try:
        engine = create_engine(db_url)
        # Test the connection
        with engine.connect() as conn:
            print("Successfully connected to the PostGIS database.")
        return engine
    except Exception as e:
        print(f"Error connecting to the PostGIS database: {e}")
        return None

if __name__ == "__main__":
    # DB URL format: 'postgresql://user:password@host:port/dbname'
    db_url = "postgresql://geo_admin:Xe0o_pan7her@localhost:5432/spatial_db"
    engine = connect_to_postgis(db_url)

    # Read local gpkg file and write to PostGIS
    scaled_output = "data/dxf_scaled_local_origin.geojson"
    rotated_output_geojson = "data/dxf_rotated90_local.geojson"
    edges_path = "data/page2_compact_edges.geojson"
    stations_path = "data/page2_stations_bound.geojson"

    if engine:
        gpkg_path = "data/s1_rectangle.gpkg"
        gdf = gpd.read_file(gpkg_path, layer="s1_rectangle")
        gdf.to_postgis("s1_rectangle", engine, if_exists="replace", index=False)
        print(f"Data from {gpkg_path} written to PostGIS table 's1_rectangle'.")
        centreline_gpkg_path = "data/Road_Centrelines_32189.geojson"
        centreline_gdf = gpd.read_file(centreline_gpkg_path)
        centreline_gdf.to_postgis("road_centreline", engine, if_exists="replace", index=False)
        print(f"Data from {centreline_gpkg_path} written to PostGIS table 'road_centreline'.")