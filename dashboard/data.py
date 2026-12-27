from pathlib import Path
import json,base64,os,pyproj
os.environ['PROJ_DATA']=os.environ['PROJ_LIB']=pyproj.datadir.get_data_dir()
import pandas as pd,geopandas as g,shapely
from shapely.geometry import LineString
from shapely.ops import transform
root=Path(__file__).resolve().parents[1]
out=root/'Data/Outputs/Layers/Dashboard'
out.mkdir(parents=True,exist_ok=True)
toLL=pyproj.Transformer.from_crs(32737,4326,always_xy=True).transform
geom=g.read_file(root/'Data/Inputs/Vector/Ndakaini Dam.shp').to_crs(32737).geometry.union_all()
def geo(obj):return json.loads(shapely.to_geojson(shapely.set_precision(transform(toLL,obj),.000001)))
def footprint(area):
 lo,hi=0,700
 for _ in range(20):
  mid=(lo+hi)/2
  obj=geom.buffer(-mid,quad_segs=3)
  if obj.area>area*1e6:lo=mid
  else:hi=mid
 assert abs(obj.area/1e6-area)<.0001
 return geo(obj.simplify(1))
df=pd.read_csv(root/'Data/Outputs/Tables/ndakaini_reservoir_interpolated.csv')
assert len(df)==68 and df.Date.is_monotonic_increasing
profile=pd.read_csv(root/'Data/Outputs/Tables/ndakaini_cross_section_profile.csv')
rows=[dict(year=r.Year,q=r.Quarter,level=r.Water_Level_m_filled,area=r.Area_km2_filled,volume=r.Volume_MCM_filled,capacity=r.Capacity_Pct_filled,estimated=bool(r.Interpolated),water=footprint(r.Area_km2_filled)) for r in df.itertuples()]
scene,(x,y),(w,h)=json.loads((root/'Data/Inputs/Imagery/context.json').read_text())
coords=[toLL(x+i*w*10,y-j*h*10) for i,j in [(0,0),(1,0),(1,1),(0,1)]]
data=dict(rows=rows,profile=profile[['Distance_m','Reconstructed_Bed_m','DEM_m','In_channel']].values.tolist(),boundary=geo(geom),coords=coords,scene=scene,image='data:image/jpeg;base64,'+base64.b64encode((root/'Data/Inputs/Imagery/context.jpg').read_bytes()).decode(),csv=(root/'Data/Outputs/Tables/ndakaini_reservoir_interpolated.csv').read_text())
(out/'data.json').write_text(json.dumps(data,allow_nan=False))

# Display-only buffers for playback, ordered by increasing surface area.
shores=[]
for step in range(1400):
 obj=geom.buffer(-step/2,quad_segs=3)
 area=obj.area/1e6
 if area<min(r['area'] for r in rows):break
 if area<=max(r['area'] for r in rows):
  shores.append([area,geo(obj.simplify(1))])
(out/'shorelines.json').write_text(json.dumps(shores[::-1],separators=(',',':')))
