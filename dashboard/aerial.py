from pathlib import Path
import os,pyproj,json,base64
os.environ["PROJ_LIB"]=os.environ["PROJ_DATA"]=pyproj.datadir.get_data_dir()
import planetary_computer as pc,numpy as np
from pystac_client import Client
from odc.stac import load
from PIL import Image
out=Path(__file__).resolve().parents[1]/'Data/Outputs/Layers/Dashboard'
out.mkdir(parents=True,exist_ok=True)
cat=Client.open('https://planetarycomputer.microsoft.com/api/stac/v1',modifier=pc.sign_inplace)
scene=json.loads((out/'data.json').read_text())['scene']
items=list(cat.search(collections=['sentinel-2-l2a'],ids=[scene]).items())
ds=load(items,bands=['B04','B03','B02'],crs='EPSG:3857',resolution=10,bbox=[36.724,-.929,36.946,-.705])
rgb=np.stack([ds[k].values[0] for k in ['B04','B03','B02']],axis=-1).astype('float32')
print(scene,rgb.shape,(rgb[:,:,0]==0).mean())
img=Image.fromarray((255*np.clip((rgb-1000)/2600,0,1)**.65).astype('uint8'))
import io
f=io.BytesIO()
img.save(f,'JPEG',quality=91)
ll=pyproj.Transformer.from_crs(3857,4326,always_xy=True).transform
x,y=float(ds.x[0])-5,float(ds.y[0])+5
coords=[ll(x+i*img.width*10,y-j*img.height*10) for i,j in [(0,0),(1,0),(1,1),(0,1)]]
(out/'aerial.json').write_text(json.dumps(dict(coords=coords,image='data:image/jpeg;base64,'+base64.b64encode(f.getvalue()).decode())))
