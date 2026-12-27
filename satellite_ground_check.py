from pathlib import Path
import os,pyproj
os.environ['PROJ_DATA']=os.environ['PROJ_LIB']=pyproj.datadir.get_data_dir()
import pandas as pd
import numpy as np
import geopandas as gpd
import rioxarray
import xarray as xr
from shapely.geometry import mapping
from odc.stac import load
import planetary_computer as pc
from pystac_client import Client
from concurrent.futures import ThreadPoolExecutor,as_completed
crs='EPSG:32737'
geom=gpd.read_file('Data/Inputs/Vector/Ndakaini Dam.shp').to_crs(crs).geometry.union_all()
bbox=gpd.GeoSeries([geom],crs=crs).to_crs(4326).total_bounds.tolist()
def composite(item):
    """Match the historical mask and reflectance scaling for one Sentinel-2 pass."""
    ds = load([item], bands=['B03','B11','SCL'], bbox=bbox, crs=crs, resolution=20,
              pool=1, groupby='id', resampling='nearest', preserve_original_order=True)
    ds = ds.rio.clip([mapping(geom)], crs, drop=False).isel(time=0)
    inside = xr.ones_like(ds.SCL, dtype='float32').rio.write_nodata(np.nan)
    inside = inside.rio.clip([mapping(geom)], crs, drop=False).notnull()
    def band(key):
        meta = item.assets[key].extra_fields.get('raster:bands', [{}])[0]
        baseline = float(item.properties.get('s2:processing_baseline') or 0)
        offset = meta.get('offset', -.1 if baseline >= 4 else 0.)
        return (ds[key].astype('float32').where(ds[key] > 0)*meta.get('scale', .0001) + offset).clip(min=0)
    green, swir = band('B03'), band('B11')
    index = (green-swir)/(green+swir).where(green+swir > 0)
    valid = ds.SCL.isin([4,5,6,7]) & inside & (abs(index) <= 1)
    water = index.where(valid)
    return water, float(water.count()/inside.sum())


folder=Path('Data/Outputs/Tables/Validation')
folder.mkdir(parents=True,exist_ok=True)
def read(item):
    date=item.datetime.date()
    try:
        m,c=composite(item)
        areas=[float((m>t).sum())*.0004 for t in [0,.05,.10]]
        return dict(date=date,scene=item.id,clear_pct=100*c,area_t0=areas[0],area_km2=areas[1],area_t10=areas[2],capacity_pct=100*(areas[1]/2.8)**1.5 if c>=.95 else np.nan)
    except Exception as e:
        print(date,type(e).__name__,str(e)[:110],flush=True)
        return dict(date=date,scene=item.id,clear_pct=np.nan)
def draw(df):
    from matplotlib.figure import Figure
    from matplotlib.dates import DateFormatter, MonthLocator
    fig=Figure(figsize=(12,5.8),layout='constrained')
    axes=fig.subplots(1,2,sharey=True)
    for ax,year,ref,reading,quarter in zip(axes,[2019,2026],['2019-12-11','2026-12-20'],[94.14,46.78],[1.5,1.6112]):
        rows=df[pd.to_datetime(df.date).dt.year==year].copy()
        rows['date']=pd.to_datetime(rows.date)
        ax.set_title(f'{year}  |  October to December')
        ax.axhline(quarter,ls='--',color='#b35613',label='Quarterly estimate')
        for row in rows.itertuples():
            if row.clear_pct < 70:continue
            missing=2.8048*(1-row.clear_pct/100)
            ax.vlines(row.date,row.area_km2,row.area_km2+missing,color='#8cb9c2',lw=3)
            ax.scatter(row.date,row.area_km2,s=42,c='#007687',zorder=3)
        ax.scatter(pd.Timestamp(ref),2.8*(reading/100)**(2/3),marker='D',s=65,c='#932541',zorder=4)
        ax.set_ylim(0,3)
        ax.grid(axis='y',alpha=.2)
        ax.xaxis.set_major_locator(MonthLocator())
        ax.xaxis.set_major_formatter(DateFormatter('%b'))
        ax.set_xlim(pd.Timestamp(f'{year}-09-28'),pd.Timestamp(f'{year}-12-31'))
    axes[0].set_ylabel('Water surface area (km?)')
    axes[0].scatter([],[],s=42,c='#007687',label='Detected water')
    axes[0].plot([],[],color='#8cb9c2',lw=3,label='If all missing pixels were water')
    axes[0].scatter([],[],marker='D',s=65,c='#932541',label='Area implied by reported storage')
    handles,labels=axes[0].get_legend_handles_labels()
    fig.legend(handles,labels,loc='outside lower center',ncol=2,fontsize=9)
    fig.suptitle('Ndakaini Dam  |  Individual satellite passes and reported storage\nPasses with at least 70% usable coverage  |  Reported storage converted using the assumed area-storage curve',fontsize=13)
    path=Path('Data/Outputs/Imagery/Validation/satellite_ground_check.png')
    path.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(path,dpi=165)


if __name__=='__main__':
    catalog=Client.open('https://planetarycomputer.microsoft.com/api/stac/v1',modifier=pc.sign_inplace,timeout=60)
    items=[]
    for year in [2019,2026]:
        end='31' if year==2019 else '26'
        period=f'{year}-10-01T00:00:00Z/{year}-12-{end}T23:59:59Z'
        found=sorted(catalog.search(collections=['sentinel-2-l2a'],bbox=bbox,datetime=period).items(),key=lambda i:i.datetime)
        print(year,len(found),flush=True)
        items.extend(found)
    rows=[]
    with ThreadPoolExecutor(4) as pool:
        tasks=[pool.submit(read,i) for i in items]
        for task in as_completed(tasks):
            row=task.result()
            rows.append(row)
            print(row['date'],round(row['clear_pct'],1),round(row.get('capacity_pct',float('nan')),2),flush=True)
    if rows:
        df=pd.DataFrame(rows).sort_values('date')
        df.to_csv(folder/'satellite_ground_check.csv',index=False)
        draw(df)
