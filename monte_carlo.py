"""Quarter-aligned historical Monte Carlo simulation for Ndakaini."""
import os, json
import pyproj
os.environ["PROJ_DATA"]=pyproj.datadir.get_data_dir()
import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from historical_validation import ROOT, TABLES, OUT, SEED

TABLE=TABLES/'Forecast'
MAP=ROOT/'Data/Outputs/Layers/Vector/Forecast'
IMAGES=ROOT/'Data/Outputs/Imagery/Forecast'
N=10000
PATHS={'Baseline':0,'Pressure':-0.1,'Recovery':0.1}
P=[5,25,50,75,95]


def simulate(v, origin, steps, seed, n=N, cases=PATHS):
    """Fit a shared seasonal persistence term, resample historical shocks in runs."""
    v=np.asarray(v,float)
    idx=np.flatnonzero(np.isfinite(v[1:]) & np.isfinite(v[:-1]))+1
    q=idx%4
    x,y=v[idx-1],v[idx]
    xmean=np.array([x[q==k].mean() for k in range(4)])
    ymean=np.array([y[q==k].mean() for k in range(4)])
    dx=x-xmean[q]
    phi=float(np.clip(dx@(y-ymean[q])/(dx@dx),0,.99))
    intercept=ymean-phi*xmean
    shocks=np.full(len(v),np.nan)
    shocks[idx]=y-intercept[q]-phi*x
    sigma=np.nanstd(shocks,ddof=1)
    rng=np.random.default_rng(seed)
    previous=np.full(n,-2)
    sims={name:np.empty((steps,n)) for name in cases}
    for k in range(steps):
        season=(len(v)+k)%4
        pool=idx[q==season]
        following=previous+1
        keep=np.isin(following,pool)&(rng.random(n)<.75)
        previous=np.where(keep,following,rng.choice(pool,n))
        assert np.all(previous%4==season)
        for name,shift in cases.items():
            before=origin if k==0 else sims[name][k-1]
            sims[name][k]=np.clip(intercept[season]+phi*before+shocks[previous]+shift*sigma,0,70)
    return sims,dict(phi=phi,sigma=float(sigma),pairs=len(idx),pool=[int(sum(q==k)) for k in range(4)])


def measures(v):
    d=np.cbrt(v/70)
    return dict(level=1978+63*d,area=2.8*d**2,volume=v,capacity=v*100/70)


def backtest(history):
    v=history.simulation_volume.to_numpy()
    eligible=history.eligible.to_numpy()
    rows=[]
    for t in range(31,len(v)-1):
        if not eligible[t]:continue
        sims,_=simulate(v[:t+1],v[t],min(12,len(v)-t-1),SEED+t,cases={'Baseline':0})
        for h in [1,4,8,12]:
            if t+h>=len(v) or not eligible[t+h]:continue
            low,mid,high=np.percentile(measures(sims['Baseline'][h-1])['level'],[5,50,95])
            actual=history.level_m.iloc[t+h]
            rows.append(dict(origin=str(history.index[t]),target=str(history.index[t+h]),horizon=h,
                actual=actual,p05=low,median=mid,p95=high,error=mid-actual,covered=low<=actual<=high))
    tests=pd.DataFrame(rows)
    tests.to_csv(OUT/'monte_carlo_hindcasts.csv',index=False)
    summary=tests.groupby('horizon').agg(n=('error','size'),mae_m=('error',lambda e:e.abs().mean()),
        rmse_m=('error',lambda e:np.sqrt((e**2).mean())),coverage_pct=('covered',lambda e:e.mean()*100))
    summary.to_csv(OUT/'monte_carlo_checks.csv')
    fig=Figure(figsize=(11,3.6),layout='constrained')
    a=fig.subplots()
    g=tests[tests.horizon==1].copy()
    g.index=pd.PeriodIndex(g.target,freq='Q')
    g=g.reindex(history.index[32:-1])
    t=g.index.to_timestamp()
    a.fill_between(t,g.p05,g.p95,color='#badfe8',label='Middle 90% of simulations')
    a.plot(t,g['median'],color='#006f80',label='Simulated median')
    a.plot(t,g.actual,'o-',ms=4,color='#ad4707',label='Satellite estimate')
    a.set(title='Historical check | One quarter ahead',ylabel='Elevation (m)')
    a.legend(ncol=3,fontsize=8)
    fig.savefig(IMAGES/'monte_carlo_checks.png',dpi=165)
    return summary


def run(history):
    for d in [TABLE,MAP,IMAGES]:d.mkdir(parents=True,exist_ok=True)
    assert str(history.index[-1])=='2026Q4' and not history.eligible.iloc[-1]
    sims,meta=simulate(history.simulation_volume,history.simulation_volume.iloc[-1],40,SEED)
    assert meta['pairs']==len(history)-1
    # Repeat the same experiment with the earlier input policy to measure sensitivity.
    earlier,_=simulate(history.storage_million_m3,history.simulation_volume.iloc[-1],40,SEED)
    comparisons=[]
    for label,paths in [('All quarters',sims),('Accepted pairs only',earlier)]:
        for case,values in paths.items():
            comparisons.append(dict(inputs=label,scenario=case,
                below30_decade_pct=100*(values.min(axis=0)<21).mean(),
                q1_2027_median_m=measures(np.median(values[0]))['level'],
                q4_2036_median_pct=100*np.median(values[-1])/70))
    pd.DataFrame(comparisons).to_csv(OUT/'monte_carlo_input_sensitivity.csv',index=False)
    assert np.all(sims['Pressure']<=sims['Baseline']) and np.all(sims['Baseline']<=sims['Recovery'])
    np.savez_compressed(TABLE/'monte_carlo_paths.npz',**sims)
    dates=pd.period_range('2027Q1',periods=40,freq='Q')
    rows=[]
    for case,v in sims.items():
        bands={key:np.percentile(value,P,axis=1) for key,value in measures(v).items()}
        for k,date in enumerate(dates):
            row=dict(year=date.year,q=date.quarter,scenario=case,kind='Monte Carlo',
                     below30_pct=float(100*np.mean(v[k]<21)))
            for key,arr in bands.items():
                row[key]=float(arr[2,k])
                for i,p in enumerate(P):row[f'{key}{p}']=float(arr[i,k])
            rows.append(row)
    df=pd.DataFrame(rows)
    df.to_csv(TABLE/'monte_carlo_quarters.csv',index=False)
    annual=[]
    for case,v in sims.items():
        for j in range(10):
            yearly=v[j*4:j*4+4]
            annual.append(dict(year=2027+j,scenario=case,any_quarter_below30_pct=100*(yearly.min(axis=0)<21).mean(),
                median_min_pct=np.median(yearly.min(axis=0))*100/70,median_max_pct=np.median(yearly.max(axis=0))*100/70))
    pd.DataFrame(annual).to_csv(TABLE/'monte_carlo_annual.csv',index=False)
    t=dates.to_timestamp()
    selected = representative_run()
    meta['selected_run'] = selected['number']
    plot_comparison(sims['Baseline'], selected)
    plot_selected_run(selected)
    risk_fig=Figure(figsize=(10,3.8),layout='constrained')
    axis=risk_fig.subplots()
    for name,colour in zip(PATHS,['#007c91','#b94d14','#207942']):
        subset=df[df.scenario==name]
        axis.plot(t,subset.below30_pct,label=name,color=colour)
    axis.set(title='Share of simulations below 30% storage in each quarter',
             ylabel='Simulations (%)',ylim=(0,100),xticks=t[::4],xticklabels=range(2027,2037))
    axis.grid(alpha=.2)
    axis.legend(ncol=3,loc='upper right')
    risk_fig.savefig(IMAGES/'monte_carlo_risk.png',dpi=165)
    risk = pd.DataFrame([
        dict(scenario=case, paths=N,
             any_quarter_below30_pct=100 * (values.min(axis=0) < 21).mean(),
             median_lowest_pct=100 * np.median(values.min(axis=0)) / 70,
             median_quarters_below30=np.median((values < 21).sum(axis=0)))
        for case, values in sims.items()
    ])
    risk.to_csv(TABLE/'monte_carlo_decade.csv', index=False)
    return df,meta


def representative_run():
    """Choose one complete path close to typical low, final and quarter-to-quarter storage."""
    paths = np.load(TABLE / 'monte_carlo_paths.npz')['Baseline'] * 100 / 70
    metrics = np.vstack([paths.min(axis=0), paths[-1], np.abs(np.diff(paths, axis=0)).mean(axis=0)])
    distances = ((metrics - np.median(metrics, axis=1, keepdims=True)) ** 2).sum(axis=0)
    index = int(distances.argmin())
    return dict(number=index + 1, capacity_pct=paths[:, index].tolist())


def storage_chart(quarters, title):
    periods = pd.period_range('2027Q1', periods=len(quarters), freq='Q')
    fig = Figure(figsize=(11, 4.6), layout='constrained')
    ax = fig.subplots()
    ax.set_title(title, loc='left', fontsize=15, fontweight='bold', color='#173956', pad=12)
    ax.set(ylabel='Reservoir capacity (%)', ylim=(0, 100), xlim=(-1, len(quarters)),
           xticks=quarters[::4], xticklabels=periods.year[::4], yticks=range(0, 101, 20))
    ax.grid(axis='y', alpha=0.25)
    ax.spines[['top', 'right']].set_visible(False)
    return fig, ax, periods


def plot_comparison(baseline, example):
    """Match the Story comparison of the first 11 runs and the selected run."""
    quarters = np.arange(len(example['capacity_pct']))
    fig, ax, _ = storage_chart(quarters, '12 of 10,000 baseline simulations')
    ax.plot(quarters, baseline[:, :11] * 100 / 70, linewidth=1, alpha=0.55)
    ax.plot(quarters, example['capacity_pct'], color='#007c91', linewidth=2.6,
            label=f"Run {example['number']:,}")
    ax.legend(loc='lower left', frameon=False)
    fig.savefig(IMAGES / 'monte_carlo_comparison.png', dpi=175)


def plot_selected_run(example):
    """Plot the same complete baseline path used by Story and Analysis."""
    storage = np.asarray(example['capacity_pct'])
    quarters = np.arange(len(storage))
    title = f"Run {example['number']:,} | Quarterly storage, 2027–2036"
    fig, ax, periods = storage_chart(quarters, title)
    ax.plot(quarters, storage, color='#007c91', linewidth=2.3, marker='o', markersize=3)
    for i, align in [(0, 'left'), (int(storage.argmin()), 'center'), (len(storage)-1, 'right')]:
        period = periods[i]
        above = i == len(storage) - 1
        ax.annotate(f'Q{period.quarter} {period.year} · {storage[i]:.1f}%',
                    (i, storage[i]), xytext=(0, 13 if above else -13), textcoords='offset points',
                    ha=align, va='bottom' if above else 'top', color='#173956',
                    fontsize=9, fontweight='bold')
    fig.savefig(IMAGES / 'monte_carlo_selected_run.png', dpi=175)


def shoreline_builder():
    import geopandas as gpd
    boundary = gpd.read_file(ROOT/'Data/Inputs/Vector/Ndakaini Dam.shp').to_crs(32737).geometry.union_all()

    def shape(area):
        lo, hi = 0, 700
        for _ in range(22):
            mid = (lo + hi) / 2
            geom = boundary.buffer(-mid, quad_segs=3)
            if geom.area > area * 1e6:
                lo = mid
            else:
                hi = mid
        assert geom.is_valid and abs(geom.area/1e6-area) < .0001
        return geom
    return shape


def export_example(shape):
    import geopandas as gpd
    from shapely.geometry import mapping
    example = representative_run()
    capacity = np.asarray(example['capacity_pct'])
    levels = measures(capacity * .7)
    periods = pd.period_range('2027Q1', periods=len(capacity), freq='Q')
    frame = pd.DataFrame(dict(run=example['number'], period=periods.astype(str),
                              year=periods.year, quarter=periods.quarter,
                              capacity_pct=capacity, level_m=levels['level'],
                              area_km2=levels['area'], storage_million_m3=levels['volume']))
    assert len(frame) == 40 and frame.capacity_pct.between(0, 100).all()
    frame.to_csv(TABLE/'monte_carlo_example.csv', index=False)
    geo = gpd.GeoDataFrame(frame, geometry=[shape(area) for area in frame.area_km2], crs=32737).to_crs(4326)
    geo.to_file(MAP/'monte_carlo_example.geojson', driver='GeoJSON', index=False)
    example['quarters'] = frame.to_dict('records')
    example['shorelines'] = {str(k): mapping(geom) for k, geom in enumerate(geo.geometry)}
    return example


def export(history,df,meta,checks):
    import geopandas as gpd
    from shapely.geometry import mapping
    shape = shoreline_builder()
    example = export_example(shape)
    first=df.iloc[0]
    values=[dict(estimate=name,origin_m=history.Water_Level_m.iloc[-1],level_m=first[f'level{p}'],
        area_km2=first[f'area{p}'],storage_million_m3=first[f'volume{p}'],capacity_pct=first[f'capacity{p}'])
        for p,name in zip([5,50,95],['P05','Median','P95'])]
    g=gpd.GeoDataFrame(df.copy(),geometry=[shape(a) for a in df.area],crs=32737).to_crs(4326)
    g.to_file(MAP/'monte_carlo_medians.geojson',driver='GeoJSON',index=False)
    q=gpd.GeoDataFrame(values,geometry=[shape(v['area_km2']) for v in values],crs=32737).to_crs(4326)
    from matplotlib.image import imread
    image = ROOT/'Data/Inputs/Imagery/context.jpg'
    _, (x, y), (width, height) = json.loads(image.with_suffix('.json').read_text())
    chart = Figure(figsize=(10,5.5), layout='constrained')
    ax = chart.subplots()
    ax.imshow(imread(image), extent=(x,x+width*10,y-height*10,y))
    for index,colour in [(2,'#ffe461'),(1,'#55d8ff'),(0,'white')]:
        shape_utm = q.to_crs(32737).geometry.iloc[index]
        for part in getattr(shape_utm, 'geoms', [shape_utm]):
            xx,yy = part.exterior.xy
            if index == 1:
                ax.fill(xx,yy,color='#0082ae',alpha=.66)
            ax.plot(xx,yy,color=colour,lw=1.6,ls='-' if index==1 else '--')
    ax.set_axis_off()
    ax.set_title('Q1 2027 baseline  |  White 5th percentile  ?  Blue median  ?  Yellow 95th percentile')
    chart.savefig(IMAGES/'monte_carlo_2027Q1.png',dpi=170)
    q.to_file(MAP/'monte_carlo_2027Q1.geojson',driver='GeoJSON',index=False)
    paths=np.load(TABLE/'monte_carlo_paths.npz')['Baseline'][:,:12].T*100/70
    payload=dict(example=example,quarters=len(history),interpolated=int(history.Interpolated.sum()),values=values,geometry=[mapping(x) for x in q.geometry],paths=paths.round(3).tolist(),
        risk=pd.read_csv(TABLE/'monte_carlo_decade.csv').to_dict('records'),
        checks=checks.reset_index().to_dict('records'),n=N,**meta)
    web=ROOT/'Data/Outputs/Layers/Dashboard'
    web.mkdir(parents=True,exist_ok=True)
    (web/'forecast.json').write_text(json.dumps(payload,allow_nan=False))
    (web/'outlook.json').write_text(json.dumps([dict(**r,water=mapping(geom),estimated=False)
        for r,geom in zip(df.to_dict('records'),g.geometry)],allow_nan=False,separators=(',',':')))
    result=pd.DataFrame(values)
    result.to_csv(TABLE/'monte_carlo_2027Q1.csv',index=False)
    return result


if __name__=='__main__':
    from historical_validation import reconstruct
    h=reconstruct()
    df,meta=run(h)
    checks=backtest(h)
    print(meta,checks,export(h,df,meta,checks),sep='\n')

