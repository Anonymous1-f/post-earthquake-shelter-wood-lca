"""Additional sensitivity analyses requested in peer review (writes data/processed/sensitivity_*.csv).

1. Steel frame mass of the container (assumed 1 500 kg): 1 000, 1 500 and 2 000 kg.
2. OSB bottleneck: sheathing boards of T1, T3 and T4 replaced by particleboard (same thickness).
3. GWP-total (fossil + biogenic, static -1/+1) next to GWP-fossil, for the primary scenarios.
4. Roundwood needed per m3 of sawnwood (FAO, ITTO and UN, 2020): 1.57, 1.82 and 2.27.
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import boq, model, run_analysis as ra, supply

OUT = ra.OUT
ef, truck = ra.build_ef()
dd = {s: pd.read_csv(OUT / f"degree_days_{s}.csv") for s in ra.SITES}


def run(site, supply_key, N=10_000):
    d = dd[site]
    inp = model.Inputs(ef=ef, truck_tkm=truck, hdd=d["hdd"].values, cdd=d["cdd"].values, grid=ra.GRID, dist=ra.SUPPLY[supply_key])
    return model.monte_carlo(inp, N=N)[0]


def summarise(res, label, **kw):
    rows = []
    for t, r in res.items():
        rows.append(dict(**kw, case=label, typology=t, median=float(np.median(r["gwp"])),
                         p05=float(np.percentile(r["gwp"], 5)), p95=float(np.percentile(r["gwp"], 95)),
                         reduction_vs_T0=float(1 - np.median(r["gwp"]) / np.median(res["T0"]["gwp"])),
                         p_lower_than_T0=float((r["gwp"] < res["T0"]["gwp"]).mean())))
    return rows


SC = {"S1_Hatay": ("antakya", "national"), "S2_Bolu": ("bolu", "regional"), "S2_Mugla": ("mugla", "regional")}

# 1 steel frame mass of the container
rows = []
for kg in (1000.0, 1500.0, 2000.0):
    boq.STEEL_FRAME_KG = kg
    for sc, (site, sup) in SC.items():
        rows += summarise(run(site, sup), f"steel frame {kg:.0f} kg", scenario=sc)
boq.STEEL_FRAME_KG = 1500.0
pd.DataFrame(rows).to_csv(OUT / "sensitivity_container_steel.csv", index=False)

# 2 particleboard instead of OSB
rows = []
boq.SHEATHING = "particleboard"
for sc, (site, sup) in SC.items():
    rows += summarise(run(site, sup), "particleboard sheathing", scenario=sc)
dem = {}
for t in ("T1", "T3", "T4"):
    q = boq.quantities(t)
    dem[t] = q.get("particleboard", 0.0)
boq.SHEATHING = "osb"
pd.DataFrame(rows).to_csv(OUT / "sensitivity_particleboard_sheathing.csv", index=False)
fao = supply.faostat()
pb = fao.loc["Particle board", "mean"]
pd.DataFrame([dict(typology=t, particleboard_m3_per_unit=v, national_demand_m3=v * supply.N_UNITS,
                   share_of_annual_particleboard_output=v * supply.N_UNITS / pb) for t, v in dem.items()]
             ).to_csv(OUT / "sensitivity_particleboard_demand.csv", index=False)

# 3 GWP-total
rows = []
for sc, (site, sup) in SC.items():
    res = run(site, sup)
    for t, r in res.items():
        bio = (r["bio_A13"] + r["bio_C"]) / (boq.AF * r["years"])
        tot = r["gwp"] + bio
        rows.append(dict(scenario=sc, typology=t, gwp_fossil_median=float(np.median(r["gwp"])),
                         gwp_biogenic_net_median=float(np.median(bio)), gwp_total_median=float(np.median(tot)),
                         gwp_total_p05=float(np.percentile(tot, 5)), gwp_total_p95=float(np.percentile(tot, 95)),
                         bio_A13_uptake_median=float(np.median(r["bio_A13"] / (boq.AF * r["years"]))),
                         p_total_lower_than_T0=float((tot < (res["T0"]["gwp"] + (res["T0"]["bio_A13"] + res["T0"]["bio_C"]) / (boq.AF * res["T0"]["years"]))).mean())))
pd.DataFrame(rows).to_csv(OUT / "sensitivity_gwp_total.csv", index=False)

# 4 roundwood per m3 sawnwood
u = pd.read_csv(OUT / "supply_units_carbon.csv")
hub_logs = pd.read_csv(OUT / "province_screening.csv").query("hub").logs.sum()
rows = []
for f in (1.57, 1.82, 2.27):
    for _, r in u.iterrows():
        s = r["sawnwood_equiv_m3_per_unit"]
        rows.append(dict(roundwood_per_m3_sawnwood=f, typology=r["typology"],
                         units_per_year=(hub_logs / (f * s)) if s > 0 else np.inf,
                         share_of_2023_deployment=(hub_logs / (f * s) / supply.N_UNITS) if s > 0 else np.inf))
pd.DataFrame(rows).to_csv(OUT / "sensitivity_log_recovery.csv", index=False)
print("done")
