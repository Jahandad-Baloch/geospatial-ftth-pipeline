import duckdb

con = duckdb.connect("spatial_analytics.duckdb")
# Install and load spatial drivers
con.execute("INSTALL spatial;")
con.execute("LOAD spatial;")

# uv run python src/geospatial_ftth_pipeline/config_duckdb.py
# Example querying a GeoJSON or GeoParquet file directly
# con.execute("SELECT * FROM ST_Read('locations.geojson') LIMIT 5;").df()