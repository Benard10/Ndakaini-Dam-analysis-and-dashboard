from pathlib import Path
import planetary_computer as pc,xarray as xr
from pystac_client import Client
out=Path(__file__).resolve().parent/'hydrology'
catalog=Client.open('https://planetarycomputer.microsoft.com/api/stac/v1',modifier=pc.sign_inplace)
asset=catalog.get_collection('terraclimate').assets['zarr-abfs']
ds=xr.open_dataset(asset.href,**asset.extra_fields['xarray:open_kwargs'])
sub=ds[['ppt','q']].sel(lon=slice(36.56,37),lat=slice(-.55,-.96) if ds.lat[0]>ds.lat[-1] else slice(-.96,-.55),time=slice('2010','2026'))
print(sub.sizes,sub.q.attrs)
assert sub.sizes['lat'] and sub.sizes['lon']
sub.compute().to_dataframe()[['ppt','q']].reset_index().to_csv(out.parent/'Data/Inputs/Tables/climate_grid.csv',index=False)
