-- Check if the geometry column exists
SELECT column_name, data_type 
FROM information_schema.columns 
WHERE table_name = 's1_rectangle';

-- Verify CRS, valid topology, simplicity, and surface area
SELECT
    ST_SRID(geometry) AS srid,
    ST_IsValid(geometry) AS is_valid,
    ST_IsSimple(geometry) AS is_simple,
    ST_Area(geometry) / 10000.0 AS area_hectares,
    ST_Perimeter(geometry) AS perimeter_metres
FROM s1_rectangle
LIMIT 1;