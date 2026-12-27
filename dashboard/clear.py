from pathlib import Path
import os,pyproj,json,base64,io
os.environ["PROJ_LIB"]=os.environ["PROJ_DATA"]=pyproj.datadir.get_data_dir()
import planetary_computer as pc,numpy as np,rasterio as rio
from pystac_client import Client
from PIL import Image
out=Path(__file__).resolve().parents[1]/'Data/Outputs/Layers/Dashboard'
out.mkdir(parents=True,exist_ok=True)
scene=json.loads((out/'data.json').read_text())['scene']
item=next(Client.open('https://planetarycomputer.microsoft.com/api/stac/v1',modifier=pc.sign_inplace).search(collections=['sentinel-2-l2a'],ids=[scene]).items())
rgb=[]
with rio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY=2):
 for band in ['B04','B03','B02']:
  with rio.open(item.assets[band].href) as src:
   from rasterio.warp import transform_bounds
   win=src.window(*transform_bounds(4326,src.crs,36.71,-.935,36.956,-.69)).round_offsets().round_lengths()
   assert src.res==(10,10)
   rgb.append(src.read(1,window=win))
   ll=pyproj.Transformer.from_crs(src.crs,4326,always_xy=True).transform
   x,y,X,Y=src.window_bounds(win)
   coords=[ll(x,Y),ll(X,Y),ll(X,y),ll(x,y)]
raw=np.stack(rgb,-1).astype('float32')
print(raw.shape,np.percentile(raw,[1,50,99]),coords)
reflectance=np.maximum(raw-1000,0)/10000
# Local contrast on reflectance only for rendering. No changes to water classifications.
lum=reflectance.mean(axis=2)
a=np.pad(lum,1,mode='edge')
mean=sum(a[j:j+lum.shape[0],i:i+lum.shape[1]] for j in range(3) for i in range(3))/9
vis=reflectance+np.clip((lum-mean)*.82,-.026,.026)[:,:,None]
vis=np.clip((vis-.006)/.21,0,1)**.68
f=io.BytesIO()
Image.fromarray((vis*255).astype('uint8')).save(f,'WEBP',quality=96,method=3)
(out/'clear.json').write_text(json.dumps(dict(coords=coords,image='data:image/webp;base64,'+base64.b64encode(f.getvalue()).decode())))