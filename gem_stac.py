from pathlib import Path
import requests,json,os,pyproj
from urllib.parse import urljoin
os.environ['PROJ_LIB']=os.environ['PROJ_DATA']=pyproj.datadir.get_data_dir()
import rasterio as rio
out=Path(__file__).resolve().parent/'hydrology'
out.mkdir(exist_ok=True)
root='https://storage.googleapis.com/climate-and-sustainability/gem-15_v1.1.0/stac/catalog.json'
def read(url,name):
 p=out/(name+'.json')
 if not p.exists():
  r=requests.get(url,timeout=90);r.raise_for_status();p.write_bytes(r.content)
 return json.loads(p.read_bytes())
def follow(url,d,rel,match):
 return urljoin(url,next(l['href'] for l in d['links'] if l['rel']==rel and match in l['href']))
col=follow(root,read(root,'catalog'),'child','collection')
region=follow(col,read(col,'collection'),'child','m10_p30')
d=read(region,'region')
print(d['links'][:3])
url=follow(region,d,'item','w36sm1.')
item=read(url,'item')
print(item['bbox'],str(item['assets'])[:1100])
asset=item['assets']['dtm']
from rasterio.warp import transform_bounds
import numpy as np
assert asset['proj:epsg']==32737
path=out.parent/'Data/Inputs/Imagery/gem15_dtm.tif'
if not path.exists():
 with rio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY=3),rio.open(urljoin(url,asset['href'])) as src:
  print(src.crs,src.res,src.nodata,src.count)
  win=src.window(*transform_bounds(4326,src.crs,36.605,-.92,36.95,-.605)).round_offsets().round_lengths()
  a=src.read(1,window=win,masked=True).filled(np.nan)
  print(a.shape,np.isfinite(a).mean(),np.nanmin(a),np.nanmax(a))
  with rio.open(path,'w',driver='GTiff',crs=src.crs,transform=src.window_transform(win),dtype='float32',height=a.shape[0],width=a.shape[1],count=1,compress='deflate',nodata=np.nan) as dst:
   dst.write(a,1);dst.update_tags(attribution='This dataset is produced by Google',source=url,license='CC BY 4.0')
