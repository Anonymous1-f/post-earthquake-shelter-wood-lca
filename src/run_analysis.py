"""Run the full analysis on the downloaded open data.

python src/run_analysis.py            # writes data/processed/*.csv
Steps: (1) map ÖKOBAUDAT datasets to materials and convert to per-kg factors,
(2) degree-days for Antakya and the three hub provinces (Muğla, Bolu, Balıkesir), (3) Monte Carlo for
S1 (Hatay, national supply) and S2 (each hub, regional supply) plus the full climate x supply grid,
(4) Sobol indices, (5) FAOSTAT supply ratios and stored CO2 (supply.py).
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import boq, data_io, model

OUT = Path(__file__).resolve().parents[1] / "data" / "processed"
SUPPLY = {"national": (300, 800, 1200), "regional": (50, 150, 300)}      # triangular transport distance, km
SITES = ["antakya", "mugla", "bolu", "balikesir"]
SCENARIOS = {"S1_Hatay": dict(site="antakya", supply="national"),
             "S2_Mugla": dict(site="mugla", supply="regional"),
             "S2_Bolu": dict(site="bolu", supply="regional"),
             "S2_Balikesir": dict(site="balikesir", supply="regional")}
SOBOL_FOR = ["S1_Hatay", "S2_Mugla"]
GRID = (0.427, 0.442, 0.462)   # kg CO2e/kWh, ETKB: 2020 generation, 2022 generation, 2020 distribution-connected consumption point
N_UNITS = 209_391    # AFAD (2024) Strategic Plan 2024-2028, p. 20


def per_kg(cand: pd.DataFrame, material: str) -> np.ndarray:
    """Convert candidate datasets to kg CO2e per kg: columns a13_fos, a13_bio, c_fos, c_bio, d."""
    rows = []
    for _, r in cand.iterrows():
        unit = str(r["unit"]).strip().lower()
        if pd.notna(r.get("conv")) and r.get("conv", 0) > 0:
            f = float(r["conv"])                       # declared unit -> 1 kg
        elif unit in ("kg",):
            f = 1.0
        elif unit in ("m3", "m³") and pd.notna(r.get("rho")) and r["rho"] > 0:
            f = 1.0 / float(r["rho"])
        else:
            continue
        g = lambda col: float(r[col]) if col in r and pd.notna(r[col]) else 0.0
        fos = "gwp_fos_" if "gwp_fos_A1-A3" in r else "gwp_tot_"
        rows.append([g(f"{fos}A1-A3") * f, g("gwp_bio_A1-A3") * f,
                     (g(f"{fos}C3") + g(f"{fos}C4")) * f, (g("gwp_bio_C3") + g("gwp_bio_C4")) * f, g("gwp_tot_D") * f])
    if not rows:
        raise ValueError(f"no usable ÖKOBAUDAT dataset for {material}; refine data_io.PATTERNS")
    return np.array(rows)


def build_ef():
    okb = data_io.load_oekobaudat()
    dens = {m: v[1] for m, v in boq.MAT.items()}
    kept, exc = data_io.quality_control(data_io.curated_candidates(okb, dens), dens)
    kept.to_csv(OUT / "oekobaudat_candidates.csv", index=False)
    exc.to_csv(OUT / "oekobaudat_excluded.csv", index=False)
    cols = ["a13_fos", "a13_bio", "c_fos", "c_bio", "d"]
    ef = {}
    for m in boq.MAT:
        k = kept[kept.material == m]
        ef[m] = k[cols].to_numpy() * k["rho_used"].to_numpy()[:, None]     # per m3 of product
    truck = kept[kept.material == "truck"]["a13_fos"].to_numpy()            # kg CO2e per t·km
    return ef, truck


def main(N=10_000, n_sobol=4096):
    ef, truck = build_ef()
    summary, sob, mods, grid = [], [], [], []
    dd = {}
    for site in SITES:
        dd[site] = data_io.degree_days(data_io.load_power(site))
        dd[site].to_csv(OUT / f"degree_days_{site}.csv")
    # full climate x supply grid (the four primary scenarios are four of its eight cells)
    for site in SITES:
        for sup, dist in SUPPLY.items():
            inp = model.Inputs(ef=ef, truck_tkm=truck, hdd=dd[site]["hdd"].values, cdd=dd[site]["cdd"].values,
                               grid=GRID, dist=dist)
            res, _ = model.monte_carlo(inp, N=N)
            for t, r in res.items():
                q = np.percentile(r["gwp"], [5, 50, 95])
                grid.append(dict(site=site, supply=sup, typology=t, p05=q[0], median=q[1], p95=q[2],
                                 p_lower_than_T0=float((r["gwp"] < res["T0"]["gwp"]).mean()),
                                 reduction_vs_T0=float(1 - np.median(r["gwp"]) / np.median(res["T0"]["gwp"])),
                                 A4=float(np.median(r["A4"])), B6=float(np.median(r["B6"]))))
            for sc, cfg in SCENARIOS.items():
                if cfg["site"] != site or cfg["supply"] != sup:
                    continue
                for t, r in res.items():
                    pd.DataFrame({k: np.asarray(v) for k, v in r.items()}).to_csv(OUT / f"mc_{sc}_{t}.csv.gz", index=False)
                    q = np.percentile(r["gwp"], [5, 50, 95])
                    summary.append(dict(scenario=sc, typology=t, p05=q[0], median=q[1], p95=q[2],
                                        p_lower_than_T0=float((r["gwp"] < res["T0"]["gwp"]).mean())))
                    mods.append(dict(scenario=sc, typology=t, **{m: float(np.median(r[m])) for m in ("A1A3", "A4", "B6", "REF", "C", "D")}))
                    for n in range(1, model.KMAX + 1):          # reuse: median GWP by number of deployments
                        sel = r["n"] == n
                        mods[-1][f"gwp_n{n}"] = float(np.median(r["gwp"][sel]))
                        mods[-1][f"p_lt_T0_n{n}"] = float((r["gwp"][sel] < res["T0"]["gwp"][sel]).mean())
                if sc in SOBOL_FOR:
                    for t in res:
                        S = model.sobol(inp, t, n_base=n_sobol)
                        pn = model.parameter_names(model.unit_arrays(t)[0])
                        names = sorted(set(model.groups(pn)), key=model.groups(pn).index)
                        sob.append(pd.DataFrame(dict(scenario=sc, typology=t, factor=names,
                                                     S1=S["S1"], ST=S["ST"], ST_conf=S["ST_conf"])))
        print("done", site, flush=True)
    pd.DataFrame(summary).to_csv(OUT / "gwp_summary.csv", index=False)
    pd.DataFrame(mods).to_csv(OUT / "gwp_modules_reuse.csv", index=False)
    pd.DataFrame(grid).to_csv(OUT / "gwp_climate_supply_grid.csv", index=False)
    pd.concat(sob).to_csv(OUT / "sobol.csv", index=False)
    print(pd.DataFrame(summary).round(2).to_string())


if __name__ == "__main__":
    main()
