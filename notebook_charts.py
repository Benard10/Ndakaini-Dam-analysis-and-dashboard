"""Chart helpers used by the guided Ndakaini notebook."""
from pathlib import Path
import csv
import os
import pyproj
os.environ['PROJ_DATA'] = pyproj.datadir.get_data_dir()
import geopandas as gpd
import pandas as pd
import numpy as np
from matplotlib.figure import Figure
from IPython.display import Image, display

ROOT = Path(__file__).resolve().parent
TABLES = ROOT/'Data/Outputs/Tables'
PLOTS = ROOT/'Data/Outputs/Imagery/Notebook'
PLOTS.mkdir(parents=True,exist_ok=True)
TEAL, AMBER, NAVY = '#007b83', '#bc510e', '#173956'


def refresh_inventory():
    """List current inputs and outputs, excluding archives and working files."""
    data = ROOT / 'Data'
    with (data / 'inventory.csv').open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['Role', 'Category', 'Relative path', 'Format', 'Bytes'])
        for role in ('Inputs', 'Outputs'):
            for path in sorted((data / role).rglob('*')):
                if path.is_file():
                    relative = path.relative_to(data)
                    writer.writerow([role, relative.parts[1], relative.as_posix(),
                                     path.suffix[1:].upper(), path.stat().st_size])


def show(path):
    if Path(path).name == "terrain.png":
        import base64
        encoded = base64.b64encode(Path(path).read_bytes()).decode()
        html = (f'<img src="data:image/png;base64,{encoded}" '
                'alt="GEM-15 elevation map with the Ndakaini catchment outlined in navy" '
                'style="display:block;width:100%;max-width:780px;height:auto;margin:0 auto">')
        display({"text/html": html, "image/png": encoded}, raw=True,
                metadata={"image/png": {"width": 780}})
    else:
        display(Image(filename=str(path),width=940))


def plot(topic):
    d = pd.read_csv(TABLES/'ndakaini_reservoir_interpolated.csv',parse_dates=['Date'])
    flow = pd.read_csv(TABLES/'quarterly_flows.csv')
    t = d.Date
    fig = Figure(figsize=(9,7.6) if topic=='terrain' else (11,3.4),layout='constrained')
    a = fig.subplots()
    a.spines[['top','right']].set_visible(False)
    a.grid(axis='y',alpha=.18)
    a.set_axisbelow(True)
    if topic in ['boundary','catchment','terrain']:
        def vector(name):
            return gpd.read_file(ROOT/'Data/Outputs/Layers/Vector'/f'{name}.geojson').to_crs(32737)
        dam=gpd.read_file(ROOT/'Data/Inputs/Vector/Ndakaini Dam.shp').to_crs(32737)
        if topic=='terrain':
            import rasterio
            with rasterio.open(ROOT/'Data/Inputs/Imagery/gem15_dtm.tif') as src:
                z=src.read(1,masked=True)
                l,b,r,u=src.bounds
                img=a.imshow(z,extent=[l,r,b,u],cmap='terrain')
                fig.colorbar(img,ax=a,label='Elevation (m)',shrink=.88,pad=.025,aspect=26)
            vector('catchment').boundary.plot(ax=a,color=NAVY,linewidth=1.7)
        if topic=='catchment':
            vector('catchment').plot(ax=a,color='#dff1e5',edgecolor=NAVY)
            vector('streams').plot(ax=a,color=TEAL,lw=.8)
            vector('downstream').plot(ax=a,color=AMBER,lw=1.5)
        dam.plot(ax=a,color=TEAL,edgecolor=NAVY)
        a.set_axis_off()
        a.set_title({'boundary':'Mapped dam margin  |  North up','catchment':'Drainage divide, streams and downstream route (orange)','terrain':'GEM-15 elevation and catchment boundary'}[topic])
    elif topic=='geometry':
        r=np.linspace(0,1,150)
        a.plot(1978+63*r,70*r**3,color=TEAL)
        a.scatter(d.Water_Level_m,d.Volume_MCM,color=AMBER,s=13)
        a.set(title='Assumed storage curve and satellite-derived estimates',xlabel='Water elevation (m)',ylabel='Million cubic metres')
    elif topic=='scenes':
        a.bar(t,d.Scenes,width=68,color=np.where(d.Sensor.str.startswith('landsat'),NAVY,TEAL))
        a.set(title='Available scenes per quarter  |  Landsat (navy) and Sentinel-2 (teal)',ylabel='Scene count')
    elif topic=='area':
        a.plot(t,d.Area_km2_filled,color=TEAL)
        a.scatter(t[d.Interpolated],d.Area_km2_filled[d.Interpolated],facecolor='white',edgecolor=AMBER,zorder=3)
        a.set(title='Estimated surface area  |  Open circles mark interpolation',ylabel='Area (km²)')
    elif topic=='monthly':
        m=pd.read_csv(TABLES/'monthly_inflow.csv',parse_dates=['Date'])
        a.plot(m.Date,m.Inflow_m3s,color=TEAL)
        a.set(title='Monthly inflow from runoff  |  Available through 2021',ylabel='Mean inflow (m³/s)')
    elif topic=='profile':
        p=pd.read_csv(TABLES/'ndakaini_cross_section_profile.csv')
        x,z=p.Distance_m.to_numpy(),p.Reconstructed_Bed_m.to_numpy()
        a.plot(x,z,color=NAVY)
        a.fill_between(x,z,2025.79,where=(z<2025.79)&p.In_channel.astype(bool).to_numpy(),color='#43b9d4',interpolate=True)
        a.axhline(2041,color=AMBER,ls='--',label='Full supply')
        a.set(title='Illustrative north–south profile  |  Q4 2026',xlabel='Distance (m)',ylabel='Elevation (m)')
        a.legend()
    elif topic=='coverage':
        q=d.assign(valid=~d.Interpolated).groupby('Year').valid.sum()
        a.bar(q.index,q,color=TEAL,label='Accepted')
        a.bar(q.index,4-q,bottom=q,color='#ffca75',label='Interpolated')
        a.set(title='Satellite coverage by year',ylabel='Quarters',yticks=range(5),ylim=(0,5.3))
        a.legend(ncol=2)
    elif topic=='capacity':
        a.plot(t,d.Capacity_Pct_filled,color=TEAL)
        a.set(title='Estimated storage as a share of design capacity',ylabel='Storage (%)',ylim=(0,100))
    elif topic=='sensitivity':
        s=pd.read_csv(TABLES/'threshold_check.csv')
        a.barh(s.threshold.astype(str),-s.level_change_m,color=[NAVY,TEAL,NAVY],height=.55)
        a.set(title='Q3 to Q4 2026  |  Estimated drop by water-index threshold',xlabel='Drop (m)',ylabel='Threshold')
    elif topic=='stress':
        a.bar(t,flow.Runoff_anomaly_pct,width=65,color=np.where(flow.Runoff_anomaly_pct<0,AMBER,TEAL))
        a.set(title='Runoff relative to the same quarter in 2010–2021',ylabel='Difference (%)')
    elif topic=='history':
        x=pd.read_csv(TABLES/'Validation/quarterly_history.csv')
        a.plot(t,x.simulation_level,color=TEAL,marker='.',ms=6,label='Satellite estimates')
        a.scatter(t[x.Interpolated],x.simulation_level[x.Interpolated],facecolor='white',edgecolor=AMBER,zorder=3,label='Interpolated')
        a.scatter(t[x.provisional],x.simulation_level[x.provisional],color=AMBER,marker='D',zorder=3,label='Provisional Q4 2026')
        a.legend(ncol=3,fontsize=9)
        a.set(title='All 68 quarterly inputs  |  2010?2026',ylabel='Elevation (m)')
    else:
        raise ValueError(topic)
    path=PLOTS/f'{topic}.png'
    if topic=='terrain':
        fig.savefig(path,dpi=200,bbox_inches='tight',pad_inches=.1)
    else:
        fig.savefig(path,dpi=150)
    show(path)
