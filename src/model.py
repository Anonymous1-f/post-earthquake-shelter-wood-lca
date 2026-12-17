"""Probabilistic life cycle model (Equations 1, 3, 4, 5 of the manuscript).

All uncertain inputs are expressed as uniform numbers u in [0, 1) and transformed
inside `evaluate`, so the same function serves Monte Carlo (common random numbers
across typologies) and Sobol analysis (SALib).
"""
from dataclasses import dataclass
import numpy as np
import boq

KMAX = 4  # maximum number of deployments


def tri_ppf(u, a, c, b):
    """Inverse CDF of the triangular distribution (min a, mode c, max b)."""
    fc = (c - a) / (b - a)
    return np.where(u < fc, a + np.sqrt(u * (b - a) * (c - a)), b - np.sqrt((1 - u) * (b - a) * (b - c)))


@dataclass
class Inputs:
    ef: dict                  # material -> array (k candidates, 5): a13_fos, a13_bio, c_fos, c_bio, d   [kg CO2e per m3 of product]
    truck_tkm: np.ndarray     # candidate emission factors, kg CO2e per t·km
    hdd: np.ndarray           # annual heating degree-days, one value per climate year
    cdd: np.ndarray           # annual cooling degree-days
    grid: tuple               # triangular (min, mode, max) kg CO2e per kWh
    dist: tuple               # triangular transport distance (km)


def parameter_names(materials):
    names = [f"t{k}" for k in range(1, KMAX + 1)] + ["n", "dist", "lambda", "ach", "cop", "eer"]
    names += [f"clim{k}" for k in range(1, KMAX + 1)] + ["fitout_repl", "env_repl", "wood_recov", "grid", "truck"]
    names += [f"ds_{m}" for m in materials]
    return names


def groups(names):
    g = []
    for n in names:
        if n.startswith("t") and n[1:].isdigit(): g.append("occupancy period")
        elif n.startswith("clim"): g.append("climate year")
        elif n.startswith("ds_"): g.append("dataset: " + n[3:])
        else: g.append(n)
    return g


def unit_arrays(typology):
    q = boq.quantities(typology, with_fitout=False)
    fo = boq.fitout()[0]
    mats = sorted(set(q) | set(fo))
    v_env = np.array([q.get(m, 0) for m in mats])                        # m3
    v_fo = np.array([fo.get(m, 0) for m in mats])
    wood = np.array([boq.MAT[m][2] for m in mats])
    rho = np.array([boq.MAT[m][1] for m in mats])                        # design density, for transport mass
    HT = boq.summarise().loc[typology, "HT_W_per_K"]
    return mats, v_env, v_fo, wood, HT, rho


def evaluate(U, names, typology, inp: Inputs, detail=False):
    """U: (N, P) uniforms. Returns GWP-fossil per m2·year (and module breakdown if detail)."""
    idx = {n: i for i, n in enumerate(names)}
    col = lambda n: U[:, idx[n]]
    N = U.shape[0]
    mats, m_env, m_fo, wood, HT, rho = unit_arrays(typology)   # m_* are volumes (m3)

    # dataset choice per material -> per-kg factors (N, M, 5)
    F = np.zeros((N, len(mats), 5))
    for j, m in enumerate(mats):
        cand = inp.ef[m]
        k = np.minimum((col(f"ds_{m}") * len(cand)).astype(int), len(cand) - 1)
        F[:, j, :] = cand[k]
    a13 = F[..., 0]; c_f = F[..., 2]; d = F[..., 4]
    s = 0.5 * col("wood_recov")                                  # share recovered to particleboard (0–50%)
    d_eff = np.where(wood[None, :], d * (1 - s[:, None]), d)    # recovered share earns no energy credit

    m_all = m_env + m_fo
    E_prod = (a13 * m_all).sum(1)
    E_C = (c_f * m_all).sum(1)
    E_D = (d_eff * m_all).sum(1)
    E_prod_fo = (a13 * m_fo).sum(1); E_prod_env = (a13 * m_env).sum(1)
    E_C_fo = (c_f * m_fo).sum(1); E_C_env = (c_f * m_env).sum(1)

    n = np.minimum((col("n") * KMAX).astype(int) + 1, KMAX)
    dist = tri_ppf(col("dist"), *inp.dist)
    truck = inp.truck_tkm[np.minimum((col("truck") * len(inp.truck_tkm)).astype(int), len(inp.truck_tkm) - 1)]
    lam = 0.9 + 0.2 * col("lambda")
    ach = 0.5 + 1.0 * col("ach")
    cop = 2.5 + 1.0 * col("cop"); eer = 2.5 + 1.0 * col("eer")
    grid = tri_ppf(col("grid"), *inp.grid)
    H = HT * lam + 0.34 * ach * boq.V
    fo_r = 0.10 + 0.20 * col("fitout_repl"); env_r = 0.02 + 0.03 * col("env_repl")

    A4 = B6 = REF = np.zeros(N); T = np.zeros(N)
    mass_t = (m_all * rho).sum() / 1000
    for k in range(1, KMAX + 1):
        on = (n >= k).astype(float)
        t = tri_ppf(col(f"t{k}"), 1.0, 3.0, 6.0)
        yi = np.minimum((col(f"clim{k}") * len(inp.hdd)).astype(int), len(inp.hdd) - 1)
        qh = 0.024 * H * inp.hdd[yi]; qc = 0.024 * H * inp.cdd[yi]
        A4 = A4 + on * mass_t * dist * truck
        B6 = B6 + on * t * (qh / cop + qc / eer) * grid
        if k > 1:
            REF = REF + on * (fo_r * (E_prod_fo + E_C_fo) + env_r * (E_prod_env + E_C_env))
        T = T + on * t
    total = E_prod + A4 + B6 + REF + E_C
    gwp = total / (boq.AF * T)
    if not detail:
        return gwp
    per = lambda x: x / (boq.AF * T)
    return dict(gwp=gwp, A1A3=per(E_prod), A4=per(A4), B6=per(B6), REF=per(REF), C=per(E_C), D=per(E_D),
                n=n, years=T, bio_A13=(F[..., 1] * m_all).sum(1), bio_C=(F[..., 3] * m_all).sum(1))


def monte_carlo(inp: Inputs, typologies=("T0", "T1", "T2", "T3", "T4"), N=10_000, seed=20261216):
    mats = sorted(set().union(*[set(unit_arrays(t)[0]) for t in typologies]))
    names = parameter_names(mats)
    U = np.random.default_rng(seed).random((N, len(names)))     # common random numbers
    return {t: evaluate(U, names, t, inp, detail=True) for t in typologies}, names


def sobol(inp: Inputs, typology, n_base=4096, seed=1):
    from SALib.sample import sobol as ss
    from SALib.analyze import sobol as sa
    mats = unit_arrays(typology)[0]
    names = parameter_names(mats)
    problem = dict(num_vars=len(names), names=names, bounds=[[0, 1]] * len(names), groups=groups(names))
    X = ss.sample(problem, n_base, calc_second_order=False, seed=seed)
    Y = evaluate(np.clip(X, 0, 1 - 1e-12), names, typology, inp)
    return sa.analyze(problem, Y, calc_second_order=False, seed=seed)
