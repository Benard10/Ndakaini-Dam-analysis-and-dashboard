# Ndakaini catchment and flow analysis
Run the notebook in order. Section 5 generates the drainage layers and Sections 11–14 show the basin and streams. Reload the hosted dashboard and select Catchment to inspect the latest outputs.

GEM-15 v1.1 DTM. This dataset is produced by Google. CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ . Source https://storage.googleapis.com/climate-and-sustainability/gem-15_v1.1.0/stac/catalog.json . The raw window, modified terrain, accumulation grid and watershed mask use EPSG:32737. GeoJSON layers use longitude and latitude. The modeled outlet is not verified. Discharge measurements can be added via Data/Inputs/Tables/outlet_gauge.csv using Quarter and Outflow_m3s columns. Missing values are unknown, not zero.

The five selected inlets have a 0.5 square kilometre stream initiation threshold. Stream area is contributing area at reach start. The inlet point attribute area is upstream land area in square kilometres. The zero area on the outlet point is a placeholder and does not represent drainage or release. Monthly climate data from TerraClimate via Microsoft Planetary Computer. Contains modified Copernicus Sentinel data (2023). See notebook for methods.


Section 15 analyses rainfall, forest change, flow scenarios and threshold sensitivity. The dashboard reads the resulting evidence.json.
