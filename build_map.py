import json,base64,os,pyproj
os.environ['PROJ_DATA']=os.environ['PROJ_LIB']=pyproj.datadir.get_data_dir()
import pandas as pd, geopandas as g
from pathlib import Path
import re
from shapely.geometry import LineString
root=Path(__file__).resolve().parent
out=root/'Data/Outputs/Explorer'
out.mkdir(parents=True,exist_ok=True)
scene,(x,y),(w,h)=json.loads((root/'Data/Inputs/Imagery/context.json').read_text())
geom=g.read_file(root/'Data/Inputs/Vector/Ndakaini Dam.shp').to_crs(32737).geometry.union_all()
line=g.GeoSeries([LineString([(36.8465,-.812),(36.8465,-.8265)])],crs=4326).to_crs(32737)[0]
def path(coords):
 return 'M'+' '.join(f'{(a-x)/10:.2f},{(y-b)/10:.2f}' for a,b in coords)
def polygon(obj):
 return ''.join(path(r.coords)+'Z' for part in getattr(obj,'geoms',[obj]) for r in [part.exterior,*part.interiors])
def shore(area):
 lo,hi=0,700
 for _ in range(19):
  mid=(lo+hi)/2
  obj=geom.buffer(-mid,quad_segs=3)
  if obj.area>area*1e6:lo=mid
  else:hi=mid
 assert abs(obj.area/1e6-area)<.0001
 return polygon(obj.simplify(.8))
df=pd.read_csv(root/'Data/Outputs/Tables/ndakaini_reservoir_interpolated.csv')
profile=pd.read_csv(root/'Data/Outputs/Tables/ndakaini_cross_section_profile.csv')
rows=[[f'{r.Year} Q{r.Quarter}',r.Area_km2_filled,r.Water_Level_m_filled,r.Volume_MCM_filled,r.Capacity_Pct_filled,bool(r.Interpolated),shore(r.Area_km2_filled)] for r in df.itertuples()]
data=[rows,profile[['Distance_m','Reconstructed_Bed_m','DEM_m','In_channel']].values.tolist(),polygon(geom),path(line.coords),w,h,scene]
explorer = out / 'Ndakaini_Explorer.html'
html = explorer.read_text(encoding='utf8')

# Refresh only the embedded data and satellite image in the standalone explorer.
declaration = 'const [D, P, outline, section, W, H, scene] = '
if html.count(declaration) != 1:
    raise ValueError('Expected one reservoir data declaration in the explorer.')
start = html.index(declaration) + len(declaration)
_, end = json.JSONDecoder().raw_decode(html, start)
html = html[:start] + json.dumps(data, allow_nan=False) + html[end:]

image = base64.b64encode((root / 'Data/Inputs/Imagery/context.jpg').read_bytes()).decode('ascii')
html, count = re.subn(
    r'(<image id="air" href="data:image/jpeg;base64,)[^"]+',
    lambda match: match.group(1) + image,
    html,
)
if count != 1:
    raise ValueError('Expected one satellite image in the explorer.')
explorer.write_text(html, encoding='utf8')
print(len(rows),len(html))
