# Ndakaini data catalogue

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

The notebook starts from the input folder and creates the outputs. Section 23 validates data.json, shorelines.json, hydro.json, forest.json, clear.json, region.json, forecast.json, outlook.json and evidence.json. The hosted dashboard reads these files on page load. Local backups are outside the workflow.

[Validation tables](Outputs/Notebook/Tables/Validation/) contain the historical inputs, annual coverage, input sensitivity and Monte Carlo checks. [Forecast tables](Outputs/Notebook/Tables/Forecast/) include the 10,000 paths per scenario, quarterly percentiles and low-storage summaries. [Maps](Outputs/Notebook/Layers/Vector/Forecast/) contain 120 median outlines and three Q1 2027 percentiles. [Forecast charts](Outputs/Notebook/Imagery/Forecast/) and [notebook charts](Outputs/Notebook/Imagery/Charts/) accompany the analysis.

The selected path is saved in [a quarterly table](Outputs/Notebook/Tables/Forecast/monte_carlo_example.csv) and [a shoreline layer](Outputs/Notebook/Layers/Vector/Forecast/monte_carlo_example.geojson). Both contain 40 quarters. The dashboard embeds all 40 shorelines for Story and Analysis.
