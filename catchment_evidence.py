"""Catchment evidence for Ndakaini. Run after generating the reservoir and basin files."""
from evidence_download import CACHE, ROOT
import json
import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio as rio
from rasterio.features import geometry_mask
from shapely.geometry import box
from scipy.stats import spearmanr
from matplotlib.figure import Figure

OUT = ROOT / 'Data/Outputs/Imagery/Validation'
OUT.mkdir(parents=True, exist_ok=True)
def geometry(name):
    folder = 'Data/Inputs/Vector' if name == 'aberdare_source.geojson' else 'Data/Outputs/Layers/Vector'
    return gpd.read_file(ROOT / folder / name).to_crs(32737).geometry.make_valid().union_all()

def analyse():
    basin = geometry('catchment.geojson')
    forest = basin.intersection(geometry('aberdare_source.geojson'))
    with rio.open(CACHE/'lossyear.tif') as src:
        codes = src.read(1)
        def mask(shape):
            geom = gpd.GeoSeries([shape], crs=32737).to_crs(src.crs)[0]
            return geometry_mask([geom], codes.shape, src.transform, invert=True)
        inside, reserve = mask(basin), mask(forest)
        assert not (reserve & ~inside).any()
        # Geodesic area of each latitude row, in hectares.
        geod = src.crs.to_epsg()
        assert geod == 4326
        from pyproj import Geod
        earth = Geod(ellps='WGS84')
        areas = []
        for r in range(src.height):
            x,y = src.transform*(0,r)
            X,Y = src.transform*(1,r+1)
            areas.append(abs(earth.polygon_area_perimeter([x,X,X,x],[y,y,Y,Y])[0])/10000)
        ha = np.broadcast_to(np.array(areas)[:,None], codes.shape)
        assert abs(ha[reserve].sum()/100-forest.area/1e6)<.1
        loss = pd.DataFrame([dict(year=y, basin_ha=ha[inside & (codes==y-2000)].sum(),
                                reserve_ha=ha[reserve & (codes==y-2000)].sum()) for y in range(2010,2026)]).set_index('year')
    with rio.open(CACHE/'1991.10.tif') as src:
        transform, shape = src.transform, src.shape
        cells = [box(*(transform*(c,r+1)),*(transform*(c+1,r))) for r,c in np.ndindex(shape)]
        weights = gpd.GeoSeries(cells,crs=4326).to_crs(32737).intersection(basin).area.to_numpy()/basin.area
        assert abs(weights.sum()-1)<1e-6
    def monthly(y,m):
        with rio.open(CACHE/f'{y}.{m}.tif') as src:
            assert src.crs.to_epsg()==4326 and src.shape==shape and src.transform==transform
            grid = src.read(1).ravel()
            assert np.all((grid>=0)&(grid<3000))
            return float(grid@weights)
    rain = pd.DataFrame([dict(year=y,oct_mm=monthly(y,10),nov_mm=monthly(y,11)) for y in range(1991,2027)]).set_index('year')
    rain['rain_mm']=rain.oct_mm+rain.nov_mm
    normal = rain.loc[1991:2020].mean()
    rain['anomaly_pct']=100*(rain.rain_mm/normal.rain_mm-1)
    rain.to_csv(ROOT/'Data/Outputs/Tables/rainfall_oct_nov.csv')
    obs=pd.read_csv(ROOT/'Data/Outputs/Tables/ndakaini_reservoir_interpolated.csv')
    q3,q4=[obs[obs.Quarter==q].set_index('Year') for q in (3,4)]
    df=rain.loc[2010:].join(loss)
    df['level_change_m']=q4.Water_Level_m_filled-q3.Water_Level_m_filled
    df['storage_change_million_m3']=q4.Volume_MCM_filled-q3.Volume_MCM_filled
    df['gap']=q3.Interpolated|q4.Interpolated
    assert q3.index.is_unique and q4.index.is_unique and df.level_change_m.notna().all()
    assert len(df)==17 and df.gap.sum()==3 and pd.isna(df.loc[2026,'reserve_ha'])
    df['prior_loss_ha']=df.reserve_ha.shift()
    # Exploratory partial rank association, adjusting each rank for the other predictor.
    common=df.loc[~df.gap,['rain_mm','prior_loss_ha','level_change_m']].dropna()
    def partial(frame,predictor,control):
        ranks=frame.rank()
        X=np.column_stack((np.ones(len(frame)),ranks[control]))
        Y=ranks[[predictor,'level_change_m']].to_numpy()
        residuals=Y-X@np.linalg.lstsq(X,Y,rcond=None)[0]
        return float(np.corrcoef(residuals.T)[0,1])
    def sensitivity(predictor,control):
        loo=[partial(common.drop(index=y),predictor,control) for y in common.index]
        return dict(r=partial(common,predictor,control),low=min(loo),high=max(loo))
    # Treat the December briefing as a unit-conditional illustration only.
    # Do not insert these figures in the measured flow time series.
    scenario = pd.DataFrame({'days':[1,30,90]})
    scenario['net_million_m3']=(1.9-3.9)*86400*scenario.days/1e6
    scenario.to_csv(ROOT/'Data/Outputs/Tables/flow_scenario.csv',index=False)
    # Vary the water-index threshold consistently in both quarters.
    check=[]
    for threshold,col in [(0,'Area_at_000'),(.05,'Area_km2'),(.10,'Area_at_010')]:
        ratios=np.array([q.loc[2026,col] for q in (q3,q4)])/2.8
        assert np.isfinite(ratios).all() and (ratios>0).all()
        check.append(dict(threshold=threshold,level_change_m=float(np.diff(1978+63*np.sqrt(ratios))[0]),
                         storage_change_million_m3=float(np.diff(70*ratios**1.5)[0])))
    assert np.isclose(check[1]['level_change_m'],df.loc[2026,'level_change_m'])
    pd.DataFrame(check).to_csv(ROOT/'Data/Outputs/Tables/threshold_check.csv',index=False)
    df.to_csv(ROOT/'Data/Outputs/Tables/catchment_evidence.csv')
    def rho(d):
        return float(spearmanr(d.rain_mm,d.level_change_m).statistic)
    summary=dict(thresholds=check,scenario=scenario.to_dict("records"),n=len(common),rain_partial=sensitivity('rain_mm','prior_loss_ha'),
                 loss_partial=sensitivity('prior_loss_ha','rain_mm'),normal=normal.to_dict(),rain_cells=int((weights>0).sum()),rho=rho(df),
                 complete_rho=rho(df[~df.gap]),prior_rho=rho(df[~df.gap].loc[:2025]),
                 loss=loss.sum().to_dict(),peak=int(loss.reserve_ha.idxmax()),
                 years=json.loads(df.reset_index().to_json(orient='records')))
    (ROOT/'Data/Outputs/Layers/Dashboard').mkdir(parents=True,exist_ok=True)
    (ROOT/'Data/Outputs/Layers/Dashboard/evidence.json').write_text(json.dumps(summary,allow_nan=False,indent=2))
    fig=Figure(figsize=(11,8),layout='constrained')
    ax=fig.subplots(3,1,sharex=True)
    for a,col,title in zip(ax,['anomaly_pct','level_change_m','reserve_ha'],
                         ['October–November rainfall vs 1991–2020 mean (%)','Q4 minus Q3 modelled water level (m)','Tree-cover loss inside the reserve within the basin (ha)']):
        vals=df[col].dropna()
        bars=a.bar(vals.index,vals,color=np.where(vals<0,'#b85828','#12768a'))
        if col=='level_change_m':
            for b,gap in zip(bars,df.gap):
                if gap:b.set_hatch('///')
        a.set_title(title,loc='left');a.axhline(0,color='#444',lw=.8)
        a.spines[['top','right']].set_visible(False)
    ax[2].text(2026,0,'N/A',ha='center',va='bottom')
    ax[2].set_xticks(df.index,df.index,rotation=45)
    fig.supxlabel('Hatching indicates an interpolated quarter. Tree-cover loss does not identify the cause.')
    fig.savefig(OUT/'catchment_evidence.png',dpi=160)
    fig.clear()
    return df,summary

if __name__=='__main__':
    df,s=analyse()
    print(df.round(2).to_string())
    print({k:v for k,v in s.items() if k!='years'})
