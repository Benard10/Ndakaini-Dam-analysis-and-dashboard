"""Rebuild the illustrated guide from saved Ndakaini grids and tables, offline."""
from pathlib import Path
import os
import json
import pyproj

os.environ["PROJ_LIB"] = os.environ["PROJ_DATA"] = pyproj.datadir.get_data_dir()
import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio.features import geometry_mask
from rasterio.plot import plotting_extent
from shapely.geometry import box
from matplotlib.figure import Figure
from matplotlib.colors import ListedColormap, LinearSegmentedColormap
from matplotlib.patches import Rectangle

HERE = Path(__file__).resolve().parent
OUT = HERE / "figures"
OUT.mkdir(exist_ok=True)
DATA = HERE.parent / "Data"
INPUT = DATA / "Inputs"
IMG = INPUT / "Imagery"
NB = DATA / "Outputs/Notebook"
TABLE = NB / "Tables"
RASTER = NB / "Layers/Raster"
VECTOR = NB / "Layers/Vector"
WEB = DATA / "Outputs/Dashboard"
NAVY, BLUE, TEAL, RUST = "#102f49", "#1261a2", "#00756e", "#b44822"
SAND, PALE = "#eadac2", "#edf3f6"


def sheet(tag, title, subtitle, height=8):
    fig = Figure(figsize=(14, height), facecolor="white")
    def line(y, text, size, color, weight):
        fig.text(.035, 1-y/height, text, va="top", color=color, size=size, weight=weight)
    line(.15, tag, 11, TEAL, "bold")
    line(.41, title, 21, NAVY, "bold")
    line(.85, subtitle, 12, NAVY, "normal")
    return fig


def panel(fig, x, y, w, h, title, caption):
    ax = fig.add_axes([x, y, w, h])
    ax.set_axis_off()
    ax.set_title(title, fontsize=13, color=NAVY, loc="left", pad=8, weight="bold")
    ax.text(0, -.045, caption, transform=ax.transAxes, va="top", fontsize=10.6, color=NAVY)
    return ax


def finish(fig, name, source):
    fig.text(.035, .025, source, size=9.6, color="#466077")
    fig.savefig(OUT / (name + ".png"), dpi=145)
    fig.clear()


def load(path):
    with rasterio.open(path) as src:
        return src.read(1), plotting_extent(src), src.transform, src.tags()


def geo(path, crs=32737):
    return gpd.read_file(path).to_crs(crs)


def paint(ax, a, extent, cmap, lo, hi):
    return ax.imshow(a, extent=extent, cmap=cmap, vmin=lo, vmax=hi, interpolation="nearest")


def window(ax, bounds, pad):
    x, y, X, Y = bounds
    ax.set(xlim=(x-pad, X+pad), ylim=(y-pad, Y+pad), aspect="equal")


def scale(ax, x, y, distance, label):
    ax.plot([x, x+distance], [y, y], lw=2.2, color=NAVY)
    ax.text(x, y+distance*.09, label, size=9, color=NAVY)


dam = geo(INPUT / "Vector/Ndakaini Dam.shp")
basin = geo(VECTOR / "catchment.geojson")
streams = geo(VECTOR / "streams.geojson")
obs = pd.read_csv(TABLE / "ndakaini_reservoir_interpolated.csv")
index_colors = LinearSegmentedColormap.from_list("index", ["#95451d", "#edd1a1", "#f3f5ed", "#72c7d5", "#07589d"])


def observations():
    fig = sheet("01   /   SATELLITE PROCESSING                                     SECTIONS 2–4",
                "From the water index to a classified shoreline",
                "2026  •  Each cell covers 20 × 20 m. Both quarters use the same extent, colour scale and strict MNDWI threshold.", 8.25)
    masks = []
    for q, y in [(3, .505), (4, .116)]:
        row = obs.query("Year == 2026 and Quarter == @q").iloc[0]
        path, = (IMG / "mndwi").glob(f"*/2026Q{q}.tif")
        a, ext, t, tags = load(path)
        assert abs(t.determinant) == 400
        valid = np.isfinite(a)
        water = a > .05
        assert np.isclose(water.sum()*.0004, row.Area_km2)
        assert int(tags["scenes"]) == row.Scenes
        masks.append((a, ext, t))
        for j in range(2):
            title = f"Q{q}   /   " + (f"Median index from {row.Scenes} scenes" if not j else "Water pixels above 0.05")
            cap = (f"{valid.sum():,} valid cells   •   {row.Clear_fraction:.3%} coverage" if not j else
                   f"{water.sum():,} blue cells × 400 m² = {row.Area_km2:.4f} km²")
            ax = panel(fig, .035 + .485*j, y, .445, .286, title, cap)
            if j:
                paint(ax, np.where(valid, water, np.nan), ext, ListedColormap([SAND, BLUE]), 0, 1)
            else:
                paint(ax, a, ext, index_colors, -.5, .5)
            dam.boundary.plot(ax=ax, color=NAVY, linewidth=.48)
            window(ax, dam.total_bounds, 75)
            scale(ax, ext[0]+40, ext[2]+50, 500, "500 m")
    finish(fig, "water-index", "Sentinel-2 quarterly composites   /   Brown to blue = low to high index (−0.5 to +0.5, clipped).   Tan = other valid pixels.   White = no data or outside the margin.")
    (a, ext, t), (b, ext2, t2) = masks
    assert t == t2 and ext == ext2
    valid = np.isfinite(a) & np.isfinite(b)
    code = np.where(valid, (a > .05).astype(int) + 2*(b > .05), np.nan)
    counts = [int((code == j).sum()) for j in range(4)]
    changes = ListedColormap([SAND, "#dc622f", "#06a894", "#184f89"])
    fig = sheet("02   /   CHANGE DETECTION                                        SECTIONS 4, 8–10",
                "Which pixels changed between Q3 and Q4 2026?",
                "Orange marks water detected only in Q3. Green marks water detected only in Q4. Dark blue marks water in both quarters.", 8.4)
    ax = panel(fig, .035,.43,.55,.393, "A   /   Change on the common valid grid",
               f"{counts[1]:,} lost   •   {counts[2]:,} gained   •   {counts[3]:,} retained   •   {counts[0]:,} other valid cells")
    paint(ax, code, ext, changes, 0, 3)
    dam.boundary.plot(ax=ax, color=NAVY, linewidth=.55)
    window(ax, dam.total_bounds, 55)
    scale(ax, ext[0]+60, ext[2]+55, 500, "500 m")
    # Choose the 800 m square with the most cells that changed classification.
    changed = (code == 1) | (code == 2)
    sums = np.lib.stride_tricks.sliding_window_view(changed, (40,40)).sum((-1,-2))
    r, col = np.unravel_index(sums.argmax(), sums.shape)
    x, top = t * (col, r)
    ax.add_patch(Rectangle((x, top-800),800,800,fc="none",ec=NAVY,lw=1.8))
    z = panel(fig,.627,.43,.325,.393,"B   /   Detail of boxed area","800 × 800 m   •   40 × 40 cells")
    paint(z,code,ext,changes,0,3)
    z.set(xlim=(x,x+800),ylim=(top-800,top))
    for j, cut in enumerate([0,.05,.10]):
        a1 = (b > cut).sum()*.0004
        ax = panel(fig,.035+j*.316,.107,.292,.217, f"Q4   /   MNDWI > {cut:.2f}",
                   f"{(b>cut).sum():,} water pixels   •   {a1:.4f} km²")
        paint(ax,np.where(np.isfinite(b), b > cut,np.nan),ext,ListedColormap([SAND,BLUE]),0,1)
    finish(fig,"water-change","Source: saved MNDWI grids. Change excludes pixels missing in either quarter. Each threshold map below uses all valid Q4 pixels.")
    print("Common grid counts", counts, "valid in only one quarter", int((np.isfinite(a)!=np.isfinite(b)).sum()))


def shoreline():
    from matplotlib.image import imread
    fig = sheet("03   /   SHORELINE RECONSTRUCTION                          SECTIONS 6, 10, 23",
                "The satellite mask and the dashboard outline answer different questions",
                "Q4 2026   •   Both represent 1.6112 km² of water. The satellite mask preserves pixel locations. The buffer matches total area.", 7.4)
    raw = json.loads((WEB / "data.json").read_text(encoding="utf8"))
    row, = [x for x in raw["rows"] if x["year"] == 2026 and x["q"] == 4]
    from shapely.geometry import shape
    outline = gpd.GeoSeries([shape(row["water"])], crs=4326).to_crs(32737)
    path, = (IMG / "mndwi").glob("*/2026Q4.tif")
    a, ext, t, _ = load(path)
    assert np.isclose(row["area"], (a > .05).sum() * .0004)
    _, (x,y), (w,h) = json.loads((IMG / "context.json").read_text())
    ax = panel(fig,.035,.42,.445,.385,"A   /   Fixed reference image","Sentinel-2   •   28 January 2023   •   10 m RGB")
    ax.imshow(imread(IMG / "context.jpg"), extent=(x,x+10*w,y-10*h,y))
    dam.boundary.plot(ax=ax,color="white",linewidth=.8)
    window(ax, dam.total_bounds, 75)
    ax = panel(fig,.52,.42,.445,.385,"B   /   Q4 mask and modelled water boundary","Blue = classified pixels   •   Orange = dashboard outline")
    paint(ax,np.where(np.isfinite(a),a>.05,np.nan),ext,ListedColormap([SAND,BLUE]),0,1)
    outline.boundary.plot(ax=ax,color="#f5561d",linewidth=1.6)
    window(ax, dam.total_bounds, 75)
    ax=fig.add_axes([.08,.135,.355,.185])
    areas=np.linspace(0,2.8,150)
    ax.plot(areas,70*(areas/2.8)**1.5,color=BLUE)
    ax.scatter(row["area"],row["volume"],color=RUST,zorder=3)
    ax.text(.13,52,"1.6112 km² → 30.56 million m³",color=NAVY,size=11)
    ax.set(xlabel="Water area (km²)",ylabel="Storage (million m³)",xlim=(0,2.8),ylim=(0,72))
    ax.spines[["top","right"]].set_visible(False)
    fig.text(.52,.285,"How the dashboard draws the orange line",fontsize=14,weight="bold",color=NAVY)
    fig.text(.52,.227,"1   Start with the fixed dam margin shown in white.",fontsize=12,color=NAVY)
    fig.text(.52,.178,"2   Move the margin inward until its area matches the mask.",fontsize=12,color=NAVY)
    fig.text(.52,.129,"3   Simplify the boundary for display and export to GeoJSON.",fontsize=12,color=NAVY)
    finish(fig,"shoreline","Contains modified Copernicus Sentinel data (2023, 2026). The 2023 photograph provides context only. The Q4 2026 estimate is provisional.")


def drainage():
    fig = sheet("04   /   TERRAIN PROCESSING                                      SECTIONS 5, 11–14",
                "Where the stream network comes from",
                "The same catchment is shown at every stage. The basin follows the grid’s downstream links, starting from the reservoir.", 6.35)
    z, ext, t, _ = load(IMG / "gem15_dtm.tif")
    mask = load(RASTER / "catchment_mask.tif")[0].astype(bool)
    acc = load(RASTER / "accumulation_km2.tif")[0]
    with np.load(RASTER / "routing.npz") as routing:
        lake = routing["lake"]
        chan = mask & ~lake & (acc >= .5)
        degree = np.bincount(routing["parent"][chan], minlength=mask.size)[chan.ravel()]
    heads, junctions = (degree == 0).sum(), (degree > 1).sum()
    assert heads + junctions == len(streams)
    for j, (title, cap) in enumerate([
        ("A   /   Source DTM", "15 m cells   •   darker greens are lower"),
        ("B   /   Accumulation", "Darker blue = more contributing area"),
        ("C   /   Channel cells", f"{chan.sum():,} cells draining ≥0.5 km²"),
        ("D   /   Traced reaches", f"{heads} headwaters + {junctions} junctions")
    ]):
        ax = panel(fig,.034+.237*j,.22,.219,.544,title,cap)
        if j == 0:
            paint(ax,z,ext,"terrain",1600,3500)
        elif j == 1:
            paint(ax,np.where(mask,np.log10(acc),np.nan),ext,"Blues",-3.8,0)
        elif j == 2:
            from scipy.ndimage import maximum_filter
            paint(ax,np.where(mask,maximum_filter(chan,size=5),np.nan),ext,ListedColormap([PALE,TEAL]),0,1)
        else:
            basin.plot(ax=ax,color=PALE)
            streams.plot(ax=ax,color=BLUE,linewidth=1.15)
            points=geo(VECTOR / "crossings.geojson")
            points[points.name!="Outlet"].plot(ax=ax,color=RUST,markersize=18,edgecolor="white",linewidth=.45)
        basin.boundary.plot(ax=ax,color=NAVY,linewidth=.85)
        dam.plot(ax=ax,color="#063c67")
        window(ax,basin.total_bounds,850)
        scale(ax,245000,9908400,4000,"4 km")
    fig.text(.035,.095,"The 53 lines terminate at junctions or the lake. Orange dots mark the five qualifying inlets.",size=13,color=NAVY)
    finish(fig,"drainage","GEM-15 DTM produced by Google (CC BY 4.0)   /   B uses a logarithmic scale. C widens the selected cells for display only. Counts use the original grid.")

def evidence():
    fig = sheet("05   /   CATCHMENT EVIDENCE                                      SECTIONS 14–15",
                "How rainfall and tree-cover loss are measured",
                "The basin outline stays fixed. Monthly rain is weighted by overlap. Annual loss is counted inside the basin and reserve.", 6.8)
    root = IMG / "evidence"
    rain, ext, t, _ = load(root / "2026.10.tif")
    nov, _, t2, _ = load(root / "2026.11.tif")
    assert t == t2
    cells = gpd.GeoSeries([box(*(t*(c,r+1)),*(t*(c+1,r))) for r,c in np.ndindex(rain.shape)],crs=4326).to_crs(32737)
    poly = basin.geometry.iloc[0]
    w = cells.intersection(poly).area / poly.area
    assert abs(w.sum()-1)<1e-6
    total = w @ (rain+nov).ravel()
    assert np.isclose(total,pd.read_csv(TABLE / "rainfall_oct_nov.csv").iloc[-1].rain_mm)
    ax = panel(fig,.035,.22,.29,.54,"A   /   CHIRPS grid","October + November 2026   •   mm")
    cells.to_frame("geometry").assign(mm=(rain+nov).ravel()).plot(ax=ax,column="mm",cmap="Blues",edgecolor="white",linewidth=1,vmin=250,vmax=650)
    ax2 = panel(fig,.354,.22,.29,.54,"B   /   Basin overlap",f"{(w>0).sum()} cells contribute   •   {total:.2f} mm")
    cells.plot(ax=ax2,facecolor=PALE,edgecolor="white")
    cells.intersection(poly).plot(ax=ax2,color="#9bd9cc",edgecolor="white")
    for a in [ax, ax2]:
        basin.boundary.plot(ax=a,color=NAVY,linewidth=1.35)
        window(a,basin.total_bounds,1900)
    for j in w[w>0].index:
        p = cells[j].intersection(poly).centroid
        if w[j]>.004:
            ax.text(p.x,p.y,f"{(rain+nov).ravel()[j]:.0f}",color=NAVY,ha="center",va="center",size=10,bbox=dict(fc="white",ec="none",alpha=.85,pad=1))
            ax2.text(p.x,p.y,f"{100*w[j]:.1f}%",ha="center",va="center",size=9.4,color=NAVY)
    forest = geo(INPUT / "Vector/aberdare_source.geojson").geometry.make_valid().union_all().intersection(poly)
    loss, _, tr, _ = load(root / "lossyear.tif")
    area = basin.to_crs(4326).geometry.iloc[0]
    inside = geometry_mask([area],loss.shape,tr,invert=True)
    rr,cc = np.where(inside & (loss>=10) & (loss<=25))
    pts = gpd.GeoSeries(gpd.points_from_xy(*(tr*(cc+.5,rr+.5))),crs=4326).to_crs(32737)
    ax = panel(fig,.672,.22,.29,.54,"C   /   Tree-cover loss","Orange = loss pixels, 2010–2025")
    basin.plot(ax=ax,color=PALE,edgecolor=NAVY)
    gpd.GeoSeries([forest],crs=32737).plot(ax=ax,color="#99d1b4")
    pts.plot(ax=ax,color="#b13f13",markersize=1.4,linewidth=0)
    dam.plot(ax=ax,color=BLUE)
    window(ax,basin.total_bounds,1900)
    fig.text(.035,.11,"Green in C marks the gazetted reserve inside the basin. Loss totals use the area of each pixel at its latitude.",size=12,color=NAVY)
    finish(fig,"evidence","CHIRPS v3   /   Hansen Global Forest Change v1.13   /   Kenya Forest Service via RCMRD. Tiny overlaps are included even when their labels are omitted.")


def forecast():
    fig = sheet("06   /   FORECAST AND VALIDATION                                  SECTIONS 16–22",
                "One possible path and the range across 10,000 runs",
                "Both panels use the baseline scenario. The selected path is one continuous run. The median is recalculated every quarter.", 7.3)
    with np.load(TABLE / "Forecast/monte_carlo_paths.npz") as data:
        vol=data["Baseline"]
    assert vol.shape==(40,10000)
    pct=vol*100/70
    metrics=np.vstack([pct.min(0),pct[-1],np.abs(np.diff(pct,axis=0)).mean(0)])
    k=np.argmin(((metrics-np.median(metrics,axis=1,keepdims=True))**2).sum(0))
    example=pd.read_csv(TABLE / "Forecast/monte_carlo_example.csv")
    np.testing.assert_allclose(example.capacity_pct,pct[:,k])
    low,mid,high=np.percentile(pct,[5,50,95],axis=1)
    periods=np.arange(40)
    ax=fig.add_axes([.078,.49,.885,.305])
    ax.fill_between(periods,low,high,color="#d1e9f5",label="5th to 95th percentiles")
    ax.plot(periods,mid,color=BLUE,label="Quarterly median",lw=2)
    ax.plot(periods,pct[:,k],color=TEAL,label=f"Run {k+1:,}",lw=2)
    ax.axhline(30,color=RUST,ls="--",label="30% threshold")
    ax.set(ylabel="Capacity (%)",ylim=(0,100))
    ax.legend(ncol=4,loc="lower center",bbox_to_anchor=(.5,1),frameon=False)
    risk=(vol<21).mean(1)*100
    ax2=fig.add_axes([.078,.17,.885,.22])
    ax2.bar(periods,risk,color=BLUE)
    ax2.set_ylabel("Runs below 30% (%)")
    for a in [ax,ax2]:
        a.set_xticks(periods[::4],range(2027,2037))
        a.set_xlim(-.6,39.6)
        a.spines[["top","right"]].set_visible(False)
        a.grid(axis="y",alpha=.18)
    count=(vol.min(0)<21).sum()
    fig.text(.078,.077,f"Each bar counts one quarter. Across the decade, {count:,} of 10,000 paths fell below 30% at least once.",size=13,color=NAVY,weight="bold")
    finish(fig,"simulation","Source: monte_carlo_paths.npz   /   40 quarters, Q1 2027 to Q4 2036. The band describes simulated outcomes under the fitted assumptions.")


if __name__ == "__main__":
    observations()
    shoreline()
    drainage()
    evidence()
    forecast()
