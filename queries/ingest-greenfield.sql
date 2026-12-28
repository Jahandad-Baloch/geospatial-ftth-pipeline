DROP TABLE IF EXISTS s1_roads_merged;

CREATE TABLE s1_roads_merged (
    id SERIAL PRIMARY KEY,
    road_name VARCHAR(100),
    road_class VARCHAR(50),
    is_planned BOOLEAN,
    geometry geometry(LineString, 32189)
);

-- Ingest existing boundary roads
INSERT INTO s1_roads_merged (road_name, road_class, is_planned, geometry)
SELECT 
    ROAD_NAME,
    SUBCLASS,
    FALSE,
    geometry
FROM s1_roads_existing;

-- (Once proposed roads are imported into s1_roads_proposed):
-- INSERT INTO s1_roads_merged (road_name, road_class, is_planned, geometry)
-- SELECT road_name, 'Local Greenfield', TRUE, geometry FROM s1_roads_proposed;