import geopandas as g,json
from pathlib import Path
root=Path(__file__).resolve().parent
f=g.read_file(root/'Data/Inputs/Vector/aberdare_source.geojson').to_crs(32737)
assert set(f.FID)=={124,142,145} and f.FOREST.eq('ABERDARES').all()
geom=f.geometry.make_valid().union_all()
basin=g.read_file(root/'Data/Outputs/Layers/Vector/catchment.geojson').to_crs(32737).geometry.union_all()
overlap=geom.intersection(basin).area
print(f.bounds,geom.area/1e6,overlap/1e6,overlap/basin.area)
result=g.GeoDataFrame([dict(name='Aberdare Forest Reserve',source='Kenya Forest Service via RCMRD',overlap_km2=overlap/1e6,share=100*overlap/basin.area,geometry=geom.simplify(8))],crs=32737).to_crs(4326)
print(result.total_bounds)
(root/'Data/Outputs/Layers/Dashboard').mkdir(parents=True,exist_ok=True)
(root/'Data/Outputs/Layers/Dashboard/forest.json').write_text(result.to_json(drop_id=True))
