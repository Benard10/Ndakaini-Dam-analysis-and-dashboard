"""Optional full satellite and catchment refresh. Run with IPython from the project root."""
from IPython.display import display

# %% Original processing step 2
# %pip install scipy psutil pystac-client planetary-computer odc-stac geopandas matplotlib rioxarray xarray "zarr>=3.1" adlfs "dask[array]" pandas numpy shapely

# %% Original processing step 3
from pathlib import Path
import json, hashlib
import numpy as np
import pandas as pd
import os, pyproj
# Keep this kernel independent of system PostGIS projection databases.
os.environ["PROJ_DATA"] = os.environ["PROJ_LIB"] = pyproj.datadir.get_data_dir()
import geopandas as gpd
import matplotlib.pyplot as plt
import xarray as xr
import rioxarray
import planetary_computer as pc
from pystac_client import Client
from odc.stac import load
from shapely.geometry import LineString, mapping
from IPython.display import display

FULL_RUN = True
REFRESH = False
ENABLE_PARALLEL = True
MAX_WORKERS = 4
MAX_RETRIES = 3
RETRY_DELAY = 5
USE_CACHE = True
SAVE_MNDWI_GEOTIFF = True
BACKFILL_TIFFS = False
SHOW_PROGRESS = True
SAVE_PROCESSING_LOG = True
IMAGE_VERSION = 'v2' 
root = Path.cwd()
out = root / 'Data/Work' / ('history' if FULL_RUN else 'trial')
products = root/'Data/Outputs' if FULL_RUN else out
for folder in ['Tables','Imagery/History','Layers/Vector','Layers/Raster']:
    (products/folder).mkdir(parents=True,exist_ok=True)
out.mkdir(parents=True,exist_ok=True)
boundary = root / 'Data/Inputs/Vector/Ndakaini Dam.shp'
crs = 'EPSG:32737'
A, V, FSL, H, basin = 2.8, 70., 2041., 63., 75.
bed = FSL - H
box = [36.74, -0.84, 36.86, -0.73]
threshold, min_clear, min_area = .05, .95, .35
quarters = pd.period_range('2010Q1','2026Q4',freq='Q')
if not FULL_RUN:
    quarters = pd.PeriodIndex(['2013Q3','2023Q3'],freq='Q')
months = pd.date_range('2010-01-01','2026-12-01',freq='MS')
plt.rcParams.update({'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':110})

# %% Original processing step 5
g = gpd.read_file(boundary)
assert g.crs and not g.empty and g.is_valid.all()
geom = g.to_crs(crs).geometry.union_all()
assert geom.geom_type in ('Polygon','MultiPolygon') and geom.area > 0
shore = gpd.GeoSeries([geom],crs=crs)
bbox = shore.to_crs(4326).total_bounds.tolist()
line = gpd.GeoSeries([LineString([(36.8465,-.812),(36.8465,-.8265)])],crs=4326).to_crs(crs).iloc[0]
print(f'Boundary {geom.area/1e6:.3f} km² | {geom.area/1e6/A:.1%} of reference area | transect {line.length:.0f} m')
fig,ax = plt.subplots(figsize=(9,4))
shore.plot(ax=ax,color='#b2e1e6',edgecolor='#006273')
ax.plot(*line.xy,color='#c35321',label='N–S section')
ax.set(xlabel='Easting (m)',ylabel='Northing (m)',title='Reservoir mask · UTM 37S')
ax.ticklabel_format(useOffset=False,style='plain')
ax.legend()
plt.show()

# %% Original processing step 7
def storage(area):
    r = area/A
    return dict(Depth_m=H*np.sqrt(r), Water_Level_m=bed+H*np.sqrt(r),
                Volume_MCM=V*r**1.5, Capacity_Pct=100*r**1.5)

assert storage(A)['Water_Level_m']==FSL and storage(0)['Volume_MCM']==0
scenario = bed + H*.475**(1/3)
print(f'47.5% implies {scenario:.2f} m and {V*.475:.2f} MCM')
print(f'2,021 m implies {100*((2021-bed)/H)**3:.1f}%')
display(pd.DataFrame([dict(Area_km2=a,**storage(a)) for a in [0,.7,1.4,2.1,A]]).round(2))

# %% Original processing step 9
catalog = Client.open('https://planetarycomputer.microsoft.com/api/stac/v1',modifier=pc.sign_inplace)
def reflectance(ds,item,key,s2):
    meta = item.assets[key].extra_fields.get('raster:bands',[{}])[0]
    scale = meta.get('scale',.0001 if s2 else .0000275)
    baseline = float(item.properties.get("s2:processing_baseline") or 0)
    fallback = (-.1 if baseline>=4 else 0.) if s2 else -.2
    offset = meta.get("offset",fallback)
    return ds[key].astype('float32').where(ds[key]>0)*scale + offset

def composite(items,s2):
    green,swir,qa = ('B03','B11','SCL') if s2 else ('green','swir16','qa_pixel')
    ds = load(items,bands=[green,swir,qa],bbox=bbox,crs=crs,resolution=20,
              pool=1,groupby='id',resampling='nearest',preserve_original_order=True)
    ds = ds.rio.clip([mapping(geom)],crs,drop=False)
    inside = xr.ones_like(ds[qa].isel(time=0),dtype='float32').rio.write_nodata(np.nan)
    inside = inside.rio.clip([mapping(geom)],crs,drop=False).notnull()
    q = ds[qa].fillna(0).astype('uint16')
    clear = q.isin([4,5,6,7]) if s2 else ((q & 63)==0)
    # Match calibration to each scene, including changes within one quarter.
    def band(key):
        return xr.concat([reflectance(ds.isel(time=i),item,key,s2)
                          for i,item in enumerate(items)],dim='time')
    a,b = band(green).clip(min=0),band(swir).clip(min=0)
    index = (a-b)/(a+b).where((a+b)>0)
    median = index.where(clear & inside & (abs(index)<=1)).median('time')
    return median, float(median.count()/inside.sum())

# %% Original processing step 11
from concurrent.futures import ThreadPoolExecutor, as_completed
from threading import local
from time import sleep, perf_counter
from IPython.display import HTML
import psutil, rasterio, requests
sessions = local()

def atomic(path, writer):
    tmp = path.with_name('.tmp-'+path.name)
    writer(tmp)
    tmp.replace(path)

def classify(row,m,c):
    def count(t):
        return int((m>t).sum())*.0004
    area = count(threshold)
    row.update(Clear_fraction=c,Area_km2=area,Area_at_000=count(0),Area_at_010=count(.10))
    if c<min_clear: return dict(row,Status='low coverage')
    if area<min_area: return dict(row,Status='small area')
    if area>A: return dict(row,Status='above design')
    return dict(row,Status='accepted',**storage(area))

def download(p,collection,s2,row,tif):
    if not hasattr(sessions,'client'):
        sessions.client = Client.open('https://planetarycomputer.microsoft.com/api/stac/v1',
                                      modifier=pc.sign_inplace,timeout=60)
    interval = f'{p.start_time.date()}T00:00:00Z/{p.end_time.date()}T23:59:59Z'
    items = sorted(sessions.client.search(collections=[collection],bbox=bbox,datetime=interval).items(),
                   key=lambda item:item.datetime)
    row['Scenes'] = len(items)
    if not items:
        return dict(row,Status='no scenes')
    m,c = composite(items,s2)
    if SAVE_MNDWI_GEOTIFF:
        def write(tmp):
            with rasterio.open(tmp,'w',driver='GTiff',height=m.shape[0],width=m.shape[1],
                    count=1,dtype=m.dtype,crs=crs,transform=m.rio.transform(),nodata=np.nan,
                    compress='deflate') as dst:
                dst.write(m.values,1)
                dst.update_tags(coverage=c,scenes=len(items))
        atomic(tif,write)
    return classify(row,m.values,c)

def measure(p):
    s2 = p.year>=2016
    collection = 'sentinel-2-l2a' if s2 else 'landsat-c2-l2'
    row = dict(Date=str(p.start_time.date()),Year=p.year,Quarter=p.quarter,Sensor=collection)
    start = perf_counter()
    def finish(data,source,attempts=0):
        return dict(data,Source=source,Attempts=attempts,Seconds=round(perf_counter()-start,3))
    tif = images/f'{p}.tif'
    f = cache/f'{p}.json'
    if USE_CACHE and not REFRESH and p.end_time < pd.Timestamp.today()-pd.Timedelta(days=120):
        if tif.exists():
            try:
                with rasterio.open(tif) as src:
                    row['Scenes']=int(src.tags()['scenes'])
                    return finish(classify(row,src.read(1),float(src.tags()['coverage'])),'GeoTIFF')
            except (OSError,ValueError,KeyError,rasterio.errors.RasterioError):
                pass
        elif not (BACKFILL_TIFFS and SAVE_MNDWI_GEOTIFF):
            try:
                saved=json.loads(f.read_text())
                if saved['Date']==row['Date'] and saved['Status'] not in ('read error','no scenes'):
                    return finish(saved,'JSON')
            except (OSError,ValueError,KeyError,TypeError):
                pass
    for i in range(MAX_RETRIES+1):
        try:
            with rasterio.Env(GDAL_HTTP_TIMEOUT=90,GDAL_NUM_THREADS='1'):
                data=download(p,collection,s2,row.copy(),tif)
            if USE_CACHE and data['Status']!='no scenes':
                atomic(f,lambda tmp:tmp.write_text(json.dumps(data)))
            return finish(data,'network',i+1)
        except Exception as exc:
            transient=isinstance(exc,(requests.RequestException,TimeoutError,ConnectionError,
                            rasterio.errors.RasterioIOError)) or type(exc).__name__ in (
                            'APIError','GetTokenError','RasterLoadError')
            if not transient or i==MAX_RETRIES:
                return finish(dict(row,Status='read error',Error=type(exc).__name__),'failed',i+1)
            sessions.__dict__.clear()
            sleep(RETRY_DELAY*2**i)


# %% Original processing step 12
def digest(settings):
    return hashlib.sha256(geom.wkb+str(settings).encode()).hexdigest()[:12]
key=digest((threshold,min_clear,min_area,A,V,H,FSL,IMAGE_VERSION))
cache=out/key
images=products/'Layers/Raster/mndwi'/digest((IMAGE_VERSION,crs,20))
for folder in (cache,images): folder.mkdir(parents=True,exist_ok=True)
free=psutil.virtual_memory().available/2**20
workers=min(MAX_WORKERS,len(quarters),max(1,int((free-512)/220))) if ENABLE_PARALLEL else 1
print(f'{workers} worker(s), {free:.0f} MiB available')
rows=[]
start=perf_counter()
bar=display(HTML('<progress></progress> Starting'),display_id=True) if SHOW_PROGRESS else None
with ThreadPoolExecutor(max_workers=workers) as pool:
    jobs=[pool.submit(measure,p) for p in quarters]
    try:
        for job in as_completed(jobs):
            row=job.result()
            rows.append(row)
            frame=pd.DataFrame(rows).sort_values('Date')
            atomic(out/'quarterly_checkpoint.csv',lambda tmp:frame.to_csv(tmp,index=False))
            if SAVE_PROCESSING_LOG:
                with (out/'processing.jsonl').open('a',encoding='utf8') as log:
                    log.write(json.dumps(dict(row,Finished=pd.Timestamp.now().isoformat()))+'\n')
            if bar:
                done,total=len(rows),len(jobs)
                elapsed=perf_counter()-start
                cached=int(frame.Source.isin(['JSON','GeoTIFF']).sum())
                failed=int((frame.Status=='read error').sum())
                eta=elapsed*(total-done)/max(1,done-cached)
                bar.update(HTML(f'<progress value="{done}" max="{total}"></progress> '
                    f'{done}/{total} | {cached} cached | {failed} failed | elapsed {elapsed:.0f}s | ETA {eta:.0f}s'))
    finally:
        for job in jobs: job.cancel()
print(f'Elapsed {perf_counter()-start:.1f} seconds')
display(frame.groupby('Source').Seconds.agg(['count','mean','max']))
if (frame.Status=='read error').all():
    raise RuntimeError('All reads failed. Check quarterly_checkpoint.csv.')
dam = pd.DataFrame(rows).sort_values('Date').reset_index(drop=True)
dam['Date'] = pd.to_datetime(dam.Date)
for col in ['Area_km2',*storage(0)]:
    if col not in dam: dam[col] = np.nan
display(dam.Status.value_counts(), dam.tail())
dam.to_csv(products/'Tables/ndakaini_reservoir_timeseries_2010_2026.csv',index=False)

# %% Original processing step 14
# Interpolate only complete internal gaps on a continuous quarterly calendar.
MAX_GAP = 3
filled = dam.sort_values('Date').reset_index(drop=True).copy()
period = filled.Date.dt.to_period('Q')
assert period.is_unique
accepted = filled.Status.eq('accepted') & filled.Area_km2.notna()
area = pd.Series(filled.Area_km2.where(accepted).values,index=period)
area = area.reindex(pd.period_range(period.min(),period.max(),freq='Q'))
gap = area.isna()
length = gap.groupby(gap.ne(gap.shift()).cumsum()).transform('sum')
estimate = area.interpolate(method='linear',limit_area='inside').where(length<=MAX_GAP)
filled['Gap_quarters'] = length.reindex(period).to_numpy()
filled['Area_km2_filled'] = estimate.reindex(period).to_numpy()
imputed = ~accepted & filled.Area_km2_filled.notna()
filled['Interpolated'] = imputed
for name,values in storage(filled.Area_km2_filled).items():
    filled[name+'_filled'] = filled[name].where(accepted,values)
assert filled.loc[accepted,'Volume_MCM_filled'].equals(filled.loc[accepted,'Volume_MCM'])
filled.to_csv(products/'Tables/ndakaini_reservoir_interpolated.csv',index=False)
display(filled.loc[imputed,['Date','Gap_quarters','Area_km2_filled','Volume_MCM_filled',
                            'Water_Level_m_filled','Capacity_Pct_filled']].round(2))


# %% Original processing step 16
def climate():
    asset = catalog.get_collection('terraclimate').assets['zarr-abfs']
    opts = asset.extra_fields['xarray:open_kwargs'].copy()
    ds = xr.open_dataset(asset.href,**opts)
    print(list(ds.data_vars))
    if "q" in ds and "ro" not in ds: ds = ds.rename({"q":"ro"})
    lon = 'lon' if 'lon' in ds.coords else 'longitude'
    lat = 'lat' if 'lat' in ds.coords else 'latitude'
    west,south,east,north = box
    def span(k,a,b):
        return slice(a,b) if ds[k][0]<ds[k][-1] else slice(b,a)
    rain = 'ppt' if 'ppt' in ds else 'pr'
    sub = ds[[rain,'ro']].sel({lon:span(lon,west,east),lat:span(lat,south,north),
                               'time':slice('2010','2026')})
    print(sub.sizes, {k:sub[k].attrs.get('units') for k in sub.data_vars})
    means = sub.weighted(np.cos(np.deg2rad(sub[lat]))).mean([lat,lon]).compute()
    frame = means.to_dataframe()[[rain,'ro']].rename(columns={rain:'Precipitation_mm','ro':'Runoff_mm'})
    frame.index = pd.to_datetime(frame.index).to_period('M').to_timestamp()
    return frame.reindex(months).rename_axis('Date').reset_index()

tc = climate()
tc['Discharge_m3s'] = tc.Runoff_mm*basin*1000/(tc.Date.dt.days_in_month*86400)
print('Months with runoff:',tc.Runoff_mm.count(),'of',len(tc))
display(tc.dropna().tail())
tc.to_csv(products/'Tables/ndakaini_upstream_discharge_2010_2026.csv',index=False)

# %% Original processing step 18
def section():
    crossing = line.intersection(geom)
    parts = list(getattr(crossing,'geoms',[crossing]))
    main = max(parts,key=lambda part:part.length)
    assert main.length>0
    left,right = sorted(line.project(pt) for pt in main.boundary.geoms)
    d = np.unique(np.r_[np.linspace(0,line.length,int(np.ceil(line.length/15))+1),
                         left,(left+right)/2,right])
    pts = gpd.GeoSeries([line.interpolate(x) for x in d],crs=crs)
    import rasterio, subprocess, sys
    terrain = root/'Data/Outputs/Layers/Raster/terrain.tif'
    if not terrain.exists():
        for script in ['gem_stac.py','drainage.py']:
            subprocess.run([sys.executable,script],check=True)
    with rasterio.open(terrain) as src:
        assert src.crs.to_epsg()==32737 and src.res==(15.,15.)
        z = np.array([v[0] for v in src.sample(zip(pts.x,pts.y))])
    assert np.isfinite(z).all()
    channel = (d>=left)&(d<=right)
    model = np.where(channel,bed+H*abs(2*d-left-right)/(right-left),z)
    return pd.DataFrame(dict(Distance_m=d,DEM_m=z,Reconstructed_Bed_m=model,
                             In_channel=channel,Full_Supply_Level_m=FSL,
                             Dec_2026_Level_m=2021.,Level_at_47_5_pct_m=scenario))
profile = section()
display(profile.nsmallest(3,'Reconstructed_Bed_m'))
profile.to_csv(products/'Tables/ndakaini_cross_section_profile.csv',index=False)

# %% Original processing step 20
valid = dam.loc[dam.Status=='accepted']
display(valid[['Area_km2',*storage(0)]].describe().T.round(3),tc.iloc[:,1:].describe().T.round(3))
annual = dam.groupby('Year').Capacity_Pct.agg(['count','min','mean','max'])
display(annual.round(2),valid.nsmallest(5,'Capacity_Pct'))
display(tc.groupby(tc.Date.dt.month.rename('Month')).Discharge_m3s.agg(['count','mean','median']).round(2))
assert dam.Date.is_unique and len(dam)==len(quarters) and len(tc)==204
assert valid.Capacity_Pct.between(0,100).all()
assert (tc.Discharge_m3s.dropna()>=0).all()
assert np.isclose(profile.loc[profile.In_channel,'Reconstructed_Bed_m'].min(),bed)

# %% Original processing step 22
fig,axes = plt.subplots(2,2,figsize=(15,9),layout='constrained')
a,b,c,e = axes.flat
for ax in axes.flat:
    ax.grid(axis='y',alpha=.2)
    ax.set_axisbelow(True)
for ax,col,title,unit,limit in [(a,'Volume_MCM','A   Estimated storage','Million m³',V),
                               (b,'Water_Level_m','B   Estimated surface level','Elevation (m)',FSL)]:
    ax.plot(filled.Date,filled[col],'.-',color='#006879',lw=1.6,label='Accepted quarter')
    if imputed.any():
        y = filled[col+'_filled']
        for i in range(1,len(filled)):
            if (imputed.iloc[i] or imputed.iloc[i-1]) and period.iloc[i]==period.iloc[i-1]+1:
                ax.plot(filled.Date.iloc[i-1:i+1],y.iloc[i-1:i+1],'--',color='#b44d12',lw=1.5)
        ax.plot(filled.Date[imputed],y[imputed],'o',ms=5,mfc='white',mec='#b44d12',label='Interpolated')
    ax.axhline(limit,color='#687478',ls='--',label='Design reference')
    ax.set(title=title,ylabel=unit)
    if valid.empty: ax.text(.5,.45,'No accepted quarters',transform=ax.transAxes,ha='center')
    ax.legend(fontsize=8,loc="lower left")
c.bar(tc.Date,tc.Discharge_m3s,width=25,color='#208f86')
c.set(title='C   Monthly runoff-derived inflow',ylabel='Mean flow (m³/s)')
for ax in [a,b,c]:
    ax.set_xlim(pd.Timestamp('2010-01-01'),pd.Timestamp('2027-01-01'))
    for start,end in [('2010','2011'),('2017','2020'),('2026-12','2027')]:
        ax.axvspan(pd.Timestamp(start),pd.Timestamp(end),color='#d98a32',alpha=.13)
x,z = profile.Distance_m.values,profile.Reconstructed_Bed_m.values
e.plot(x,profile.DEM_m,'--',color='gray',label='DEM')
e.plot(x,z,color='#825b3b',label='Terrain / assumed bed')
for level,color,label in [(FSL,'#b0ddeb','Full supply · 2,041 m'),(2021,'#2981ae','Dec 2026 scenario · 2,021 m')]:
    e.fill_between(x,z,level,where=profile.In_channel.values&(z<=level),interpolate=True,color=color,label=label)
e.axhline(scenario,color='#aa4520',ls=':',label=f'47.5% model · {scenario:.1f} m')
e.set(title='D   Illustrative cross-section',xlabel='Distance from north end (m)',ylabel='Elevation (m)')
e.legend(fontsize=8)
fig.suptitle('Ndakaini Dam   /   2010–2026' + ('' if FULL_RUN else '   •   Optical trial'),fontsize=17)
fig.savefig(products/'Imagery/History/Ndakaini_Dam_Interpolated_2010_2026.png',dpi=300)
plt.show()
print(products.resolve())

# %% Original processing step 25
import subprocess, sys
from IPython.display import FileLink
if FULL_RUN and len(filled)==68 and filled.Area_km2_filled.notna().all():
    subprocess.run([sys.executable, "build_map.py"], check=True)
    display(FileLink("Data/Outputs/Explorer/Ndakaini_Explorer.html"))
else:
    print("The explorer requires all 68 quarterly areas.")

# %% Original processing step 27
from pathlib import Path
import json,sys,subprocess,os,pyproj
os.environ['PROJ_DATA']=os.environ['PROJ_LIB']=pyproj.datadir.get_data_dir()
import numpy as np,pandas as pd,geopandas as gpd,rasterio as rio
import matplotlib.pyplot as plt
from IPython.display import display,FileLink
H_DIR=Path('hydrology')
REBUILD=False
def run_module(name):
    subprocess.run([sys.executable,name+'.py'],check=True)
if REBUILD or not (H_DIR.parent/'Data/Inputs/Imagery/gem15_dtm.tif').exists():
    run_module('gem_stac')
item=json.loads((H_DIR/'item.json').read_bytes())
print(item['id'],item['bbox'],item['assets']['dtm']['href'])
with rio.open(H_DIR.parent/'Data/Inputs/Imagery/gem15_dtm.tif') as src:
    assert src.res==(15.,15.) and src.crs.to_epsg()==32737
    print(src.shape, 'Valid fraction',np.isfinite(src.read(1)).mean())

# %% Original processing step 29
if REBUILD or not (Path('Data/Outputs/Layers/Raster/routing.npz')).exists():
    run_module('drainage')
if REBUILD or not (H_DIR.parent/'Data/Inputs/Tables/climate_grid.csv').exists():
    run_module('basin_climate')
run_module('basin_outputs')
def layer(name):
    return gpd.read_file(Path('Data/Outputs/Layers/Vector')/(name+'.geojson')).to_crs(32737)
basins,streams,down,points=map(layer,['catchment','streams','downstream','crossings'])
dam_outline=gpd.read_file('Data/Inputs/Vector/Ndakaini Dam.shp').to_crs(32737)
assert points.distance(dam_outline.geometry.union_all().boundary).max()<1
display(basins.drop(columns='geometry'),points.drop(columns='geometry'))
fig,ax=plt.subplots(figsize=(9,8))
basins.plot(ax=ax,color='#dbefe6',edgecolor='#265f55')
streams.plot(ax=ax,color='#127aad',linewidth=.9)
dam_outline.plot(ax=ax,color='#00577c')
down.plot(ax=ax,color='#df6428',linestyle='--')
points.plot(ax=ax,color='#182a36',markersize=12)
ax.set(title='Ndakaini drainage | orange = potential downstream route',xlabel='Easting (m)',ylabel='Northing (m)')
ax.ticklabel_format(style='plain',useOffset=False)
plt.show()

# %% Original processing step 31
flows=pd.read_csv(Path('.')/'Data/Outputs/Tables/quarterly_flows.csv')
assert len(flows)==68 and flows.Quarter.is_unique
display(flows.count(),flows.dropna(subset=['Inflow_m3s']).tail())
dates=pd.PeriodIndex(flows.Quarter,freq='Q').to_timestamp()
fig,axes=plt.subplots(3,1,figsize=(12,7),sharex=True,layout='constrained')
for ax,col,title in zip(axes,['Inflow_m3s','Runoff_anomaly_pct','Storage_deficit_pct'],['Runoff-derived inflow (m³/s)','Runoff departure (%)','Storage deficit (%)']):
    ax.plot(dates,flows[col],color='#057374',marker='.',lw=1.3)
    ax.set_ylabel(title)
    ax.grid(axis='y',alpha=.25)
axes[1].axhline(0,color='gray',ls='--')
plt.show()

# %% Original processing step 33
import shutil
npm=shutil.which('npm.cmd') or shutil.which('npm')
run_module('dashboard/data')
if npm and Path('dashboard/node_modules').exists():
    subprocess.run([npm,'run','build'],cwd='dashboard',check=True)
display(FileLink('dashboard/Ndakaini_Dashboard.html'),FileLink('Data/Outputs/Tables/quarterly_flows.csv'))
