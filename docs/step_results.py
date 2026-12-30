"""Refresh the result tables in the notebook and README from saved project data."""
import json
import os
import re
from pathlib import Path
from io import BytesIO
from base64 import b64decode
import subprocess

import numpy as np
import pandas as pd
import pyproj
from PIL import Image

os.environ["PROJ_DATA"] = os.environ["PROJ_LIB"] = pyproj.datadir.get_data_dir()
import geopandas as gpd
import rasterio

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "Data/Inputs"
NB = ROOT / "Data/Outputs/Notebook"
WEB = ROOT / "Data/Outputs/Dashboard"
T = NB / "Tables"
V = T / "Validation"
F = T / "Forecast"
R = NB / "Layers/Raster"
G = NB / "Layers/Vector"
notebook = ROOT / "Ndakaini_Dam_Water_Security_2010_2036.ipynb"
results = {}


def payload(name):
    return json.loads((WEB / (name + ".json")).read_bytes())


def result(step, title, columns, rows, source, note=""):
    def line(values):
        assert len(values) == len(columns)
        return "| " + " | ".join(map(str, values)) + " |"
    link = source.relative_to(ROOT).as_posix()
    assert source.exists()
    parts = [f"**{step} · {title}**", "", line(columns), line(["---"] * len(columns))]
    parts.extend(line(row) for row in rows)
    parts.extend(["", f"[Inspect {source.name}]({link})" + (" · " + note if note else "")])
    results[step] = "\n".join(parts)


def raster(path):
    with rasterio.open(path) as src:
        return src.read(1), src.transform, src.crs.to_epsg()


def dimensions(a):
    return f"{a.shape[0]:,} × {a.shape[1]:,}"


def count(path):
    return len(json.loads(path.read_bytes())["features"])


margin = INPUT / "Vector/Ndakaini Dam.shp"
dam = gpd.read_file(margin)
geo = dam.to_crs(32737).geometry.union_all()
centre = gpd.GeoSeries([geo], crs=32737).centroid.to_crs(4326).iloc[0]
result("1.1", "Files needed to read the dam margin", ["Component", "Role", "Bytes"],
       [(ext, label, f"{margin.with_suffix(ext).stat().st_size:,}") for ext, label in
        [(".shp","Geometry"),(".shx","Feature index"),(".dbf","Attributes"),(".prj","Coordinate system")]], margin.parent)
result("1.2", "Geometry checks", ["Features","Geometry","Valid","Source projection"],
       [[len(dam), geo.geom_type, f"{dam.is_valid.sum()} of {len(dam)}", str(dam.crs)]], margin.parent)
result("1.3", "Projected area and geographic centre", ["Mapped area","Design area","Longitude","Latitude"],
       [[f"{geo.area/1e6:.3f} km²","2.800 km²",f"{centre.x:.5f}°",f"{centre.y:.5f}°"]],margin.parent)
result("1.4", "Bounds of the fixed search window", ["West","South","East","North"],
       [[f"{v:.5f}°" for v in dam.to_crs(4326).total_bounds]], NB/"Imagery/Charts/boundary.png")
raw = T/"ndakaini_reservoir_timeseries_2010_2026.csv"
filled = T/"ndakaini_reservoir_interpolated.csv"
obs = pd.read_csv(filled)
obs.index = pd.PeriodIndex(obs.Date, freq="Q").astype(str)
assert len(obs)==68 and obs.index.is_unique
result("2.1","Check the assumed storage curve",["Area (km²)","Level (m)","Volume (million m³)","Capacity"],
       [[f"{r*2.8:.2f}",f"{1978+63*np.sqrt(r):,.2f}",f"{70*r**1.5:.2f}",f"{100*r**1.5:.1f}%"] for r in (0,.25,1)],
       NB/"Imagery/Charts/geometry.png","These are calibration examples, not field observations.")
grids = []
for q in ["2026Q3","2026Q4"]:
    tif, = (INPUT/"Imagery/mndwi").glob(f"*/{q}.tif")
    a,tr,epsg = raster(tif)
    pixels = (a>.05).sum()
    assert np.isclose(pixels*abs(tr.determinant)/1e6,obs.loc[q].Area_km2)
    grids.append([q,dimensions(a),f"{np.isfinite(a).sum():,}",f"{pixels:,}",f"{obs.loc[q].Area_km2:.4f}"])
result("2.2","Read the saved median index grids",["Quarter","Rows × columns","Valid pixels","Water pixels","Water (km²)"],grids,tif.parent,
       "20 m pixels. The original scene bands are not included.")
result("2.3","Apply the coverage and area tests",["Quarter","Coverage","Raw area (km²)","Decision"],
       [[q,f"{obs.loc[q].Clear_fraction:.2%}",f"{obs.loc[q].Area_km2:.4f}",obs.loc[q].Status] for q in ("2010Q2","2026Q3","2026Q4")],raw)
result("2.4","Reconcile the calendar by sensor",["Source","Quarters","Scenes","Passed","Low coverage"],
       [[s,len(g),int(g.Scenes.sum()),sum(g.Status=="accepted"),sum(g.Status=="low coverage")] for s,g in obs.groupby("Sensor")],raw,
       "The image screen includes the provisional final quarter. Section 16 applies stricter scoring rules.")
result("3","Trace the inputs used in this run",["Input","Quarters","First","Last"],
       [[s,len(g),g.index[0],g.index[-1]] for s,g in obs.groupby("Source")],raw)
result("3.1","Read the image dates",["Image","Use","Grid spacing"],
       [["28 Jan 2023","Natural-colour location reference","10 m"],["Q3 and Q4 2026","Quarterly water classification","20 m"]],INPUT/"Imagery/context.json")
result("4","Follow one rejected quarter through interpolation",["Period","Raw km²","Used km²","Filled?","Storage (million m³)"],
       [[q,f"{r.Area_km2:.4f}",f"{r.Area_km2_filled:.4f}","Yes" if r.Interpolated else "No",f"{r.Volume_MCM_filled:.2f}"] for q,r in obs.iloc[:3].iterrows()],filled,
       "The midpoint is calculated in area before converting it to volume.")
dtm = INPUT/"Imagery/gem15_dtm.tif"
z,tr,crs = raster(dtm)
result("5.1","Inspect the source terrain",["Grid","Cell width","Projection","Finite elevations"],
       [[dimensions(z),f"{tr.a:g} m",f"EPSG:{crs}",f"{np.isfinite(z).mean():.2%}"]],dtm)
mask = raster(R/"catchment_mask.tif")[0].astype(bool)
acc = raster(R/"accumulation_km2.tif")[0]
with np.load(R/"routing.npz") as r:
    lake=r["lake"]
    selected=mask & ~lake & (acc>=.5)
    deg=np.bincount(r["parent"][selected],minlength=mask.size)[selected.ravel()]
result("5.2","Account for the drainage area",["Grid class","Cells","Area (km²)"],
       [[n,f"{m.sum():,}",f"{m.sum()*abs(tr.determinant)/1e6:.4f}"] for n,m in
        [("Reservoir",lake),("Contributing land",mask & ~lake),("Basin including water",mask)]],R/"catchment_mask.tif",
       "The land polygon used for climate weights follows the exact margin.")
climate = INPUT/"Tables/climate_grid.csv"
cl = pd.read_csv(climate)
result("5.3","Check climate coverage before weighting",["Grid locations","Months","Rows","Last month"],
       [[len(cl[["lat","lon"]].drop_duplicates()),cl.time.nunique(),f"{len(cl):,}",cl.time.max()[:7]]],climate)
crossings = json.loads((G/"crossings.geojson").read_bytes())["features"]
inlets = [x["properties"] for x in crossings if x["properties"]["name"].startswith("Inlet")]
assert sum(deg!=1)==count(G/"streams.geojson")
result("5.4","Trace qualifying cells into reaches",["Selected cells","Headwaters","Junctions","Reaches","Inlets"],
       [[f"{selected.sum():,}",sum(deg==0),sum(deg>1),count(G/"streams.geojson"),len(inlets)]],G/"streams.geojson")
profile = T/"ndakaini_cross_section_profile.csv"
stations = pd.read_csv(profile)
channel = stations[stations.In_channel]
result("6","Locate the modelled cross-section",["Stations","First bank","Midpoint","Second bank","Width"],
       [[len(stations),f"{channel.Distance_m.min():.2f} m",f"{(channel.Distance_m.min()+channel.Distance_m.max())/2:.2f} m",f"{channel.Distance_m.max():,.2f} m",f"{channel.Distance_m.max()-channel.Distance_m.min():.2f} m"]],profile,
       "Distances run south from the northern endpoint.")
annual = V/"monte_carlo_input_years.csv"
years = pd.read_csv(annual)
result("7","Years with interpolated or provisional values",["Year","Eligible","Interpolated","Provisional"],
       years.loc[years.accepted<4,["year","accepted","interpolated","provisional"]].values.tolist(),annual)
result("8","Convert the measured change in area",["Period","Area (km²)","Level (m)","Volume (million m³)","Capacity"],
       [[q,f"{r.Area_km2:.4f}",f"{r.Water_Level_m:,.2f}",f"{r.Volume_MCM:.2f}",f"{r.Capacity_Pct:.2f}%"] for q,r in obs.tail(2).iterrows()],filled)
passes = V/"satellite_ground_check.csv"
single = pd.read_csv(passes)
result("8.1","Compare individual passes against the 95% rule",["Date","Clear","Capacity from pass"],
       [[r.date,f"{r.clear_pct:.2f}%",f"{r.capacity_pct:.2f}%" if pd.notna(r.capacity_pct) else "Withheld"] for r in single.itertuples() if r.date in ("2019-12-15","2026-12-13","2026-12-20")],passes)
thresholds=T/"threshold_check.csv"
result("9","Reclassify Q3 and Q4 2026",["MNDWI cut-off","Level change (m)","Volume change (million m³)"],
       [[f"{a:.2f}",f"{b:.2f}",f"{c:.2f}"] for a,b,c in pd.read_csv(thresholds).values],thresholds)
outlines = []
for period in ("2017Q4","2024Q2"):
    target = obs.loc[period].Area_km2_filled
    lo, hi = 0, 700
    for _ in range(22):
        mid=(lo+hi)/2
        difference=geo.buffer(-mid,quad_segs=3).area-target*1e6
        if difference>0:
            lo=mid
        else:
            hi=mid
    assert abs(difference)<100
    outlines.append([period,f"{target:.4f}",f"{mid:.2f}",f"{abs(difference):.2f}"])
result("10","Check the two modelled outlines",["Period","Target area (km²)","Inward buffer (m)","Area error (m²)"],
       outlines,NB/"Imagery/Charts/shorelines.png")
result("11","Check that the catchment fits inside the elevation window",["Basin cells on outer edge","Lowest source elevation in basin","Highest"],
       [[int(mask[[0,-1]].sum()+mask[1:-1,[0,-1]].sum()),f"{np.nanmin(z[mask]):,.1f} m",f"{np.nanmax(z[mask]):,.1f} m"]],R/"catchment_mask.tif")
result("12","Rank the channels at the shoreline",["Inlet","Upstream land (km²)"],
       [[r["name"],f"{r['area']:.3f}"] for r in inlets],G/"crossings.geojson",
       "Small paths below the stream threshold still contribute to inflow.")
flow=T/"quarterly_flows.csv"
flows=pd.read_csv(flow)
result("13","Compare the same season across years",["Period","Runoff (mm)","Seasonal anomaly","Mean inflow (m³/s)"],
       [[r.Quarter,f"{r.Runoff_mm:.2f}",f"{r.Runoff_anomaly_pct:+.1f}%",f"{r.Inflow_m3s:.3f}"] for r in flows.dropna(subset=["Runoff_mm"]).iloc[[0,1,2,3]].itertuples()],flow,
       "Each row uses its own calendar quarter’s 2010–2021 reference.")
forest=payload("forest")["features"][0]["properties"]
points=gpd.read_file(G/"crossings.geojson").to_crs(32737)
result("14","Verify the crossings and reserve intersection",["Crossings within 1 m","Reserve inside basin","Share of basin"],
       [[f"{sum(points.distance(geo.boundary)<1)} of {len(points)}",f"{forest['overlap_km2']:.2f} km²",f"{forest['share']:.1f}%"]],WEB/"forest.json")
ev=payload("evidence")
evidence=T/"catchment_evidence.csv"
e=pd.read_csv(evidence)
rain=T/"rainfall_oct_nov.csv"
rainfall=pd.read_csv(rain)
result("15","Inventory the evidence rasters",["Input","Saved grids","Years","Measurement"],
       [["CHIRPS",len(list((INPUT/"Imagery/evidence").glob("????.??.tif"))),"1991–2026","October and November rainfall"],
        ["Hansen",int((INPUT/"Imagery/evidence/lossyear.tif").exists()),"2010–2025 analysed","Year of tree-cover loss"]],INPUT/"Imagery/evidence")
result("15.1","Sum annual loss over the two masks",["Area","Loss (ha)","Last observed year"],
       [[label,f"{e[k].sum():.2f}",int(e.loc[e[k].notna(),"year"].max())] for label,k in [("Whole basin","basin_ha"),("Reserve within basin","reserve_ha")]],evidence)
result("15.2","Weight and combine October and November rainfall",["Year","October (mm)","November (mm)","Combined (mm)","Anomaly"],
       [[r.year,f"{r.oct_mm:.2f}",f"{r.nov_mm:.2f}",f"{r.rain_mm:.2f}",f"{r.anomaly_pct:+.2f}%"] for r in rainfall.tail(3).itertuples()],rain,
       f"1991–2020 combined mean = {ev['normal']['rain_mm']:.2f} mm.")
result("15.3","Match each year to Q4 minus Q3",["Year","Level change (m)","Volume change (million m³)","Prior loss (ha)"],
       [[r.year,f"{r.level_change_m:+.2f}",f"{r.storage_change_million_m3:+.2f}",f"{r.prior_loss_ha:.2f}"] for r in e.tail(3).itertuples()],evidence)
scenario=T/"flow_scenario.csv"
result("15.4","Illustrate a constant −2 m³/s imbalance",["Days","Conditional change (million m³)"],
       [[r.days,f"{r.net_million_m3:.4f}"] for r in pd.read_csv(scenario).itertuples()],scenario,"These assumptions are separate from gauge measurements.")
result("15.5","Check how individual years affect the result",["Predictor","Adjusted rank correlation","Leave-one-year-out range"],
       [[label,f"{ev[k]['r']:.3f}",f"{ev[k]['low']:.3f} to {ev[k]['high']:.3f}"] for label,k in [("Rainfall","rain_partial"),("Prior reserve loss","loss_partial")]],WEB/"evidence.json",
       f"Both ranges cross zero in the {ev['n']}-year sample.")
history=V/"quarterly_history.csv"
hist=pd.read_csv(history)
result("16.1","Reconcile the first quarter",["Month","Days","Inflow (m³/s)","Volume (million m³)"],
       [[str(r.Date.date())[:7],r.Date.days_in_month,f"{r.Inflow_m3s:.4f}",f"{r.Inflow_m3s*r.Date.days_in_month*.0864:.4f}"] for r in pd.read_csv(T/"monthly_inflow.csv",parse_dates=["Date"]).head(3).itertuples()],T/"monthly_inflow.csv",
       f"Q1 2010 total = {hist.proxy_in_million_m3.iloc[0]:.4f} million m³.")
result("16.2","Distinguish model inputs from validation targets",["Class","Quarters","Simulation","Scoring"],
       [[name,int(hist[k].sum()),"Yes",score] for name,k,score in [("Eligible","eligible","Yes"),("Interpolated","Interpolated","No"),("Provisional","provisional","No")]],history)
result("16.3","Reconcile the historical series",["Years","Storage rows","Changes","Complete inflow quarters"],
       [[len(years),len(hist),hist.change_million_m3.count(),hist.proxy_in_million_m3.count()]],history)
forecast=payload("forecast")
paths=F/"monte_carlo_paths.npz"
with np.load(paths) as archive:
    sims={k:archive[k] for k in archive.files}
base=sims["Baseline"]
example=F/"monte_carlo_example.csv"
run=pd.read_csv(example)
k=int(run.run.iloc[0])-1
np.testing.assert_allclose(run.capacity_pct,base[:,k]*100/70)
quarters=F/"monte_carlo_quarters.csv"
q=pd.read_csv(quarters)
decade=F/"monte_carlo_decade.csv"
sens=V/"monte_carlo_input_sensitivity.csv"
sensitivity=pd.read_csv(sens)
result("17.1","Translate each scenario into a quarterly shift",["Scenario","Multiplier","Shift (million m³)"],
       [[name,f"{shift:+.1f}",f"{shift*forecast['sigma']:+.4f}"] for name,shift in [("Baseline",0),("Pressure",-.1),("Recovery",.1)]],WEB/"forecast.json")
result("17.2","Count transitions by destination quarter",["Q1","Q2","Q3","Q4","Fitted slope","Residual SD (million m³)"],
       [[*forecast["pool"],f"{forecast['phi']:.4f}",f"{forecast['sigma']:.4f}"]],WEB/"forecast.json")
result("17.3","Convert baseline storage back to area and elevation",["Median for","Volume (million m³)","Area (km²)","Level (m)","Capacity"],
       [[f"{r.year} Q{r.q}",f"{r.volume:.2f}",f"{r.area:.4f}",f"{r.level:,.2f}",f"{r.capacity:.2f}%"] for r in q[q.scenario=="Baseline"].iloc[[0,-1]].itertuples()],quarters)
pct=base*100/70
metrics=np.array([pct.min(0),pct[-1],np.abs(np.diff(pct,axis=0)).mean(0)])
target=np.median(metrics,axis=1)
assert np.argmin(((metrics-target[:,None])**2).sum(0))==k
result("17.4","Verify the selected run against the three selection criteria",["Series","Minimum","Final","Mean absolute change (points)"],
       [[label,f"{m[0]:.2f}%",f"{m[1]:.2f}%",f"{m[2]:.2f}"] for label,m in [("Median of each metric",target),(f"Run {k+1:,}",metrics[:,k])]],paths)
result("17.5","Align the time axis with the source table",["Position","Quarter","Run","Capacity"],
       [[i+1,run.period[i],int(run.run[i]),f"{run.capacity_pct[i]:.2f}%"] for i in [0,3,39]],example)
result("17.6","Compare one path with the full baseline distribution",["Quarter","P05","Selected path","P50","P95"],
       [[run.period[i],*[f"{v:.2f}%" for v in (np.percentile(pct[i],5),pct[i,k],np.median(pct[i]),np.percentile(pct[i],95))]] for i in [0,35,39]],quarters)
result("17.7","Track the same path through its low point",["Milestone","Quarter","Level (m)","Capacity"],
       [[label,run.period[i],f"{run.level_m[i]:,.2f}",f"{run.capacity_pct[i]:.2f}%"] for label,i in [("Start",0),("Lowest",run.capacity_pct.idxmin()),("End",len(run)-1)]],example)
assert ((sims["Pressure"]<=base)&(base<=sims["Recovery"])).all()
result("17.8","Verify the simulation arrays",["Scenario","Quarters","Paths","Values outside 0–70 million m³"],
       [[name,*a.shape,int((~np.isfinite(a)|(a<0)|(a>70)).sum())] for name,a in sims.items()],paths)
result("17.9","Test the effect of using only eligible pairs",["Scenario","All quarters","Eligible pairs only","Difference (points)"],
       [[name,f"{values[0]:.2f}%",f"{values[1]:.2f}%",f"{values[0]-values[1]:+.2f}"] for name in sims for values in [sensitivity[sensitivity.scenario==name].below30_decade_pct.to_numpy()]],sens,
       "Each entry counts paths below 30% at least once during the decade.")
yearly=pd.read_csv(F/"monte_carlo_annual.csv")
result("17.10","Compare four quarterly counts with one annual count",["Baseline 2027","Q1","Q2","Q3","Q4","Any quarter"],
       [["Below 30%",*[f"{v:.2f}%" for v in q[(q.scenario=="Baseline")&(q.year==2027)].below30_pct],f"{yearly[(yearly.year==2027)&(yearly.scenario=='Baseline')].any_quarter_below30_pct.iloc[0]:.2f}%"]],F/"monte_carlo_annual.csv")
result("17.11","Check the comparison chart against the source array",["Displayed runs","Baseline population","Selected run","Values checked"],
       [[12,base.shape[1],f"{k+1:,}",len(run)]],NB/"Imagery/Forecast/monte_carlo_comparison.png",
       "The selected trajectory matches its source column in every quarter.")
checks=V/"monte_carlo_checks.csv"
result("18","Check forecast errors by lead time",["Quarters ahead","Tests","MAE (m)","RMSE (m)","Inside P05–P95"],
       [[r.horizon,r.n,f"{r.mae_m:.2f}",f"{r.rmse_m:.2f}",f"{r.coverage_pct:.1f}%"] for r in pd.read_csv(checks).itertuples()],checks)
result("19","Count each path once across 40 quarters",["Scenario","Paths below 30%","Total paths","Decade frequency"],
       [[name,f"{(a.min(0)<21).sum():,}",f"{a.shape[1]:,}",f"{(a.min(0)<21).mean():.2%}"] for name,a in sims.items()],decade)
scene,origin,size=json.loads((INPUT/"Imagery/context.json").read_bytes())
result("20.1","Verify the image used as a map backdrop",["Scene date","Size (pixels)","Ground coverage","Purpose"],
       [[pd.to_datetime(scene.split("_")[2][:8]).date(),f"{size[0]} × {size[1]}",f"{size[0]*10:,} × {size[1]*10:,} m","Location reference"]],INPUT/"Imagery/context.jpg")
example_map=G/"Forecast/monte_carlo_example.geojson"
example_geo=gpd.read_file(example_map)
assert run.period.tolist()==example_geo.period.tolist()
result("20.2","Match selected-run polygons to the quarterly table",["First period","Last period","CSV rows","Polygons","Valid geometries"],
       [[run.period.iloc[0],run.period.iloc[-1],len(run),len(example_geo),example_geo.is_valid.sum()]],example_map)
first=F/"monte_carlo_2027Q1.csv"
result("20.3","Map the Q1 2027 baseline percentiles",["Outline","Area (km²)","Level (m)","Capacity"],
       [[r.estimate,f"{r.area_km2:.4f}",f"{r.level_m:,.2f}",f"{r.capacity_pct:.2f}%"] for r in pd.read_csv(first).itertuples()],first)
result("21","Compare capacity at the end of 2036",["Q4 scenario","P05","Median","P95","Median level (m)"],
       [[r.scenario,f"{r.capacity5:.2f}%",f"{r.capacity50:.2f}%",f"{r.capacity95:.2f}%",f"{r.level:,.2f}"] for r in q[(q.year==2036)&(q.q==4)].itertuples()],quarters,
       "Endpoint percentiles do not describe how often a path crossed the threshold earlier.")
outlook = pd.DataFrame(payload("outlook"))
medians = gpd.read_file(G/"Forecast/monte_carlo_medians.geojson")
audit=[]
for name in sims:
    rows=q[q.scenario==name]
    exported=outlook[outlook.scenario==name]
    shapes=medians[medians.scenario==name]
    ordered=(np.diff(rows[["capacity5","capacity25","capacity50","capacity75","capacity95"]],axis=1)>=0).all(axis=1)
    assert len(rows)==len(exported)==len(shapes)==40 and ordered.all()
    assert rows[["year","q"]].values.tolist()==exported[["year","q"]].values.tolist()
    np.testing.assert_allclose(rows.level,exported.level)
    audit.append([name,len(rows),len(exported),int(shapes.is_valid.sum()),int(ordered.sum())])
result("22","Reconcile the scenario exports",["Scenario","CSV rows","JSON rows","Valid polygons","Ordered percentile sets"],
       audit,G/"Forecast/monte_carlo_medians.geojson","All exported median levels agree with the quarterly table.")
data=payload("data")
shores=payload("shorelines")
assert np.all(np.diff([s[0] for s in shores])>=0)
result("23.1","Separate observations from playback frames",["Historical quarters","Interpolated","Profile stations","Intermediate shapes"],
       [[len(data["rows"]),sum(r["estimated"] for r in data["rows"]),len(data["profile"]),len(shores)]],WEB/"data.json",
       "Intermediate shapes smooth the animation without adding measurements.")
image_rows=[]
for name in ["clear","region"]:
    with Image.open(BytesIO(b64decode(payload(name)["image"].split(",")[1]))) as img:
        image_rows.append([name+".json",img.format,f"{img.width:,} × {img.height:,}","Local satellite view" if name=="clear" else "Regional overview"])
result("23.2","Decode the packaged satellite backgrounds",["Layer","Encoding","Pixels","Display"],image_rows,INPUT/"Imagery/dashboard")
hydro=payload("hydro")
checks_by_file={
    "data":f"{len(data['rows'])} historical quarters",
    "forecast":f"{len(forecast['example']['quarters'])} selected quarters",
    "hydro":f"{len(hydro['streams']['features'])} reaches and {len(hydro['flow'])} flow records",
    "forest":f"{forest['overlap_km2']:.2f} km² reserve overlap",
    "evidence":f"{len(ev['years'])} annual comparisons",
    "outlook":f"{len(outlook)} scenario quarters",
    "shorelines":f"{len(shores)} playback shapes",
    "clear":image_rows[0][2]+" pixels",
    "region":image_rows[1][2]+" pixels",
}
assert len(data['rows'])==len(hydro['flow'])==len(obs)
result("23.3","Check the nine files delivered to the dashboard",["First loaded","File","Result","Bytes"],
       [["Story" if i<5 else "Analysis",f"[{name}.json](Data/Outputs/Dashboard/{name}.json)",outcome,
         f"{(WEB/(name+'.json')).stat().st_size:,}"] for i,(name,outcome) in enumerate(checks_by_file.items())],ROOT/"Data/inventory.csv")


# Reinsert only our own result cells. Preserve every computation and its saved output.
book=json.loads(notebook.read_bytes())
cells=[c for c in book["cells"] if not c.get("metadata",{}).get("ndakaini_result")]
def heading(cell):
    if cell["cell_type"]!="markdown":
        return None
    title="".join(cell["source"]).splitlines()[0]
    if title.startswith("### Fetch missing CHIRPS"):
        return "15"
    hit=re.match(r"^##?#? (\d+(?:\.\d+)?) ",title)
    return hit[1] if hit else None

new=[]
used=set()
for i,cell in enumerate(cells):
    new.append(cell)
    if cell["cell_type"]=="markdown":
        step=heading(cell)
    last = i==len(cells)-1 or cells[i+1]["cell_type"]=="markdown"
    if last and cell["cell_type"]=="code" and step in results and step not in used:
        new.append(dict(cell_type="markdown",id="result-"+step.replace(".","-"),
                        metadata={"ndakaini_result":True},source=results[step].splitlines(True)))
        used.add(step)
assert used==set(results),set(results)-used
book["cells"]=new
readme=ROOT/"README.md"
guide=readme.read_text(encoding="utf8")
guide=re.sub(r"\n<!-- results:[\d.]+ -->.*?<!-- /results -->\n","",guide,flags=re.S)
for sec in range(1,24):
    main=guide.index("## Notebook figures and maps")
    marker=re.search(fr"^### {sec} · .*?$",guide[main:],re.M)
    assert marker,sec
    pos=main+marker.end()
    body="\n\n".join(text for key,text in results.items() if key.split(".")[0]==str(sec) and key!="3.1")
    guide=guide[:pos]+f"\n<!-- results:{sec} -->\n\n{body}\n\n<!-- /results -->\n"+guide[pos:]
pos=guide.index("### 3.1 · Satellite image preview")+len("### 3.1 · Satellite image preview")
guide=guide[:pos]+"\n<!-- results:3.1 -->\n\n"+results["3.1"]+"\n\n<!-- /results -->\n"+guide[pos:]
notebook.write_bytes((json.dumps(book,ensure_ascii=False,indent=1)+"\n").replace("\n","\r\n").encode())
readme.write_text(guide,encoding="utf8")
subprocess.run(["node","dashboard/sync-readme.cjs"],cwd=ROOT,check=True)
print(f"Updated {len(results)} tables in the notebook and both project guides.")
