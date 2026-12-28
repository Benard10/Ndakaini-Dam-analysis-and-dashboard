# Modelling the Future Water Security of Ndakaini Dam under Climate Change, Land-Use Dynamics, Population Growth and Infrastructure Losses, 2010–2036
**Thika Reservoir, Kenya · Historical reconstruction and validation, 2010–2026**

The proposed scenario period is 2027–2036. The historical tests below assess predictive skill before any future scenarios are published.
Companion to `Ndakaini_Dam_Hydrological_Analysis_2010_2026.md`

How much open water can we see each quarter? What storage does its area imply? How does estimated inflow vary with rainfall? Which parts of a reservoir cross-section can we actually observe?

| Evidence | Time step | Interpretation |
|---|---|---|
| Landsat 5/7/8 and Sentinel-2 | Quarterly | Median spectral signal within the supplied shoreline |
| Area scaling | Quarterly | Model estimates conditional on the design anchors |
| TerraClimate | Monthly | Regional runoff converted to an inflow proxy |
| GEM-15 | Static | Terrain plus an illustrative submerged channel |

Run the notebook in order from the project folder with Python 3.12. Sections 1–15 process the inputs, Sections 16–22 reconstruct and simulate storage, and Section 23 checks the dashboard files. Existing outputs are replaced under their original names.

## 1 · Check the spatial footprint
The shapefile is the limit of the search for water. Compare its area with the stated 2.80 km² design area. A smaller boundary places a ceiling on detectable storage. A larger one can include wetlands. Inspect the transect before interpreting the profile. Longitude comes first in geographic coordinates. Southern latitudes are negative.

## 2 · Translate area into storage
For area $a$ in km² use $r=a/2.80$. The specification gives $V=70r^{1.5}$ million m³, depth at the wall $h=63\sqrt r$ m and surface elevation $1978+h$ m. These empirical curves share endpoints. They are not a surveyed stage–storage table. Mean depth differs from wall depth.

The inverse relation is $E=1978+63(V/70)^{1/3}$. Check the two December 2026 references independently. Neither value is a gauge reading supplied with this project.

## 3 · Retrieve optical scenes
Use the [Planetary Computer STAC catalog](https://planetarycomputer.microsoft.com/api/stac/v1). Search by quarter, then apply local pixel quality tests. Scene-wide cloud percentages can misrepresent conditions over a small dam. Use collection asset metadata for reflectance calibration where available. For Sentinel SAFE data without an explicit offset, subtract 1,000 DN from processing baseline 04.00 onward before scaling. Floor negative reflectances at zero to keep the index bounded.

Landsat QA bits 0–5 flag fill, dilated cloud, cirrus where available, cloud, shadow and snow. Sentinel SCL classes 4–7 include unclassified pixels. The 20 m grid resamples Landsat’s 30 m measurements without increasing their native detail.

## 4 · Measure water and preserve gaps
$$\mathrm{MNDWI}=(Green-SWIR_1)/(Green+SWIR_1)$$

Take the median of valid indices per pixel. Count pixels above 0.05 and multiply by 0.0004 km². The 0.00 and 0.10 thresholds test shoreline sensitivity. Their spread is not a statistical confidence interval. Missing pixels can understate area even after screening.

Require 95% valid coverage as a working criterion. Retain raw areas below the report's 0.35 km² cutoff for inspection because real drawdowns can also produce small areas. Flag estimates above design area for review. Leave rejected model values blank. Dates identify period starts, not acquisition dates.

### Parallel processing
The notebook processes up to four quarters at a time and keeps the final table in date order.

The notebook checks Data/Inputs first, including recent quarters. It uses a matching MNDWI raster when available, then saved water areas at the original threshold, then a matching quarterly summary. Only missing observations require network access. New composites are saved under Data/Inputs/Imagery/mndwi. Change IMAGE_VERSION after modifying masks or calibration.

Rerun Section 2 after a failed read. Transient failures retry after 5, 10 and 20 seconds. Keep the output tables closed when running the notebook.


### 4.1 · Estimate missing quarters
Interpolate water area in equal quarterly steps between accepted endpoints, then apply the same storage equations. Ignore low-coverage raw areas. Fill at most three consecutive missing quarters and never extrapolate. Longer gaps can conceal seasonal peaks or droughts. Use the original series for extremes and descriptive statistics. Columns ending in _filled combine accepted and interpolated values.

## 5 · Estimate monthly inflow from TerraClimate
The local TerraClimate grid is weighted by the part of each cell inside the contributing catchment. Multiply runoff depth in millimetres by the contributing area in km² and by 1,000. Divide the resulting volume by the seconds in that month to estimate mean m³/s.

**Coverage check.** The trial returned January 2010 through December 2021 (144 months). Check the latest nonempty date on each run before interpreting the 2022–2026 gap.

## 6 · Trace the valley from north to south
Sample the conditioned GEM-15 DTM about every 15 m along the specified line. Retain terrain outside the reservoir to show the banks. Within the longest continuous polygon crossing, draw a symmetric V from full supply to the assumed bed. The location and depth of this channel are hypotheses. A satellite DEM cannot recover underwater terrain. The routing surface assigns 2,041 m to the reservoir mask and fills nearby gaps. Its flat portion is a reference surface, not measured water elevation. See README.md for equations and units.

## 7 · Summarise coverage and extremes
Use accepted quarters for comparisons. Annual minima are minima of quarterly composites. A short December event may be invisible in a three-month median. Compare years with similar coverage and inspect the sensor change in 2016 before attributing shifts to hydrology.

## 8 · Compare storage, surface level, inflow and channel geometry
Open circles identify interpolated quarters. Read the storage, inflow and channel plots together and check the coverage dates.

## 9 · Interpretation and validation
1. Compare the lowest accepted quarters with 2010, 2017–2019 and late 2026. Report clear coverage and the area range across thresholds alongside each minimum. An incomplete quarter can change as new scenes arrive.
2. Check whether low inflow precedes falling storage. Rainfall and runoff are monthly depths. Sum them over a quarter only when all three months are present. A storage change also includes releases, withdrawals, direct rainfall, evaporation and seepage.
3. Before operational use, compare estimates with dated gauge levels, release records and an authoritative elevation–area–volume curve. Replace the synthetic channel with surveyed soundings and verify the elevation datum.
4. To repeat an analysis after changing calibration or masks, change IMAGE_VERSION in Section 2.1. Inspect the Status column before using any CSV. Empty values indicate missing evidence.

**Source trail** · Local Markdown specification and boundary · [Landsat](https://planetarycomputer.microsoft.com/dataset/landsat-c2-l2) · [Sentinel-2](https://planetarycomputer.microsoft.com/dataset/sentinel-2-l2a) · [TerraClimate](https://planetarycomputer.microsoft.com/dataset/terraclimate) · [Copernicus DEM](https://planetarycomputer.microsoft.com/dataset/cop-dem-glo-30)

## 10 · Compare the reconstructed shorelines
Section 10 compares estimated shorelines for two quarters. The dashboard supports playback and zoom.

## 11 · Aberdare drainage and reservoir inflow
Section 5 reads GEM-15 terrain and the climate grid. It writes the routing products to Data/Outputs/Notebook/Layers/Raster. The hydrology folder stores the original catalogue metadata.

[Google GEM-15 v1.1](https://developers.google.com/earth-engine/datasets/catalog/projects_climate-and-sustainability_assets_gem-15_v1_1) · This dataset is produced by Google · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This analysis modifies the DTM by filling gaps and routing runoff. The product is experimental. Its 15 m spacing does not imply 15 m boundary accuracy.

### 11.1 · Static STAC and windowed reads
The [catalog](https://storage.googleapis.com/climate-and-sustainability/gem-15_v1.1.0/stac/catalog.json) uses relative child and item links. Section 5.1 follows the collection, m10_p30 region and w36sm1 item. The full analysis rectangle lies within this item. Read only the **dtm** Cloud Optimized GeoTIFF window in EPSG:32737. Elevation is in metres relative to EGM2008. Retain the raw masked values separately from the routing surface.

## 12 · Delineate the contributing area and snap streams
1. Rasterize the supplied full boundary. Impose a level 2,041 m reservoir for routing only. Interpolate remaining voids within 100 cells. Water is masked in GEM-15. This procedure cannot recover bathymetry.
2. Start a priority flood at the terrain perimeter. Route each non-lake cell to the steepest downslope D8 neighbour on the filled surface. Retain the flood parent on flats. Stop contributions at the **first** lake cell. Reject basins reaching the raster edge.
3. Accumulate upstream cell counts using 225 m² per cell. Trace reaches above 0.5 km². Project each terminal point to the nearest point on the supplied polygon boundary. Sub-threshold drainage remains in the area balance.
4. Of the lake exits that do not drain back to the lake, use the one nearest the reference wall (36.8503 E, 0.8203 S). Snap to the boundary and follow 230 downstream cells. This is a surface route hypothesis, about 157 m from the reference point. Confirm with spillway coordinates before operational use.

The modeled boundary includes 71.79 km², approximately 4.3% below the Markdown estimate of 75 km². Validate against surveyed drainage, diversions and culverts. No individual channel names are assumed.

## 13 · Water stress indicators and discharge
Intersect each TerraClimate grid cell with the contributing land polygon in UTM. Use overlap fractions to weight monthly precipitation and runoff depths. This replaces the earlier rectangular proxy for this section. Retain the original analysis for comparison. For a complete quarter, inflow in m³/s equals runoff in mm times land area in km² times 1,000 divided by seconds in the quarter. This assumes same-month delivery without diversions or routing delay. The modeled area excludes direct reservoir precipitation.

**Runoff anomaly** is the percentage departure from the 2010?2021 mean for the same calendar quarter. Negative values indicate relatively dry conditions. **Storage deficit** is 100 minus modeled percentage capacity. These are supply indicators, not a demand-to-supply stress index. Do not extrapolate runoff beyond available climate data.

**Outflow** remains missing unless a file named Data/Inputs/Tables/outlet_gauge.csv contains unique Quarter labels such as 2019Q4 and nonnegative quarterly mean Outflow_m3s. Include only measured downstream discharge. Rerun section 12 and rebuild the dashboard after adding it. Storage changes alone cannot identify downstream releases, withdrawals, evaporation and seepage separately.

## 14 · Supply the dashboard data
Section 5 writes hydro.json. Section 23 verifies all nine layers. Reload the hosted dashboard to read the updated data.

## 15 · What could explain the 2026 decline?

I compare three independent lines of evidence with the quarterly storage model. CHIRPS estimates rainfall over the mapped catchment, Hansen records tree-cover loss, and a December briefing describes the direction of the flow imbalance. The briefing is not a gauge series. I keep its scenario separate from the operational data.

Run from the project root. This section can run independently using the saved inputs. The 73 small GeoTIFFs retain their source URLs. See README section 15 for formulas, checks and references. Run Section 15 to fetch **missing** source windows.

### 15.1 · Compare like periods

I use October and November because December 2026 is incomplete. Q4 minus Q3 compares two satellite composites, not water levels recorded on specific dates. A negative change means the modelled level fell. A missing 2026 forest observation is unknown, not zero. The reserve is a subset of the catchment.

To test whether the signs persist, I exclude quarters with interpolated values, compare previous-year reserve loss with current-year level change, and repeat the partial rank calculations after omitting each year in turn. The resulting range measures sensitivity to individual years. It is not a confidence interval.

### 15.2 · Flow scenario and interpretation

[People Daily](https://peopledaily.digital/insights/nairobi-water-shortage-why-ongoing-rain-in-the-capital-isnt-filling-ndakaini-dam) reported figures of 1.9 entering and 3.9 leaving. Only if both represent concurrent m³/s can they be scaled to volumes. No duration is confirmed. The calculation omits direct rain, evaporation, groundwater and transfers. Do not use it to validate the storage model.

The 2026 rainfall shortfall and reported imbalance are consistent with depletion. The rank relationships are weak and change sign when individual years are removed. These records cannot quantify logging’s contribution. A dated harvest inventory, matched gauge observations and daily withdrawals would help separate those effects.