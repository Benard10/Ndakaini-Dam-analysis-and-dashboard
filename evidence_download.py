from pathlib import Path
import os,pyproj
os.environ['PROJ_DATA']=os.environ['PROJ_LIB']=pyproj.datadir.get_data_dir()
import rasterio as rio, concurrent.futures as cf
from rasterio.windows import from_bounds,Window
ROOT=Path(__file__).resolve().parent
CACHE=ROOT/'Data/Inputs/Imagery/evidence'
CACHE.mkdir(exist_ok=True)
def fetch(key):
 url=('https://storage.googleapis.com/earthenginepartners-hansen/GFC-2025-v1.13/Hansen_GFC-2025-v1.13_lossyear_00N_030E.tif' if key=='lossyear' else 'https://data.chc.ucsb.edu/products/CHIRPS/v3.0/monthly/global/tifs/chirps-v3.0.'+key+'.tif')
 path=CACHE/(key+'.tif')
 if path.exists():return
 with rio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_TIMEOUT=30,GDAL_HTTP_MAX_RETRY=1),rio.open(url) as src:
  win=from_bounds(36.68,-.85,36.88,-.65,src.transform)
  w=Window(int(win.col_off)-1,int(win.row_off)-1,int(win.width)+4,int(win.height)+4)
  v=src.read(1,window=w)
  assert v.min()>=0 and v.max()<(26 if key=='lossyear' else 3000)
  with rio.open(path,'w',driver='GTiff',height=v.shape[0],width=v.shape[1],count=1,crs=src.crs,transform=src.window_transform(w),dtype=v.dtype,compress='deflate') as dst:
   dst.write(v,1)
   dst.update_tags(source=url)
  print(key, v.min(),v.max(),flush=True)
def acquire():
 keys=['lossyear']+[f'{y}.{m}' for y in range(2026,1990,-1) for m in [10,11]]
 with cf.ThreadPoolExecutor(5) as pool:
  jobs={pool.submit(fetch,k):k for k in keys}
  for job in cf.as_completed(jobs):
   if job.exception():print('Missing',jobs[job],str(job.exception())[:140],flush=True)
if __name__=='__main__':acquire()

