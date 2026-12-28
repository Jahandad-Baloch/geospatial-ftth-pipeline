# Project Definition Document — v1.1

**Project:** Greenfield FTTH Network Optimization  
**Study Area:** Barrhaven South S1 Urban Expansion Area (Focus Site: 3882 Barnsdale Road / Quinn's Pointe Phases 6–8)  
**Standard Spatial Reference System:** EPSG:32189 (NAD83 CSRS / MTM Zone 9, Units: Metres)  
**Status:** Phase 1 Execution / Spatial Baseline Definition  

---

## 1. Study Area & Spatial Boundary

### 1.1 Geographic Hierarchy
1. **Tier 1 (Macro CDP Boundary):** Barrhaven South Urban Expansion Area S1 (~130 ha). Authoritative high-level planning boundary.
2. **Tier 2 (Phase 1 Priority Execution Site):** 3882 Barnsdale Road (Application D02-02-26-0053 / D07-16-26-0015; 47.30 ha zoned residential/park/SWM, nested within the 69.45 ha Master Servicing area).

### 1.2 Geodetic Baseline
All vector linework, graphs, and spatial joins must be projected and computed in **EPSG:32189**. Planar operations in unprojected CRS (EPSG:4326) or distorted conformal CRS (EPSG:3857) are strictly prohibited.

---

## 2. Demand Modeling & Network Tiering

### 2.1 Residential Premises (Ground Truth from Draft Plan of Subdivision)
* **Total Residential Units:** 942 units (Application baseline) / 1,008 units (CEP buildout envelope).
* **Unit Typologies:**
  * Single Detached: 448 units (306 × 36' lots, 142 × 43' lots)
  * Executive Townhomes: 396 units (across 88 townhouse blocks)
  * Avenue Townhomes: 98 units
* **Street Count:** 18 new local residential rights-of-way (ROW).

### 2.2 Industrial & Commercial Demand Tier
* **Industrial / Logistics Zone:** 16.41 ha.
* Modeled as a separate class requiring point-to-point (P2P) Active Ethernet or dedicated 1:4 enterprise splits, isolated from the residential PON split tree.

---

## 3. Optical Network Architecture Constraints

### 3.1 PON Architecture Assumptions
* **Technology:** GPON (ITU-T G.984) and XGS-PON (ITU-T G.9807.1) co-existence.
* **Split Topology:** Centralized 1:32 or 2-stage distributed (1:4 MST at curb, 1:8 FDH).
* **Serving Area Constraint (FDH Cabinet):** Max 288 or 576 homes passed per Fiber Distribution Hub (FDH).
* **Optical Loss Budget:** Class B+ (28.0 dB).
  * Fiber attenuation: 0.35 dB/km @ 1310 nm.
  * 1:32 splitter loss: 17.5 dB (or 1:4 [7.2 dB] + 1:8 [10.5 dB] = 17.7 dB).
  * Connection & splice margin: 3.0 dB.
  * Maximum drop cable length (MST to premise): 90 m.

---

## 4. Optimization Formulation

$$
\min \quad \sum_{e \in E_{\text{feeder}}} \left( C_{\text{trench}}(e) + C_{\text{feeder\_cable}}(e) \right) x_e + \sum_{e \in E_{\text{dist}}} \left( C_{\text{trench}}(e) + C_{\text{dist\_cable}}(e) \right) y_e + \sum_{k \in K} C_{\text{FDH}} z_k
$$

Subject to:
1. **Topology Constraint:** Fiber cables must strictly traverse the planned road rights-of-way (ROW) network ($G = (V, E)$).
2. **Coverage Constraint:** Every premise demand point $d \in D$ must connect to an MST such that $\text{dist}_{\text{network}}(d, \text{MST}) \le 90\text{ m}$.
3. **Capacity Constraint:** The sum of demand points assigned to FDH $k$ must not exceed $C_{\max}$ ($C_{\max} \in \{288, 576\}$).
4. **Optical Budget Constraint:** Total optical path attenuation from the Central Office / OLT to any subscriber ONT $\le 28\text{ dB}$.

---

## 5. Phased Execution Plan (Revised)

* **Phase 1:** Study Boundary & Road Graph Extraction (Vector PDF extraction, Georeferencing, EPSG:32189 transformation, Topological ring closure).
* **Phase 2:** Road Graph Topology (`s1_road_graph.gpkg` with node/edge topology, street widths, split intersections).
* **Phase 3:** Address/Lot Demand Point Synthesis (`s1_demand.gpkg` from 942 unit subdivision CAD lots).
* **Phase 4:** Constrained MST/FDH Clustering (`s1_pon_clusters.gpkg` via $K$-Medoids / capacitated $P$-median).
* **Phase 5:** Road-Constrained Steiner Minimal Tree Routing (`s1_fibre_network.gpkg` using pgRouting / NetworkX).
* **Phase 6:** Optical Loss Verification & WebGL Interactive Rendering (deck.gl / MapLibre).
