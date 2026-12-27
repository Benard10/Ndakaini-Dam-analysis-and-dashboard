import os,pyproj,json,base64,io
os.environ['PROJ_DATA']=os.environ['PROJ_LIB']=pyproj.datadir.get_data_dir()
from pystac_client import Client
import planetary_computer as pc,numpy as np
from odc.stac import load
from rasterio.transform import from_bounds
from rasterio.warp import reproject,Resampling,transform_bounds
from PIL import Image
from pathlib import Path
out=Path(__file__).resolve().parents[1]/'Data/Outputs/Layers/Dashboard'
out.mkdir(parents=True,exist_ok=True)
z=12
r=20037508.342789244
size=2*r/4096
cx,cy=pyproj.Transformer.from_crs(4326,3857,always_xy=True).transform(36.835,-.817)
a,b=round((cx+r)/size)-2,round((r-cy)/size)-2
bounds=(a*size-r,r-(b+4)*size,(a+4)*size-r,r-b*size)
bbox=transform_bounds(3857,4326,*bounds)
cat=Client.open('https://planetarycomputer.microsoft.com/api/stac/v1',modifier=pc.sign_inplace)
items=list(cat.search(collections=['cop-dem-glo-30'],bbox=bbox).items())
ds=load(items,bands=['data'],crs='EPSG:3857',resolution=30,bbox=bbox)
u=np.empty((1024,1024),'float32')
reproject(ds.data.values[0],u,src_transform=ds.odc.geobox.transform,src_crs='EPSG:3857',dst_transform=from_bounds(*bounds,1024,1024),dst_crs='EPSG:3857',resampling=Resampling.bilinear)
print(u.min(),u.max(),bbox)
gy,gx=np.gradient(u/38.22)
rgb=np.stack([np.interp(u,[1550,1900,2040,2130,2300,2700,3200],v) for v in [[92,125,164,190,215,222,252],[141,166,193,207,214,197,240],[128,140,158,161,165,154,223]]],-1)
rgb=np.clip(rgb*(1+np.clip((gx+gy)*1.15,-.43,.36))[:,:,None],0,255).astype('uint8')
v=np.rint((u+10000)*10).astype('int32')
dem=np.stack([v>>16,(v>>8)&255,v&255],-1).astype('uint8')
tiles={}
for i in range(4):
 for j in range(4):
  for name,img in [('dem',dem),('land',rgb)]:
   f=io.BytesIO()
   Image.fromarray(img[j*256:j*256+256,i*256:i*256+256]).save(f,'PNG')
   tiles[f'{name}/{a+i}/{b+j}']=base64.b64encode(f.getvalue()).decode()
(out/'terrain.json').write_text(json.dumps(dict(tiles=tiles,bounds=bbox)))
