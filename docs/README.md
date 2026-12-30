# Ndakaini Dam · Illustrated processing guide

[Project overview](../README.md) · [Notebook](../Ndakaini_Dam_Water_Security_2010_2036.ipynb) · [Data catalogue](../Data/README.md) · [Routing guide](../hydrology/README.md)

**How to read the evidence.** The maps below come from the saved rasters, vectors and model outputs. The first two use the [Q3](../Data/Inputs/Imagery/mndwi/8c669d48b17d/2026Q3.tif) and [Q4](../Data/Inputs/Imagery/mndwi/8c669d48b17d/2026Q4.tif) 2026 index grids. The original green and shortwave infrared scene stacks are not included. Earlier quarters in this run use [saved area measurements](../Data/Inputs/Tables/satellite_areas_8c669d48b17d.csv). Only the two local composites support a pixel-by-pixel comparison here.

| Question | Start here |
| --- | --- |
| Which pixels were classified as water? | [Satellite processing](#satellite-processing) |
| Why does the dashboard shoreline differ from the pixel mask? | [Storage and shoreline geometry](#storage-and-shoreline-geometry) |
| How are drainage, runoff and forest overlap derived? | [Terrain and catchment evidence](#terrain-and-catchment-evidence) |
| Which observations enter the forecast? | [Historical record](#historical-record) |
| How are paths simulated and tested? | [Simulation and validation](#simulation-and-validation) |
| What becomes a map, table or dashboard layer? | [Maps and dashboard delivery](#maps-and-dashboard-delivery) |

## Satellite processing

![Quarterly median index and classified pixels for Q3 and Q4 2026](figures/water-index.png)

**Read each row from left to right.** The left panel retains the continuous water index. The right panel applies the 0.05 threshold. The blue area contracts from 5,376 to 4,028 pixels, a reduction of 1,348 pixels or 0.5392 km². That is a 25.1% decrease in classified area. Storage decreases by a different percentage because the area-to-volume curve is nonlinear.

### 1 · Establish the measurement boundary
Read the four matching shapefile components in `Data/Inputs/Vector`. Check that the layer has a coordinate system and contains valid, non-empty polygons. Transform to longitude and latitude for the image search, then dissolve the polygons in UTM zone 37S (EPSG:32737) for area and distance calculations.

The fixed margin limits the pixels eligible for classification. The measured water area changes each quarter inside that margin. Keep the mapped footprint separate from the 2.80 km² design area used to calibrate storage.

### 2.2 · Select and calibrate the satellite bands
For 2010–2015, use Landsat Collection 2 Level 2 green, shortwave infrared (`swir16`) and `qa_pixel`. From 2016, use Sentinel-2 Level 2A bands B03, B11 and SCL. Load each scene separately on a 20 m UTM grid with nearest-neighbour sampling. Clip to the dam polygon. Resampling changes pixel spacing, not the original detail.

Keep positive digital numbers and apply each scene’s scale and offset before combining scenes. Use the asset metadata when available. Otherwise use 0.0000275 × DN − 0.2 for Landsat or 0.0001 × DN for Sentinel-2, subtracting 0.1 from Sentinel processing baseline 04.00 onward. Clamp negative reflectance to zero.

For Landsat, require all six lowest quality bits to be clear. For Sentinel-2, retain SCL classes 4, 5, 6 and 7. For each valid pixel compute the modified normalised difference water index, MNDWI = (green − SWIR1) / (green + SWIR1). Exclude zero denominators and values outside [−1, 1]. Take the median of the valid **indices** at each pixel across the quarter.

### 2.3 · Count water pixels and decide whether to accept a quarter
Divide the number of dam pixels with a valid quarterly median by the number inside the margin. A quarter needs at least 95% coverage. Count medians strictly above 0.05 and multiply by 0.0004 km² per pixel. Repeat at 0.00 and 0.10 for Section 9. Keep the raw count-derived area even when it fails the checks.

Apply the checks in order. Flag low coverage first, then areas below 0.35 km² or above 2.80 km². For an accepted area A, use r = A / 2.80. The estimated depth is 63√r metres, the elevation is 1,978 + 63√r metres and the storage is 70r√r million m³. Divide by 70 and multiply by 100 for percentage capacity. The assumed curve gives 2,041 m at full supply and zero volume at zero area.

**Q4 2026 example.** The 24 scenes gave 99.986% coverage. The 4,028 water pixels represent 1.6112 km². The curve gives 2,025.79 m, 30.56 million m³ and 43.65% capacity. This estimate passes the image checks but remains provisional for validation.

### 2.4 · Process the quarterly calendar and record provenance
Build 68 consecutive quarters from Q1 2010 to Q4 2026. For each quarter, first try its MNDWI GeoTIFF. At the default 0.05 threshold, the next option is a saved measurement for the same grid. Then try a matching cached JSON record. Only missing inputs require a catalogue search and a new composite.

The grid identifier depends on the dam geometry, image version, projection and pixel spacing. The result cache also includes the classification and storage settings. Up to four quarters run at once. A transient read failure can retry after 5, 10 and 20 seconds. Unresolved read errors stop the run before the raw table is written.

Inspect `Source`, `Scenes`, `Clear_fraction` and `Status` in [ndakaini_reservoir_timeseries_2010_2026.csv](../Data/Outputs/Notebook/Tables/ndakaini_reservoir_timeseries_2010_2026.csv). The supplied run reused 66 saved measurements and classified two local GeoTIFFs. Reusing the measurements does not repeat the original scene processing.

### 3 · Check image availability and coverage
The scene-count chart groups observations by quarter and colours them by sensor. Compare the counts with `Clear_fraction` before judging reliability. A large stack can still leave cloudy pixels. Section 3.1 shows the fixed context image and up to two recent local MNDWI grids. A missing preview can mean that the quarter was loaded from saved measurements.

The record contains 24 Landsat quarters and 44 Sentinel-2 quarters. Of these, 59 pass the image screen and nine fail coverage. Section 16 sets aside one of the 59 as provisional, leaving 58 eligible validation observations.

### 4 · Fill only short gaps in water area
Sort by date, reject duplicate quarters and reindex to a continuous calendar. Temporarily mask rejected measurements. Identify consecutive missing runs and linearly interpolate only those bounded by accepted areas on both sides and lasting one to three quarters. Leave longer or unbounded gaps unresolved.

**Q2 2010 example.** Coverage was only 5.32%, so the raw 0.0908 km² cannot represent the whole reservoir. The accepted areas on either side were 2.2804 and 2.4368 km². Their midpoint is 2.3586 km². Applying the curve to that area gives 54.12 million m³, or 77.31% capacity.

Preserve the raw columns, set `Interpolated` and `Gap_quarters`, and write the recalculated values to the `_filled` columns in [ndakaini_reservoir_interpolated.csv](../Data/Outputs/Notebook/Tables/ndakaini_reservoir_interpolated.csv). Check that accepted volumes are unchanged. Imputed quarters enter the simulation history but cannot serve as validation targets.

![Pixel changes, enlarged 800 m square and threshold comparison](figures/water-change.png)

**Compare only cells observed in both quarters.** Of 7,004 common valid cells, 1,349 changed from water to non-water, one changed in the other direction, 4,027 stayed water and 1,627 stayed non-water. Eight cells were valid in only one quarter. The boxed 800 m square is the 40 × 40 window with the most changed cells. It is deliberately selected to show detail. The counts refer to the entire common grid.

## Storage and shoreline geometry

### 6 · Construct the north–south profile
Draw a line along 36.8465° E from 0.812° S to 0.8265° S. Project it into UTM zone 37S, intersect it with the dam margin and keep the longest crossing. Sample the terrain at intervals no greater than 15 m. Add the exact bank locations and midpoint to the sample distances.

Use sampled elevation outside the crossing. Inside it, construct a symmetric V from 2,041 m at each bank down to 1,978 m at the centre. The imposed lake surface in the routing raster cannot reveal the submerged bed. Check the 15 m raster resolution, finite samples and the modelled minimum before writing [ndakaini_cross_section_profile.csv](../Data/Outputs/Notebook/Tables/ndakaini_cross_section_profile.csv).

The saved profile has 111 stations. Its banks are 517.87 m and 1,485.47 m from the northern endpoint, a modelled width of 967.60 m. The cross-section illustrates geometry. The quarterly storage calculation uses the area curve in Section 2.

![Fixed reference scene and measured mask with the dashboard outline overlaid](figures/shoreline.png)

**Follow the orange line around the central island.** The model shrinks the supplied perimeter. It has no information about the location of dry pixels within that perimeter. Use the index grid for pixel-level change and the modelled outline to illustrate storage. The 2023 photograph supplies context only.

### 7 · Reconcile annual coverage
Group the filled table by year. Count rows without interpolation and subtract that count from four to obtain the filled portion of each stacked bar. The complete calendar contains four quarters per year. Check that the interpolated portions sum to nine.

The chart’s accepted portion includes the provisional Q4 2026 image estimate. For the stricter split used in historical testing, read the separate accepted, interpolated and provisional columns in [monte_carlo_input_years.csv](../Data/Outputs/Notebook/Tables/Validation/monte_carlo_input_years.csv).

### 8 · Read the storage series

Plot the filled quarterly capacity from the [reservoir table](../Data/Outputs/Notebook/Tables/ndakaini_reservoir_interpolated.csv). From Q3 to Q4 2026, modelled volume decreased from 47.11 to 30.56 million m³. Using unrounded values gives −16.56 million m³ and a level change of −7.42 m.

![Quarterly capacity history](../Data/Outputs/Notebook/Imagery/Charts/capacity.png)

### 8.1 · Compare quarterly storage with reported readings and individual passes
Match each reported December reading to the same year’s Q4 estimate. Check that each year appears once. Calculate the gap as reported percentage minus modelled percentage in percentage points. Keep the approximate 2025 and provisional 2026 flags in [reported_storage_comparison.csv](../Data/Outputs/Notebook/Tables/reported_storage_comparison.csv).

For 2026, 46.78% reported on 20 December minus 43.65% from the composite gives +3.13 percentage points. A dated reading and a quarterly median represent different time windows. This gap cannot establish a calibration correction.

To check timing, inspect the 42 individual Sentinel-2 passes for 2019 and 2026 in [satellite_ground_check.csv](../Data/Outputs/Notebook/Tables/Validation/satellite_ground_check.csv). The notebook reuses [satellite_passes.csv](../Data/Inputs/Tables/satellite_passes.csv) when available. Each pass is assessed separately and receives a capacity estimate only at ≥95% clear coverage. Compare nearby dates without substituting a single pass for the quarterly composite.

![Single-pass measurements compared with reported dates](../Data/Outputs/Notebook/Imagery/Validation/satellite_ground_check.png)

### 9 · Separate threshold sensitivity from scene sensitivity
**Threshold test.** Hold the Q3 and Q4 2026 image sets fixed. Use the saved water areas at MNDWI cut-offs 0.00, 0.05 and 0.10. Apply the same area curve to both quarters and subtract Q3 from Q4. The respective level changes are −7.23, −7.42 and −7.90 m in [threshold_check.csv](../Data/Outputs/Notebook/Tables/threshold_check.csv).

**Scene test.** Hold the cut-off at 0.05 and read the three saved area estimates from [scene_selection_areas.csv](../Data/Inputs/Tables/scene_selection_areas.csv). Recalculate storage for all 24 scenes, the 23 remaining after excluding 1 October, and the 22 remaining after also excluding 18 December. Q4 capacity changes from 43.65% to 44.71% and 45.20%. The notebook converts these saved selections rather than downloading and recompositing the omitted passes here.

Both tests retain the same storage curve. They assess classification and scene choice, leaving the bed-shape assumption untested.

### 10 · Construct comparable shorelines
Take the filled water areas for Q4 2017 and Q2 2024. Start with the same projected margin for each. Search for an inward buffer between 0 and 700 m. If the remaining polygon is too large, increase the buffer. Otherwise reduce it. Repeat 22 times.

Check that the result is valid and differs from the target by less than 0.0001 km² (100 m²). Plot each result against the original margin at the same scale. Matching total area does not recover the position of individual wet pixels. Section 20 reuses this procedure for the simulated maps.

## Terrain and catchment evidence

### 5 · Trace the DTM into the reservoir

Assign 2,041 m to the rasterised dam, interpolate voids and flood the terrain from the edges. Route across eight neighbours, keep land draining to the lake and accumulate the upstream cell count. Multiplying by 225 m² per cell gives the area used for the 0.5 km² threshold. Trace the 5,408 qualifying cells from 29 headwaters and 24 junctions to produce 53 reaches and five inlet points.

The five inlets capture 66.13 km² of upstream land. Include smaller paths when calculating runoff over 68.99 km². [Follow the full routing and inflow calculation](../hydrology/README.md) with the source rasters, crossing checks and unit conversions.

### 11 · Inspect the terrain and drainage divide
Read the original GEM-15 window with missing cells masked. Use the raster bounds for the elevation image and its colour scale in metres. Reproject the exported catchment to UTM zone 37S before overlaying the divide and dam margin.

Inspect the divide against the surrounding ridges. If it appears cut off, check the DTM window and the edge assertion in Section 5.2. The colour image shows the source terrain. The routing calculation used a separately conditioned surface.

![Elevation, accumulated drainage area, qualifying cells and traced reaches](figures/drainage.png)

### 12 · Read the network

Trace each branch towards the impoundment on the [catchment map](../Data/Outputs/Notebook/Imagery/Charts/catchment.png). The line attribute gives contributing area at the start of each reach. Successive reaches can share upstream land. Adding their attributes would count the same area more than once. The dashed downstream line is a candidate route.

### 13 · Compare runoff within the same season
Read [quarterly_flows.csv](../Data/Outputs/Notebook/Tables/quarterly_flows.csv). For each calendar quarter, average the complete runoff depths for that same quarter in 2010–2021. Divide the current depth by its matching mean, subtract one and multiply by 100. This compares Q4 with other Q4 values rather than with wetter quarters.

Amber bars indicate a negative anomaly and teal bars indicate a nonnegative anomaly. Later blanks reflect unavailable TerraClimate data. A runoff anomaly compares seasonal supply with its historical average. Storage deficit instead measures the gap between current and full capacity.

### 14 · Check the crossings and calculate reserve overlap
Read the six crossing points back from GeoJSON and project them to UTM. Require every point to lie within 1 m of the dam boundary. Section 5 checks the original snap at a tighter tolerance before export.

Verify that the three source features have IDs 124, 142 and 145 and identify the Aberdares. Repair invalid geometry and union the features before intersecting with the exported basin. Divide the overlap by the area of that same basin polygon. The overlap is 44.78 km², or 62.4% of 71.79 km².

Calculate the overlap before simplifying the reserve by 8 m for [forest.json](../Data/Outputs/Dashboard/forest.json). The gazetted boundary defines a legal area. Section 15 uses a different dataset to estimate tree-cover loss.

### 15.1 · Measure tree-cover loss within two boundaries
Read the Hansen loss-year grid and rasterise the basin and its intersection with the gazetted reserve on that grid. Check that all reserve-mask cells fall inside the basin. For each latitude row compute cell area on the WGS84 ellipsoid and divide square metres by 10,000 to obtain hectares. The rasterised reserve area must agree with the vector intersection within 0.1 km².

For each year from 2010 through 2025, select the code equal to year minus 2000. Sum its cell areas once for the basin and separately for the reserve overlap. The totals are 289.31 ha and 110.00 ha respectively. The reserve is already part of the basin. Do not add these numbers or interpret them as net forest change. The 2026 loss value remains unknown.

### 15.2 · Convert rainfall grids into basin totals
Use October 1991 as the reference grid. Build one polygon per CHIRPS cell and intersect it with the whole catchment in UTM zone 37S. Divide each intersection area by basin area. Ten cells have positive weights, which must sum to one within 0.000001. Section 5 instead excludes the reservoir when weighting land runoff.

Check all 72 October and November grids for 1991–2026 against the reference projection, shape and transform. Require values from zero up to, but excluding, 3,000 mm. Multiply each grid by the overlap weights and sum. Add October and November depths for each year before calculating the 1991–2020 mean.

For 2026, 184.59 mm plus 261.84 mm gives 446.43 mm. Relative to 576.01 mm, the anomaly is 100 × (446.43 / 576.01 − 1) = −22.50%. The output is [rainfall_oct_nov.csv](../Data/Outputs/Notebook/Tables/rainfall_oct_nov.csv).

![Rainfall cell totals, basin overlap weights and tree-cover loss pixels](figures/evidence.png)

**Read A and B together.** Each rainfall value in A is multiplied by the fraction of the basin in the corresponding cell in B. The map labels omit very small slivers, but the calculation includes all ten intersections. C uses a finer grid and a different unit, hectares of tree-cover loss.

### 15.3 · Match observations without using future information
For each year, subtract Q3 from Q4 for filled elevation and volume. Flag a pair when either quarter was interpolated. Join the October–November rainfall by year. Shift reserve loss forward by one row so the 2026 comparison uses 2025 loss.

The 17 annual pairs include three flagged pairs. Excluding these leaves 14. Requiring prior-year loss leaves 13 complete rows. Rank rainfall, loss and level change. To isolate rainfall, regress its ranks and the level-change ranks separately on an intercept and ranked loss, then correlate the two residual series. Swap the predictors for the loss comparison. Repeat after dropping each year in turn to see how much a single year changes the result.

### 15.4 · Test a conditional flow assumption
Keep the two briefing figures separate from measured releases. If 1.9 and 3.9 both mean m³/s and stay constant, their difference is −2 m³/s. Multiply by 86,400 seconds per day and divide by one million. The implied changes are −0.1728, −5.184 and −15.552 million m³ over 1, 30 and 90 days.

Save this illustration in [flow_scenario.csv](../Data/Outputs/Notebook/Tables/flow_scenario.csv). Check that the 0.05 threshold result from Section 9 matches the 2026 elevation change in [catchment_evidence.csv](../Data/Outputs/Notebook/Tables/catchment_evidence.csv). Neither the assumed rates nor their difference fills missing gauge values.

### 15.5 · Compare complete and incomplete years
Calculate Spearman’s rank correlation for all 17 pairs, the 14 without interpolation and the 13 unfilled pairs ending in 2025. This last subset excludes the provisional quarter and differs from the 13-row prior-loss sample. Compare these correlations with the two adjusted correlations and their leave-one-year-out ranges.

Write the annual records, rainfall reference, loss totals, threshold results and flow illustration to [evidence.json](../Data/Outputs/Dashboard/evidence.json). Read the aligned rainfall, level-change and loss panels by year. Shared timing alone cannot assign responsibility for the decline.

## Historical record

### 16.1 · Reconcile monthly and quarterly time series
Check for 68 consecutive quarters and 204 monthly dates starting in January 2010. Multiply each monthly mean flow by the actual days in that month and 86,400 seconds per day. Divide by one million for volume in million m³.

Sum the three monthly depths and volumes only when all months are present. Check quarterly rainfall and runoff against [quarterly_flows.csv](../Data/Outputs/Notebook/Tables/quarterly_flows.csv), including the positions of missing values. For Q1 2010 the reconstructed inflow proxy is 13.373 million m³. Keep the 2022–2026 inflow entries missing.

### 16.2 · Separate the inputs for simulation and testing
Join rainfall, runoff, proxy inflow, measured outflow and prior-year reserve loss to the storage calendar. The model uses the storage series. The joined evidence supports separate comparisons.

Keep a record eligible only if the image screen accepted it, it was not interpolated and it precedes Q4 2026. Use `level_m` and `storage_million_m3` for this restricted series. Use `simulation_volume` and `simulation_level` for all 68 quarters, including the provisional endpoint. Check four rows per year, finite levels and volumes between 0 and 70 million m³.

### 16.3 · Audit annual counts and unexplained changes
Write the annual counts to [monte_carlo_input_years.csv](../Data/Outputs/Notebook/Tables/Validation/monte_carlo_input_years.csv). The 58 eligible observations, nine interpolations and one provisional observation account for all 68 quarters. Compute consecutive changes from the full series, giving 67 transitions.

In [quarterly_history.csv](../Data/Outputs/Notebook/Tables/Validation/quarterly_history.csv), subtract the proxy inflow volume from the storage change to get `unresolved_million_m3`. The residual can include evaporation, withdrawals, spills, transfers, measurement error and timing differences. Missing inflow leaves the residual unknown. It cannot identify a measured release.

## Simulation and validation

### 17.1 · Fix the simulation experiment
Use seed 2036, 10,000 paths per scenario and 40 quarters beginning in Q1 2027. Start all paths at the provisional 30.5552 million m³ from Q4 2026. Use coefficients of 0 for Baseline, −0.1 for Pressure and +0.1 for Recovery. Multiply each by the fitted residual standard deviation to obtain a shift in million m³.

### 17.2 · Fit the seasonal model and draw historical residuals
Form each pair from the previous volume x and current volume y. Group by the destination quarter. The four groups contain 16, 17, 17 and 17 observations. Subtract each group’s means from x and y. Divide the sum of their cross-products by the sum of squared centred x values. Limit the resulting shared slope to 0–0.99. The fit gives 0.7259.

For each quarter, subtract the slope times mean x from mean y to obtain its intercept. Subtract the fitted value from each actual y. The sample standard deviation of these residuals is 7.5267 million m³. The scenario adjustments are therefore about ±0.7527 million m³ per step.

Sample a residual for the destination season. If the historical successor of the last sampled index belongs to that season, give it a 75% chance of continuing. Otherwise draw from the full matching season. All scenarios use the same sampled indices. Add the seasonal intercept, slope times prior simulated volume, residual and scenario adjustment. Clip each result to 0–70 million m³ and carry it into the next step.

### 17.3 · Convert simulated volume to comparable measures
For each path and quarter, let d be the cube root of volume divided by 70, with the division inside the root. Calculate elevation as 1,978 + 63d metres, area as 2.8d² km² and capacity as 100 × volume / 70. Convert all simulated values before taking percentiles. This reverses the storage relation used for the satellite record.

### 17.4 · Choose one continuous baseline run
For every baseline path, calculate its minimum capacity, final capacity and mean absolute change between successive simulated quarters. Find the median across paths for each of those three measures. Sum each path’s three squared deviations from the corresponding medians. Select the lowest score and convert the zero-based array index to a one-based run number.

The selected run is 9,183. Its 40 values belong to the same simulated trajectory. Connecting quarterly medians could select a different trajectory at every date.

### 17.8 · Run the paired scenarios
The preceding definitions prepare the model and plotting functions. This cell runs the simulation. Confirm that Q4 2026 is present as the starting value and excluded from scoring. Require 67 adjacent pairs for the full fit. Each scenario produces an array with 40 time rows and 10,000 path columns. Column j uses the same sequence of residual indices in all three scenarios.

### 17.9 · Test sensitivity to the historical inputs
Repeat the fit using only adjacent eligible observations. Keep the same starting volume, seed, scenario shifts and sampling rules. The restricted fit uses 51 pairs. Its baseline decade frequency is 32.66% compared with 64.78% for the complete fit. The difference reflects a change in the fitted sample as well as the available residuals.

Check Pressure ≤ Baseline ≤ Recovery for each corresponding path and quarter. Save both policy summaries in [monte_carlo_input_sensitivity.csv](../Data/Outputs/Notebook/Tables/Validation/monte_carlo_input_sensitivity.csv). Only the primary arrays go into [monte_carlo_paths.npz](../Data/Outputs/Notebook/Tables/Forecast/monte_carlo_paths.npz).

### 17.10 · Summarise quarters and years
For each quarter and scenario, compute the 5th, 25th, 50th, 75th and 95th percentiles across the 10,000 paths. Count the fraction strictly below 21 million m³. Write 120 rows to [monte_carlo_quarters.csv](../Data/Outputs/Notebook/Tables/Forecast/monte_carlo_quarters.csv).

For each calendar year, take the minimum and maximum within each path’s four quarters first. Calculate the medians of those extremes and count the paths whose minimum fell below 21 million m³. This produces 30 rows in [monte_carlo_annual.csv](../Data/Outputs/Notebook/Tables/Forecast/monte_carlo_annual.csv). Adding quarterly percentages would count repeated crossings more than once.

![The selected baseline run, simulated range and quarterly low-storage frequencies](figures/simulation.png)

### 18 · Test forecasts against later satellite estimates
Begin at Q4 2017. For each eligible starting quarter, refit the model using the available storage history through that date. Run the baseline with seed 2036 plus the starting row index. Score horizons of 1, 4, 8 and 12 quarters only where the target is eligible. The comparisons are against modelled satellite elevations, not independent gauge surveys.

**First test.** From Q4 2017, the Q1 2018 median was 2,019.97 m. The satellite estimate was 2,021.30 m, giving an error of −1.33 m. It fell inside the 2,011.71–2,030.41 m interval. Inspect the individual rows in [monte_carlo_hindcasts.csv](../Data/Outputs/Notebook/Tables/Validation/monte_carlo_hindcasts.csv).

Group errors by horizon. Average their absolute values for MAE and take the square root of their mean squares for RMSE. Count estimates within the inclusive 5th–95th percentile interval. The 1-, 4-, 8- and 12-quarter groups contain 33, 30, 26 and 22 tests. The shortest horizon covers 28 of 33 with an MAE of 2.86 m. The longest test spans three years, leaving the full ten-year horizon untested.

![One-quarter historical predictions and satellite estimates](../Data/Outputs/Notebook/Imagery/Forecast/monte_carlo_checks.png)

### 19 · Count low-storage events at the right time scale
Thirty percent of 70 million m³ is 21 million m³. Count storage strictly below this threshold. For a single quarter, count across paths in that row. For a decade, take the minimum of each path’s 40 quarters and count that path once if its minimum is below the threshold.

The decade totals are 6,478 Baseline, 7,933 Pressure and 5,191 Recovery paths out of 10,000 per scenario. The plot shows quarterly frequencies. The decade table also records the median minimum capacity and the median number of quarters below the threshold. These frequencies depend on the fitted history and scenario assumptions.

## Maps and dashboard delivery

### 20.1 · Prepare the background for the forecast map
Reuse the paired `context.jpg` and `context.json` when present. If they are missing, search Sentinel-2 imagery from 2023–2024 with scene cloud cover below 10%. Inspect at most the six least cloudy scenes and require at least 97% valid SCL classes in the local window. Use the 10 m red, green and blue bands for the image.

The saved backdrop is dated 28 January 2023. The metadata gives its UTM origin and dimensions. Its role is geographic context. The 2027 shoreline comes from simulated storage.

### 20.2 · Export the selected path as a table and polygons
Convert the 40 percentages for Run 9,183 to volume by multiplying by 0.7 million m³ per percentage point. Apply Section 17.3 to get area and level. Check 40 rows and capacity within 0–100%. Use the Section 10 buffer search in UTM for each area, then transform the polygons to longitude and latitude.

Match [monte_carlo_example.csv](../Data/Outputs/Notebook/Tables/Forecast/monte_carlo_example.csv) to [monte_carlo_example.geojson](../Data/Outputs/Notebook/Layers/Vector/Forecast/monte_carlo_example.geojson) by period. The dashboard embeds both readings and outlines in [forecast.json](../Data/Outputs/Dashboard/forecast.json). Run 9,183 reaches its minimum of 26.39% in Q4 2035 and ends at 53.09% in Q4 2036.

### 20.3 · Map percentiles and scenario medians separately
Convert each of the 120 scenario-quarter median areas to a polygon. Save the results in [monte_carlo_medians.geojson](../Data/Outputs/Notebook/Layers/Vector/Forecast/monte_carlo_medians.geojson) and pair each outline with its statistics in [outlook.json](../Data/Outputs/Dashboard/outlook.json).

For Q1 2027 Baseline, map the 5th, 50th and 95th percentile areas of 1.3105, 1.8219 and 2.3267 km². The three outlines share one margin and background. They describe simulated areas, not surveyed bank positions. Save the comparison in `monte_carlo_2027Q1.geojson` and its matching CSV.

Package the 12 comparison paths, selected example, first-quarter outlines, validation summaries, model settings and risk counts in [forecast.json](../Data/Outputs/Dashboard/forecast.json). The dashboard uses the summary values from all runs even though it displays only a small sample of paths.

![First-quarter 2027 baseline percentile shorelines](../Data/Outputs/Notebook/Imagery/Forecast/monte_carlo_2027Q1.png)

### 21 · Compare the endpoint with the full trajectory

Filter the [quarterly results](../Data/Outputs/Notebook/Tables/Forecast/monte_carlo_quarters.csv) to Q4 2036 and compare P05, P50 and P95 for each scenario. Compare those endpoints with the [decade minima](../Data/Outputs/Notebook/Tables/Forecast/monte_carlo_decade.csv). Run 9,183 ends at 53.09% yet crossed below 30% a year earlier. The last quarter alone misses that event.

### 22 · Check the forecast exports before delivery
Read back [outlook.json](../Data/Outputs/Dashboard/outlook.json). Check 68 history rows, 67 pairs and 120 scenario records, with 40 per scenario. Require median volumes in the 0–70 million m³ range and nondecreasing capacity percentiles from P05 through P95. Check that the exported levels match the table in the same order.

These checks validate counts, ordering and numerical consistency. The polygon area check runs earlier during the buffer search. Predictive accuracy is evaluated separately in Section 18.

### 23.1 · Build historical records and playback shapes
Read the 68 filled quarters in date order. Store each level, area, volume, capacity and interpolation flag with its area-matched shoreline. The historical export uses 20 bisection steps over 0–700 m. Check area within 0.0001 km² before simplifying by 1 m and rounding longitude and latitude to six decimals. The Section 10 and 20 notebook maps use 22 steps.

Add the margin, profile stations, context image and its four corners, and the original filled CSV to [data.json](../Data/Outputs/Dashboard/data.json). For smooth playback, make a second set of inward buffers in 0.5 m steps. Keep areas within the historical range and reverse the sequence into ascending area. The supplied [shorelines.json](../Data/Outputs/Dashboard/shorelines.json) has 259 intermediate shapes. These shapes add no observations.

### 23.2 · Build the two satellite display layers
First check `Data/Inputs/Imagery/dashboard`. Copy a saved layer when present. Only a missing input triggers a rebuild, after which the notebook saves a reusable copy.

For [clear.json](../Data/Outputs/Dashboard/clear.json), use the scene recorded in [data.json](../Data/Outputs/Dashboard/data.json). Read the 10 m RGB bands, subtract 1,000, clamp at zero and divide by 10,000. Use a 3 × 3 local brightness comparison to enhance contrast. Encode a WebP image with geographic corners. This display adjustment never enters MNDWI.

For [region.json](../Data/Outputs/Dashboard/region.json), read the RGB channels of 18 ESA WorldCover 2021 imagery tiles. Reduce each to 750 × 750 pixels, join six across and three down and encode a 4,500 × 2,250 JPEG. The regional mosaic supplies context when zoomed out.

### 23.3 · Validate the delivery files and refresh the inventory
Parse all nine JSON files and reject empty payloads. Compare the 68 historical rows in [data.json](../Data/Outputs/Dashboard/data.json) and 68 flow records in [hydro.json](../Data/Outputs/Dashboard/hydro.json) with the reservoir table. Check that [outlook.json](../Data/Outputs/Dashboard/outlook.json) has all 120 scenario quarters. Then enumerate files under `Data/Inputs` and `Data/Outputs`, recording each file’s role, category, relative path, format and bytes in `Data/inventory.csv`.

The hosted app requests data, forecast, hydro, forest and evidence when Story opens. It adds outlook, shorelines, clear and region for Analysis. The standalone HTML embeds the data at build time. Rebuild it after changes and verify a historical quarter and a forecast quarter in the dashboard.

## Rebuild the six processing figures

From the project root with the [notebook dependencies](../requirements-validation.txt) installed, run the following command.

```powershell
python docs/processing_figures.py
```

The [plotting script](processing_figures.py) reads the existing inputs and outputs and writes PNG files to [figures](figures/). It checks the grid alignment, areas, scene counts, reach counts, rainfall weights and selected simulation against the saved results. It requires the two 2026 index rasters. It does not download replacement scenes or rerun the full analysis.

The other charts in this guide are the notebook’s existing figures. Recreate them by running the corresponding sections. See the [source and attribution notes](../README.md#processing-methods-and-validation) and [GEM-15 attribution](../hydrology/README.md).
