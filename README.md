Here is a clean, honest **`README.md`**, a targeted **`.gitignore`** tailored to your exact directory tree, and step-by-step **`git` commands** to publish it safely on GitHub.

---

## 1. `README.md`

```markdown
# Greenfield FTTH Network Optimization — Barrhaven South S1 (Ottawa)

> **Project Status:** **Work-in-Progress (Paused).** Phase 1–2 spatial/CAD ingestion, EPSG:32189 boundary extraction, street-network graph compaction/calibration, PostGIS/pgRouting Docker setup, and the Phase 3 `deck.gl` + MapLibre frontend bootstrap are implemented. Demand synthesis, FDH clustering, Steiner/pgRouting optimization, and live layer wiring are planned for future iterations.

A reproducible geospatial and civil-network pipeline exploring how greenfield **GPON / XGS-PON Fiber-to-the-Home (FTTH)** topologies can be planned alongside approved municipal master-planning geometry—minimizing estimated civil trenching and fiber length subject to road-network, PON capacity, and Class B+ (28.0 dB) optical loss constraints.

**Study Area:** Barrhaven South Urban Expansion Area S1 (~130 ha, Ottawa, ON), focused on the 3882 Barnsdale Road / Quinn's Pointe Phases 6–8 subdivision plan (942–1,008 planned residential units across 18 local rights-of-way + 16.41 ha industrial/logistics zone), projected in **EPSG:32189 (NAD83 CSRS / MTM Zone 9)**.

---

## Current Implementation Status

### Implemented
* **Spatial Database Stack (`Dockerfile`, `docker-compose.yml`, `queries/`):** Containerized PostgreSQL 17 with `PostGIS 3.6`, `pgRouting 4.0`, and `pgvector`, plus SQL checks (`verify-crs.sql`, `ingest-greenfield.sql`, `clip-boundary.sql`).
* **Boundary, CAD & Vector-PDF Extraction (`src/ingestion/`, `src/polygonize/`, `convert_to_dxf.sh`):** Extracts subdivision linework and study-area boundaries from municipal planning vector PDFs and DXF exports into EPSG:32189 GeoJSON and GeoPackage baselines (`data/geopackages/`, `data/boundary-polygon/`).
* **Routable Street-Network Graph (`src/street_network/`, `build_street_network.py`, `diagnose_station_distances.py`):** Isolates centrelines, calibrates station geometry, planarizes intersections, and generates compact routable node/edge graphs (`data/page2_routable_edges.geojson`, `data/page2_routable_nodes.geojson`) with visual diagnostics (`data/page2_network_calibration.png`, `data/page2_compact_graph_inspection.png`).
* **WebGL Front-End Bootstrap (`frontend/`):** Vite + React + TypeScript starter integrated with **MapLibre GL** and **deck.gl v9** (`frontend/src/App.tsx`), verified locally with a sample cabinet scatterplot overlay.
* **Architecture & Spec Docs (`docs/project-docs/`):** Project Definition Document (v1.0/v1.1), MILP formulation, optical loss budget assumptions, and environment setup guide.

### Pending / Roadmap
* **Lot-Level Demand Synthesis:** Synthesize the 942 planned residential premise points (448 single detached, 396 executive townhomes, 98 avenue townhomes) from subdivision geometry.
* **Capacitated Clustering & Steiner Routing:** Group demand into MST/FDH serving areas ($C_{\max} \in \{288, 576\}$, $\le 90\text{ m}$ drop) and compute road-constrained feeder/distribution trees via `pgRouting` / `NetworkX`.
* **Optical Budget Verification & Live Map Layers:** Validate end-to-end dB attenuation ($\le 28\text{ dB}$) and stream PostGIS/GeoJSON network outputs into `deck.gl`.

---

## Tech Stack

* **Geospatial & Graph Processing (Python 3.13 / `uv`):** `geopandas`, `shapely`, `networkx`, `scipy`, `rasterio`, `pymupdf`, `ezdxf`, `duckdb`, `sqlalchemy`, `geoalchemy2`, `pydeck`
* **Spatial Database:** PostgreSQL 17 + PostGIS + pgRouting + pgvector (Docker)
* **Frontend (WebGL):** React, TypeScript, Vite, `maplibre-gl`, `@deck.gl/core`, `@deck.gl/layers`, `@deck.gl/react`

---

## Repository Layout

```text
├── Dockerfile & docker-compose.yml   # PostgreSQL 17 + PostGIS + pgRouting + pgvector
├── pyproject.toml & uv.lock          # Python 3.13 geospatial & graph dependencies
├── build_street_network.py           # Street-network assembly entry script
├── diagnose_station_distances.py     # Station calibration diagnostics
├── convert_to_dxf.sh                 # Vector PDF -> DXF/SVG conversion helper
├── queries/                          # SQL boundary clipping & CRS verification
├── src/
│   ├── ingestion/                    # ArcGIS, ISED, study-area & polygon merging
│   ├── polygonize/                   # CAD layer inspection & DXF/boundary extraction
│   └── street_network/               # Routable graph building, compaction & plotting
├── docs/project-docs/                # PDD v1.0/v1.1, blueprint & implementation docs
└── frontend/                         # Vite + React + TypeScript + MapLibre + deck.gl v9
```

---

## Quickstart (Current Components)

### 1. Spatial Database
Create a `.env` file (`POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`), then start PostgreSQL + spatial extensions:
```bash
docker compose up -d --build
```

### 2. Python Environment
```bash
uv sync
```

### 3. Front-End Map Prototype
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173` to view the MapLibre + deck.gl v9 base map prototype.

---

*Note: This repository is a personal research and engineering methodology prototype built around publicly available municipal planning documents and does not represent an official engineering construction design.*
```
