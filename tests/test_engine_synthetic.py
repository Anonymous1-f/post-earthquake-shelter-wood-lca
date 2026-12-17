"""Mechanical test of the engine with SYNTHETIC placeholder factors.
These numbers are NOT data and must never be reported; they only exercise the code."""
import sys, numpy as np
sys.path.insert(0, "src")
import boq, model
rng = np.random.default_rng(0)
def cand(lo, hi, bio=0.0, k=4):
    a = rng.uniform(lo, hi, k)
    return np.column_stack([a, np.full(k, -bio), a * 0.05, np.full(k, bio), -a * 0.3])
ef = {m: cand(0.2, 0.6, bio=1.6 if boq.MAT[m][2] else 0.0) * boq.MAT[m][1] for m in boq.MAT}  # per m3
inp = model.Inputs(ef=ef, truck_tkm=np.array([0.08, 0.1, 0.12]), hdd=rng.uniform(800, 1200, 20),
                   cdd=rng.uniform(100, 300, 20), grid=(0.4, 0.45, 0.5), dist=(300, 800, 1200))
res, names = model.monte_carlo(inp, N=2000)
for t, r in res.items():
    assert np.isfinite(r["gwp"]).all() and (r["gwp"] > 0).all(), t
    print(t, "median", round(float(np.median(r["gwp"])), 2), "n mean", r["n"].mean().round(2))
p = (res["T2"]["gwp"] < res["T0"]["gwp"]).mean(); print("P(T2<T0) synthetic", round(p, 3))
S = model.sobol(inp, "T1", n_base=256)
print("Sobol ST (synthetic):", {k: round(v, 3) for k, v in zip(S["names"] if "names" in S else [], S["ST"])} or S["ST"][:5])
print("ENGINE OK")
