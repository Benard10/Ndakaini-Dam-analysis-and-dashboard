from drainage import *
(root/'Data/Outputs/Layers/Vector').mkdir(parents=True,exist_ok=True)
import json,pandas as pd,shapely,base64,io
from shapely.geometry import shape,LineString,Point,box
from shapely.ops import nearest_points
from rasterio.features import shapes
from PIL import Image
def get(n):
 with rio.open(root/'Data/Outputs/Layers/Raster'/(n+'.tif')) as f:return f.read(1)
with rio.open(root/'Data/Outputs/Layers/Raster/terrain.tif') as f:T=f.transform;z=f.read(1);w=f.width
b=get('catchment_mask').astype(bool)
a=get('accumulation_km2').ravel()
p=np.load(root/'Data/Outputs/Layers/Raster/routing.npz');lake=p['lake'];lk=lake.ravel();dn=p['parent'].ravel()
dam=gpd.read_file(root/'Data/Inputs/Vector/Ndakaini Dam.shp').to_crs(32737).geometry.union_all()
def xy(k):return T*(int(k%w)+.5,int(k//w)+.5)
def snap(k):return nearest_points(Point(xy(k)),dam.boundary)[1].coords[0]
def export(name,records):
 df=gpd.GeoDataFrame(records,crs=32737).to_crs(4326)
 df.to_file(root/'Data/Outputs/Layers/Vector'/(name+'.geojson'),driver='GeoJSON')
 return json.loads(df.to_json(drop_id=True))
basin=shapely.union_all([shape(s) for s,v in shapes(b.astype('uint8'),mask=b,transform=T)])
land=basin.difference(dam)
area=land.area/1e6
catch=export('catchment',[dict(geometry=basin.simplify(8),total_km2=basin.area/1e6,land_km2=area)])
streams=[]
m=b.ravel()&~lk&(a>=.5)
ix=np.flatnonzero(m)
deg=np.bincount(dn[ix],minlength=m.size)
for start in ix[deg[ix]!=1]:
 k=start;line=[xy(k)]
 while True:
  k=dn[k]
  line.append(snap(k) if lk[k] else xy(k))
  if lk[k] or deg[k]!=1:break
 streams.append(dict(geometry=LineString(line).simplify(9),area=float(a[start])))
network=export('streams',streams)
inlets=sorted(ix[lk[dn[ix]]],key=lambda k:-a[k])
assert abs(a[np.flatnonzero(~lk&lk[dn])].sum()-((b&~lake).sum()*.000225))<.01
wall=gpd.GeoSeries([Point(36.8503,-.8203)],crs=4326).to_crs(32737)[0]
exitids=np.flatnonzero(lk&~b.ravel()[dn])
k=min(exitids,key=lambda k:wall.distance(Point(xy(k))))
outlet=snap(k)
pts=[dict(geometry=Point(snap(dn[j])),name='Inlet '+str(i+1),area=float(a[j])) for i,j in enumerate(inlets)]
pts.append(dict(geometry=Point(outlet),name='Outlet',area=0.))
assert all(pt['geometry'].distance(dam.boundary)<.001 for pt in pts)
points=export('crossings',pts)
line=[outlet]
for _ in range(230):
 k=dn[k];line.append(xy(k))
assert not b.flat[k]
down=export('downstream',[dict(geometry=LineString(line).simplify(8))])
grid=pd.read_csv(out.parent/'Data/Inputs/Tables/climate_grid.csv',parse_dates=['time'])
cells=grid[['lon','lat']].drop_duplicates().copy()
d=1/48
polys=gpd.GeoSeries([box(x-d,y-d,x+d,y+d) for x,y in cells.values],crs=4326).to_crs(32737).intersection(land)
cells['weight']=polys.area.values/land.area
assert abs(cells.weight.sum()-1)<.0001
grid=grid.merge(cells[cells.weight>0],on=['lon','lat'])
assert grid[['ppt','q']].notna().all().all()
ts=grid[['ppt','q']].multiply(grid.weight,axis=0).groupby(grid.time).sum()
months=pd.date_range('2010-01','2026-12',freq='MS')
ts=ts.reindex(months).rename(columns={'ppt':'Rain_mm','q':'Runoff_mm'})
ts.index.name='Date'
ts['Inflow_m3s']=ts.Runoff_mm*area*1000/(months.days_in_month*86400)
ts.to_csv(root/'Data/Outputs/Tables/monthly_inflow.csv')
q=ts[['Runoff_mm','Rain_mm']].groupby(months.to_period('Q')).sum(min_count=3)
days=pd.Series(months.days_in_month).groupby(months.to_period('Q')).sum()
q['Inflow_m3s']=q.Runoff_mm*area*1000/(days*86400)
base=q.loc['2010Q1':'2021Q4','Runoff_mm'].groupby(lambda p:p.quarter).mean()
q['Runoff_anomaly_pct']=100*(q.Runoff_mm/q.index.quarter.map(base).to_numpy()-1)
reservoir=pd.read_csv(root/'Data/Outputs/Tables/ndakaini_reservoir_interpolated.csv')
assert (pd.to_datetime(reservoir.Date).dt.to_period('Q').values==q.index.values).all()
q['Storage_deficit_pct']=100-reservoir.Capacity_Pct_filled.values
q['Interpolated_storage']=reservoir.Interpolated.values
q['Outflow_m3s']=np.nan
gauges=root/'Data/Inputs/Tables/outlet_gauge.csv'
if gauges.exists():
 g=pd.read_csv(gauges)
 assert g.Quarter.is_unique and g.Outflow_m3s.dropna().ge(0).all()
 q['Outflow_m3s']=q.index.astype(str).map(g.set_index('Quarter').Outflow_m3s)
q.index.name='Quarter'
q.to_csv(root/'Data/Outputs/Tables/quarterly_flows.csv')
print(area,basin.area/1e6,basin.bounds,len(streams),len(inlets),wall.distance(Point(outlet)),q.count())
# North-up display only. Routing uses the original projected terrain.
from rasterio.warp import reproject,Resampling,transform_bounds
from rasterio.transform import from_bounds,array_bounds
bounds=transform_bounds(32737,3857,*array_bounds(*z.shape,T))
u=np.empty(z.shape,'float32')
reproject(z,u,src_transform=T,src_crs=32737,dst_transform=from_bounds(*bounds,w,len(z)),dst_crs=3857,resampling=Resampling.bilinear)
gy,gx=np.gradient(u/15)
v=np.clip(72+(u-2050)*.032+145*(gx+gy),24,200)
img=Image.fromarray(np.stack([v*.82,v*.99,v*1.06],axis=2).clip(0,255).astype('uint8'))
f=io.BytesIO();img.save(f,'JPEG',quality=90)
west,south,east,north=transform_bounds(3857,4326,*bounds)
geo=gpd.GeoSeries([basin],crs=32737).to_crs(4326).total_bounds.tolist()
print('basin bbox',geo)
obj=dict(area=area,total=basin.area/1e6,catch=catch,streams=network,down=down,points=points,extent=geo,flow=json.loads(q.to_json(orient='records')),csv=(root/'Data/Outputs/Tables/quarterly_flows.csv').read_text(),coords=[[west,north],[east,north],[east,south],[west,south]],image='data:image/jpeg;base64,'+base64.b64encode(f.getvalue()).decode())
(root/'Data/Outputs/Layers/Dashboard').mkdir(parents=True,exist_ok=True)
(root/'Data/Outputs/Layers/Dashboard/hydro.json').write_text(json.dumps(obj,allow_nan=False))
