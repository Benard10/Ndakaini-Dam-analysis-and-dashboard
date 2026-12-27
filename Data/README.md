# Ndakaini data catalogue

Run the notebook from the project root. Keep the four Ndakaini Dam shapefile components together. The [inventory](inventory.csv) lists relative paths, types and byte sizes. The inventory includes optional local files used for image capture and older map layers. These files are excluded from Git. The CSV tables open in Excel.

| Folder | Contents |
| --- | --- |
| [Input vectors](Inputs/Vector/) | Dam margin shapefile and gazetted Aberdare forest boundary |
| [Input imagery](Inputs/Imagery/) | GEM-15 terrain, satellite context, catchment imagery and the evidence folder with CHIRPS rainfall and Hansen tree loss |
| [Input tables](Inputs/Tables/) | Climate grid and optional outlet_gauge.csv if measured releases become available |
| [Output vectors](Outputs/Layers/Vector/) | Catchment, stream network, crossing points and downstream route |
| [Raster layers](Outputs/Layers/Raster/) | Conditioned terrain, catchment mask, flow accumulation, routing grid and available MNDWI tiles |
| [Dashboard layers](Outputs/Layers/Dashboard/) | Map data, local imagery and simulated shorelines bundled in the app |
| [Output imagery](Outputs/Imagery/) | Historical charts, validation figures and forecast maps |
| [Output tables](Outputs/Tables/) | Water levels, storage, profile, flows, rainfall, tree-cover comparisons and sensitivity checks |

The [historical explorer](Outputs/Explorer/Ndakaini_Explorer.html) is a standalone map. The local archive preserves earlier runs and the notebook backup. It stays outside version control. A raw satellite refresh creates temporary logs and checkpoints under Data/Work/history. Keep these during a run to resume interrupted downloads. Section 23 updates the inventory.

[Validation tables](Outputs/Tables/Validation/) contain the historical inputs, annual coverage, input sensitivity and Monte Carlo checks. [Forecast tables](Outputs/Tables/Forecast/) include the 10,000 paths per scenario, quarterly percentiles and low-storage summaries. [Maps](Outputs/Layers/Vector/Forecast/) contain 120 median outlines and three Q1 2027 percentiles. [Forecast charts](Outputs/Imagery/Forecast/) and [notebook charts](Outputs/Imagery/Notebook/) accompany the analysis.

The selected path is saved in [a quarterly table](Outputs/Tables/Forecast/monte_carlo_example.csv) and [a shoreline layer](Outputs/Layers/Vector/Forecast/monte_carlo_example.geojson). Both contain 40 quarters. The dashboard embeds all 40 shorelines for Story and Analysis.
