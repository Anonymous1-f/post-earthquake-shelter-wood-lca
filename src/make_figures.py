"""Result figures (Figures 2-5). 17 cm wide, 600 dpi, journal-green tints.
Colour encodes material family only (steel = grey, wood-based = green); typologies are
identified by axis labels, markers and direct labels, so figures stay legible in greyscale."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
import matplotlib.patheffects as pe
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from style import GREEN, GREEN_DARK, TINT, TINT2, INK, GREY, FONT

ROOT = Path(__file__).resolve().parents[1]
P, F = ROOT / "data" / "processed", ROOT / "figures"
CM = 1 / 2.54
plt.rcParams.update({"font.family": FONT, "font.size": 8, "axes.labelsize": 8, "axes.titlesize": 8.5,
                     "xtick.labelsize": 7.5, "ytick.labelsize": 7.5, "axes.edgecolor": GREY,
                     "axes.linewidth": 0.6, "xtick.color": GREY, "ytick.color": GREY, "text.color": INK,
                     "axes.labelcolor": INK, "legend.frameon": False, "savefig.dpi": 600})
TYP = ["T0", "T1", "T2", "T3", "T4"]
LABEL = {"T0": "T0 Steel container", "T1": "T1 Light timber frame", "T2": "T2 CLT panel",
         "T3": "T3 Glulam post-beam", "T4": "T4 Timber-sandwich"}
SC = {"S1_Hatay": "S1 Hatay", "S2_Mugla": "S2 Muğla", "S2_Bolu": "S2 Bolu", "S2_Balikesir": "S2 Balıkesir"}
STEEL_FILL, STEEL_EDGE = "#E4E4E4", "#5A5A5A"
MARK = {"T0": "s", "T1": "o", "T2": "^", "T3": "D", "T4": "v"}


def fam(t):
    return (STEEL_FILL, STEEL_EDGE) if t == "T0" else (TINT2, GREEN)


def clean(ax, grid_axis="x"):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(axis=grid_axis, color="#E6E6E6", lw=0.5)
    ax.set_axisbelow(True)


def panel(ax, s):
    ax.text(-0.02, 1.04, s, transform=ax.transAxes, weight="bold", fontsize=9, ha="right")


def load_mc(sc, t):
    return pd.read_csv(P / f"mc_{sc}_{t}.csv.gz")


# ---------------------------------------------------------------- Figure 2: distributions
def fig2():
    fig, axes = plt.subplots(2, 2, figsize=(17 * CM, 12.6 * CM), sharex=True, sharey=True)
    for ax, (sc, name), lab in zip(axes.ravel(), SC.items(), "abcd"):
        for i, t in enumerate(TYP[::-1]):
            g = load_mc(sc, t)["gwp"].to_numpy()
            fill, edge = fam(t)
            x = np.linspace(np.percentile(g, 0.5), np.percentile(g, 99.5), 300)
            from scipy.stats import gaussian_kde
            k = gaussian_kde(np.log(g))(np.log(x)) / x
            k = 0.38 * k / k.max()
            ax.fill_between(x, i, i + k, color=fill, lw=0)
            ax.plot(x, i + k, color=edge, lw=0.8)
            q5, q25, q50, q75, q95 = np.percentile(g, [5, 25, 50, 75, 95])
            ax.plot([q5, q95], [i - 0.12] * 2, color=edge, lw=0.8)
            ax.add_patch(plt.Rectangle((q25, i - 0.2), q75 - q25, 0.16, fc="white", ec=edge, lw=0.8))
            ax.plot([q50, q50], [i - 0.2, i - 0.04], color=edge, lw=1.6)
            ax.text(q95 * 1.04, i - 0.12, f"{q50:.0f}", va="center", fontsize=7, color=INK)
        ax.set_xscale("log")
        ax.set_xticks([20, 30, 50, 100, 200]); ax.set_xticklabels(["20", "30", "50", "100", "200"])
        ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
        ax.set_xlim(18, 300)
        ax.set_yticks(range(5)); ax.set_yticklabels([LABEL[t] for t in TYP[::-1]])
        ax.set_ylim(-0.45, 4.6)
        ax.set_title(name, loc="left", color=INK)
        clean(ax); panel(ax, lab)
    h = [Patch(fc=STEEL_FILL, ec=STEEL_EDGE, lw=0.8, label="Steel-based"), Patch(fc=TINT2, ec=GREEN, lw=0.8, label="Wood-based"),
         Line2D([], [], color=GREY, lw=0.8, label="Box: 25th-75th percentile, whisker: 5th-95th, bar: median (value at right)")]
    fig.supxlabel("GWP-fossil per functional unit (kg CO$_2$e m$^{-2}$ year$^{-1}$, log scale)", fontsize=8, y=0.095)
    fig.legend(handles=h, loc="lower center", ncol=3, fontsize=7, bbox_to_anchor=(0.55, -0.01))
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    save(fig, "fig2_gwp_distributions")


# ---------------------------------------------------------------- Figure 3: module contributions
def fig3():
    m = pd.read_csv(P / "gwp_modules_reuse.csv")
    mods = [("A1A3", "A1-A3 Product", GREEN_DARK, None), ("A4", "A4 Transport", "#7FA978", None),
            ("REF", "Refurbishment", "#B9D3B1", None), ("C", "C1-C4 End of life", TINT2, None),
            ("B6", "B6 Operational energy", "#FFFFFF", "////")]
    fig, axes = plt.subplots(2, 2, figsize=(17 * CM, 12.4 * CM), sharey=True, sharex=True)
    for ax, (sc, name), lab in zip(axes.ravel(), SC.items(), "abcd"):
        d = m[m.scenario == sc].set_index("typology").loc[TYP[::-1]]
        y = np.arange(5)
        left = np.zeros(5)
        for key, txt, col, hatch in mods:
            v = d[key].to_numpy()
            ax.barh(y, v, left=left, height=0.56, color=col, edgecolor="white" if hatch is None else GREY,
                    lw=0.6 if hatch is None else 0.5, hatch=hatch, label=txt)
            left += v
        ax.barh(y, d["D"].to_numpy(), height=0.56, color="white", edgecolor=GREEN, lw=0.6, hatch="....",
                label="D Beyond system boundary")
        for yi, tot in zip(y, left):
            ax.text(tot + 1, yi, f"{tot:.0f}", va="center", fontsize=7)
        ax.axvline(0, color=GREY, lw=0.6)
        ax.set_yticks(y); ax.set_yticklabels([LABEL[t] for t in TYP[::-1]])
        if lab in "cd":
            ax.set_xlabel("Median GWP-fossil (kg CO$_2$e m$^{-2}$ year$^{-1}$)")
        ax.set_title(name, loc="left"); clean(ax); panel(ax, lab)
        ax.set_xlim(-22, 100)
    h, l = axes[0, 0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=6, fontsize=6.8, bbox_to_anchor=(0.53, -0.01), handlelength=1.4, columnspacing=1.0)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    save(fig, "fig3_module_contributions")


# ---------------------------------------------------------------- Figure 4: reuse
def fig4():
    m = pd.read_csv(P / "gwp_modules_reuse.csv")
    fig, axes = plt.subplots(1, 2, figsize=(17 * CM, 6.8 * CM), sharey=False)
    sc = "S1_Hatay"
    d = m[m.scenario == sc].set_index("typology")
    ax = axes[0]
    n = np.arange(1, 5)
    for t in TYP:
        col = STEEL_EDGE if t == "T0" else GREEN
        v = [d.loc[t, f"gwp_n{k}"] for k in n]
        ax.plot(n, v, color=col, lw=1.6 if t == "T0" else 1.1, marker=MARK[t], ms=4.5, mfc="white", mec=col, mew=0.9)
    # T0 band from Monte Carlo draws
    g0 = load_mc(sc, "T0")
    lo = [np.percentile(g0.gwp[g0.n == k], 5) for k in n]; hi = [np.percentile(g0.gwp[g0.n == k], 95) for k in n]
    ax.fill_between(n, lo, hi, color=STEEL_FILL, alpha=0.6, lw=0, zorder=0)
    ends = sorted([(d.loc[t, "gwp_n4"], t) for t in TYP])
    ypos, last = {}, -1e9
    for v, t in ends:
        yv = max(v, last + 11); ypos[t] = yv; last = yv
    for t in TYP:
        ax.text(4.12, ypos[t], t, va="center", fontsize=7, color=STEEL_EDGE if t == "T0" else GREEN_DARK)
    ax.set_xticks(n); ax.set_xlim(0.8, 4.45)
    ax.set_xlabel("Number of deployments, n"); ax.set_ylabel("Median GWP-fossil (kg CO$_2$e m$^{-2}$ year$^{-1}$)")
    ax.set_title("S1 Hatay: median by reuse level (grey band: T0, 5th-95th)", loc="left"); clean(ax, "y"); panel(ax, "a")
    ax = axes[1]
    for t in TYP[1:]:
        v = [100 * min(m[(m.scenario == sc2) & (m.typology == t)][f"p_lt_T0_n{j}"].iloc[0] for sc2 in SC) for j in n]
        ax.plot(n, v, color=GREEN, lw=1.0, marker=MARK[t], ms=4, mfc="white", mec=GREEN_DARK, mew=0.8)
    ax.set_ylim(88, 100.8); ax.set_xticks(n); ax.set_xlim(0.8, 4.2)
    ax.set_xlabel("Number of deployments, n"); ax.set_ylabel("Probability of lower GWP than T0 (%)")
    ax.set_title("Paired comparison with T0 (lowest of the four scenarios)", loc="left"); clean(ax, "y"); panel(ax, "b")
    h = [Line2D([], [], color=GREY, marker=MARK[t], mfc="white", mec=GREY, lw=0, ms=4.5, label=LABEL[t]) for t in TYP]
    fig.legend(handles=h, loc="lower center", ncol=5, fontsize=6.6, bbox_to_anchor=(0.5, -0.01), handlelength=1.6, columnspacing=0.9)
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    save(fig, "fig4_reuse")


# ---------------------------------------------------------------- Figure 5: Sobol
def fig5():
    s = pd.read_csv(P / "sobol.csv")
    s = s[s.scenario == "S1_Hatay"].copy()
    s["factor"] = s["factor"].str.replace("dataset: ", "Dataset: ").str.replace("_", " ")
    ren = {"n": "Number of deployments", "occupancy period": "Occupancy period", "dist": "Transport distance",
           "lambda": "Thermal conductivity", "ach": "Air change rate", "cop": "Heating COP", "eer": "Cooling EER",
           "climate year": "Climate year", "fitout_repl": "Fit-out replacement", "env_repl": "Envelope replacement",
           "wood_recov": "Wood recovery share", "grid": "Grid emission factor", "truck": "Dataset: truck"}
    s["factor"] = s["factor"].replace(ren)
    top = s.groupby("factor")["ST"].max().sort_values(ascending=False)
    keep = top[top >= 0.01].index[::-1]
    fig, ax = plt.subplots(figsize=(17 * CM, 7.4 * CM))
    y = np.arange(len(keep))
    ax.barh(y, [top[f] for f in keep], height=0.7, color=TINT, lw=0)
    for j, t in enumerate(TYP):
        d = s[s.typology == t].set_index("factor").reindex(keep)
        col = STEEL_EDGE if t == "T0" else GREEN
        ax.errorbar(d["ST"], y + (j - 2) * 0.13, xerr=d["ST_conf"], fmt=MARK[t], ms=3.8, mfc="white" if t != "T0" else STEEL_FILL,
                    mec=col, ecolor=col, elinewidth=0.6, capsize=0, label=LABEL[t])
    ax.set_yticks(y); ax.set_yticklabels(keep); ax.set_xlim(0, 0.85)
    ax.set_xlabel("Total-order Sobol index, S$_T$ (bars: maximum across typologies; lines: 95% bootstrap interval)")
    ax.set_title("S1 Hatay", loc="left"); clean(ax)
    ax.legend(loc="lower right", fontsize=7)
    fig.tight_layout()
    save(fig, "fig5_sobol")


def save(fig, name):
    for ext in ("png", "pdf"):
        fig.savefig(F / f"{name}.{ext}", bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)
    print("saved", name)




# ---------------------------------------------------------------- Figure 6: supply
def fig6():
    r = pd.read_csv(P / "supply_ratios.csv")
    u = pd.read_csv(P / "supply_units_carbon.csv").set_index("typology")
    prods = ["Sawnwood", "Oriented strand board (OSB)", "Particle board", "Medium/high density fibreboard (MDF/HDF)", "Other fibreboard"]
    pl = {"Sawnwood": "Sawnwood (incl. glulam, CLT)", "Oriented strand board (OSB)": "OSB",
          "Particle board": "Particleboard", "Medium/high density fibreboard (MDF/HDF)": "MDF/HDF",
          "Other fibreboard": "Wood-fibre insulation board"}
    fig, axes = plt.subplots(1, 2, figsize=(17 * CM, 7.0 * CM), gridspec_kw=dict(width_ratios=[1.45, 1]))
    ax = axes[0]
    y = np.arange(len(prods))[::-1]
    for j, t in enumerate(TYP):
        d = r[r.typology == t].set_index("product")
        col = STEEL_EDGE if t == "T0" else GREEN
        for k, p in enumerate(prods):
            if p not in d.index:
                continue
            v = d.loc[p, "supply_ratio"] * 100
            yy = y[k] + (j - 2) * 0.13
            if np.isinf(v):
                ax.plot(3000, yy, marker=">", color=col, ms=4.5, mfc="white", mec=col)
            else:
                ax.plot(v, yy, marker=MARK[t], ms=4.5, color=col, mfc="white" if t != "T0" else STEEL_FILL, mec=col, lw=0)
    ax.axvline(100, color=GREEN_DARK, lw=0.8, ls="--")
    ax.text(90, y[0] + 0.42, "one year of national\nproduction", fontsize=6.3, color=GREEN_DARK, va="bottom", ha="right")
    ax.axvspan(2000, 5000, color=TINT, lw=0)
    ax.text(3000, y[0] + 0.42, "no domestic\nproduction", fontsize=6.3, ha="center", va="bottom", color=GREEN_DARK)
    ax.set_xscale("log"); ax.set_xlim(0.1, 5000)
    ax.set_xticks([0.1, 1, 10, 100, 1000]); ax.set_xticklabels(["0.1", "1", "10", "100", "1 000"])
    ax.set_yticks(y); ax.set_yticklabels([pl[p] for p in prods]); ax.set_ylim(-0.6, len(prods) - 0.2)
    ax.set_xlabel("Demand of 209 391 units as % of annual production (2020–2024 mean)")
    clean(ax); panel(ax, "a")
    ax = axes[1]
    wt = TYP[1:]
    F_LO, F_MID, F_HI = 1.57, 1.82, 2.27          # roundwood per m3 sawnwood (FAO, ITTO and UN, 2020)
    v = [u.loc[t, "units_per_year_hubs_logs_upper"] / F_MID / 1000 for t in wt]
    ax.barh(np.arange(4)[::-1], v, height=0.55, color=TINT2, edgecolor=GREEN, lw=0.7)
    lo = [u.loc[t, "units_per_year_hubs_logs_upper"] / F_HI / 1000 for t in wt]
    hi = [u.loc[t, "units_per_year_hubs_logs_upper"] / F_LO / 1000 for t in wt]
    ax.errorbar(v, np.arange(4)[::-1], xerr=[np.array(v) - np.array(lo), np.array(hi) - np.array(v)], fmt="none",
                ecolor=GREEN_DARK, elinewidth=0.7, capsize=1.8, capthick=0.7)
    hubs = [("Muğla", "o"), ("Bolu", "s"), ("Balıkesir", "^")]
    for (hname, mk) in hubs:
        ax.plot([u.loc[t, f"units_per_year_{hname}_logs_upper"] / F_MID / 1000 for t in wt], np.arange(4)[::-1], mk, ms=3.8,
                mfc="white", mec=GREEN_DARK, mew=0.8, label=hname)
    for i, (t, val) in enumerate(zip(wt, v)):
        ax.text(hi[i] * 1.1, 3 - i + 0.3, f"{val:,.0f}".replace(",", " "), va="center", fontsize=7)
    ax.axvline(209.391, color=STEEL_EDGE, lw=0.8, ls="--")
    ax.text(209.391 * 1.06, 3.62, "units deployed\nin 2023", fontsize=6.5, color=STEEL_EDGE, va="center")
    ax.set_xscale("log"); ax.set_xlim(20, 30000)
    ax.set_xticks([100, 1000, 10000]); ax.set_xticklabels(["100", "1 000", "10 000"])
    ax.set_yticks(np.arange(4)[::-1]); ax.set_yticklabels([LABEL[t] for t in wt]); ax.set_ylim(-0.5, 4.0)
    ax.set_xlabel("Units per year from hub log output (thousand)")
    ax.legend(loc="center right", bbox_to_anchor=(1.0, 0.42), fontsize=6.3, handletextpad=0.3, frameon=False, borderaxespad=0.1)
    clean(ax); panel(ax, "b")
    h = [Line2D([], [], color=STEEL_EDGE if t == "T0" else GREEN, marker=MARK[t], lw=0, mfc="white", ms=4.5, label=LABEL[t]) for t in TYP]
    fig.legend(handles=h, loc="lower center", ncol=5, fontsize=6.8, bbox_to_anchor=(0.5, -0.01))
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    save(fig, "fig6_supply")




# ---------------------------------------------------------------- Figure: study area map
import json, unicodedata, glob
from matplotlib.patches import Polygon as MplPolygon
from matplotlib.collections import PatchCollection
from matplotlib.colors import BoundaryNorm, ListedColormap

QUAKE11 = ["Adana", "Adıyaman", "Diyarbakır", "Elazığ", "Gaziantep", "Hatay", "Kahramanmaraş", "Kilis", "Malatya", "Osmaniye", "Şanlıurfa"]
ALIAS = {"k. maras": "kahramanmaras", "kinkkale": "kirikkale", "zinguldak": "zonguldak", "afyon": "afyonkarahisar"}


def norm(s):
    s = str(s).replace("ı", "i").replace("İ", "I")
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower().strip()
    return ALIAS.get(s, s)


def province_production():
    f = glob.glob(str(ROOT / "data/raw/ogm/x_*/*/*3.2 *"))[0]
    df = pd.read_excel(f, sheet_name=0, header=None)
    hdr = df.iloc[6]
    cols = [c for c in range(2, 16) if int(hdr[c]) in range(2021, 2026)]
    rows = df[df[0].astype(str).str.match(r"^TR[0-9A-C]{3}$")]
    val = rows[cols].apply(lambda c: pd.to_numeric(c.astype(str).str.replace(" ", ""), errors="coerce")).mean(axis=1)
    return {norm(n): v / 1000 for n, v in zip(rows[1], val)}


def polys(geom):
    if geom["type"] == "Polygon":
        return [geom["coordinates"][0]]
    return [p[0] for p in geom["coordinates"]]


SITE_STYLE = {"antakya": ("S1 Antakya (Hatay)", STEEL_EDGE, "-", "o"), "mugla": ("S2 Muğla", GREEN, "-", "^"),
              "bolu": ("S2 Bolu", GREEN_DARK, "--", "s"), "balikesir": ("S2 Balıkesir", "#7FA978", ":", "D")}
SITE_XY = {"antakya": (36.20, 36.16, -0.2, -0.85), "mugla": (37.22, 28.36, 0.9, -0.85),
           "bolu": (40.73, 31.61, 0.7, 0.45), "balikesir": (39.65, 27.89, 1.2, 0.55)}
HUBN = ["mugla", "bolu", "balikesir"]


def fig_map():
    gj = json.load(open(ROOT / "data/raw/geo/turkiye_provinces_ne10m.geojson"))
    prod = province_production()
    bounds = [0, 50, 150, 300, 600, 2000]
    cmap = ListedColormap(["#F4F8F2", "#DCEBD6", "#B9D6AE", "#86B979", "#4F8E47"])
    normc = BoundaryNorm(bounds, cmap.N)
    fig = plt.figure(figsize=(17 * CM, 11.6 * CM))
    ax = fig.add_axes([0.0, 0.52, 0.62, 0.47])
    q11 = {norm(n) for n in QUAKE11}
    for f in gj["features"]:
        n = norm(f["properties"]["name"])
        v = prod.get(n)
        for ring in polys(f["geometry"]):
            ax.add_patch(MplPolygon(ring, closed=True, fc=cmap(normc(v)) if v is not None else "#FFFFFF", ec="white", lw=0.35))
    for f in gj["features"]:
        n = norm(f["properties"]["name"])
        for ring in polys(f["geometry"]):
            if n in q11:
                ax.add_patch(MplPolygon(ring, closed=True, fc="none", ec=STEEL_EDGE, lw=0.9, hatch="////", alpha=0.9))
            if n in HUBN:
                ax.add_patch(MplPolygon(ring, closed=True, fc="none", ec=GREEN_DARK, lw=1.3))
    for site, (lat, lon, dx, dy) in SITE_XY.items():
        ax.plot(lon, lat, marker="o", ms=4.5, mfc="white", mec=INK, mew=1.0, zorder=5)
        ax.text(lon + dx, lat + dy, SITE_STYLE[site][0].replace(" (Hatay)", ""), fontsize=6.8, weight="bold", ha="center", zorder=6,
                path_effects=[pe.withStroke(linewidth=2.0, foreground="white")])
    ax.set_xlim(25.6, 45.0); ax.set_ylim(35.7, 42.3)
    ax.set_aspect(1 / np.cos(np.radians(39)))
    ax.axis("off"); panel(ax, "a")
    cax = fig.add_axes([0.04, 0.485, 0.3, 0.018])
    cb = matplotlib.colorbar.ColorbarBase(cax, cmap=cmap, norm=normc, orientation="horizontal", ticks=bounds)
    cb.outline.set_linewidth(0.4); cb.ax.tick_params(labelsize=6.2, length=2)
    cb.set_label("Industrial roundwood, 2021–2025 mean (thousand m$^3$ year$^{-1}$)", fontsize=6.4)
    h = [Patch(fc="none", ec=STEEL_EDGE, hatch="////", lw=0.9, label="11 provinces affected in 2023"),
         Patch(fc="none", ec=GREEN_DARK, lw=1.3, label="S2 hub provinces")]
    ax.legend(handles=h, loc="lower right", bbox_to_anchor=(1.0, -0.2), fontsize=6.3, ncol=1)
    # (b) province screening
    t = pd.read_csv(P / "province_screening.csv")
    rng = np.random.default_rng(3)
    b = fig.add_axes([0.71, 0.58, 0.27, 0.37])
    x = t["n_M60"] + rng.uniform(-0.22, 0.22, len(t)); y = t["industrial_roundwood"] / 1000
    o = ~t["hub"]
    b.scatter(x[o], y[o], s=9, color="#C4C4C4", lw=0, zorder=2)
    hh = t[t["hub"]]
    b.scatter(x[t["hub"]], y[t["hub"]], s=20, color=GREEN_DARK, lw=0, zorder=3)
    for _, r in hh.iterrows():
        b.text(r.n_M60 + 0.3, r.industrial_roundwood / 1000 + (60 if r.name_ne != "Balikesir" else 70), r.province, fontsize=6.4, color=GREEN_DARK, ha="left")
    for nm, lab, dx, dy in [("Hatay", "Hatay", 0.25, 70), ("K. Maras", "Kahramanmaraş", 0.25, 90), ("Kastamonu", "Kastamonu", 0.2, 0)]:
        r = t[t.name_ne == nm].iloc[0]
        b.scatter([r.n_M60], [r.industrial_roundwood / 1000], s=18, marker="s" if nm != "Kastamonu" else "o",
                  facecolor="white" if nm != "Kastamonu" else "#C4C4C4", edgecolor=STEEL_EDGE, lw=0.8, zorder=4)
        b.text(r.n_M60 + dx, r.industrial_roundwood / 1000 + dy, lab, fontsize=6.2, color=STEEL_EDGE)
    b.set_xlabel("Earthquakes M ≥ 6 within 100 km, 1900–2026", fontsize=6.8)
    b.set_ylabel("Industrial roundwood\n(thousand m$^3$ year$^{-1}$)", fontsize=6.8)
    b.set_xlim(-0.6, 11.5); b.set_ylim(-60, 2050)
    b.set_xticks(range(0, 12, 2)); b.tick_params(labelsize=6.3); clean(b, "both"); panel(b, "b")
    # (c, d) degree-days
    for k, (key, lab_k, ylab) in enumerate([("hdd", "c", "HDD (K·day)"), ("cdd", "d", "CDD (K·day)")]):
        a = fig.add_axes([0.07 + k * 0.51, 0.13, 0.42, 0.26])
        for site, (nm, col, ls, mk) in SITE_STYLE.items():
            d = pd.read_csv(P / f"degree_days_{site}.csv", index_col=0)
            a.plot(d.index, d[key], color=col, lw=1.0, ls=ls, marker=mk, ms=2.4, mfc="white", mec=col, mew=0.7, label=nm)
        a.set_ylabel(ylab); clean(a, "y"); panel(a, lab_k)
        a.set_xticks([2005, 2010, 2015, 2020, 2024]); a.set_xlabel("Year")
    hl = [Line2D([], [], color=c, lw=1.0, ls=ls, marker=mk, ms=3, mfc="white", mec=c, label=nm) for nm, c, ls, mk in SITE_STYLE.values()]
    fig.legend(handles=hl, loc="lower center", ncol=4, fontsize=6.6, bbox_to_anchor=(0.5, -0.01), handlelength=2.2, columnspacing=1.2)
    save(fig, "fig_map_study_area")


# ---------------------------------------------------------------- Figure: layer sections
def fig_sections():
    import boq
    T = boq.typologies()
    lab = {"steel": "Steel sheet", "pur": "PUR core", "mineral_wool": "Mineral wool", "wood_fibre": "Wood-fibre board",
           "sawn_c24": "C24 timber", "glulam": "Glulam", "clt": "CLT", "osb": "OSB", "cement_board": "Cement-bonded board",
           "pvc_floor": "PVC", "linoleum": "Linoleum", "epdm": "EPDM", "timber_cladding": "Timber cladding"}
    style = {"steel": (STEEL_EDGE, None), "pur": ("#EDEDED", "oo"), "mineral_wool": ("#F7F7F7", "xxxx"),
             "wood_fibre": (TINT2, "...."), "sawn_c24": ("#9CC48F", None), "glulam": ("#7FA978", None), "clt": ("#6E9C67", "----"),
             "osb": ("#C9DEC1", "////"), "cement_board": ("#CFCFCF", None), "pvc_floor": ("#B5B5B5", None),
             "linoleum": ("#D9D2C0", None), "epdm": ("#3A3A3A", None), "timber_cladding": ("#B9D3B1", "||")}
    fig, axes = plt.subplots(3, 5, figsize=(17 * CM, 9.6 * CM), sharex=True)
    used = set()
    for j, t in enumerate(TYP):
        for i, el in enumerate(T[t]):
            ax = axes[i, j]
            x = 0.0
            for l in el.layers:
                d = max(l.d, 0.004) * 1000
                c, h = style[l.mat]
                ax.add_patch(plt.Rectangle((x, 0), d, 1, fc=c, ec=INK, lw=0.4, hatch=h))
                used.add(l.mat); x += d
            if el.frame_frac:
                ax.text(x / 2, 1.08, f"{lab[el.frame_mat]} {int(round(el.frame_frac*100))}% of area", ha="center", fontsize=5.6, color=GREEN_DARK)
                used.add(el.frame_mat)
            true_d = sum(l.d for l in el.layers) * 1000
            ax.text(x + 4, 0.5, f"{true_d:.0f} mm\nU = {boq.u_value(el):.2f}", va="center", fontsize=5.8)
            ax.set_xlim(0, 260); ax.set_ylim(-0.1, 1.35); ax.set_yticks([])
            for s_ in ("top", "right", "left"):
                ax.spines[s_].set_visible(False)
            if i == 0:
                ax.set_title(LABEL[t], fontsize=7, loc="left")
            if j == 0:
                ax.set_ylabel(el.name.capitalize(), fontsize=7.5, rotation=0, ha="right", va="center")
            if i == 2:
                ax.set_xlabel("mm (layers under 4 mm drawn at 4 mm)", fontsize=6)
            ax.tick_params(labelsize=6)
    h = [Patch(fc=style[m][0], ec=INK, lw=0.4, hatch=style[m][1], label=lab[m]) for m in lab if m in used]
    fig.legend(handles=h, loc="lower center", ncol=7, fontsize=6.2, bbox_to_anchor=(0.5, -0.01), handlelength=1.6, columnspacing=0.9)
    fig.tight_layout(rect=(0.03, 0.1, 1, 1), h_pad=0.6, w_pad=0.4)
    save(fig, "fig_sections")


if __name__ == "__main__" and len(sys.argv) > 1:
    {"map": fig_map, "sections": fig_sections}[sys.argv[1]]()

if __name__ == "__main__" and len(sys.argv) == 1:
    fig2(); fig3(); fig4(); fig5(); fig6(); fig_map(); fig_sections()
