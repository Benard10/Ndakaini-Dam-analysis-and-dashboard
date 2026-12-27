"""Historical reconstruction for Monte Carlo validation for Ndakaini."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
TABLES = ROOT / "Data/Outputs/Tables"
OUT = TABLES / "Validation"
FIG = ROOT / "Data/Outputs/Imagery/Validation"
SEED = 2036


def reconstruct():
    OUT.mkdir(parents=True, exist_ok=True)
    FIG.mkdir(parents=True, exist_ok=True)
    data = pd.read_csv(TABLES / "ndakaini_reservoir_interpolated.csv")
    data.index = pd.PeriodIndex(data.Date, freq="Q")
    assert data.index.equals(pd.period_range("2010Q1", "2026Q4", freq="Q"))
    m = pd.read_csv(TABLES / "monthly_inflow.csv", parse_dates=["Date"]).set_index("Date")
    assert m.index.equals(pd.date_range("2010-01-01", "2026-12-01", freq="MS"))
    m["proxy_in_million_m3"] = m.Inflow_m3s * m.index.days_in_month * 86400 / 1e6
    q = m.groupby(m.index.to_period("Q"))[["Rain_mm","Runoff_mm","proxy_in_million_m3"]].sum(min_count=3)
    flow = pd.read_csv(TABLES / "quarterly_flows.csv", index_col="Quarter")
    flow.index = pd.PeriodIndex(flow.index, freq="Q")
    assert q.index.equals(flow.index)
    for key in ["Rain_mm","Runoff_mm"]:
        np.testing.assert_allclose(q[key], flow[key], equal_nan=True)
    land = pd.read_csv(TABLES / "catchment_evidence.csv", index_col="year")
    x = data[["Sensor","Clear_fraction","Status","Interpolated","Water_Level_m","Volume_MCM"]].join(q)
    x.index.name = "quarter"
    x["prior_reserve_loss_ha"] = (x.index.year-1).map(land.reserve_ha)
    x["measured_outflow_m3s"] = flow.Outflow_m3s
    x["eligible"] = (x.Status=="accepted") & ~x.Interpolated & (x.index < pd.Period("2026Q4"))
    x["level_m"] = x.Water_Level_m.where(x.eligible)
    x["storage_million_m3"] = x.Volume_MCM.where(x.eligible)
    # Use the complete series for the outlook and retain independent targets for scoring.
    x["simulation_volume"] = data.Volume_MCM_filled
    x["simulation_level"] = data.Water_Level_m_filled
    x["provisional"] = x.index == pd.Period("2026Q4")
    assert x.simulation_volume.between(0, 70).all()
    assert x.simulation_level.notna().all()
    assert x.groupby(x.index.year).size().eq(4).all()
    assert (x.eligible | x.Interpolated | x.provisional).all()
    x["change_million_m3"] = x.simulation_volume.diff()
    annual = x.groupby(x.index.year).agg(
        quarters=("simulation_volume", "count"),
        accepted=("eligible", "sum"),
        interpolated=("Interpolated", "sum"),
        provisional=("provisional", "sum"),
        mean_storage_million_m3=("simulation_volume", "mean"),
        mean_level_m=("simulation_level", "mean"))
    annual.index.name = "year"
    annual.to_csv(OUT / "monte_carlo_input_years.csv")
    x["unresolved_million_m3"] = x.change_million_m3 - x.proxy_in_million_m3
    x.to_csv(OUT / "quarterly_history.csv")
    return x
