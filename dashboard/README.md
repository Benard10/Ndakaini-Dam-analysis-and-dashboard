<div align="center" style="width:100%;text-align:center">
<p align="center" style="width:100%;text-align:center">
  <img src="dam.svg" width="96" height="96" alt="Ndakaini Dam logo">
</p>
<h1 align="center" style="width:100%;text-align:center">Ndakaini Dam</h1>
<p align="center" style="width:100%;text-align:center"><strong>Water storage and future water security · 2010–2036</strong></p>
<p align="center" style="width:100%;text-align:center">
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square" alt="Python 3.12">
  <img src="https://img.shields.io/badge/Jupyter-Notebook-D65D0E?style=flat-square" alt="Jupyter Notebook">
  <img src="https://img.shields.io/badge/Imagery-Landsat%20%2B%20Sentinel--2-007B83?style=flat-square" alt="Landsat and Sentinel-2 imagery">
  <img src="https://img.shields.io/badge/Monte%20Carlo-10%2C000%20runs-07598E?style=flat-square" alt="10,000 Monte Carlo runs per scenario">
</p>
<p align="center" style="width:100%;text-align:center">
  <a href="https://benard10.github.io/Ndakaini-Dam-analysis-and-dashboard/"><strong>Open the live dashboard</strong></a>
    ·  
  <a href="../Ndakaini_Dam_Water_Security_2010_2036.ipynb"><strong>Explore the notebook</strong></a>
</p>
<p align="center" style="width:100%;text-align:center">
  How much water did Ndakaini Dam hold each quarter, and how often could storage fall below 30% over the next decade? I used satellite imagery to estimate storage from 2010 to 2026, then simulated 10,000 possible paths for each of three scenarios from 2027 to 2036.
</p>
<p align="center" style="width:100%;text-align:center">
  In <strong>Story</strong>, compare the shorelines at low and high storage. In <strong>Analysis</strong>, move through the quarters to see how the water level, reservoir profile and stored volume change together.
</p>
<p align="center" style="width:100%;text-align:center">
  <a href="#using-the-dashboard">Dashboard guide</a>   ·  
  <a href="#analysis-workflow">Workflow diagram</a>   ·  
  <a href="#notebook-figures-and-maps">Step-by-step results</a>
    ·  
  <a href="../Data/README.md">Data catalogue</a>
    ·  
  <a href="#run-the-project">Run the project</a>
    ·  
  <a href="Ndakaini_Offline.html">Offline dashboard</a>
</p>
</div>

## Analysis workflow

[![Ndakaini workflow with Q3 and Q4 satellite water masks, the stream network and simulated capacity](../docs/figures/workflow.png)](../notebook-workflow.svg)

[Open the full-resolution diagram](../notebook-workflow.svg) · [View the PNG](../docs/figures/workflow.png) · [Follow all 23 steps](#notebook-figures-and-maps) · [Read the processing methods](../docs/README.md)

**Follow the two branches.** Satellite pixels provide the area used to estimate storage. Elevation cells provide the paths used to map drainage. Both appear in the dashboard. Only the quarterly storage series drives the simulation.

| Follow a result | What you can verify |
| --- | --- |
| [1–4 · Satellite classification](#satellite-results) | 20 m pixels → water area → accepted or interpolated quarter |
| [5–10 · Terrain and storage](#reservoir-results) | Drainage cells → streams and inflow, then a separate check of the bed profile and shoreline model |
| [11–15 · Catchment evidence](#catchment-results) | Inlet areas, forest overlap, rainfall weights and annual comparisons |
| [16–19 · Simulation and testing](#simulation-results) | 68 quarters → 67 transitions → 10,000 paths per scenario → historical errors |
| [20–23 · Maps and delivery](#delivery-results) | Scenario percentiles → shoreline polygons → nine dashboard files |

## Using the dashboard

The hosted dashboard reads the processed files in [Data/Outputs/Dashboard](../Data/Outputs/Dashboard/). When you open **Story**, it loads five files to present the dam’s history, catchment and future scenarios. Use the chapter controls to move through the findings.

The first time you open **Analysis**, the dashboard loads four more files. Pause playback and select a quarter to update the shoreline, reservoir profile, water level and stored volume together. Download the corresponding CSV to inspect the values behind the charts.

After rerunning the notebook, reload the hosted page once the updated files are in place. The offline HTML keeps the results from its last build.

| To explore          | What to do                                                                                                      | What to look for                                                                                                                                       |
| ------------------- | --------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Historical change   | In Story, use the arrows or chapter bars to browse chapters 1–16. Drag the divider in chapter 4.               | Compare the Q4 2017 and Q2 2024 shorelines. Some Story illustrations are fixed snapshots.                                                              |
| Future scenarios    | Select Part 2 for chapters 17–23.                                                                              | Follow Run 9,183 alongside other possible paths. The risk chart summarises all runs.                                                                   |
| Quarterly storage   | In Analysis, pause playback and select a quarter on the chart or slider.                                        | Orange circles mark filled gaps. The provisional Q4 2026 estimate uses data available on 26 December.                                                  |
| Drainage and inflow | Choose **Expand**, reopen **Layers** and select **Catchment**. Click a cyan stream or outlet. | Inspect upstream area. For Q4 2019, compare the estimated inflow of 5.94 m³/s with the [flow table](../Data/Outputs/Notebook/Tables/quarterly_flows.csv). |
| Map background      | Under **Layers**, select **Satellite only** or **Satellite + OpenFreeMap**.                   | The January 2023 image stays fixed. [Roads and place names](https://openfreemap.org/) require internet access.                                          |
| Underlying values   | Download the reservoir, flow or outlook CSV.                                                                    | The TerraClimate record ends in December 2021. Blank flow values mean unknown.                                                                         |

In **Story → Terrain**, cyan lines follow drainage derived from the 15 m terrain model. Orange dashes indicate a possible downstream route. Yellow marks the reservoir margin in the reservoir view and the drainage divide in the catchment view. The terrain-derived basin covers 71.79 km², compared with the 75 km² reported by [Nairobi Water](https://nairobiwater.co.ke/thika-dam/).

### Follow one quarter through the project

In **Analysis**, pause playback and select **Q4 2026**. The [historical table](../Data/Outputs/Notebook/Tables/ndakaini_reservoir_interpolated.csv) records an estimated water area of **1.61 km²**. The storage model converts that area to an elevation of **2,025.79 m**, a volume of **30.56 million cubic metres** and **43.7%** of capacity. The map, cross-section and statistics all use that row. The satellite background is from January 2023. The blue shoreline represents the selected quarter.

Advance one quarter to **Q1 2027**. The trend changes from yellow to cyan and the map uses the first shoreline from Run 9,183. The [selected-run table](../Data/Outputs/Notebook/Tables/Forecast/monte_carlo_example.csv) gives **2,024.53 m**, **28.21 million cubic metres** and **40.3%** full. Select **Outlook CSV** to download the 40 quarters and compare them with the notebook.

### Why the risk chart and the selected run differ

Run 9,183 illustrates how storage could change over time. I selected it because its lowest storage, final storage and typical quarterly changes were close to the medians across the 10,000 baseline simulations. The scenario selector in Analysis lets readers compare that path with the quarterly medians for Baseline, Pressure and Recovery.

Notebook section 19 asks how often storage falls below **30%**. Each point on its chart counts the share of simulations below that threshold in one quarter. The [decade summary](../Data/Outputs/Notebook/Tables/Forecast/monte_carlo_decade.csv) counts each run once if it falls below 30% at least once in the ten years.

| Scenario | Assumption                                            | Runs below 30% at least once |
| -------- | ----------------------------------------------------- | ---------------------------: |
| Baseline | Historical seasonal changes                           |                       64.78% |
| Pressure | Subtract about 0.75 million cubic metres each quarter |                       79.33% |
| Recovery | Add about 0.75 million cubic metres each quarter      |                       51.91% |

These percentages depend on the assumptions. The 30% threshold is an illustrative reference for low storage. The [validation tests](../Data/Outputs/Notebook/Tables/Validation/monte_carlo_checks.csv) extend up to three years. The one-quarter tests had a mean absolute elevation error of 2.86 m.

### Dashboard data files

The hosted page reads the first five files when Story opens. Analysis loads the other four when first selected. Keep the filenames and relative folder structure intact.

**Story startup**

| File                                                 | Contents                                                                                 |
| ---------------------------------------------------- | ---------------------------------------------------------------------------------------- |
| [data.json](../Data/Outputs/Dashboard/data.json)         | 68 historical quarters, dam boundary, cross-section, satellite background and CSV export |
| [forecast.json](../Data/Outputs/Dashboard/forecast.json) | Selected simulation, comparison paths, validation scores and risk summaries              |
| [hydro.json](../Data/Outputs/Dashboard/hydro.json)       | Drainage area, streams, crossings, terrain image, quarterly flows and flow CSV           |
| [forest.json](../Data/Outputs/Dashboard/forest.json)     | Gazetted reserve boundary and its overlap with the catchment                             |
| [evidence.json](../Data/Outputs/Dashboard/evidence.json) | Rainfall, forest loss, water-level changes and threshold comparisons                     |

**First visit to Analysis**

| File                                                     | Contents                                                            |
| -------------------------------------------------------- | ------------------------------------------------------------------- |
| [outlook.json](../Data/Outputs/Dashboard/outlook.json)       | 120 quarterly results and shoreline polygons across three scenarios |
| [shorelines.json](../Data/Outputs/Dashboard/shorelines.json) | Area-matched shoreline shapes for playback                          |
| [clear.json](../Data/Outputs/Dashboard/clear.json)           | Georeferenced close-up satellite image                              |
| [region.json](../Data/Outputs/Dashboard/region.json)         | Regional satellite mosaic                                           |

---

## How the dashboard results were calculated

> [Open the analysis notebook](../Ndakaini_Dam_Water_Security_2010_2036.ipynb) to see how satellite images became quarterly storage estimates and how those estimates informed the simulations. For an overview, [view the workflow chart](#notebook-data-processing-and-analysis).

### What I found

- **Late 2026.** Estimated storage fell from 67.3% in Q3 to 43.7% in Q4, a decline of 23.7 percentage points using the unrounded values. The provisional Q4 estimate was 30.56 million cubic metres. [Quarterly storage record](../Data/Outputs/Notebook/Tables/ndakaini_reservoir_interpolated.csv)
- **The catchment.** The terrain model mapped 71.79 km² draining towards Ndakaini. The gazetted Aberdare Forest Reserve covers 44.78 km² of that area, or 62.4%. [Catchment boundary](../Data/Outputs/Notebook/Layers/Vector/catchment.geojson) · [Forest boundary](../Data/Inputs/Vector/aberdare_source.geojson)
- **The next decade.** In the selected simulation, Run 9,183, storage reaches its lowest point of 26.4% in Q4 2035 and recovers to 53.1% a year later. The timing belongs to this particular run. [All 40 quarters](../Data/Outputs/Notebook/Tables/Forecast/monte_carlo_example.csv)

## Notebook data processing and analysis

[Open the illustrated processing guide](../docs/README.md) for the inputs, calculations, intermediate maps and checks behind all 23 sections.

### What the satellite actually recorded

![Q3 and Q4 2026 median water index beside the classified masks](../docs/figures/water-index.png)

The two left panels show the saved **quarterly median MNDWI** grids. Blue in the right panels marks pixels above 0.05. The detected water area fell from 2.1504 to 1.6112 km². Each pixel represents 400 m². The supplied run uses saved measurements for the other 66 quarters. It does not include the individual raw scene bands.

![Water lost and gained, a magnified detail, and the effect of changing the classification threshold](../docs/figures/water-change.png)

On the common valid grid, 1,349 cells changed from water to non-water and one changed in the other direction. The net loss of 1,348 pixels equals **0.5392 km²**. Eight cells valid in only one quarter were excluded from this comparison. The enlarged square shows the 800 m window with the most changes.

[Compare the pixel mask with the modelled dashboard outline](../docs/figures/shoreline.png) · [Check the original areas](../Data/Outputs/Notebook/Tables/ndakaini_reservoir_timeseries_2010_2026.csv) · [Rebuild the figures](../docs/README.md#rebuild-the-six-processing-figures)

### How the processing stages connect

The [notebook](../Ndakaini_Dam_Water_Security_2010_2036.ipynb) answers two different questions. **How much water was stored?** Satellite observations provide a quarterly water area, which the reservoir model converts to storage. **Where does water enter?** A 15 m digital terrain model (DTM) provides the drainage paths. TerraClimate runoff provides the inflow estimate. Only the storage history feeds the Monte Carlo model.

[Follow the DTM processing steps](../hydrology/README.md) · [Inspect the mapped streams](../Data/Outputs/Notebook/Layers/Vector/streams.geojson) · [Check the inlet points](../Data/Outputs/Notebook/Layers/Vector/crossings.geojson)

### How the notebook prepares and analyses the data

| Section | Processing step | Result to verify |
| --- | --- | --- |
| 1–3.1 | Project the dam margin to UTM 37S. Align Landsat (2010–2015) and Sentinel-2 (2016–2026) to a 20 m grid. Screen invalid pixels using each sensor’s quality flags. | Check that the mask covers the same reservoir footprint in both periods. |
| 2.3–2.4, 4 | Take the quarterly median water index (MNDWI) per pixel. Count pixels above 0.05 and multiply by 400 m². Require ≥95% coverage and 0.35–2.80 km² of water. Fill internal gaps of at most three quarters in Section 4. | The [quarterly record](../Data/Outputs/Notebook/Tables/ndakaini_reservoir_interpolated.csv) has 58 accepted estimates, nine interpolations and one provisional estimate. |
| 5.1–5.2 | Read the [GEM-15 DTM](../Data/Inputs/Imagery/gem15_dtm.tif), rasterise the lake at 2,041 m, fill voids and route flow across the eight neighbouring cells. | Inspect the [routing grid](../Data/Outputs/Notebook/Layers/Raster/routing.npz), [basin mask](../Data/Outputs/Notebook/Layers/Raster/catchment_mask.tif) and [upstream area](../Data/Outputs/Notebook/Layers/Raster/accumulation_km2.tif). |
| 5.4 · Streams | Keep basin land cells draining ≥0.5 km². Trace downstream from each headwater and junction. Stop at the next junction or the lake and snap lake entries to the dam margin. | 5,408 channel cells form **53 reaches and five inlets**. The separate [outlet route](../Data/Outputs/Notebook/Layers/Vector/downstream.geojson) is unverified. |
| 5.3–5.4 · Inflow | Intersect TerraClimate cells with 68.9870 km² of contributing land. Weight runoff by overlap, convert mm to m³ and divide by elapsed seconds. | Check [monthly inflow](../Data/Outputs/Notebook/Tables/monthly_inflow.csv) and [quarterly totals](../Data/Outputs/Notebook/Tables/quarterly_flows.csv). The supplied runoff record ends in 2021. |
| 6–10 | Inspect the [north–south profile](../Data/Outputs/Notebook/Tables/ndakaini_cross_section_profile.csv). Review the coverage flags and modelled storage, then compare water thresholds of 0.00, 0.05 and 0.10. | Check the sensitivity of storage to the shoreline definition. The profile below the water is modelled. |
| 11–14 | Plot the terrain and drainage network, inspect the shoreline crossings and intersect the gazetted forest boundary with the catchment. | Compare the [stream map](../Data/Outputs/Notebook/Imagery/Charts/catchment.png) with the 71.79 km² basin and 44.78 km² reserve overlap. |
| 15 | Weight CHIRPS rainfall over the basin. Compare October–November rain and prior-year tree loss with the Q3-to-Q4 water-level change. | Inspect [catchment evidence](../Data/Outputs/Notebook/Tables/catchment_evidence.csv). These associations alone cannot identify the cause of a decline. |
| 16–19 | Build [68 quarterly records](../Data/Outputs/Notebook/Tables/Validation/quarterly_history.csv). Fit the seasonal storage model using 67 changes and simulate 10,000 paths per scenario for 40 quarters. | Review [historical checks](../Data/Outputs/Notebook/Tables/Validation/monte_carlo_checks.csv) at horizons up to 12 quarters. |
| 20–22 | Convert simulated storage to water levels and shoreline polygons. Count runs crossing below 21 million m³ at least once in 2027–2036. | Compare the [40 outlines for Run 9,183](../Data/Outputs/Notebook/Layers/Vector/Forecast/monte_carlo_example.geojson) with [risk across all runs](../Data/Outputs/Notebook/Tables/Forecast/monte_carlo_decade.csv). |
| 23 | Validate the nine [dashboard files](../Data/Outputs/Dashboard/) and refresh the [inventory](../Data/inventory.csv). | Reload the hosted app to see updated data. Rebuild the standalone HTML to include those changes offline. |

### How the DTM produces the stream network

![Source terrain, contributing area, selected channel cells and extracted stream reaches](../docs/figures/drainage.png)

**Read the map from the headwaters towards the dam.** A 15 m × 15 m cell contributes 225 m². A channel begins when at least 2,223 cells drain through one location. The notebook follows downstream links from 29 headwaters and 24 junctions. Each of those 53 starting points produces one line in [streams.geojson](../Data/Outputs/Notebook/Layers/Vector/streams.geojson).

Five lines enter the reservoir. Together their upstream areas total 66.13 km². Smaller drainage paths also reach the shore, so the inflow calculation uses the full **68.99 km² of contributing land**. The **71.79 km² catchment** includes the water surface. The animated highlights show the direction of the modelled paths. Their speed does not measure discharge.

[See the routing algorithm, inlet areas, checks and worked inflow example](../hydrology/README.md)

### What to rerun when an input changes

| Change | Rerun and verify |
| --- | --- |
| New DTM window or dam margin | Rerun from the start when the margin changes. Regenerate any cached imagery and water areas tied to the old footprint. For a DTM change alone, replace the cached DTM and rerun from Section 5 through Section 23. Check that the basin stays inside the raster. |
| Different stream threshold | Edit the upstream-area test in `make_basin_layers()` and rerun Section 5.4, including its call cell. Refresh Sections 11–14 and the final checks. Reach and inlet counts can change. The full catchment and climate weights should stay the same. |
| Additional climate months | Update `climate_grid.csv` and rerun from Section 5. Check for three complete months before interpreting a new quarterly inflow. |
| Dashboard code or offline data | Follow the [dashboard build instructions](#build-the-dashboard-separately). The Pages workflow copies committed outputs. It does not run the notebook or rebuild the app. |

### Where the files go

Run the [notebook](../Ndakaini_Dam_Water_Security_2010_2036.ipynb) from top to bottom. It creates missing folders, reuses local observations and downloads missing data where a source is available. Each processing step writes its results under the same filenames.

| Folder                                           | What belongs here                                                                    |
| ------------------------------------------------ | ------------------------------------------------------------------------------------ |
| [Data/Inputs](../Data/Inputs/)                       | Source boundaries, terrain, climate grids, satellite measurements and cached imagery |
| [Data/Outputs/Notebook](../Data/Outputs/Notebook/)   | Tables, validation results, raster and vector layers, charts and maps                |
| [Data/Outputs/Dashboard](../Data/Outputs/Dashboard/) | Nine JSON files read by the hosted dashboard                                         |

Section 23 checks the dashboard files and updates the [inventory](../Data/inventory.csv). The notebook ends there. The web application and offline snapshot have a separate build process.

## Run the project

### View the latest local results

Start in the **project root**, the folder containing the notebook, `Data` and `dashboard`. If your terminal is inside `dashboard`, run `cd ..` first.

```sh
python -m http.server 8000 --bind 127.0.0.1
```

Open [the local dashboard](http://127.0.0.1:8000/) and select **Analysis**. After processing new observations, reload this page. Stop the server with Ctrl+C. The prebuilt hosted files work without Node.js.

If the dashboard shows old results, check that the address starts with `http://` and that the server is running from the project root. If a layer fails to load, open [the local data file](http://127.0.0.1:8000/Data/Outputs/Dashboard/data.json) and check the other eight filenames against the [dashboard data files](#dashboard-data-files). Story screenshots and written captions need separate review after the data changes.

### Reproduce the analysis

1. Use Python 3.12 and install the [analysis dependencies](../requirements-validation.txt) with `python -m pip install -r requirements-validation.txt`.
2. Open the [notebook](../Ndakaini_Dam_Water_Security_2010_2036.ipynb) in Jupyter or VS Code. Select the matching kernel. Check that the setup cell points to your project folder.
3. Choose **Restart Kernel and Run All**. Sections 1–15 process the historical record. Sections 16–22 simulate and validate the outlook. Section 23 verifies the dashboard exports.
4. Confirm that the last cell lists nine JSON files, then reload the local dashboard.

The supplied observations support an offline analysis. See the [notebook setup](../Ndakaini_Dam_Water_Security_2010_2036.ipynb) for optional download packages. Keep all four dam shapefile components, the Aberdare boundary and the scene selection table together with the other inputs.

### Reuse satellite inputs and recover from interrupted downloads

Section 2 checks each quarter for a local water-index raster, then for saved water areas at the original threshold, then for a matching quarterly summary. Only missing observations require a download from the [Planetary Computer catalogue](https://planetarycomputer.microsoft.com/api/stac/v1). The notebook stores new composites under `Data/Inputs/Imagery/mndwi`.

If a read fails, close any open output CSVs and rerun Section 2. Check the `Status` column before interpreting the results. After changing the pixel masks or reflectance calibration, change `IMAGE_VERSION` in Section 2.1 so earlier composites are kept separate.

<details>
<summary>Build and publish the dashboard</summary>

### Build the dashboard separately

Use Node.js 24 in the full source project after editing the web application or when you want a new offline snapshot. From the project root, run the following commands.

```sh
cd dashboard
npm ci
npm run check
npm run build
```

For a hosted-only build that preserves the existing offline snapshot, use `node build.cjs --hosted-only` instead of the last command. With Microsoft Edge installed, run `node story_test.cjs` from the dashboard folder to check Story, the timeline and controls.

Edit the [project README](../README.md) first. Run `npm run docs` inside `dashboard` to update the [dashboard README](README.md) without building the application. The build also runs this sync. Direct edits to the generated guide will be overwritten.

### Publishing on GitHub

The [Pages workflow](../.github/workflows/pages.yml) publishes the root page, hosted dashboard, Story images, compiled web modules and nine JSON files. The [offline snapshot](Ndakaini_Offline.html) stays in the repository.

1. Create an empty GitHub repository and push the project to the `main` branch.
2. In the repository, open **Settings → Pages**. Under **Build and deployment**, set **Source** to **GitHub Actions**. [GitHub Pages setup](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
3. Open **Actions → Publish Ndakaini dashboard**. If the initial push happened before Pages was enabled, select **Run workflow** on `main`. Open the published URL from the deployment summary.

For a data-only update, commit the nine processed JSON files and push to `main`. For application changes, build separately and commit the generated pages and web modules. The workflow publishes the committed files.

### Files to keep during cleanup

Keep the five `dashboard/story-*.jpg` images, the HTML files, `dashboard/web/` and all nine dashboard JSON files. The app needs them at runtime or during publishing. Keep `dashboard/capture-assets/` for rebuilding the story imagery and `Data/Inputs/` for offline reproduction. The routing grids under `Data/Outputs/Notebook/Layers/Raster/` are analysis outputs used to trace streams.

Dashboard tests regenerate `check*.jpg`, `future*.jpg`, `profile-*.png` and `animated-streams.jpg` in the dashboard folder. Those previews and Python bytecode caches can be removed after review. Keep personal archives and backups separate from the active data inventory.

</details>

<details>
<summary>Dashboard source files and project structure</summary>

## Dashboard and project files

The [dashboard folder](./) contains the application source, the hosted files and an offline snapshot. Paths below are relative to the project root.

| File or folder                                                                                     | Purpose                                                               |
| -------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------- |
| [main.ts](main.ts) and [story.ts](story.ts)                                      | Start Story, display catchment statistics and load Analysis on demand |
| [app.ts](app.ts) and [charts.ts](charts.ts)                                      | Connect the timeline, map, profiles, charts and CSV exports           |
| [currents.ts](currents.ts) and [waves.ts](waves.ts)                              | Animate streams and the reservoir surface                             |
| [index.html](index.html), [theme.css](theme.css) and [dam.svg](dam.svg) | Provide the source template, styling and logo                         |
| [build.cjs](build.cjs)                                                                    | Compile the hosted and offline versions from the source               |
| [Hosted page](Ndakaini_Dashboard.html) and [web modules](web/)                   | Load the processed data over HTTP                                     |
| [Offline snapshot](Ndakaini_Offline.html)                                                 | Open a self-contained copy of the results captured at build time      |
| [README sync](sync-readme.cjs)                                                            | Generate the dashboard guide with paths relative to its folder        |

</details>

## Processing methods and validation

<details>
<summary>Water masks, storage equations, terrain and flow calculations</summary>

### Satellite water area | Notebook sections 1–4

The workflow uses UTM zone 37S (EPSG:32737) for metric calculations. Area in square kilometres is projected polygon area in m² divided by 1,000,000. The boundary comparison is 100 × polygon area / 2.80. Landsat covers 2010–2015 and Sentinel-2 covers 2016–2026. Both use a 20 m comparison grid. Resampling Landsat does not create finer observations.

| Step                                       | Formula and decision                                                                                                                                                                                                                              |
| ------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Surface reflectance                        | For positive digital number DN, ρ = max(0, scale × DN + offset). Asset metadata takes precedence. Landsat defaults to 0.0000275 × DN − 0.2. Sentinel defaults to 0.0001 × DN, minus 0.1 from processing baseline 04.00 onward.               |
| Valid observations                         | Landsat requires (QA_PIXEL & 63) = 0. Sentinel retains SCL classes 4, 5, 6 and 7. Only valid observations inside the reservoir count.                                                                                                             |
| Modified normalized difference water index | MNDWI = (G − S) / (G + S), with green reflectance G and shortwave infrared S (SWIR1). Require G + S > 0 and absolute index ≤ 1.                                                                                                                 |
| Quarterly composite                        | For each pixel take the median of its valid scene indices. Coverage = pixels with a valid median / pixels inside the mask.                                                                                                                        |
| Open water area                            | A(t) = count(median MNDWI > t) × 20² / 1,000,000 km². Use t = 0.05. Also calculate 0.00 and 0.10 for sensitivity.                                                                                                                              |
| Acceptance                                 | Require coverage ≥ 0.95 and 0.35 ≤ A ≤ 2.80 km². The raw area is retained for rejected quarters but is excluded from the storage calculation.                                                                                                 |
| Gap filling                                | For k consecutive missing quarters bounded by accepted areas A₀ and A₁, Aⱼ = A₀ + j(A₁ − A₀)/(k + 1), j = 1…k. Only fill complete gaps of at most three quarters. Never extrapolate. Recalculate all modeled quantities from filled area. |

### Area, elevation and storage | Notebook sections 2, 4 and 8

The engineering anchors are 2.80 km², 70 million m³ (MCM), 2,041 m full supply and 63 m maximum wall depth. The bed elevation assumption is 2,041 − 63 = 1,978 m. Use the dimensionless ratio r = A / 2.80.

| Quantity                             | Formula                          |
| ------------------------------------ | -------------------------------- |
| Wall depth in metres                 | h = 63 × √r                    |
| Surface elevation in metres          | E = 1,978 + h                    |
| Storage in MCM                       | V = 70 × r^1.5                  |
| Percentage capacity                  | C = 100 × V / 70                |
| Storage deficit in percentage points | D = 100 − C                     |
| Inverse elevation                    | E = 1,978 + 63 × (V / 70)^(1/3) |
| Capacity from elevation              | C = 100 × ((E − 1,978) / 63)³ |

For example, 47.5% implies 33.25 MCM and 2,027.16 m. A level of 2,021 m implies 31.8%. These are separate scenarios. A surveyed storage curve would be needed to calibrate these estimates.

### Cross-section and footprint | Sections 6, 8 and 10

The transect runs from (36.8465, −0.8120) to (36.8465, −0.8265). The notebook samples the conditioned DTM at intervals of L / ceil(L / 15) metres, adding the two banks and channel midpoint. L is projected transect length. For distance x along the longest reservoir crossing with left and right distances a and b, the assumed V-shaped channel is

    bed(x) = 1978 + 63 × |2x − a − b| / (b − a)
    water depth(x) = max(0, E − bed(x)) within the channel

Outside the crossing the profile uses the DTM. The flat 2,041 m routing surface inside the mask is imposed. The DTM cannot recover submerged terrain.

The map finds an inward buffer distance d by bisection over 0–700 m so area(buffer(boundary, −d)) ≈ A × 1,000,000 m². The dashboard checks the area before simplification to within 0.0001 km². This preserves the modeled area approximately. It does not establish where the shoreline actually lay.

### Terrain, drainage and streams | Sections 5 and 11–12

[Google GEM-15 v1.1](https://developers.google.com/earth-engine/datasets/catalog/projects_climate-and-sustainability_assets_gem-15_v1_1) · **This dataset is produced by Google** · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The modified terrain, drainage and relief derive from the bare-earth dtm asset. The [static STAC catalog](https://storage.googleapis.com/climate-and-sustainability/gem-15_v1.1.0/stac/catalog.json) leads to m10_p30 and item w36sm1. Section 5.1 keeps the original elevation window in `Data/Inputs/Imagery/gem15_dtm.tif` separately from the conditioned routing surface. Elevations are in metres relative to EGM2008. The 15 m grid spacing does not establish the accuracy of the catchment boundary. Valid fraction = finite DTM cells / total cells.

1. Rasterize the reservoir on the 15 m grid. Assign water cells 2,041 m and interpolate remaining voids within 100 cells. Save this conditioned surface as Data/Outputs/Notebook/Layers/Raster/terrain.tif. Priority flooding starts at open edges. For newly reached cell j from parent i, filled elevation Fⱼ = max(zⱼ, Fᵢ).
2. Select the neighbour with greatest positive descent (Fᵢ − Fⱼ) / distance. Distance is 15 m for cardinal neighbours and 15√2 m diagonally. The code divides by 1 or √2 because the common factor 15 cancels. Flats retain flood parents. A land cell contributes when its route first reaches the reservoir.
3. Accumulation Nᵢ = 1 + sum of upstream neighbour counts. Upstream area = Nᵢ × 225 / 1,000,000 km². A stream starts at ≥ 0.5 km², equivalent to ≥ 2,223 cells. Trace between headwaters, junctions and the lake. Simplify lines by 9 m and snap terminal points to the nearest supplied polygon boundary. Stream width encodes contributing area, not discharge.
4. Basin area = mask cells × 0.000225 km² = 71.7885 km². Contributing land = area of the raster-derived basin polygon excluding the exact reservoir polygon = 68.9870 km². The shapefile and rasterized boundary differ slightly. Include minor drainage below the stream threshold in this area.
5. Among exits that do not return to the reservoir, select the point nearest the wall reference (36.8503, −0.8203). Snap to the shoreline and follow 230 downstream cells. The chosen point is about 157 m from the reference. Verify the actual spillway location before operational use.

For display only, Section 5.4 reprojects the conditioned terrain to Web Mercator. It calculates gradients gₓ and gᵧ with nominal spacing 15 m, brightness B = clip(72 + 0.032(z − 2050) + 145(gₓ + gᵧ), 24, 200), and RGB = clip(B × [0.82, 0.99, 1.06], 0, 255). Routing stays on the UTM grid. The optional satellite overlay uses a fixed Sentinel-2 image from 28 January 2023. Contains modified Copernicus Sentinel data (2023).

### Rainfall, inflow and stress | Sections 5 and 13

For each TerraClimate cell, measure its overlap with contributing land in UTM zone 37S. Divide that area by the total contributing land area S = 68.9870 km². The weights should sum to one. Multiply each monthly depth by its weight and sum across cells. This excludes direct rainfall on reservoir water.

For runoff R mm, 1 mm over 1 km² equals 1,000 m³. Runoff volume = R × S × 1,000 m³. Mean inflow Q = R × S × 1,000 / (days × 86,400) m³/s. Sum three complete monthly rainfall and runoff depths for a quarter. Use total calendar days, including leap days. Assume runoff arrives within its month. This omits channel losses, transfers and routing delays.

Runoff anomaly = 100 × (quarter runoff / mean runoff for the same calendar quarter in 2010–2021 − 1). Negative values indicate below-average runoff. Storage deficit and runoff anomaly are supply indicators. Neither measures demand relative to supply.

**Measured outflow** is imported only from Data/Inputs/Tables/outlet_gauge.csv with unique Quarter keys such as 2019Q4 and nonnegative Outflow_m3s values in m³/s. The downstream route supplies no flow rate. The notebook does not infer releases from changes in storage.

### Summaries and processing controls

- For n valid values, mean = Σx / n and sample standard deviation = √(Σ(x − mean)² / (n − 1)). Descriptive summaries report counts, minima, maxima, median and quartiles. Notebook annual capacity summaries exclude missing and rejected quarters. The dashboard includes flagged interpolations in its four-quarter annual means and extrema.
- KPI change = current quarter − previous quarter. Capacity change uses percentage points. The first quarter has no change value.
- The notebook processes up to four quarters concurrently. Transient read failures retry after 5, 10 and 20 seconds. Check the observation status and coverage before interpreting any revised series.

</details>

<details>
<summary>Boundary and basemap sources</summary>

## Aberdare forest boundary

Open **Story** for the regional forest and terrain screenshots. In **Analysis → Layers**, enable **Aberdare Forest Reserve** to show the green boundary. The [Kenya Gazetted Forest Dataset](https://www.arcgis.com/home/item.html?id=1840df8b60aa4b7c8ee553e9c19dd205) credits Kenya Forest Service via RCMRD. The three ABERDARES features (124, 142, 145) are saved in Data/Inputs/Vector/aberdare_source.geojson. Run Section 14 to regenerate Data/Outputs/Dashboard/forest.json. In EPSG:32737, overlap = area(union of gazetted polygons intersected with the modeled catchment), approximately 44.78 km². The share is 100 × overlap / catchment area, approximately 62.4%. Calculations precede 8 m display simplification. This is a mapped designation, not measured tree cover, the whole mountain range or a legal survey. The overview uses a regional Sentinel-2 mosaic.

## Open satellite basemaps

The regional story frame includes all three reserve polygons and the dam. The regional overview uses a downsampled [ESA WorldCover 2021 Sentinel-2 RGBNIR composite](https://esa-worldcover.org/en/data-access) from the ESA WorldCover project, CC BY 4.0. Contains modified Copernicus Sentinel data (2021, 2023). The close-up uses the 28 January 2023 scene on the original 10 m grid with a local contrast stretch and WebP encoding. These display changes do not modify the hydrological inputs. Section 23 exports clear.json and region.json from the cached images.

</details>

## 15 · Investigating the fall in water level

The provisional 2026 Q4 composite places the reservoir 7.42 m below Q3, with 16.56 million cubic metres less water. The model estimates a change between two satellite composites. It cannot measure the amount withdrawn between two dates. October–November was drier than normal and Nairobi Water reported more water leaving than entering. Both observations are consistent with falling storage. The available evidence cannot separate their contributions or assign a fraction to timber harvesting.

<details>
<summary>Reproduce the evidence analysis and inspect the sensitivity tests</summary>

### Prepare the evidence files

Run the notebook through Section 15 to regenerate the evidence chart and [evidence.json](../Data/Outputs/Dashboard/evidence.json). Continue through Section 23 to check all nine files together.

The analysis reads Data/Outputs/Notebook/Tables/ndakaini_reservoir_interpolated.csv, Data/Outputs/Notebook/Layers/Vector/catchment.geojson and Data/Inputs/Vector/aberdare_source.geojson. Run Section 15 to retrieve missing files only. The downloader reads a window around 36.68–36.88° E and 0.85–0.65° S with extra edge pixels. It retains the source grid, georeferencing and URL in each GeoTIFF under Data/Inputs/Imagery/evidence. The archive contains 72 monthly rainfall windows and one loss-year window. Keep this snapshot for reproducibility because source products can be revised.

### Rainfall over the drainage area

I used [CHIRPS v3 monthly precipitation](https://www.chc.ucsb.edu/data/chirps3) at 0.05° resolution. October and November are complete in all study years. I omitted December from every year to keep the comparison consistent. These totals do not describe the whole quarter or the full short rains.

1. Transform the grid polygons and drainage boundary B to WGS 84 / UTM zone 37S (EPSG 32737). For each cell i calculate wᵢ = area(cellᵢ ∩ B) / area(B). Ten cells contribute. Check that the weights sum to one within 0.000001, that grids align and that all values are valid.
2. Calculate Pᵧ = Σᵢ wᵢ (Octoberᵢᵧ + Novemberᵢᵧ) in mm. The 1991–2020 normal P̄ = Σ Pᵧ / 30 over those years. Anomaly (%) = 100 × (Pᵧ / P̄ − 1).
3. In 2026, 184.59 + 261.84 = 446.43 mm against 576.01 mm, a 22.5% deficit. In 2025 the total was lower at 377.59 mm, yet the modelled fall was only 1.57 m. Rainfall alone cannot explain the contrast. Gridded rainfall cannot resolve every ridge or represent measured inflow.

### Forest disturbance and catchment boundaries

I intersected the gazetted reserve with the terrain-derived catchment. The overlap covers 44.78 / 71.79 × 100 ≈ 62.4% of the drainage area. The legal boundary does not measure actual canopy cover.

For each year y from 2010 through 2025, I selected [Hansen Global Forest Change v1.13](https://developers.google.com/earth-engine/datasets/catalog/UMD_hansen_global_forest_change_2025_v1_13) pixels with lossyear = y − 2000 and centres inside the target polygon. For each latitude row I calculated the absolute geodesic area of a pixel on the WGS84 ellipsoid. Annual loss (ha) = Σ selected pixel areas (m²) / 10,000. The reserve mask must lie within the basin mask. Its raster area must agree with the polygon area within 0.1 km².

The reserve accounts for 110.00 ha of the 289.31 ha detected across the basin. The largest reserve loss was 28.92 ha in 2014. Each pixel records one stand-replacement event. The measure excludes regrowth and cannot distinguish harvesting, fires or other causes. The 2026 value is missing. [Kimakia tender records](https://ppra.go.ke/?mdocs-file=15660#page=3) and the [December court decision](https://citizen.digital/article/court-lifts-aberdare-forest-logging-ban-sets-strict-conditions-n395725) cannot establish dates or areas actually cleared within this catchment. The December decision followed the [November supply warning](https://www.kbc.co.ke/water-rationing-in-nairobi-and-environs-over-low-water-levels-at-ndakaini/).

[Njoroge and colleagues](https://jsre.jkuat.ac.ke/index.php/jsre/article/download/190/146/1854#page=14) studied historical streamflow at upstream gauge 4CB05 over 1950–2018. Their estimated 54% land-use and land-cover contribution and 46% climate contribution concern a historical change in a smaller drainage area. Neither percentage estimates the effect of logging on 2026 reservoir storage. [Research in Kenya’s Mau forests](https://www.sciencedirect.com/science/article/pii/S016719871730185X) provides context for soil infiltration. Local measurements would be needed to quantify that process here.

### Quarterly comparison and sensitivity

For each year, ΔH = H₄ − H₃ and ΔV = V₄ − V₃. Capacity change in percentage points = 100 × ΔV / 70 with volumes in million m³. Count years with ΔH < 0 and divide by eligible pairs. Thirteen of 17 declined, including 11 of 14 after excluding interpolated endpoints in 2012, 2016 and 2021. The 2026 change was −23.65 percentage points. The 2015 decline was larger at about −28.84 points. Compare 2026 with the median of the preceding 16 Q4 percentages (59.30%). Six earlier Q4 estimates were lower. For dated observations, the comparison gap is modelled quarterly percentage minus reported percentage. Their timing differs, so this gap includes timing and model error.

For t = 0, 0.05 and 0.10 use the saved water areas for the same two quarters. Aₜ = count(median MNDWI > t) × 400 / 1,000,000 km² on the 20 m grid. Set r = Aₜ / 2.8, H = 1978 + 63√r metres and V = 70r^1.5 million m³. Subtract Q3 from Q4 separately at each threshold.

| Threshold | ΔH (m) | ΔV (million m³) |
| --------- | ------: | ----------------: |
| 0.00      |  −7.23 |           −16.71 |
| 0.05      |  −7.42 |           −16.56 |
| 0.10      |  −7.90 |           −16.86 |

The direction persists across thresholds. This range tests the shoreline definition only. It provides no confidence interval or independent check of bathymetry.

### Historical association tests

Spearman ρ = Pearson correlation of average ranks of Pᵧ and ΔHᵧ. It was −0.159 across 17 years, −0.134 for the 14 pairs without interpolation and −0.159 for the 13 such pairs ending in 2025.

For the two-predictor comparison I paired rainfall with reserve loss from the preceding year. This lag avoids using future observations and permits a 2026 comparison with 2025 loss. It does not establish the time taken for hydrological effects. The first year lacks a prior loss value. After also excluding interpolated pairs, 13 years remain.

For predictor X and the other predictor Z, set D = [1, rank(Z)]. Fit least squares separately to rank(X) and rank(ΔH). For each ranked vector u, calculate residual e = u − D × least_squares(D,u). The partial rank correlation is corr(eₓ,eΔH). Exchange X and Z and repeat. Omit each year in turn, rerank and refit. The minimum and maximum show dependence on individual years.

| Predictor                  | Partial correlation | Leave-one-year-out range |
| -------------------------- | ------------------: | -----------------------: |
| October–November rainfall |             −0.120 |        −0.381 to +0.062 |
| Prior reserve loss         |             −0.073 |        −0.238 to +0.183 |

Both signs are unstable. The tests do not control for starting storage, abstraction, transfers, preceding soil moisture or serial dependence. They cannot identify causal shares.

### Water balance and Nairobi demand

Over a common period, ΔS = river inflow + direct rainfall on water + net transfers + net groundwater − withdrawals − spill − evaporation. Use consistent volumes and avoid counting transfers already measured in river flow. For a water depth in mm over water area in km², volume in million m³ = depth × area / 1,000.

The [December briefing](https://peopledaily.digital/insights/nairobi-water-shortage-why-ongoing-rain-in-the-capital-isnt-filling-ndakaini-dam) gave figures of 1.9 entering and 3.9 leaving. Only if both represent simultaneous m³/s held constant for d days does the two-flow contribution equal (1.9 − 3.9) × 86,400 × d / 1,000,000. For 1, 30 and 90 days this gives −0.1728, −5.184 and −15.552 million m³. Neither units nor persistence are confirmed. These illustrations do not enter the measured outflow series or validate the quarterly change.

The citywide supply gap is demand minus supply, 950 − 710 = 240 million litres per day, or 100 × 240 / 950 = 25.3% of demand. This citywide figure cannot be used as the dam’s withdrawal rate. A full attribution requires dated harvest polygons, daily river and transfer gauges, withdrawal and spill records, local rainfall and a surveyed stage–storage curve.

### Generated files

- [Annual rainfall](../Data/Outputs/Notebook/Tables/rainfall_oct_nov.csv) and [joined evidence](../Data/Outputs/Notebook/Tables/catchment_evidence.csv) retain the interpolation flag and missing forest year in the joined table.
- [Threshold results](../Data/Outputs/Notebook/Tables/threshold_check.csv) and [conditional flow scenarios](../Data/Outputs/Notebook/Tables/flow_scenario.csv) keep model sensitivity separate from operational evidence.
- [Notebook figure](../Data/Outputs/Notebook/Imagery/Validation/catchment_evidence.png) and [dashboard data](../Data/Outputs/Dashboard/evidence.json) are regenerated by notebook Section 15. Reload the hosted page after processing. Recheck the narrative values whenever the input snapshot changes.

### Published readings and estimates

Story chapter 10 compares individual reports with October–December estimates. The [comparison table](../Data/Outputs/Notebook/Tables/reported_storage_comparison.csv) is generated by notebook section 8. Gap in percentage points = reported percentage − estimated capacity percentage. The 2017 value was the December peak, the 2025 figure was approximate and the 2026 estimate was provisional. The 2026 report quotes 46.78% and 32.74 million cubic metres. The quoted volume corresponds to 46.77% of 70 million cubic metres. The chart uses the reported percentage. The volume gap is 32.74 − 30.5552 ≈ 2.18 million cubic metres.

### Individual satellite passes near the reported readings

The [scene comparison](../Data/Outputs/Notebook/Imagery/Validation/satellite_ground_check.png) and [42-pass table](../Data/Outputs/Notebook/Tables/Validation/satellite_ground_check.csv) are a diagnostic of the existing quarterly estimates. Section 8 uses saved passes. If missing, it reads Sentinel-2 L2A scenes from Microsoft Planetary Computer for October–December 2019 and 1 October–26 December 2026. Each pass uses the original 20 m grid, scene classes 4–7, and water index threshold 0.05. The CSV reports detected area even for partial scenes. The capacity column is populated only at 95% or better usable coverage.

The graph shows passes with at least 70% coverage to illustrate the effect of missing pixels. The upper end of each vertical line assumes all missing pixels are water. It equals detected area + 2.8048 × (1 − usable fraction) km², using the 7,012 cells in the raster mask. This is a missing-pixel sensitivity check. The red diamond converts reported storage to an implied area using 2.8 × (reported percentage / 100)^(2/3). The resulting area depends on the assumed reservoir shape.

The 10 December 2019 pass had zero usable pixels. On 15 December the detected area was 2.2856 km² with 91.8% coverage. Even assigning all missing pixels to water gives 2.5156 km², below the 2.6895 km² implied by the 11 December reading. The two dates differ. On 20 December 2026 the usable area was only 37.9%. The 13 December pass gave 44.51% storage at 99.3% coverage. The 1 October 2026 pass warrants review because the water index detected 0.196 km² while Sentinel-2 scene class 6 covered 2.0456 km². These classification methods can disagree even when coverage is high.

### Sensitivity to individual scenes

The [2026 scene sensitivity table](../Data/Outputs/Notebook/Tables/Validation/quarterly_scene_sensitivity.csv) records three runs of the original Q4 calculation. I recalculated the pixelwise median MNDWI with the same mask and threshold of 0.05. All 24 scenes gave 1.6112 km² and 43.65% storage. Excluding 1 October gave 1.6372 km² and 44.71%. Excluding both 1 October and 18 December gave 1.6492 km² and 45.20%. The change in percentage points equals each alternative result minus the all-scene result. The historical series and simulation use the complete quarter. The alternatives show how sensitive the estimate is to individual scenes.

</details>

## 16 · Historical inputs for Monte Carlo simulation

Run the notebook from the project root with Python 3.12 and the packages in requirements-validation.txt. Sections 16–23 run the simulation, validate it and export dashboard data. The historical reconstruction reads the complete quarterly storage series and the original satellite estimates, monthly_inflow.csv, quarterly_flows.csv and catchment_evidence.csv. The code checks calendar continuity and verifies the quarterly rainfall and runoff totals.

### Reconstructing storage and inflow

Monthly inflow proxy (million m³) = mean flow (m³/s) × days in month × 86,400 / 1,000,000. Sum rainfall, runoff and proxy volumes separately for each complete three-month period. Retain missing values after 2021. Join annual reserve loss by calendar year minus one. Of 68 quarters, nine had insufficient coverage and 2026 Q4 was provisional. All 68 quarterly storage values enter the simulation, with 58 accepted estimates available for validation. The 67 adjacent changes include 47 with complete runoff estimates. No gauge releases were supplied. The monthly proxy cannot reconstruct independent monthly water levels.

For quarter t, ΔVₜ = Vₜ − Vₜ₋₁ and unresolved volume Uₜ = ΔVₜ − proxy inflowₜ. U combines net transfers, rain on water, evaporation, releases, withdrawals, groundwater, spill and measurement errors. The timing of satellite composites differs from end-of-quarter readings. U is not an abstraction series.

## 17–19 · Simulation and historical checks

The method follows the principle of repeated random sampling described in the [Numiqo Monte Carlo tutorial](https://numiqo.com/tutorial/monte-carlo-simulation). I used the historical storage record to define the distribution of changes and retained the season of each sampled quarter. The fitted model describes net changes in storage. Future climate, withdrawals, transfers, population and infrastructure effects remain unmeasured.

For each of the 67 adjacent pairs, let x be starting storage and y be ending storage in million cubic metres. Group by the ending calendar quarter q. The seasonal means are x̄q and ȳq. Estimate persistence as φ = clip(Σ(x − x̄q)(y − ȳq) / Σ(x − x̄q)², 0, 0.99). The seasonal intercept is aᵩ = ȳq − φx̄q. Each historical deviation is e = y − aᵩ − φx. The fitted φ is 0.7259 and the sample standard deviation σ of e is 7.5267 million cubic metres. The quarter pools contain 16, 17, 17 and 17 deviations respectively.

Start at the provisional Q4 2026 storage of 30.5552 million cubic metres. For each of 10,000 paths, sample the first deviation uniformly from the Q1 pool. In later quarters continue to the next historical pair with probability 0.75 when it is available. Otherwise sample uniformly from the pool for that calendar quarter. The filled series allows a sequence to continue across interpolated quarters. The continuation probability is an assumption. The generator uses NumPy default_rng with seed 2036.

For each step calculate Vₜ = clip(aᵩ + φVₜ₋₁ + eₜ + cσ, 0, 70). Baseline uses c = 0, Pressure uses −0.1 and Recovery uses +0.1. All cases use identical draws. The adjustment of ±0.7527 million cubic metres per quarter tests the effect of a sustained difference in net storage. It is an illustrative assumption. The reservoir's previous storage carries into each new quarter.

For each quarter and scenario, calculate the 5th, 25th, 50th, 75th and 95th percentiles across paths. The middle 50% spans P25–P75 and the middle 90% spans P05–P95. The median line joins separate quarterly medians. Each individual simulation can follow a different trajectory.

Historical checks start at Q4 2017. Fit using all quarters through each accepted origin, including internal gaps filled by that date and simulate up to 12 quarters ahead with seed 2036 plus the zero-based origin index. Score only eligible targets. For error e = simulated median elevation minus satellite elevation, MAE = mean(|e|) and RMSE = √mean(e²). Coverage is the percentage of satellite estimates within P05–P95.

| Horizon     | Tests | MAE (m) | RMSE (m) | Coverage |
| ----------- | ----: | ------: | -------: | -------: |
| 1 quarter   |    33 |    2.86 |     3.74 |    84.8% |
| 4 quarters  |    30 |    4.52 |     5.46 |    83.3% |
| 8 quarters  |    26 |    3.59 |     4.00 |    96.2% |
| 12 quarters |    22 |    3.66 |     4.26 |    95.5% |

The one-quarter range covered 28 of 33 estimates. The bands may understate uncertainty. Tests overlap and extend only three years ahead. The ten-year results depend on the historical sampling and scenario assumptions.

## 20–23 · Water levels, maps and low-storage frequency

For storage V, calculate d = (V / 70)^(1/3), elevation H = 1978 + 63d metres, area A = 2.8d² km² and capacity C = 100V / 70 percent. Calculate percentiles separately for each measure. For the map, contract the dam outline in EPSG 32737 by a distance between 0 and 700 m using 22 bisection steps. Check that the polygon area matches the target within 0.0001 km². Export in EPSG 4326. The shoreline is illustrative and depends on assumed reservoir geometry. The background is the 28 January 2023 Sentinel-2 image.

The 30% reference corresponds to 21 million cubic metres. For a quarter, count paths where V < 21 and divide by 10,000. For a year or decade, count each path once if its minimum falls below 21 during the period. Multiply by 100 for a percentage. Annual minimum and maximum storage summaries take the median across individual path minima and maxima. These are conditional simulation frequencies. The threshold is a research choice.

The baseline median for Q1 2027 is 2,028.82 m and 52.5% full. For Q4 2036 the baseline median is 53.0%, with the middle 90% spanning 25.8–74.4%. Across the decade the share of paths below 30% at least once was 64.78% for Baseline, 79.33% for Pressure and 51.91% for Recovery.

I repeated the simulation with the 51 accepted pairs and the same provisional starting level, seed and sampling rules. The baseline share fell to 32.66%. The sensitivity comparison captures the combined effect of filling gaps and including Q4 2026 in the historical sample. It cannot isolate either effect. [Annual input coverage](../Data/Outputs/Notebook/Tables/Validation/monte_carlo_input_years.csv) · [Input sensitivity](../Data/Outputs/Notebook/Tables/Validation/monte_carlo_input_sensitivity.csv)

The Story uses chapters 17–23 for the outlook. Chapter 20 shows the four quarters of 2027. Chapter 21 follows the selected run through all 40 quarters. Chapter 22 compares its low point in late 2035 with late 2036. Analysis shows the historical record in yellow and the simulation in cyan. Analysis defaults to run 9,183. The map, profile, statistics and CSV follow the same 40 quarters. Baseline, Pressure and Recovery show quarterly medians and percentile bands. The pink overlay marks the Q1 2027 shoreline for the selected outlook.

- [Quarterly summaries](../Data/Outputs/Notebook/Tables/Forecast/monte_carlo_quarters.csv) · [Annual summaries](../Data/Outputs/Notebook/Tables/Forecast/monte_carlo_annual.csv) · [Decade summary](../Data/Outputs/Notebook/Tables/Forecast/monte_carlo_decade.csv)
- [Simulation paths](../Data/Outputs/Notebook/Tables/Forecast/monte_carlo_paths.npz) · [Historical checks](../Data/Outputs/Notebook/Tables/Validation/monte_carlo_checks.csv) · [Individual historical tests](../Data/Outputs/Notebook/Tables/Validation/monte_carlo_hindcasts.csv)
- [12-run comparison](../Data/Outputs/Notebook/Imagery/Forecast/monte_carlo_comparison.png) · [Run 9,183 chart](../Data/Outputs/Notebook/Imagery/Forecast/monte_carlo_selected_run.png) · [Low-storage chart](../Data/Outputs/Notebook/Imagery/Forecast/monte_carlo_risk.png) · [Q1 map](../Data/Outputs/Notebook/Imagery/Forecast/monte_carlo_2027Q1.png)
- [Median outlines](../Data/Outputs/Notebook/Layers/Vector/Forecast/monte_carlo_medians.geojson) · [Q1 outlines](../Data/Outputs/Notebook/Layers/Vector/Forecast/monte_carlo_2027Q1.geojson)

Chapter 17 shows one complete baseline simulation. Its minimum storage, final storage and mean absolute change between consecutive quarters minimise the sum of squared differences from the respective medians of these three measures across all runs. The example is run 9,183 with seed 2036. Chapter 19 shows 12 baseline paths, with run 9,183 highlighted alongside the first 11 runs.

The selected path is saved in the [quarterly table](../Data/Outputs/Notebook/Tables/Forecast/monte_carlo_example.csv) and [shoreline layer](../Data/Outputs/Notebook/Layers/Vector/Forecast/monte_carlo_example.geojson). Both contain 40 quarters. The dashboard embeds all 40 shorelines for Story and Analysis. Analysis defaults to run 9,183 and offers three scenario medians for comparison.

### Protecting Nairobi’s water supply

Run 9,183 reaches 26.4% storage in late 2035. I used this dry period to explore what could help keep water reaching households. The intervention examples are proposals for testing. The simulation has no measured effect for any of them.

- **Aberdares.** Protect native forest along the streams that feed Ndakaini. Track dry-season river flows and compare inflow to Ndakaini with rainfall over the same period. Monitor tree survival and carbon stocks for long-term climate mitigation. The upstream Thika study linked a historical decline in streamflow to changes in land use and vegetation. Local monitoring is needed to measure the effect of restoration. [Thika watershed study](https://jsre.jkuat.ac.ke/index.php/jsre/article/download/190/146/1854#page=14) · [Upper Tana–Nairobi Water Fund](https://www.nature.org/content/dam/tnc/nature/en/documents/Nairobi-Water-Fund-Business-Case_FINAL.pdf)
- **Northern Collector Tunnel.** Track the water transferred to Ndakaini, downtime and the flow remaining for downstream communities. The operating rules protect low river flows. Compare actual transfers against the periods when the tunnel can operate. [Operating principles](https://documents1.worldbank.org/curated/en/816971468047948899/pdf/SFG1171-V5-EA-P096367-ESIA-Northern-Collector-Tunnel-Part-1-Box393239B-PUBLIC-Disclosed-11-4-2015.pdf#page=15)
- **Rainwater harvesting.** Recommend that developers include basement tanks in new high-rise buildings to collect rainwater from rooftops where feasible. Homes with space for tanks, schools and other institutions can collect and store rainwater for cleaning, flushing toilets and watering gardens. Allow for filtration, safe overflow and a separate supply from drinking water. Compare treated water use before and after installation. [UNEP rainwater harvesting guidance](https://www.unep.org/en/news-and-stories/story/innovative-smart-phone-app-improve-rainwater-harvesting-africa)
- **Network repairs.** Compare neighbourhood inflow with metered consumption, known unmetered use and changes in local storage. Check meter errors and unauthorised use before estimating physical leakage. Record repair times and hours of supply. [Nairobi Water strategic plan](https://www.nairobiwater.co.ke/wp-content/uploads/2025/12/NCWSC_STRATEGIC_PLAN.pdf#page=47)
- **Drought planning.** Assess how early operating decisions, alternative supplies and priority service for hospitals and schools could limit interruptions. Track household supply hours and the duration of low storage. The 30% line in this study is an illustrative reference.

Chapter 23 brings together the historical findings, the example dry spell in run 9,183 and recommendations for protecting rivers, harvesting rain, repairing leaks and planning for dry periods.

## Notebook figures and maps

Read these tables alongside the corresponding notebook cells. The values come from the supplied run. The linked files let you check the full records behind each example. [Return to the workflow diagram](#analysis-workflow).

<a id="satellite-results"></a>

### 1 · The reservoir boundary
<!-- results:1 -->

**1.1 · Files needed to read the dam margin**

| Component | Role | Bytes |
| --- | --- | --- |
| .shp | Geometry | 9,164 |
| .shx | Feature index | 108 |
| .dbf | Attributes | 207 |
| .prj | Coordinate system | 138 |

[Inspect Vector](../Data/Inputs/Vector)

**1.2 · Geometry checks**

| Features | Geometry | Valid | Source projection |
| --- | --- | --- | --- |
| 1 | Polygon | 1 of 1 | EPSG:4326 |

[Inspect Vector](../Data/Inputs/Vector)

**1.3 · Projected area and geographic centre**

| Mapped area | Design area | Longitude | Latitude |
| --- | --- | --- | --- |
| 2.802 km² | 2.800 km² | 36.83793° | -0.81863° |

[Inspect Vector](../Data/Inputs/Vector)

**1.4 · Bounds of the fixed search window**

| West | South | East | North |
| --- | --- | --- | --- |
| 36.81818° | -0.82580° | 36.85151° | -0.80775° |

[Inspect boundary.png](../Data/Outputs/Notebook/Imagery/Charts/boundary.png)

<!-- /results -->


![The reservoir boundary](../Data/Outputs/Notebook/Imagery/Charts/boundary.png)

### 2 · From area to storage
<!-- results:2 -->

**2.1 · Check the assumed storage curve**

| Area (km²) | Level (m) | Volume (million m³) | Capacity |
| --- | --- | --- | --- |
| 0.00 | 1,978.00 | 0.00 | 0.0% |
| 0.70 | 2,009.50 | 8.75 | 12.5% |
| 2.80 | 2,041.00 | 70.00 | 100.0% |

[Inspect geometry.png](../Data/Outputs/Notebook/Imagery/Charts/geometry.png) · These are calibration examples, not field observations.

**2.2 · Read the saved median index grids**

| Quarter | Rows × columns | Valid pixels | Water pixels | Water (km²) |
| --- | --- | --- | --- | --- |
| 2026Q3 | 101 × 186 | 7,005 | 5,376 | 2.1504 |
| 2026Q4 | 101 × 186 | 7,011 | 4,028 | 1.6112 |

[Inspect 8c669d48b17d](../Data/Inputs/Imagery/mndwi/8c669d48b17d) · 20 m pixels. The original scene bands are not included.

**2.3 · Apply the coverage and area tests**

| Quarter | Coverage | Raw area (km²) | Decision |
| --- | --- | --- | --- |
| 2010Q2 | 5.32% | 0.0908 | low coverage |
| 2026Q3 | 99.90% | 2.1504 | accepted |
| 2026Q4 | 99.99% | 1.6112 | accepted |

[Inspect ndakaini_reservoir_timeseries_2010_2026.csv](../Data/Outputs/Notebook/Tables/ndakaini_reservoir_timeseries_2010_2026.csv)

**2.4 · Reconcile the calendar by sensor**

| Source | Quarters | Scenes | Passed | Low coverage |
| --- | --- | --- | --- | --- |
| landsat-c2-l2 | 24 | 183 | 19 | 5 |
| sentinel-2-l2a | 44 | 871 | 40 | 4 |

[Inspect ndakaini_reservoir_timeseries_2010_2026.csv](../Data/Outputs/Notebook/Tables/ndakaini_reservoir_timeseries_2010_2026.csv) · The image screen includes the provisional final quarter. Section 16 applies stricter scoring rules.

<!-- /results -->


![From area to storage](../Data/Outputs/Notebook/Imagery/Charts/geometry.png)

### 3 · Satellite coverage
<!-- results:3 -->

**3 · Trace the inputs used in this run**

| Input | Quarters | First | Last |
| --- | --- | --- | --- |
| GeoTIFF | 2 | 2026Q3 | 2026Q4 |
| Measurements | 66 | 2010Q1 | 2026Q2 |

[Inspect ndakaini_reservoir_timeseries_2010_2026.csv](../Data/Outputs/Notebook/Tables/ndakaini_reservoir_timeseries_2010_2026.csv)

<!-- /results -->


![Satellite coverage](../Data/Outputs/Notebook/Imagery/Charts/scenes.png)

### 3.1 · Satellite image preview
<!-- results:3.1 -->

**3.1 · Read the image dates**

| Image | Use | Grid spacing |
| --- | --- | --- |
| 28 Jan 2023 | Natural-colour location reference | 10 m |
| Q3 and Q4 2026 | Quarterly water classification | 20 m |

[Inspect context.json](../Data/Inputs/Imagery/context.json)

<!-- /results -->


![Natural-colour reservoir image and quarterly water-index composites](../Data/Outputs/Notebook/Imagery/Charts/satellite_preview.png)

The preview uses the local colour image and the latest two available water-index rasters. Quarters with measurements alone still appear in the coverage chart.

### 4 · Water extent and gaps
<!-- results:4 -->

**4 · Follow one rejected quarter through interpolation**

| Period | Raw km² | Used km² | Filled? | Storage (million m³) |
| --- | --- | --- | --- | --- |
| 2010Q1 | 2.2804 | 2.2804 | No | 51.45 |
| 2010Q2 | 0.0908 | 2.3586 | Yes | 54.12 |
| 2010Q3 | 2.4368 | 2.4368 | No | 56.83 |

[Inspect ndakaini_reservoir_interpolated.csv](../Data/Outputs/Notebook/Tables/ndakaini_reservoir_interpolated.csv) · The midpoint is calculated in area before converting it to volume.

<!-- /results -->


![Water extent and gaps](../Data/Outputs/Notebook/Imagery/Charts/area.png)

<a id="reservoir-results"></a>

### 5 · From terrain to streams and monthly inflow
<!-- results:5 -->

**5.1 · Inspect the source terrain**

| Grid | Cell width | Projection | Finite elevations |
| --- | --- | --- | --- |
| 2,324 × 2,562 | 15 m | EPSG:32737 | 99.69% |

[Inspect gem15_dtm.tif](../Data/Inputs/Imagery/gem15_dtm.tif)

**5.2 · Account for the drainage area**

| Grid class | Cells | Area (km²) |
| --- | --- | --- |
| Reservoir | 12,461 | 2.8037 |
| Contributing land | 306,599 | 68.9848 |
| Basin including water | 319,060 | 71.7885 |

[Inspect catchment_mask.tif](../Data/Outputs/Notebook/Layers/Raster/catchment_mask.tif) · The land polygon used for climate weights follows the exact margin.

**5.3 · Check climate coverage before weighting**

| Grid locations | Months | Rows | Last month |
| --- | --- | --- | --- |
| 110 | 144 | 15,840 | 2021-12 |

[Inspect climate_grid.csv](../Data/Inputs/Tables/climate_grid.csv)

**5.4 · Trace qualifying cells into reaches**

| Selected cells | Headwaters | Junctions | Reaches | Inlets |
| --- | --- | --- | --- | --- |
| 5,408 | 29 | 24 | 53 | 5 |

[Inspect streams.geojson](../Data/Outputs/Notebook/Layers/Vector/streams.geojson)

<!-- /results -->


Section 5 first builds the [stream network](../hydrology/README.md). The chart then converts area-weighted runoff into mean monthly inflow. Blank months have no runoff estimate.

![Monthly inflow](../Data/Outputs/Notebook/Imagery/Charts/monthly.png)

### 6 · The reservoir profile
<!-- results:6 -->

**6 · Locate the modelled cross-section**

| Stations | First bank | Midpoint | Second bank | Width |
| --- | --- | --- | --- | --- |
| 111 | 517.87 m | 1001.67 m | 1,485.47 m | 967.60 m |

[Inspect ndakaini_cross_section_profile.csv](../Data/Outputs/Notebook/Tables/ndakaini_cross_section_profile.csv) · Distances run south from the northern endpoint.

<!-- /results -->


![The reservoir profile](../Data/Outputs/Notebook/Imagery/Charts/profile.png)

### 7 · Which years have gaps?
<!-- results:7 -->

**7 · Years with interpolated or provisional values**

| Year | Eligible | Interpolated | Provisional |
| --- | --- | --- | --- |
| 2010 | 3 | 1 | 0 |
| 2012 | 1 | 3 | 0 |
| 2015 | 3 | 1 | 0 |
| 2016 | 2 | 2 | 0 |
| 2017 | 3 | 1 | 0 |
| 2021 | 3 | 1 | 0 |
| 2026 | 3 | 0 | 1 |

[Inspect monte_carlo_input_years.csv](../Data/Outputs/Notebook/Tables/Validation/monte_carlo_input_years.csv)

<!-- /results -->


![Which years have gaps?](../Data/Outputs/Notebook/Imagery/Charts/coverage.png)

### 8 · Storage over time
<!-- results:8 -->

**8 · Convert the measured change in area**

| Period | Area (km²) | Level (m) | Volume (million m³) | Capacity |
| --- | --- | --- | --- | --- |
| 2026Q3 | 2.1504 | 2,033.21 | 47.11 | 67.30% |
| 2026Q4 | 1.6112 | 2,025.79 | 30.56 | 43.65% |

[Inspect ndakaini_reservoir_interpolated.csv](../Data/Outputs/Notebook/Tables/ndakaini_reservoir_interpolated.csv)

**8.1 · Compare individual passes against the 95% rule**

| Date | Clear | Capacity from pass |
| --- | --- | --- |
| 2019-12-15 | 91.80% | Withheld |
| 2026-12-13 | 99.33% | 44.51% |
| 2026-12-20 | 37.92% | Withheld |

[Inspect satellite_ground_check.csv](../Data/Outputs/Notebook/Tables/Validation/satellite_ground_check.csv)

<!-- /results -->


**Quarterly storage and filled gaps**

![Quarterly storage and filled gaps](../Data/Outputs/Notebook/Imagery/Charts/capacity.png)

**Satellite estimates and published readings**

![Satellite estimates and published readings](../Data/Outputs/Notebook/Imagery/Validation/satellite_ground_check.png)

### 9 · Does the shoreline definition matter?
<!-- results:9 -->

**9 · Reclassify Q3 and Q4 2026**

| MNDWI cut-off | Level change (m) | Volume change (million m³) |
| --- | --- | --- |
| 0.00 | -7.23 | -16.71 |
| 0.05 | -7.42 | -16.56 |
| 0.10 | -7.90 | -16.86 |

[Inspect threshold_check.csv](../Data/Outputs/Notebook/Tables/threshold_check.csv)

<!-- /results -->


![Does the shoreline definition matter?](../Data/Outputs/Notebook/Imagery/Charts/sensitivity.png)

### 10 · Compare two shorelines
<!-- results:10 -->

**10 · Check the two modelled outlines**

| Period | Target area (km²) | Inward buffer (m) | Area error (m²) |
| --- | --- | --- | --- |
| 2017Q4 | 1.0356 | 147.86 | 0.58 |
| 2024Q2 | 2.4512 | 18.10 | 2.55 |

[Inspect shorelines.png](../Data/Outputs/Notebook/Imagery/Charts/shorelines.png)

<!-- /results -->


![The fixed 2023 context photograph, classified Q4 2026 pixels and the area-matched outline](../docs/figures/shoreline.png)

The orange outline comes from shrinking a fixed margin until the area matches the classified pixels. Look at the central dry patch to see why equal total area does not imply an identical shoreline. The two historical outlines below use this same modelling approach.

![Illustrative area-matched shorelines for Q4 2017 and Q2 2024](../Data/Outputs/Notebook/Imagery/Charts/shorelines.png)

The outlines match estimated surface areas. They are illustrative reconstructions of the shoreline.

<a id="catchment-results"></a>

### 11 · Terrain above the reservoir
<!-- results:11 -->

**11 · Check that the catchment fits inside the elevation window**

| Basin cells on outer edge | Lowest source elevation in basin | Highest |
| --- | --- | --- |
| 0 | 2,038.0 m | 3,518.0 m |

[Inspect catchment_mask.tif](../Data/Outputs/Notebook/Layers/Raster/catchment_mask.tif)

<!-- /results -->


![Terrain above the reservoir](../Data/Outputs/Notebook/Imagery/Charts/terrain.png)

### 12 · Where the streams converge
<!-- results:12 -->

**12 · Rank the channels at the shoreline**

| Inlet | Upstream land (km²) |
| --- | --- |
| Inlet 1 | 31.661 |
| Inlet 2 | 18.207 |
| Inlet 3 | 7.500 |
| Inlet 4 | 6.871 |
| Inlet 5 | 1.886 |

[Inspect crossings.geojson](../Data/Outputs/Notebook/Layers/Vector/crossings.geojson) · Small paths below the stream threshold still contribute to inflow.

<!-- /results -->


Follow the 53 reaches downstream to the five inlet points. The orange route beyond the wall is a possible exit. The model does not establish the spillway location or release rate.

![Where the streams converge](../Data/Outputs/Notebook/Imagery/Charts/catchment.png)

### 13 · Seasonal runoff
<!-- results:13 -->

**13 · Compare the same season across years**

| Period | Runoff (mm) | Seasonal anomaly | Mean inflow (m³/s) |
| --- | --- | --- | --- |
| 2010Q1 | 193.84 | +180.4% | 1.720 |
| 2010Q2 | 335.07 | -20.8% | 2.940 |
| 2010Q3 | 3.42 | -93.8% | 0.030 |
| 2010Q4 | 28.30 | -91.1% | 0.246 |

[Inspect quarterly_flows.csv](../Data/Outputs/Notebook/Tables/quarterly_flows.csv) · Each row uses its own calendar quarter’s 2010–2021 reference.

<!-- /results -->


![Seasonal runoff](../Data/Outputs/Notebook/Imagery/Charts/stress.png)

### 14 · Check forest overlap and stream crossings
<!-- results:14 -->

**14 · Verify the crossings and reserve intersection**

| Crossings within 1 m | Reserve inside basin | Share of basin |
| --- | --- | --- |
| 6 of 6 | 44.78 km² | 62.4% |

[Inspect forest.json](../Data/Outputs/Dashboard/forest.json)

<!-- /results -->


![Gazetted forest within the drainage divide, streams and reservoir crossings](../Data/Outputs/Notebook/Imagery/Charts/forest_overlap.png)

### 15 · What could explain the decline?
<!-- results:15 -->

**15 · Inventory the evidence rasters**

| Input | Saved grids | Years | Measurement |
| --- | --- | --- | --- |
| CHIRPS | 72 | 1991–2026 | October and November rainfall |
| Hansen | 1 | 2010–2025 analysed | Year of tree-cover loss |

[Inspect evidence](../Data/Inputs/Imagery/evidence)

**15.1 · Sum annual loss over the two masks**

| Area | Loss (ha) | Last observed year |
| --- | --- | --- |
| Whole basin | 289.31 | 2025 |
| Reserve within basin | 110.00 | 2025 |

[Inspect catchment_evidence.csv](../Data/Outputs/Notebook/Tables/catchment_evidence.csv)

**15.2 · Weight and combine October and November rainfall**

| Year | October (mm) | November (mm) | Combined (mm) | Anomaly |
| --- | --- | --- | --- | --- |
| 2024 | 150.00 | 529.30 | 679.30 | +17.93% |
| 2025 | 262.29 | 115.30 | 377.59 | -34.45% |
| 2026 | 184.59 | 261.84 | 446.43 | -22.50% |

[Inspect rainfall_oct_nov.csv](../Data/Outputs/Notebook/Tables/rainfall_oct_nov.csv) · 1991–2020 combined mean = 576.01 mm.

**15.3 · Match each year to Q4 minus Q3**

| Year | Level change (m) | Volume change (million m³) | Prior loss (ha) |
| --- | --- | --- | --- |
| 2024 | -0.15 | -0.38 | 0.38 |
| 2025 | -1.57 | -3.97 | 0.31 |
| 2026 | -7.42 | -16.56 | 15.31 |

[Inspect catchment_evidence.csv](../Data/Outputs/Notebook/Tables/catchment_evidence.csv)

**15.4 · Illustrate a constant −2 m³/s imbalance**

| Days | Conditional change (million m³) |
| --- | --- |
| 1 | -0.1728 |
| 30 | -5.1840 |
| 90 | -15.5520 |

[Inspect flow_scenario.csv](../Data/Outputs/Notebook/Tables/flow_scenario.csv) · These assumptions are separate from gauge measurements.

**15.5 · Check how individual years affect the result**

| Predictor | Adjusted rank correlation | Leave-one-year-out range |
| --- | --- | --- |
| Rainfall | -0.120 | -0.381 to 0.062 |
| Prior reserve loss | -0.073 | -0.238 to 0.183 |

[Inspect evidence.json](../Data/Outputs/Dashboard/evidence.json) · Both ranges cross zero in the 13-year sample.

<!-- /results -->


![CHIRPS grid cells, basin weights and tree-cover loss inside the drainage boundary](../docs/figures/evidence.png)

Read each cell in A with its overlap in B. The ten weighted intersections give 446.43 mm for October–November 2026. C shows loss pixels for 2010–2025. Its green area is the reserve overlap, so the maps cover different time periods.

![What could explain the decline?](../Data/Outputs/Notebook/Imagery/Validation/catchment_evidence.png)

<a id="simulation-results"></a>

### 16 · Reconstruct the historical record
<!-- results:16 -->

**16.1 · Reconcile the first quarter**

| Month | Days | Inflow (m³/s) | Volume (million m³) |
| --- | --- | --- | --- |
| 2010-01 | 31 | 0.1706 | 0.4571 |
| 2010-02 | 28 | 1.1846 | 2.8659 |
| 2010-03 | 31 | 3.7521 | 10.0496 |

[Inspect monthly_inflow.csv](../Data/Outputs/Notebook/Tables/monthly_inflow.csv) · Q1 2010 total = 13.3726 million m³.

**16.2 · Distinguish model inputs from validation targets**

| Class | Quarters | Simulation | Scoring |
| --- | --- | --- | --- |
| Eligible | 58 | Yes | Yes |
| Interpolated | 9 | Yes | No |
| Provisional | 1 | Yes | No |

[Inspect quarterly_history.csv](../Data/Outputs/Notebook/Tables/Validation/quarterly_history.csv)

**16.3 · Reconcile the historical series**

| Years | Storage rows | Changes | Complete inflow quarters |
| --- | --- | --- | --- |
| 17 | 68 | 67 | 48 |

[Inspect quarterly_history.csv](../Data/Outputs/Notebook/Tables/Validation/quarterly_history.csv)

<!-- /results -->


![Reconstruct the historical record](../Data/Outputs/Notebook/Imagery/Charts/history.png)

### 17 · Simulate 40 quarters
<!-- results:17 -->

**17.1 · Translate each scenario into a quarterly shift**

| Scenario | Multiplier | Shift (million m³) |
| --- | --- | --- |
| Baseline | +0.0 | +0.0000 |
| Pressure | -0.1 | -0.7527 |
| Recovery | +0.1 | +0.7527 |

[Inspect forecast.json](../Data/Outputs/Dashboard/forecast.json)

**17.2 · Count transitions by destination quarter**

| Q1 | Q2 | Q3 | Q4 | Fitted slope | Residual SD (million m³) |
| --- | --- | --- | --- | --- | --- |
| 16 | 17 | 17 | 17 | 0.7259 | 7.5267 |

[Inspect forecast.json](../Data/Outputs/Dashboard/forecast.json)

**17.3 · Convert baseline storage back to area and elevation**

| Median for | Volume (million m³) | Area (km²) | Level (m) | Capacity |
| --- | --- | --- | --- | --- |
| 2027 Q1 | 36.74 | 1.8219 | 2,028.82 | 52.49% |
| 2036 Q4 | 37.08 | 1.8331 | 2,028.97 | 52.97% |

[Inspect monte_carlo_quarters.csv](../Data/Outputs/Notebook/Tables/Forecast/monte_carlo_quarters.csv)

**17.4 · Verify the selected run against the three selection criteria**

| Series | Minimum | Final | Mean absolute change (points) |
| --- | --- | --- | --- |
| Median of each metric | 26.05% | 52.97% | 9.84 |
| Run 9,183 | 26.39% | 53.09% | 9.88 |

[Inspect monte_carlo_paths.npz](../Data/Outputs/Notebook/Tables/Forecast/monte_carlo_paths.npz)

**17.5 · Align the time axis with the source table**

| Position | Quarter | Run | Capacity |
| --- | --- | --- | --- |
| 1 | 2027Q1 | 9183 | 40.30% |
| 4 | 2027Q4 | 9183 | 49.12% |
| 40 | 2036Q4 | 9183 | 53.09% |

[Inspect monte_carlo_example.csv](../Data/Outputs/Notebook/Tables/Forecast/monte_carlo_example.csv)

**17.6 · Compare one path with the full baseline distribution**

| Quarter | P05 | Selected path | P50 | P95 |
| --- | --- | --- | --- | --- |
| 2027Q1 | 32.02% | 40.30% | 52.49% | 75.75% |
| 2035Q4 | 25.79% | 26.39% | 53.35% | 74.51% |
| 2036Q4 | 25.85% | 53.09% | 52.97% | 74.44% |

[Inspect monte_carlo_quarters.csv](../Data/Outputs/Notebook/Tables/Forecast/monte_carlo_quarters.csv)

**17.7 · Track the same path through its low point**

| Milestone | Quarter | Level (m) | Capacity |
| --- | --- | --- | --- |
| Start | 2027Q1 | 2,024.53 | 40.30% |
| Lowest | 2035Q4 | 2,018.41 | 26.39% |
| End | 2036Q4 | 2,029.01 | 53.09% |

[Inspect monte_carlo_example.csv](../Data/Outputs/Notebook/Tables/Forecast/monte_carlo_example.csv)

**17.8 · Verify the simulation arrays**

| Scenario | Quarters | Paths | Values outside 0–70 million m³ |
| --- | --- | --- | --- |
| Baseline | 40 | 10000 | 0 |
| Pressure | 40 | 10000 | 0 |
| Recovery | 40 | 10000 | 0 |

[Inspect monte_carlo_paths.npz](../Data/Outputs/Notebook/Tables/Forecast/monte_carlo_paths.npz)

**17.9 · Test the effect of using only eligible pairs**

| Scenario | All quarters | Eligible pairs only | Difference (points) |
| --- | --- | --- | --- |
| Baseline | 64.78% | 32.66% | +32.12 |
| Pressure | 79.33% | 51.28% | +28.05 |
| Recovery | 51.91% | 19.28% | +32.63 |

[Inspect monte_carlo_input_sensitivity.csv](../Data/Outputs/Notebook/Tables/Validation/monte_carlo_input_sensitivity.csv) · Each entry counts paths below 30% at least once during the decade.

**17.10 · Compare four quarterly counts with one annual count**

| Baseline 2027 | Q1 | Q2 | Q3 | Q4 | Any quarter |
| --- | --- | --- | --- | --- | --- |
| Below 30% | 0.00% | 6.73% | 1.10% | 8.47% | 14.09% |

[Inspect monte_carlo_annual.csv](../Data/Outputs/Notebook/Tables/Forecast/monte_carlo_annual.csv)

**17.11 · Check the comparison chart against the source array**

| Displayed runs | Baseline population | Selected run | Values checked |
| --- | --- | --- | --- |
| 12 | 10000 | 9,183 | 40 |

[Inspect monte_carlo_comparison.png](../Data/Outputs/Notebook/Imagery/Forecast/monte_carlo_comparison.png) · The selected trajectory matches its source column in every quarter.

<!-- /results -->


The first chart compares the first 11 baseline simulations with Run 9,183, highlighted in blue. The second chart follows the selected run on its own.

![Twelve baseline simulations with Run 9,183 highlighted](../Data/Outputs/Notebook/Imagery/Forecast/monte_carlo_comparison.png)

Run 9,183 begins at 40.3% full in Q1 2027, reaches its minimum of 26.4% in Q4 2035 and ends at 53.1% in Q4 2036. Each point belongs to the same simulation.

![Run 9,183 quarterly storage from 2027 to 2036](../Data/Outputs/Notebook/Imagery/Forecast/monte_carlo_selected_run.png)

### 18 · Check the historical performance
<!-- results:18 -->

**18 · Check forecast errors by lead time**

| Quarters ahead | Tests | MAE (m) | RMSE (m) | Inside P05–P95 |
| --- | --- | --- | --- | --- |
| 1 | 33 | 2.86 | 3.74 | 84.8% |
| 4 | 30 | 4.52 | 5.46 | 83.3% |
| 8 | 26 | 3.59 | 4.00 | 96.2% |
| 12 | 22 | 3.66 | 4.26 | 95.5% |

[Inspect monte_carlo_checks.csv](../Data/Outputs/Notebook/Tables/Validation/monte_carlo_checks.csv)

<!-- /results -->


![Check the historical performance](../Data/Outputs/Notebook/Imagery/Forecast/monte_carlo_checks.png)

### 19 · Compare pressure and recovery
<!-- results:19 -->

**19 · Count each path once across 40 quarters**

| Scenario | Paths below 30% | Total paths | Decade frequency |
| --- | --- | --- | --- |
| Baseline | 6,478 | 10,000 | 64.78% |
| Pressure | 7,933 | 10,000 | 79.33% |
| Recovery | 5,191 | 10,000 | 51.91% |

[Inspect monte_carlo_decade.csv](../Data/Outputs/Notebook/Tables/Forecast/monte_carlo_decade.csv)

<!-- /results -->


![Selected run and simulated capacity range compared with the quarterly share below 30 percent](../docs/figures/simulation.png)

A quarterly bar counts paths below 30% on one date. The decade measure counts each path once if it crossed the threshold at any time. This distinction explains why the baseline decade value is higher than any single bar.

![Compare pressure and recovery](../Data/Outputs/Notebook/Imagery/Forecast/monte_carlo_risk.png)

<a id="delivery-results"></a>

### 20 · Map the first quarter of 2027
<!-- results:20 -->

**20.1 · Verify the image used as a map backdrop**

| Scene date | Size (pixels) | Ground coverage | Purpose |
| --- | --- | --- | --- |
| 2023-01-28 | 442 × 269 | 4,420 × 2,690 m | Location reference |

[Inspect context.jpg](../Data/Inputs/Imagery/context.jpg)

**20.2 · Match selected-run polygons to the quarterly table**

| First period | Last period | CSV rows | Polygons | Valid geometries |
| --- | --- | --- | --- | --- |
| 2027Q1 | 2036Q4 | 40 | 40 | 40 |

[Inspect monte_carlo_example.geojson](../Data/Outputs/Notebook/Layers/Vector/Forecast/monte_carlo_example.geojson)

**20.3 · Map the Q1 2027 baseline percentiles**

| Outline | Area (km²) | Level (m) | Capacity |
| --- | --- | --- | --- |
| P05 | 1.3105 | 2,021.10 | 32.02% |
| Median | 1.8219 | 2,028.82 | 52.49% |
| P95 | 2.3267 | 2,035.43 | 75.75% |

[Inspect monte_carlo_2027Q1.csv](../Data/Outputs/Notebook/Tables/Forecast/monte_carlo_2027Q1.csv)

<!-- /results -->


![Map the first quarter of 2027](../Data/Outputs/Notebook/Imagery/Forecast/monte_carlo_2027Q1.png)

### 21 · Interpret the ten-year outlook
<!-- results:21 -->

**21 · Compare capacity at the end of 2036**

| Q4 scenario | P05 | Median | P95 | Median level (m) |
| --- | --- | --- | --- | --- |
| Baseline | 25.85% | 52.97% | 74.44% | 2,028.97 |
| Pressure | 21.94% | 49.05% | 70.56% | 2,027.68 |
| Recovery | 29.76% | 56.88% | 78.33% | 2,030.20 |

[Inspect monte_carlo_quarters.csv](../Data/Outputs/Notebook/Tables/Forecast/monte_carlo_quarters.csv) · Endpoint percentiles do not describe how often a path crossed the threshold earlier.

<!-- /results -->


Compare the final quarter with the minimum reached earlier in each path. A reservoir can recover by the end of 2036 after crossing the low-storage threshold. The baseline example reached 26.39% in Q4 2035 and ended at 53.09%.

### 22 · Reconcile the scenario maps and tables
<!-- results:22 -->

**22 · Reconcile the scenario exports**

| Scenario | CSV rows | JSON rows | Valid polygons | Ordered percentile sets |
| --- | --- | --- | --- | --- |
| Baseline | 40 | 40 | 40 | 40 |
| Pressure | 40 | 40 | 40 | 40 |
| Recovery | 40 | 40 | 40 | 40 |

[Inspect monte_carlo_medians.geojson](../Data/Outputs/Notebook/Layers/Vector/Forecast/monte_carlo_medians.geojson) · All exported median levels agree with the quarterly table.

<!-- /results -->


Read each row across. Each scenario should have 40 quarterly records in the CSV and JSON and 40 valid polygons. A lower count indicates that an export needs investigation before publishing.

### 23 · Verify the dashboard handoff
<!-- results:23 -->

**23.1 · Separate observations from playback frames**

| Historical quarters | Interpolated | Profile stations | Intermediate shapes |
| --- | --- | --- | --- |
| 68 | 9 | 111 | 259 |

[Inspect data.json](../Data/Outputs/Dashboard/data.json) · Intermediate shapes smooth the animation without adding measurements.

**23.2 · Decode the packaged satellite backgrounds**

| Layer | Encoding | Pixels | Display |
| --- | --- | --- | --- |
| clear.json | WEBP | 2,741 × 2,711 | Local satellite view |
| region.json | JPEG | 4,500 × 2,250 | Regional overview |

[Inspect dashboard](../Data/Inputs/Imagery/dashboard)

**23.3 · Check the nine files delivered to the dashboard**

| First loaded | File | Result | Bytes |
| --- | --- | --- | --- |
| Story | [data.json](../Data/Outputs/Dashboard/data.json) | 68 historical quarters | 788,507 |
| Story | [forecast.json](../Data/Outputs/Dashboard/forecast.json) | 40 selected quarters | 950,303 |
| Story | [hydro.json](../Data/Outputs/Dashboard/hydro.json) | 53 reaches and 68 flow records | 2,367,339 |
| Story | [forest.json](../Data/Outputs/Dashboard/forest.json) | 44.78 km² reserve overlap | 34,627 |
| Story | [evidence.json](../Data/Outputs/Dashboard/evidence.json) | 17 annual comparisons | 7,871 |
| Analysis | [outlook.json](../Data/Outputs/Dashboard/outlook.json) | 120 scenario quarters | 2,529,532 |
| Analysis | [shorelines.json](../Data/Outputs/Dashboard/shorelines.json) | 259 playback shapes | 1,751,498 |
| Analysis | [clear.json](../Data/Outputs/Dashboard/clear.json) | 2,741 × 2,711 pixels | 5,974,495 |
| Analysis | [region.json](../Data/Outputs/Dashboard/region.json) | 4,500 × 2,250 pixels | 4,907,908 |

[Inspect inventory.csv](../Data/inventory.csv)

<!-- /results -->


The first five files load with Story. The remaining four support Analysis. The hosted version reads these files directly. The offline version must be rebuilt to include a new set of outputs.

### Refresh the evidence after rerunning the notebook

Save and close the notebook after completing Section 23. From the project root, use the same Python environment as the analysis and a local installation of Node.js.

```powershell
python docs/processing_figures.py
python docs/step_results.py
```

The [figure script](../docs/processing_figures.py) creates the six processing illustrations. The [table script](../docs/step_results.py) reads saved outputs, checks them and refreshes the marked result cells and README tables. It also synchronises the dashboard guide. The overview diagram and explanatory text describe the supplied run. Review them separately if inputs change.
