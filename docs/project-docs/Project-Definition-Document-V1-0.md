# Project Definition Document — v1.0

**Project:** Greenfield FTTH Network Optimization
**Study Area:** Barrhaven South S1 Future Neighbourhood, Ottawa
**Status:** Project definition / before data acquisition

---

## 1. Study Area

### Barrhaven South S1 — West of Greenbank

S1 is a planned future neighbourhood in Barrhaven South, identified in Ottawa's Official Plan as an urban expansion area.

The study area is approximately **130 ha (320 acres)**. The City's master-planning process covers transportation, water, sanitary, stormwater, environmental protection, parks, roads, and community design. 

### Study boundary

For the project, the **official S1 planning boundary** will be the authoritative geographic boundary.

We will **not** initially define the area ourselves using an arbitrary radius or road buffer.

---

# 2. Research Question

### Primary question

> **Given the approved master-planning geometry of Barrhaven South S1, how can a future GPON/XGS-PON FTTH network be organized and routed to serve the planned residential development while minimizing estimated network construction cost?**

This breaks into three practical questions:

1. **Demand:** Where are the future FTTH customers?
2. **Clustering:** How should those customers be grouped into PON serving areas?
3. **Routing:** Which planned road corridors should carry the fibre network?

The experiment therefore connects **community planning → demand modelling → PON clustering → road-constrained fibre routing**.

---

# 3. Inputs

For **Version 1**, we intentionally limit the inputs.

| Input                                           | Purpose                                             |
| ----------------------------------------------- | --------------------------------------------------- |
| **S1 official boundary**                        | Defines the experiment                              |
| **Approved S1 Community Design Plan**           | Provides planned land use and development structure |
| **S1 transportation/master-plan material**      | Provides the planned road network                   |
| **Residential land-use/density information**    | Defines future FTTH demand                          |
| **Relevant environmental/land-use constraints** | Prevents obviously infeasible routes                |
| **Existing surrounding road network**           | Allows the future S1 network to connect outward     |

### Explicitly deferred

We will **not** initially ingest:

* utility poles
* ducts
* manholes
* telecom infrastructure
* Civil Anchors
* ISED broadband data
* detailed construction-cost databases
* detailed existing building inventory
* construction forecasting

Those are later enhancements, not prerequisites for proving that the basic optimizer works.

The City confirms that the S1 CDP integrates low-, medium- and higher-density housing with green space, transportation corridors and other land uses, while the transportation study addresses extensions of collector and local streets. 

---

# 4. Outputs

The first version should produce four principal outputs.

### A. Demand model

```text
planned residential area
        ↓
estimated premises
        ↓
geospatial demand points
```

### B. PON serving areas

```text
residential demand
        ↓
capacity-constrained clusters
        ↓
candidate serving nodes
```

### C. Fibre route

```text
serving nodes
      +
planned road graph
      ↓
road-constrained fibre trees
```

### D. Performance/cost report

At minimum:

* estimated premises served
* number of PON serving areas
* total fibre length
* feeder fibre length
* distribution fibre length
* road length utilized
* estimated construction cost
* premises per serving area

The final output should also be exportable as GIS data for visualization.

---

# 5. Assumptions

We need a small set of explicit assumptions so the experiment remains understandable.

### Geographic assumptions

1. Fibre is routed along the **planned road network** rather than across arbitrary private land.
2. Road intersections form candidate graph nodes.
3. Residential demand is represented geographically rather than treating the whole S1 area as a single demand point.
4. Environmental/planning constraints are treated as routing constraints where appropriate.

### Network assumptions

5. Every modeled residential premise must be served.
6. PON serving areas have a defined maximum capacity.
7. Fibre routes follow the road graph.
8. The initial model represents **logical/civil routing**, not detailed optical engineering.

### Cost assumptions

9. Initially, construction cost is approximated primarily from route length and road/civil class.
10. Detailed trenching, duct occupancy, restoration, pole attachment, and construction scheduling costs are deferred.

### Data assumptions

11. The City's approved planning material is authoritative for the S1 future-development scenario.
12. Where a planned building footprint does not exist, residential land-use/density information will be used to construct a demand model.
13. Every downloaded source will retain its provenance and acquisition date.

These assumptions are deliberately conservative. We can relax them later.

---

# 6. Optimization Objective

## Primary objective

> **Minimize the estimated cost of the FTTH network required to serve all modeled residential demand in S1, subject to PON capacity and road-network constraints.**

Conceptually:

$$
\min \; C_{\text{fibre}} + C_{\text{civil}}
$$

subject to:

$$
\text{all demand points served}
$$

$$
\text{PON capacity constraints satisfied}
$$

$$
\text{routes remain on feasible road corridors}
$$

$$
\text{planning/environmental constraints respected}
$$

### Optimization sequence

We will **not** attempt to solve everything simultaneously at first.

Instead:

```text
1. Model demand
       ↓
2. Cluster demand
       ↓
3. Locate serving nodes
       ↓
4. Route fibre through road graph
       ↓
5. Calculate cost
       ↓
6. Compare alternative solutions
```

This makes the system much easier to debug and validate.

---

# 7. Phase 1–6 Execution Plan

## Phase 1 — Establish the Study Boundary

**Objective:** Obtain and validate the authoritative S1 boundary.

### Tasks

* Locate the official S1 boundary.
* Acquire it.
* Convert it to the project's standard CRS.
* Validate geometry.
* Calculate area.
* Create a simple map.

### Deliverable

```text
s1_boundary.gpkg
```

**Success criterion:** We have one unambiguous polygon defining the experiment.

---

## Phase 2 — Build the Future Road Graph

**Objective:** Turn the approved S1 transportation plan into a routable graph.

### Tasks

* Obtain planned road geometry.
* Identify road classes.
* Clean geometries.
* Split roads at intersections.
* Create graph nodes and edges.
* Add edge lengths.

### Deliverable

```text
s1_road_graph.gpkg
```

**Success criterion:** We can calculate a road-network path between two points in S1.

---

## Phase 3 — Build the Residential Demand Model

**Objective:** Convert the future land-use plan into geographically distributed FTTH demand.

### Tasks

* Identify residential land-use areas.
* Extract available density/development information.
* Estimate premises.
* Generate representative demand points.
* Associate each demand point with the nearest feasible road location.

### Deliverable

```text
s1_demand.gpkg
```

**Success criterion:** Every modeled residential area has a defensible number and geographic distribution of premises.

---

## Phase 4 — Create the PON Serving Model

**Objective:** Determine feasible PON serving areas.

### Tasks

* Define initial GPON/XGS-PON capacity assumptions.
* Cluster demand points.
* Enforce capacity constraints.
* Identify candidate FDH/splitter locations.
* Calculate serving-area statistics.

### Deliverable

```text
s1_pon_clusters.gpkg
```

**Success criterion:** Every modeled premise belongs to exactly one feasible serving area.

---

## Phase 5 — Optimize Fibre Routing

**Objective:** Connect the serving areas and demand through the planned road network.

### Tasks

* Construct candidate road graph.
* Calculate shortest-path candidates.
* Apply Steiner-tree approximation.
* Generate feeder/distribution topology.
* Calculate route lengths.
* Calculate estimated cost.

### Deliverable

```text
s1_fibre_network.gpkg
```

**Success criterion:** Every demand cluster is connected through a valid road-constrained fibre topology.

---

## Phase 6 — Evaluate and Visualize

**Objective:** Turn the optimization into a comprehensible engineering/research result.

### Tasks

Generate:

* network map
* PON clusters
* fibre routes
* statistics
* cost breakdown
* assumptions
* data provenance

Compare alternative scenarios such as:

```text
Scenario A — GPON
Scenario B — XGS-PON
Scenario C — different serving-area limits
Scenario D — different cost assumptions
```

### Deliverables

```text
s1_network.geojson
s1_metrics.json
s1_report.html
```

and eventually the WebGL visualization.

---

# The guiding principle

From this point forward, let's follow one rule:

> **We do not collect a dataset unless the current phase requires it.**

So we are **not** going to spend time figuring out ISED, utility poles, ducts, Civil Anchors, every Ottawa API, or every possible planning layer right now.

Our next task is simply:

## **Phase 1 — Find, acquire, and validate the official S1 boundary.**

Once that is complete, we move to Phase 2. This keeps the project incremental, testable, and much easier to reason about. 


