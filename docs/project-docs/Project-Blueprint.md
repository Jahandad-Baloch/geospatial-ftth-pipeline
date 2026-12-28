## Title
**Greenfield FTTH Network Optimization for Barrhaven South S1, Ottawa**

### Description
Develop a reproducible geospatial optimization pipeline that uses the approved master-planning geometry of Barrhaven South S1 to determine how a future GPON/XGS-PON FTTH network could serve the planned residential buildings while minimizing fibre/civil construction cost subject to realistic road and network constraints.

### Research Question
Given the planned buildings and planned road network of Barrhaven South S1, what FTTH topology and fibre routing minimize estimated construction cost while satisfying PON capacity and serving every planned building?

### Input → optimization → output relationship.
```text
PLANNED COMMUNITY
│
├── buildings / demand
├── roads
├── land use
└── constraints
        │
        ▼
CIVIL NETWORK GRAPH
        │
        ▼
FTTH OPTIMIZATION
        │
┌──────┴──────┐
▼             ▼
clustering     fibre routing
│             │
└──────┬──────┘
        ▼
PROPOSED FTTH DESIGN
```

### Objective

**Minimize estimated civil + fibre network length/cost.**

Subject to:

* every building is connected;
* fibre follows the available/planned road network;
* PON capacity constraints are respected;
* splitter/serving-area constraints are respected;
* forbidden/environmentally constrained areas are not crossed.

More realistic cost factors will be added later

### Possible Extensions

* every possible telecom technology;
* detailed optical power-budget optimization;
* every existing utility;
* detailed construction scheduling;
* 3D visualization;
* machine learning;
* national broadband comparisons.


### Study Area

**Barrhaven South S1 / Phase 3**, west of Greenbank.

The City identifies S1 as approximately **130 ha / 320 acres** and describes it as a future neighbourhood that will integrate with existing Barrhaven, industrial/logistics areas and the highway. ([Engage Ottawa][1])

The most important development is that the City's 2026 master-plan process has reached an approved stage.

The City says Council approved the master-plan studies on **July 15, 2026**, and that the approved package establishes the basis for subsequent subdivision, zoning and infrastructure approvals. ([Engage Ottawa][1])

Experiment Interpretation:
**What could the FTTH network look like if telecom planning were incorporated at this stage of community development?**

### Data Stack

We need **five data categories** initially.

| Category                                 | Purpose                         |
| ---------------------------------------- | ------------------------------- |
| **Study boundary**                       | Define S1                       |
| **Planned roads**                        | Build the civil routing graph   |
| **Buildings / planned development**      | Define FTTH demand              |
| **Land-use / constraints**               | Prevent unrealistic routes      |
| **Existing surrounding roads/buildings** | Connect S1 to the outside world |


### Data Stack Phase 2:

* utility poles
* ducts
* manholes
* telecom infrastructure
* ISED broadband
* national census data
* construction forecast
* detailed civil anchors

### Planned Community Information Source

The City describes the **Community Design Plan (CDP)** as the primary blueprint for S1 and says it integrates housing densities, green spaces, transportation corridors, commercial/industrial uses and other community elements. ([Engage Ottawa][1])

The approved master-plan package includes four particularly relevant studies:

1. **Updated Barrhaven South Urban Expansion Area Community Design Plan**
2. **Addendum to the Barrhaven South Urban Expansion Area Community Transportation Plan**
3. **Addendum to the Barrhaven South Urban Expansion Area Master Servicing Study**
4. **Phase Three Environmental Impact Study**

The City identifies these as the studies underlying the approved master plan. ([Engage Ottawa][1])

For our purposes, the first two are the most important initially.

## Execution Plan

We work through **six phases**.

### Phase 1 — Define the study area

**Goal:** Obtain one authoritative S1 boundary and verify it visually.

Deliverable:

```text
data/raw/study_area/s1_boundary.gpkg
```

Validation:

```text
CRS
area
geometry validity
bounding box
```


### Phase 2 — Build the future road graph

**Goal:** Obtain the planned/approved road network relevant to S1.

Conceptually:

```text
planned road centreline
       ↓
clean geometry
       ↓
split at intersections
       ↓
graph nodes + edges
```

Output:

```text
data/processed/roads/s1_road_graph.gpkg
```

Each edge eventually needs something like:

```text
edge_id
geometry
length_m
road_class
status
```


### Phase 3 — Build the demand model

This is the most important conceptual step.

We need to answer:

> **Where are the future FTTH customers?**

For an actual built neighbourhood, building footprints and addresses would be excellent.

For **greenfield S1**, however, we have to distinguish between:

```text
CURRENT PHYSICAL BUILDINGS
          vs.
PLANNED FUTURE BUILDINGS / RESIDENTIAL DEVELOPMENT
```

The CDP is therefore critical.

The City says S1's CDP integrates low-, medium-, and higher-density housing and other land uses. ([Engage Ottawa][1])

So our initial demand model should probably be:

```text
planned residential land use
             +
planned density
             ↓
estimated residential demand
             ↓
demand points / building proxies
```

We should **not pretend that today's building footprint dataset represents tomorrow's S1 buildings**.

That's an important research assumption.

### Phase 4 — Construct the FTTH problem

We turn geography into an optimization problem.

```text
Residential demand points
          │
          ▼
Nearest feasible road nodes
          │
          ▼
Road network graph
          │
          ▼
Candidate PON serving areas
```

Then impose capacity.

For example, conceptually:

```text
OLT
 │
 ├── feeder
 │
 ├── splitter/FDH
 │      ├── distribution fibre
 │      ├── homes
 │      └── homes
 │
 └── splitter/FDH
        ├── homes
        └── homes
```

We can choose the exact GPON/XGS-PON capacity assumptions **after** the geographic model works.

That prevents telecom parameters from contaminating the first stage.

---

### Phase 5 — Optimize routing

Now we finally use our proposed algorithms.

#### Step A — Capacity-constrained clustering

Group demand points into feasible serving areas.

For example:

```text
            S1
┌───────────┼───────────┐
│           │           │
Cluster A   Cluster B   Cluster C
│           │           │
FDH         FDH         FDH
```

#### Step B — Road-constrained routing

For each cluster:

```text
serving node
    │
    ├──── road ──── building
    │
    ├──── road ──── building
    │
    └──── road ──── building
```

#### Step C — Steiner approximation

Find a low-cost tree connecting the serving point and demand points through the road graph.

The important word is **approximation**.

We don't need an exact NP-hard Steiner Minimal Tree solver initially.

---

#### Phase 6 — Produce the result

The first useful result should be very simple:

### Map

```text
S1 boundary
planned roads
residential demand
PON clusters
feeder routes
distribution routes
```

### Metrics

For example:

| Metric                      | Result |
| --------------------------- | -----: |
| Residential demand          |      N |
| PON serving areas           |      N |
| Total road length used      |   N km |
| Feeder fibre                |   N km |
| Distribution fibre          |   N km |
| Average homes/serving area  |      N |
| Estimated construction cost |     $N |
| Fibre per premise           |    N m |


---

## Next Phase - Add Complicated Data

This part is to make the project easier to manage.

## Version 1

```text
S1 boundary
      +
planned roads
      +
planned residential demand
      ↓
FTTH topology
```

## Version 2

Add:

```text
existing roads
existing buildings
existing infrastructure
```

Here we connect the new community to the surrounding network.

## Version 3

Add:

```text
construction forecast
utility poles
ducts
manholes
civil anchors
```

Here we approach a realistic civil-engineering cost model.

## Version 4

Add:

```text
ISED broadband
demographics
sensitivity analysis
alternative technology scenarios
```

ISED becomes useful here as contextual/baseline information, rather than something we force into the first optimization.

---

### What our first experiment should NOT claim

This is important for scientific credibility.

Version 1 should **not** claim:

> "This is the actual optimal network Ottawa should build."

Instead:

> **"This experiment evaluates a reproducible methodology for optimizing a hypothetical FTTH topology using publicly available planning and geospatial data for Barrhaven South S1."**

That's a stronger research statement.

The result is a **model**, not an engineering construction drawing.

---

# 10. The project's success criterion

At the end of Phase 1–6, we should be able to answer:

> **Given the approved S1 community plan, where should FTTH serving nodes be located, which planned roads should carry fibre, how should residential demand be clustered, and what is the resulting estimated network length/cost?**

And we should be able to reproduce that answer by running:

```bash
python pipeline.py --study-area barrhaven-s1
```

Ideally producing:

```text
output/
├── demand.gpkg
├── road_graph.gpkg
├── pon_clusters.gpkg
├── fibre_routes.gpkg
├── network.geojson
├── metrics.json
└── report.html
```

---

# 11. Our immediate next step

**We do not download anything yet.**

We first establish a tiny **Project Definition Document** containing only:

```text
1. Study area
2. Research question
3. Inputs
4. Outputs
5. Assumptions
6. Optimization objective
7. Phase 1–6 execution plan
```

Then we execute **Phase 1 only**.

For Phase 1, our sole task will be:

> **Find and obtain the authoritative S1 study-area boundary, verify it, and save it as the project's canonical boundary.**

Once that is correct, we move to Phase 2.

That gives us a manageable workflow: **one study area → one question → one phase at a time**, rather than trying to solve the entire data architecture before we've produced our first useful geographic object.

[1]: https://engage.ottawa.ca/s1-barrhavensouth-phase3 "S1- Barrhaven South - West of Greenbank - Future Neighbourhood | Engage Ottawa"
