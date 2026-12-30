# How the terrain becomes a stream network

[Notebook](../Ndakaini_Dam_Water_Security_2010_2036.ipynb) · [Workflow diagram](../notebook-workflow.svg) · [Data catalogue](../Data/README.md) · [Catchment map](../Data/Outputs/Notebook/Imagery/Charts/catchment.png)

**Section 5 builds the drainage network.** Sections 11–14 plot the saved layers and check the crossings and forest overlap. The cyan lines show where the model routes runoff over the terrain. A line does not establish whether a channel carries water year-round.

Run the notebook from the project root through Section 5.4. The four function definitions are followed by a cell that runs `get_terrain()`, `get_climate_grid()`, `route_terrain()` and `make_basin_layers()` in that order. The final function also reads the quarterly reservoir table produced earlier. The JSON files beside this guide describe the terrain catalogue. The analysis writes its results under `Data/Outputs`.

## 1. Prepare the elevation grid

1. **Read the digital terrain model (DTM).** Section 5.1 reuses [gem15_dtm.tif](../Data/Inputs/Imagery/gem15_dtm.tif) when available. Otherwise it finds the GEM-15 v1.1 bare-earth asset for tile `w36sm1`. It transforms the window from 36.605° to 36.950° E and 0.920° to 0.605° S into UTM zone 37S (EPSG:32737) and reads the corresponding pixels. The saved window has 2,324 rows and 2,562 columns at 15 m spacing.
2. **Mark the reservoir.** Section 5.2 projects the [dam polygon](../Data/Inputs/Vector/) onto the same grid. It assigns 2,041 m to reservoir cells so land drainage can terminate at the water boundary. This is an assumed surface for routing. It says nothing about the submerged bed.
3. **Fill missing elevations.** Search up to 100 cells for valid neighbours and stop if any elevation is still missing. Save [terrain.tif](../Data/Outputs/Notebook/Layers/Raster/terrain.tif). The subsequent depression filling happens in memory. This distinction matters when comparing the elevation image with the flow paths.

## 2. Route each land cell to a neighbour

Start at the open edges of the raster. A priority queue visits the lowest available elevation first. Each newly reached cell records the neighbour that reached it as its parent. Raise the routing elevation to at least the parent elevation so a local pit cannot trap the path.

On the filled surface, compare each interior land cell with its eight neighbours. Divide the elevation drop by 15 m for an orthogonal move or 15√2 m for a diagonal move. Choose the steepest positive slope. Where there is no positive drop, keep the flood parent to cross the flat. [routing.npz](../Data/Outputs/Notebook/Layers/Raster/routing.npz) stores the downstream cell index in `parent` and the reservoir mask in `lake`.

Two passes over these links answer different questions.

| Pass | Calculation | Result |
| --- | --- | --- |
| Which cells drain to the reservoir? | Start with the lake marked. Visit downstream cells before their upstream neighbours. A land cell inherits the membership of its parent. | [catchment_mask.tif](../Data/Outputs/Notebook/Layers/Raster/catchment_mask.tif) contains 319,060 basin cells including water. If any basin cell touches the window edge, enlarge the DTM window. |
| How much area drains through each cell? | Start every cell at one. In reverse order, add each land cell’s count to its parent. Stop at the lake or an open edge. Multiply by 225 m² per cell. | [accumulation_km2.tif](../Data/Outputs/Notebook/Layers/Raster/accumulation_km2.tif) gives upstream area in km². This is the grid used to extract streams. |

## 3. Turn the accumulation grid into stream lines

![Source elevation, accumulation, channel mask and final reaches](../docs/figures/drainage.png)

Compare B and C to see where the 0.5 km² cut-off removes small branches. C widens the surviving cells for visibility. D shows the exported lines and five inlet points. [See the rainfall, forest and satellite processing maps](../docs/README.md).

Section 5.4 uses the downstream links to connect cells. The threshold alone produces a mask, so tracing the links is essential.

1. **Select channel cells.** Keep land inside the catchment with upstream area ≥ 0.5 km². A 15 m cell covers 0.000225 km². The first qualifying count is 2,223 cells because 2,222 cells cover only 0.49995 km². The current grid retains **5,408 channel cells**.
2. **Find reach starts.** Count how many selected cells flow directly into each selected cell. Zero marks a headwater, one continues an existing reach, and two or more mark a junction. The grid has **29 headwaters and 24 junctions**.
3. **Trace each reach.** From each start, follow the parent indices through cell centres until the next junction or lake cell. At a lake entry, replace the final coordinate with the nearest point on the dam polygon. Simplify each line with a 9 m tolerance in UTM before converting to longitude and latitude.
4. **Export [streams.geojson](../Data/Outputs/Notebook/Layers/Vector/streams.geojson).** The 29 + 24 starts yield **53 reaches**. The `area` field records upstream km² at the start of a reach. Adding the reach areas would double-count nested drainage areas.
5. **Identify inlets.** Select the last channel cell before each lake crossing, rank by upstream area and save the snapped points in [crossings.geojson](../Data/Outputs/Notebook/Layers/Vector/crossings.geojson). Five channels meet the threshold here. The code does not impose a five-inlet limit.

| Modelled inlet | Upstream land area (km²) |
| --- | ---: |
| 1 | 31.66 |
| 2 | 18.21 |
| 3 | 7.50 |
| 4 | 6.87 |
| 5 | 1.89 |

The five inlets account for **66.13 km²** when summed before rounding. Smaller drainage paths also feed the lake. The notebook checks **all 1,319 land cells that route directly into water** against the full raster land area, allowing a difference below 0.01 km². It checks that every snapped crossing lies within 0.001 m of the supplied boundary. That tolerance checks the geometry operation, not survey accuracy.

## 4. Separate the outlet from the inflows

The notebook searches lake cells whose parent leaves the basin and chooses the one nearest the wall reference at 36.8503° E, 0.8203° S. It snaps the point to the boundary, follows 230 downstream steps and simplifies the line by 8 m. The final cell must be outside the basin.

The orange dashed [downstream route](../Data/Outputs/Notebook/Layers/Vector/downstream.geojson) is a candidate path. The outlet location is unverified. Its point attribute `area = 0` is a placeholder. Measured releases require a separate `Data/Inputs/Tables/outlet_gauge.csv` with unique `Quarter` keys and nonnegative `Outflow_m3s` readings. Missing measurements remain unknown.

## 5. Calculate inflow from the contributing land

| Area | How it is obtained | Use |
| --- | --- | --- |
| 71.7885 km² | 319,060 basin cells × 0.000225 km² | Total basin including the lake. The [catchment polygon](../Data/Outputs/Notebook/Layers/Vector/catchment.geojson) is simplified by 8 m for display. |
| 68.984775 km² | 306,599 land cells × 0.000225 km² | Raster check on drainage into the lake |
| 68.9870 km² | Polygonise the basin mask and subtract the exact reservoir polygon before simplification | Area used for runoff volume and climate weights. The slight difference comes from the rasterised shoreline. |

Section 5.3 obtains monthly precipitation (`ppt`) and runoff (`q`) from [TerraClimate](../Data/Inputs/Tables/climate_grid.csv). Section 5.4 intersects each climate cell with the contributing land in UTM and divides the overlap by 68.9870 km². The weights must sum to one within 0.0001.

Multiply each depth by its weight and sum across cells. Convert weighted **runoff** to mean inflow. For example, 10 mm over 68.9870 km² gives 689,870 m³. Over 30 days that averages 0.266 m³/s. This assumes runoff reaches the reservoir within the month and omits routing delays and channel losses.

[Monthly inflow](../Data/Outputs/Notebook/Tables/monthly_inflow.csv) feeds the [quarterly flow table](../Data/Outputs/Notebook/Tables/quarterly_flows.csv). Require three complete months and divide the total volume by the actual seconds in the quarter. The supplied series ends in December 2021. Later runoff and inflow remain blank. Section 15 uses CHIRPS for a separate rainfall comparison.

## 6. Check the dashboard

[hydro.json](../Data/Outputs/Dashboard/hydro.json) packages the basin as `catch`, reaches as `streams`, crossings as `points`, the candidate outlet line as `down` and quarterly values as `flow`. Only the relief image is reprojected to Web Mercator for display. The stream animation follows the exported line coordinates. Its speed is illustrative.

In **Analysis → Layers**, enable **Streams** and **Labels**. Choose **Expand → Layers → Catchment** to inspect the divide. Compare the mapped branches with the [Section 12 figure](../Data/Outputs/Notebook/Imagery/Charts/catchment.png). After regenerating data, reload the hosted dashboard or rebuild the [offline snapshot](../dashboard/README.md#build-the-dashboard-separately).

**Sources.** GEM-15 v1.1 DTM. This dataset is produced by Google. [Source catalogue](https://storage.googleapis.com/climate-and-sustainability/gem-15_v1.1.0/stac/catalog.json) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Terrain and drainage layers are derived products. TerraClimate is accessed via Microsoft Planetary Computer. Contains modified Copernicus Sentinel data (2023).
