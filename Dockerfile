FROM postgres:17

COPY --from=ghcr.io/pglayers/pgx-pgvector:17  / /
COPY --from=ghcr.io/pglayers/pgx-pgrouting:17   / /
COPY --from=ghcr.io/pglayers/pgx-postgis:17   / /