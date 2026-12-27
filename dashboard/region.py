import os,pyproj
os.environ['PROJ_LIB']=os.environ['PROJ_DATA']=pyproj.datadir.get_data_dir()
import numpy as np,rasterio as rio,concurrent.futures,base64,json,io
from PIL import Image
from pathlib import Path
out=Path(__file__).resolve().parents[1]/'Data/Outputs/Layers/Dashboard'
out.mkdir(parents=True,exist_ok=True)
def tile(pair):
 x,y=pair
 lat='N00' if y==0 else 'S%02d'%abs(y)
 u=f'https://esa-worldcover-s2.s3.eu-central-1.amazonaws.com/rgbnir/2021/{lat}/ESA_WorldCover_10m_2021_v200_{lat}E{x:03}_S2RGBNIR.tif'
 with rio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY=2),rio.open(u) as src:
  a=src.read([1,2,3],out_shape=(3,750,750))
  print(pair,src.descriptions,src.bounds,np.percentile(a,[5,50,95]),flush=True)
  return a.transpose(1,2,0)
with concurrent.futures.ThreadPoolExecutor(4) as pool:
 parts=list(pool.map(tile,[(x,y) for y in [0,-1,-2] for x in range(34,40)]))
img=np.vstack([np.hstack(parts[i:i+6]) for i in (0,6,12)])
if img.max()>255:img=(255*np.clip(img.astype(float)/3200,0,1)**.7).astype('uint8')
f=io.BytesIO()
Image.fromarray(img).save(f,'JPEG',quality=88)
(out/'region.json').write_text(json.dumps(dict(image='data:image/jpeg;base64,'+base64.b64encode(f.getvalue()).decode())))
