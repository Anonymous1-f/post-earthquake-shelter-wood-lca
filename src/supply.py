"""National and regional wood supply (Section 2.8).

Bounds avoid unverified conversion factors:
* glulam and CLT need at least their own volume of sawnwood, and sawnwood at least its own
  volume of logs, so demand expressed in sawnwood or log volume is a LOWER bound and the
  number of units regional log output could supply is an UPPER bound.
"""
import glob, zipfile, sys
from pathlib import Path
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import boq

ROOT = Path(__file__).resolve().parents[1]
RAW, OUT = ROOT / "data" / "raw", ROOT / "data" / "processed"
N_UNITS = 209_391                     # AFAD (2024), p. 20
FAO_YEARS = range(2020, 2025)
OGM_YEARS = range(2021, 2026)

# model material -> FAOSTAT product group used for comparison
GROUP = {"sawn_c24": "Sawnwood", "timber_cladding": "Sawnwood", "glulam": "Sawnwood", "clt": "Sawnwood",
         "osb": "Oriented strand board (OSB)", "particleboard": "Particle board",
         "mdf": "Medium/high density fibreboard (MDF/HDF)", "wood_fibre": "Other fibreboard"}


def faostat():
    z = zipfile.ZipFile(next((RAW / "faostat").glob("Forestry_E_All_Data*.zip")))
    name = [n for n in z.namelist() if n.endswith("(Normalized).csv")][0]
    df = pd.read_csv(z.open(name), encoding="latin-1", low_memory=False)
    df = df[(df["Area Code"] == 223) & (df["Element"] == "Production") & df["Year"].isin(FAO_YEARS)]
    items = sorted(set(GROUP.values())) + ["Sawnwood, coniferous", "Industrial roundwood"]
    t = df[df["Item"].isin(items)].pivot_table(index="Item", columns="Year", values="Value", aggfunc="sum")
    t["mean"] = t.mean(axis=1)
    t.to_csv(OUT / "faostat_turkiye_production.csv")
    return t


def hubs():
    """Hub provinces selected by src/screening.py (top five in more than half of 18 screening specifications)."""
    t = pd.read_csv(OUT / "province_screening.csv")
    h = t[t.hub].sort_values("rank_sum")
    return h.set_index("province")[["industrial_roundwood", "logs"]]


def main():
    fao = faostat()
    ogm = hubs()
    rows, units = [], []
    for t in ["T0", "T1", "T2", "T3", "T4"]:
        q = boq.quantities(t)
        dem = {}
        for m, v in q.items():
            if m in GROUP:
                dem[GROUP[m]] = dem.get(GROUP[m], 0) + v
        for g, v in dem.items():
            prod = fao.loc[g, "mean"] if g in fao.index else np.nan
            rows.append(dict(typology=t, product=g, m3_per_unit=v, national_demand_m3=v * N_UNITS,
                             annual_production_m3=prod, supply_ratio=(v * N_UNITS / prod) if prod > 0 else np.inf))
        sawn = dem.get("Sawnwood", 0.0)
        per_hub = {f"units_per_year_{h}_logs_upper": (ogm.loc[h, "logs"] / sawn) if sawn > 0 else np.inf for h in ogm.index}
        units.append(dict(typology=t, sawnwood_equiv_m3_per_unit=sawn,
                          units_per_year_hubs_logs_upper=(ogm["logs"].sum() / sawn) if sawn > 0 else np.inf, **per_hub,
                          stored_CO2_t_per_unit=boq.stored_co2(q) / 1000,
                          stored_CO2_Mt_national=boq.stored_co2(q) * N_UNITS / 1e9))
    r = pd.DataFrame(rows); u = pd.DataFrame(units)
    r.to_csv(OUT / "supply_ratios.csv", index=False); u.to_csv(OUT / "supply_units_carbon.csv", index=False)
    pd.set_option("display.width", 200)
    print(fao[["mean"]].round(0)); print(ogm.round(0)); print(r.round(3).to_string()); print(u.round(2).to_string())


if __name__ == "__main__":
    main()
