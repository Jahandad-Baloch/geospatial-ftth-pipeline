# Geospatial FTTH Pipeline - Environment Setup Guide

This guide walks through setting up the complete development environment for the **Geospatial FTTH (Fiber to the Home) Pipeline** using **WSL2 (Ubuntu)**, **Python (`uv`)**, and **Docker** with **PostGIS + pgRouting + pgvector**.

---

## Prerequisites & VS Code Extensions

Ensure you have **VS Code** running on Windows with the **WSL extension** installed (`ms-vscode-remote.remote-wsl`).

### Recommended VS Code Extensions:

* **Python:** `ms-python.python`
* **Docker:** `ms-azuretools.vscode-docker`
* **PostgreSQL Client:** `ms-ossdata.vscode-pgsql`
* **ESLint (TypeScript):** `dbaeumer.vscode-eslint`

---

## 1. System Dependencies (WSL Ubuntu)

Open your **WSL Ubuntu terminal** and install the core build tools and C/C++ geospatial header dependencies:

```bash
# Update Ubuntu package indices
sudo apt update && sudo apt upgrade -y

# Install core build dependencies for spatial processing
sudo apt install -y build-essential curl git libgeos-dev libproj-dev libgdal-dev pkg-config

```

---

## 2. Python Environment Setup (`uv`)

We use [`uv`](https://github.com/astral-sh/uv?utm_source=gemini) as a modern, high-performance Python package manager.

```bash
# Install uv
curl -sSf https://astral.sh/uv/install.sh | sh

# Source environment (or restart terminal)
source $HOME/.cargo/env

# Initialize project directory and virtual environment
mkdir -p ~/geospatial-ftth-pipeline && cd ~/geospatial-ftth-pipeline
uv init

# Install core geospatial data processing libraries
uv add scipy networkx duckdb geopandas shapely rasterio pydeck

```

---

## 3. Database Container Setup (PostgreSQL 17 + pglayers)

We use **`pglayers`** multi-stage Docker builds to layer pre-compiled spatial extensions (`postgis`, `pgrouting`, `pgvector`) onto the official PostgreSQL 17 base image.

### Create `Dockerfile`

Create a file named `Dockerfile` in the project root:

```dockerfile
FROM postgres:17

COPY --from=ghcr.io/pglayers/pgx-pgvector:17  / /
COPY --from=ghcr.io/pglayers/pgx-pgrouting:17   / /
COPY --from=ghcr.io/pglayers/pgx-postgis:17     / /

```

### Create Environment Variables (`.env`)

Create a `.env` file in the project root to store database credentials:

```env
POSTGRES_DB=ftth_db
POSTGRES_USER=geo_admin
POSTGRES_PASSWORD=geo_password

```

### Create `docker-compose.yml`

Create a `docker-compose.yml` file in the project root:

```yaml
services:
  db:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: spatial_pg
    environment:
      POSTGRES_DB: ${POSTGRES_DB}
      POSTGRES_USER: ${POSTGRES_USER}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    ports:
      - "5432:5432"
    volumes:
      - pgdata:/var/lib/postgresql/data

volumes:
  pgdata:

```

---

## 4. Build Container & Enable Extensions

### Build and Start Database Container

Run from your WSL terminal inside the project directory:

```bash
docker compose up -d --build

```

### Enable Spatial Extensions

Run `psql` inside the container to enable PostGIS, PostGIS Raster, and pgRouting:

```bash
# Execute extension creation queries
docker exec -it spatial_pg psql -U ${POSTGRES_USER:-geo_admin} -d ${POSTGRES_DB:-spatial_db} -c "
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS postgis_raster;
CREATE EXTENSION IF NOT EXISTS pgrouting;
"

```

---

## 5. Verification

Verify that all spatial extensions are active:

```bash
docker exec -it spatial_pg psql -U ${POSTGRES_USER:-geo_admin} -d ${POSTGRES_DB:-spatial_db} -c "
SELECT extname, extversion FROM pg_extension WHERE extname IN ('postgis', 'postgis_raster', 'pgrouting', 'vector');
"

```

Expected output:

```text
    extname     | extversion 
----------------+------------
 postgis        | 3.6.4
 postgis_raster | 3.6.4
 pgrouting      | 4.0.1
(3 rows)

```

### 1. Install nvm (Node Version Manager) & Update Node/npm
```
# Download and install nvm:
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.7/install.sh | bash

# in lieu of restarting the shell
\. "$HOME/.nvm/nvm.sh"

# Download and install Node.js:
nvm install 24

# Verify the nvm, Node.js and npm versions:
nvm --version # Should print "0.40.7"
node -v # Should print "v24.21.0".
npm -v # Should print "11.19.0".
```

---

### 2. Bootstrap Vite + React + TypeScript Project

Create the frontend subdirectory within your repository root:

```bash
# Bootstrap Vite React + TS template inside a 'frontend' folder
npm create vite@latest frontend -- --template react-ts

# Navigate to frontend directory
cd frontend

# Install base project dependencies
npm install

```

---

### 3. Install Geospatial Dependencies (MapLibre GL & deck.gl v9)

Install MapLibre GL JS along with deck.gl v9 packages:

```bash
npm install maplibre-gl @deck.gl/core @deck.gl/layers @deck.gl/react @deck.gl/mapbox

```

---

### 4. Configure Base Map Component (`src/App.tsx`)

Replace the contents of `src/App.tsx` with a starter component that overlays a deck.gl scatterplot layer on top of a MapLibre base map:

```tsx
import React from 'react';
import DeckGL from '@deck.gl/react';
import { ScatterplotLayer } from '@deck.gl/layers';
import Map from 'react-map-gl/maplibre';
import 'maplibre-gl/dist/maplibre-gl.css';

// Initial viewport focused over a sample region
const INITIAL_VIEW_STATE = {
  longitude: -75.6972,
  latitude: 45.4215,
  zoom: 12,
  pitch: 30,
  bearing: 0,
};

export default function App() {
  // Sample FTTH Network Node / Cabinet Location
  const layers = [
    new ScatterplotLayer({
      id: 'ftth-cabinets',
      data: [
        { position: [-75.6972, 45.4215], name: 'Primary Distribution Point A', size: 120 },
        { position: [-75.7050, 45.4280], name: 'Primary Distribution Point B', size: 90 },
      ],
      getPosition: (d: any) => d.position,
      getRadius: (d: any) => d.size,
      getFillColor: [0, 150, 255, 200],
      pickable: true,
      radiusScale: 1,
      radiusMinPixels: 6,
    }),
  ];

  return (
    <div style={{ width: '100vw', height: '100vh', margin: 0, padding: 0 }}>
      <DeckGL
        initialViewState={INITIAL_VIEW_STATE}
        controller={true}
        layers={layers}
        getTooltip={({ object }: any) => object && `${object.name}`}
      >
        <Map
          mapStyle="https://basemaps.cartocdn.com/gl/positron-gl-style/style.json"
        />
      </DeckGL>
    </div>
  );
}

```

---

### 5. Fix CSS Layout & Clean Up

Update `src/index.css` to ensure full-bleed map rendering without scrollbars:

```css
html, body, #root {
  width: 100%;
  height: 100%;
  margin: 0;
  padding: 0;
  overflow: hidden;
}

```

---

### 6. Run Development Server

Start the local frontend server:

```bash
npm run dev

```

> **Verification:** Open `http://localhost:5173` in your browser. You should see a vector map rendered via MapLibre with glowing blue vector points rendered by deck.gl v9.
