# Ndakaini data catalogue

[Illustrated processing guide](../docs/README.md) · [Rebuild the figures](../docs/README.md#rebuild-the-six-processing-figures)

Start with the [two local 2026 water-index rasters](Inputs/Imagery/mndwi/8c669d48b17d/), [saved satellite measurements](Inputs/Tables/satellite_areas_8c669d48b17d.csv) and [quarterly classification table](Outputs/Notebook/Tables/ndakaini_reservoir_timeseries_2010_2026.csv). The `Source` column identifies which input supplied each quarter. The [change map](../docs/figures/water-change.png) compares only pixels valid in both local rasters.

[Notebook outputs](Outputs/Notebook/) contain the analysis files. [Dashboard outputs](Outputs/Dashboard/) contain only the nine JSON files used by the app.

Run the notebook from the project root. Keep the four Ndakaini Dam shapefile components together. The [inventory](inventory.csv) lists relative paths, types and byte sizes. The inventory covers active inputs and outputs. The CSV tables open in Excel.

| Folder | Contents |
| --- | --- |
| [Input vectors](Inputs/Vector/) | Dam margin shapefile and gazetted Aberdare forest boundary |
| [Input imagery](Inputs/Imagery/) | GEM-15 terrain, satellite context, dashboard backgrounds and water-index rasters and the evidence folder with CHIRPS rainfall and Hansen tree loss |
| [Input tables](Inputs/Tables/) | Climate grid, satellite measurements, individual passes, scene selection areas and optional outlet_gauge.csv if measured releases become available |
| [Output vectors](Outputs/Notebook/Layers/Vector/) | Catchment, stream network, crossing points and downstream route |
| [Raster layers](Outputs/Notebook/Layers/Raster/) | Conditioned terrain, catchment mask, flow accumulation, and routing grid |
| [Dashboard layers](Outputs/Dashboard/) | Map data, local imagery and simulated shorelines read by the hosted dashboard |
| [Output imagery](Outputs/Notebook/Imagery/) | Notebook charts, validation figures and forecast maps |
| [Output tables](Outputs/Notebook/Tables/) | Water levels, storage, profile, flows, rainfall, tree-cover comparisons and sensitivity checks |

## Trace a stream from source to display

The input DTM and the finished stream lines serve different purposes. Use these files in order to investigate a missing branch or a misplaced crossing.

| Stage | Files | What to inspect |
| --- | --- | --- |
| 5.1 · Source | [GEM-15](Inputs/Imagery/gem15_dtm.tif) and [dam boundary](Inputs/Vector/) | Confirm the 15 m grid and project the polygon to EPSG:32737. |
| 5.2 · Surface | [terrain.tif](Outputs/Notebook/Layers/Raster/terrain.tif) | The lake is set to 2,041 m and missing values are interpolated. The depression-filled surface exists only during routing. |
| 5.2 · Direction | [routing.npz](Outputs/Notebook/Layers/Raster/routing.npz) | `parent` stores the downstream cell index. `lake` flags reservoir cells. |
| 5.2 · Drainage | [catchment mask](Outputs/Notebook/Layers/Raster/catchment_mask.tif) and [accumulation](Outputs/Notebook/Layers/Raster/accumulation_km2.tif) | Intersect basin land with cells draining at least 0.5 km². |
| 5.4 · Geometry | [basin](Outputs/Notebook/Layers/Vector/catchment.geojson), [streams](Outputs/Notebook/Layers/Vector/streams.geojson), [crossings](Outputs/Notebook/Layers/Vector/crossings.geojson) and [downstream route](Outputs/Notebook/Layers/Vector/downstream.geojson) | Expect 53 reaches, five inlets and one candidate outlet. GeoJSON is in longitude and latitude. |
| 5.3–5.4 · Inflow | [climate grid](Inputs/Tables/climate_grid.csv) → [monthly inflow](Outputs/Notebook/Tables/monthly_inflow.csv) → [quarterly flows](Outputs/Notebook/Tables/quarterly_flows.csv) | Weight runoff by land overlap. Do not replace missing measurements with zeros. |
| 5.4 · Display | [hydro.json](Outputs/Dashboard/hydro.json) | Compare `streams`, `points`, `down` and `flow` with their source files before rebuilding the offline dashboard. |

The [hydrology guide](../hydrology/README.md) explains the thresholds, geometry checks and land-area calculation.

## Other outputs

The notebook starts from the input folder and creates the outputs. Section 23 validates data.json, shorelines.json, hydro.json, forest.json, clear.json, region.json, forecast.json, outlook.json and evidence.json. The hosted dashboard reads these files on page load. Local backups are outside the workflow.

[Validation tables](Outputs/Notebook/Tables/Validation/) contain the historical inputs, annual coverage, input sensitivity and Monte Carlo checks. [Forecast tables](Outputs/Notebook/Tables/Forecast/) include the 10,000 paths per scenario, quarterly percentiles and low-storage summaries. [Maps](Outputs/Notebook/Layers/Vector/Forecast/) contain 120 median outlines and three Q1 2027 percentiles. [Forecast charts](Outputs/Notebook/Imagery/Forecast/) and [notebook charts](Outputs/Notebook/Imagery/Charts/) accompany the analysis.

The selected path is saved in [a quarterly table](Outputs/Notebook/Tables/Forecast/monte_carlo_example.csv) and [a shoreline layer](Outputs/Notebook/Layers/Vector/Forecast/monte_carlo_example.geojson). Both contain 40 quarters. The dashboard embeds all 40 shorelines for Story and Analysis.
