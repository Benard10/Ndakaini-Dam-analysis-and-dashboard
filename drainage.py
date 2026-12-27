from pathlib import Path
import os,pyproj,numpy as np
os.environ['PROJ_DATA']=os.environ['PROJ_LIB']=pyproj.datadir.get_data_dir()
import rasterio as rio,geopandas as gpd
from rasterio.features import geometry_mask
from rasterio.fill import fillnodata
from heapq import heapify,heappop,heappush
root=Path(__file__).resolve().parent
out=root/'hydrology'
(root/'Data/Outputs/Layers/Raster').mkdir(parents=True,exist_ok=True)
def write(name,a,T,nodata=None):
 with rio.open(root/'Data/Outputs/Layers/Raster'/(name+'.tif'),'w',driver='GTiff',height=a.shape[0],width=a.shape[1],count=1,dtype=a.dtype,crs=32737,transform=T,compress='deflate',nodata=nodata) as dst:
  dst.write(a,1);dst.update_tags(source='GEM-15 v1.1 DTM, modified',attribution='This dataset is produced by Google',license='CC BY 4.0')
def route():
 with rio.open(out.parent/'Data/Inputs/Imagery/gem15_dtm.tif') as src:
  z=src.read(1);T=src.transform
 geom=gpd.read_file(root/'Data/Inputs/Vector/Ndakaini Dam.shp').to_crs(32737).geometry.union_all()
 lake=geometry_mask([geom],z.shape,T,invert=True)
 z[lake]=2041
 z=fillnodata(z,mask=np.isfinite(z).astype('uint8'),max_search_distance=100)
 assert np.isfinite(z).all()
 write('terrain',z,T)
 print('terrain ready',lake.sum())
 # Priority flood from open edges. A flat lake acts as a single terminal feature for land runoff.
 h,w=z.shape
 edge=np.zeros(z.shape,bool);edge[[0,-1],:]=True;edge[:,[0,-1]]=True
 ids=np.flatnonzero(edge).tolist()
 parent=np.full(z.size,-1,np.int32)
 parent[ids]=ids
 queue=[(float(z.flat[k]),k) for k in ids];heapify(queue)
 order=np.empty(z.size,np.int32)
 seen=memoryview(parent);vals=memoryview(z.ravel());seq=memoryview(order)
 offsets=(-w,-1,1,w,-w-1,-w+1,w-1,w+1)
 count=0
 while queue:
  level,k=heappop(queue)
  seq[count]=k;count+=1
  for step in offsets:
   j=k+step
   if j<0 or j>=z.size or seen[j]!=-1:continue
   seen[j]=k
   heappush(queue,(max(level,vals[j]),j))
 assert count==z.size
 # Replace the flood parent on slopes with the steepest descent on the filled surface.
 filled=z.ravel().copy();fv=memoryview(filled)
 for k in seq:fv[k]=max(fv[k],fv[seen[k]])
 surf=filled.reshape(z.shape)
 best=np.zeros_like(z)
 for step in offsets:
  dy,dx=next((r,c) for r in [-1,0,1] for c in [-1,0,1] if r*w+c==step)
  drop=(surf-np.roll(surf,(-dy,-dx),axis=(0,1)))/(2**.5 if dx and dy else 1)
  change=(drop>best)&~edge&~lake
  ix=np.flatnonzero(change)
  parent[ix]=ix+step;best[change]=drop[change]
 # Stable order within filled flats retains the parent before its children.
 order=order[np.argsort(filled[order],kind='stable')]
 land=lake.ravel().astype('uint8')
 acc=np.ones(z.size,np.int32)
 A=memoryview(acc);B=memoryview(land);L=memoryview(lake.ravel().astype('uint8'))
 for k in memoryview(order):
  if not L[k]: B[k]=B[seen[k]]
 for k in memoryview(order)[::-1]:
  if not L[k] and seen[k]!=k:A[seen[k]]+=A[k]
 basin=land.reshape(z.shape).astype(bool)
 assert not np.any(edge&basin),'Enlarge DTM window'
 print('catchment incl water',basin.sum()*.000225)
 write('catchment_mask',basin.astype('uint8'),T,0)
 write('accumulation_km2',(acc.reshape(z.shape)*.000225).astype('float32'),T)
 np.savez_compressed(root/'Data/Outputs/Layers/Raster/routing.npz',parent=parent.reshape(z.shape),lake=lake)
if __name__=='__main__':route()
