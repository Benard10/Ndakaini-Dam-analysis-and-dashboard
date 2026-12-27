import os,pyproj
os.environ['PROJ_DATA']=os.environ['PROJ_LIB']=pyproj.datadir.get_data_dir()
from pystac_client import Client
import planetary_computer as pc, geopandas as g, numpy as np
from odc.stac import load
from PIL import Image
from pathlib import Path
shape=g.read_file('Data/Inputs/Vector/Ndakaini Dam.shp').to_crs(32737)
x,y,X,Y=shape.total_bounds
bounds=[x-350,(y+Y)/2-1340,X+350,(y+Y)/2+1340]
bbox=g.GeoSeries([__import__('shapely').box(*bounds)],crs=32737).to_crs(4326).total_bounds.tolist()
cat=Client.open('https://planetarycomputer.microsoft.com/api/stac/v1',modifier=pc.sign_inplace)
items=list(cat.search(collections=['sentinel-2-l2a'],bbox=bbox,datetime='2023-01-01/2024-12-31',query={'eo:cloud_cover':{'lt':10}}).items())
for item in sorted(items,key=lambda i:i.properties['eo:cloud_cover'])[:6]:
 ds=load([item],bands=['B04','B03','B02','SCL'],crs='EPSG:32737',resolution=10,bbox=bbox)
 if np.isin(ds.SCL.values,[4,5,6,7]).mean()<.97:continue
 rgb=np.stack([ds[k].values[0] for k in ['B04','B03','B02']],axis=-1).astype(float)
 img=Image.fromarray((255*np.clip((rgb-1000)/2600,0,1)**.65).astype('uint8'))
 img.save('Data/Inputs/Imagery/context.jpg',quality=93)
 print(item.id)
 import json
 Path('Data/Inputs/Imagery/context.json').write_text(json.dumps([item.id,[float(ds.x[0])-5,float(ds.y[0])+5],img.size]))
 break
