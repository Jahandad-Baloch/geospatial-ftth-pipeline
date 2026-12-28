-- Ensure pgRouting extension is active
CREATE EXTENSION IF NOT EXISTS pgrouting;

DROP TABLE IF EXISTS s1_roads_existing;

CREATE TABLE s1_roads_existing AS
SELECT 
    r."OBJECTID" AS original_id,
    r."ROAD_NAME" AS road_name,
    r."SUBCLASS" AS subclass,
    r."MAINT_SUBCLASS" AS maint_subclass,
    -- Clip geometries cleanly to a 50-meter buffer around the S1 polygon
    ST_Intersection(r.geometry, ST_Buffer(b.geometry, 50.0)) AS geometry
FROM road_centreline r
JOIN s1_rectangle b 
    ON ST_Intersects(r.geometry, ST_Buffer(b.geometry, 50.0))
WHERE ST_GeometryType(ST_Intersection(r.geometry, ST_Buffer(b.geometry, 50.0))) IN ('ST_LineString', 'ST_MultiLineString');

-- Ensure strictly 2D single LineStrings (pgRouting requirement)
ALTER TABLE s1_roads_existing 
    ALTER COLUMN geometry TYPE geometry(LineString, 32189) 
    USING ST_GeometryN(ST_Force2D(geometry), 1);

CREATE INDEX idx_s1_roads_existing_geom ON s1_roads_existing USING GIST(geometry);