### Root-Cause Clarity: The Exact Data Journey

The pipeline to produce the clean, properly oriented inspection map (`data/cad_rotated90_inspection.png`) comprises a 3-step physical data flow:

```
[Vector PDF: S1 Barrhaven South - Draft Plan of Subdivision.pdf]
                        │
                        ▼ (Acrobat / Vector Converter)
[Raw DXF: S1 Barrhaven South - Draft Plan of Subdivision.dxf]
  - Units: Paper Inches (0.0 to 35.53 in X, -0.73 to 48.00 in Y)
  - Flattened: All linework merged to Layer "0"
                        │
                        ▼ (Scale Factor: * 25.4 [1:1000 metric scale])
[Intermediate GeoJSON: data/dxf_scaled_local_origin.geojson]
  - Units: Local Ground Meters (Scale 1:1000)
  - Orientation: Horizontal landscape (Borrisokane at bottom)
                        │
                        ▼ (+90.0° Counter-Clockwise Rotation around Origin)
[Inspection Map: data/cad_rotated90_inspection.png]
  - Orientation: Borrisokane Road along the left / vertical axis
  - Barnsdale Road along the bottom / right axis
```

---

### Step-by-Step Breakdown: Inputs, Process, and Outputs

#### Step 1: Input Vector PDF to CAD DXF Conversion
* **Input File:** `S1 Barrhaven South - Draft Plan of Subdivision.pdf` (Stantec Geomatics Ltd., Scale 1:1000).
* **The Process:** A CAD/vector converter extracts the vector paths (lines, polylines) from the PDF stream into an AutoCAD DXF file.
* **The Structural Output:**
  * Coordinates are translated into **paper layout inches** ($36'' \times 48''$ ARCH E sheet).
  * Text callouts, dimension lines, lot ticks, and street boundaries are flattened onto AutoCAD Layer `'0'`.
  * Spatial extent: $X \in [0.00, 35.53]$ inches, $Y \in [-0.73, 48.00]$ inches.

#### Step 2: Metric Ground Scaling ($1:1{,}000$) & Debris Filtering
* **Input File:** `data/drawing-files/S1 Barrhaven South - Draft Plan of Subdivision.dxf`.
* **The Process:**
  * **Scale Conversion:** The surveyor specifies `Scale 1:1000` and `Distances in Metres`. On paper, $1\text{ inch} = 25.4\text{ mm}$. Scaled at $1:1{,}000$, every paper inch corresponds exactly to:
    $$1.0\text{ inch} \times 0.0254\text{ m/in} \times 1{,}000 = \mathbf{25.4\text{ meters on the ground}}$$
    Every coordinate $(x, y)$ is multiplied by $25.4$.
  * **CAD Noise Pruning:** PDF vectorization creates thousands of sub-meter line fragments (arrowheads, text serifs, dimension ticks). Any line with ground length $< 5.0\text{ meters}$ is discarded.
* **Output Artifact:** `data/dxf_scaled_local_origin.geojson` (14,683 clean civil lines in local metric space).

#### Step 3: Conformal $+90^\circ$ CCW Orientation & Inspection Rendering
* **Input File:** `data/dxf_scaled_local_origin.geojson`.
* **The Process:**
  * **Topological Orientation:** On the Stantec PDF sheet, Borrisokane Road is drawn horizontally along the bottom margin. To orient it vertically (matching its north-south orientation in the Ottawa road network), the coordinates undergo a $+90^\circ$ counter-clockwise rotation:
    $$x_{\text{rot}} = -y_{\text{local}}, \quad y_{\text{rot}} = x_{\text{local}}$$
  * **Thresholding for Legibility:** Filter to lines $\ge 20.0\text{ m}$ so that the street corridors and major lot blocks stand out visually without dense boundary hatching.
  * **Safe Matplotlib Rendering:** Set `aspect=1.0` (equal 2D Euclidean Cartesian plane) without assigning an unprojected geographic CRS (`EPSG:4326`), eliminating the `aspect must be finite and positive` error.
* **Output Artifact:** `data/cad_rotated90_inspection.png` (High-resolution visual plot with clear grid markings and annotated corner anchors).

