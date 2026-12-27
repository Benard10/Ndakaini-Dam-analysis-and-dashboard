from pathlib import Path
import rasterio as rio
from rasterio.windows import from_bounds
url='https://esa-worldcover-s2.s3.eu-central-1.amazonaws.com/rgbnir/2021/S01/ESA_WorldCover_10m_2021_v200_S01E036_S2RGBNIR.tif'
with rio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MAX_RETRY=1),rio.open(url) as src:
 print(src.bounds,src.dtypes,src.res,flush=True)
 win=from_bounds(36.61,-.85,36.95,-.65,src.transform).round_offsets().round_lengths()
 rgb=src.read([1,2,3],window=win)
 print(rgb.shape,rgb.min(),rgb.max(),flush=True)
 with rio.open(Path(__file__).resolve().parents[1]/'Data/Inputs/Imagery/catchment-rgb.png','w',driver='PNG',width=win.width,height=win.height,count=3,dtype=rgb.dtype) as dst:
  dst.write(rgb)
