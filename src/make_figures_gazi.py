"""Turkish figures drawn at their final printed size for the Journal of the Faculty of Engineering
and Architecture of Gazi University.

Journal rules: text on figures in Times New Roman 10 pt as printed, black, not bold, not in capitals,
in Turkish; no frame; width 8.5 cm or 12-15 cm; 300 dpi. Every figure here is drawn 15 cm wide and is
placed in the article at exactly that width, so 10 pt in the file is 10 pt on the page.

Data and drawing helpers come from make_figures.py and fig_architecture.py; translation, decimal
comma and black-text hooks come from make_figures_tr.py. Output: figures/tr/<name>_tr.png

    python src/make_figures_gazi.py [fig1 arch sections map fig2 fig3 fig4 fig5 fig6]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_figures_tr as mtr          # installs translation / colour / weight / family hooks
import matplotlib
import matplotlib.pyplot as plt
import matplotlib.ticker
import matplotlib.patheffects as pe
from matplotlib.font_manager import FontProperties
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle

FS = 10.0
FontProperties.get_size_in_points = lambda self: FS        # every text 10 pt
RC = {
    "font.family": "Times New Roman", "font.size": FS, "mathtext.fontset": "custom",
    "mathtext.rm": "Times New Roman", "mathtext.it": "Times New Roman:italic",
    "mathtext.bf": "Times New Roman", "mathtext.sf": "Times New Roman",
    "axes.edgecolor": "#000000", "xtick.color": "#000000", "ytick.color": "#000000",
    "axes.labelcolor": "#000000", "text.color": "#000000", "legend.frameon": False,
    "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "xtick.major.size": 2.5, "ytick.major.size": 2.5, "legend.handlelength": 1.6,
    "legend.columnspacing": 1.2, "legend.handletextpad": 0.5, "legend.borderaxespad": 0.2,
}

import make_figures as mf                 # these set their own rcParams on import ...
import fig_architecture as fa
from style import GREEN, GREEN_DARK, TINT, TINT2
plt.rcParams.update(RC)                   # ... so the journal settings go last

CM = 1 / 2.54
FW = 15.0                                  # figure width, cm
INK = "#000000"
F = mf.F
TYP = mf.TYP
STEEL_FILL, STEEL_EDGE, MARK = mf.STEEL_FILL, mf.STEEL_EDGE, mf.MARK
NAME = {"T0": "T0 Çelik konteyner", "T1": "T1 Hafif ahşap karkas", "T2": "T2 CLT panel",
        "T3": "T3 Glulam kolon-kiriş", "T4": "T4 Ahşap-sandviç hibrit"}
NAME2 = {"T0": "T0 Çelik\nkonteyner", "T1": "T1 Hafif ahşap\nkarkas", "T2": "T2 CLT\npanel",
         "T3": "T3 Glulam\nkolon-kiriş", "T4": "T4 Ahşap-sandviç\nhibrit"}
SC = mf.SC

# map colours come from province_screening.csv (OGM 2021-2025 means), raw workbook not needed
_t = pd.read_csv(mf.P / "province_screening.csv")
mf.province_production = lambda: {mf.norm(n): v / 1000 for n, v in zip(_t.name_ne, _t.industrial_roundwood)}


def clean(ax, grid_axis="x"):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    if grid_axis:
        ax.grid(axis=grid_axis, color="#E6E6E6", lw=0.5)
    ax.set_axisbelow(True)


def save(fig, name):
    fig.savefig(F / f"{name}.png")          # hook -> figures/tr/<name>_tr.png, 300 dpi, no cropping
    plt.close(fig)


# ================================================================== Şekil 1: yöntem akışı
def fig1():
    W, H = 150.0, 118.0
    fig = plt.figure(figsize=(W / 25.4, H / 25.4))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
    LW = 0.8
    LH = 4.3                                # line height of 10 pt text in mm (1.2 spacing)

    def box(x, y, w, h, title, body="", lw=LW, dash=False):
        ax.add_patch(Rectangle((x, y), w, h, fc="white", ec=INK, lw=lw,
                               ls=(0, (3, 2)) if dash else "-", joinstyle="miter"))
        lines = [title] + ([body] if body else [])
        txt = "\n".join(lines)
        ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center", linespacing=1.2)
        return dict(l=x, r=x + w, t=y + h, b=y, cy=y + h / 2, cx=x + w / 2)

    def line(pts, arrow=True):
        xs, ys = zip(*pts)
        ax.plot(xs, ys, color=INK, lw=LW, solid_capstyle="butt", solid_joinstyle="miter")
        if arrow:
            (x0, y0), (x1, y1) = pts[-2], pts[-1]
            ax.annotate("", xy=(x1, y1), xytext=(x0 + 0.8 * (x1 - x0), y0 + 0.8 * (y1 - y0)),
                        arrowprops=dict(arrowstyle="-|>,head_length=0.5,head_width=0.22",
                                        color=INK, lw=LW, shrinkA=0, shrinkB=0))

    def dot(x, y):
        ax.plot([x], [y], "o", ms=2.6, color=INK, zorder=5)

    xa, wa = 0.5, 37.0          # açık veri
    xb, wb = 43.0, 37.0         # hesap modülleri
    bus = 83.5
    xc, wc = 87.0, 25.0         # benzetim
    obus = 115.5
    xd, wd = 119.0, 30.5        # çıktılar
    for x, w, t in [(xa, wa, "Açık veri"), (xb, wb, "Hesap modülleri"), (xc, wc, "Benzetim"), (xd, wd, "Çıktılar")]:
        ax.text(x + w / 2, H - 3.0, t, ha="center", va="center")
        ax.plot([x, x + w], [H - 5.8, H - 5.8], color=GREEN, lw=0.9)
    rows = [100.0, 80.0, 60.0, 40.0, 20.0]
    bh = 16.0
    A = {}
    A["field"] = box(xa, rows[0] - bh / 2, wa, bh, "Birim tanımı, AFAD", "geometri ve iç donatı\n(varsayımlar)")
    A["oeko"] = box(xa, rows[1] - bh / 2, wa, bh, "ÖKOBAUDAT", "jenerik EN 15804\nveri setleri")
    A["clim"] = box(xa, rows[2] - bh / 2, wa, bh, "NASA POWER", "günlük T2M, dört il,\n2005–2024")
    A["stat"] = box(xa, rows[4] - bh / 2, wa, bh, "FAOSTAT, OGM, USGS", "odun üretimi,\ndepremsellik, birimler")
    asm = box(xa, rows[3] - 6, wa, 12, "Model varsayımları", dash=True)
    B = {}
    B["boq"] = box(xb, rows[0] - bh / 2, wb, bh, "M1 Metraj", "5 tipoloji ve\niç donatı modülü", lw=1.5)
    B["lci"] = box(xb, rows[1] - bh / 2, wb, bh, "M2 Envanter eşleştirme", "A1–A3, A4, C1–C4, D;\nbiyojenik karbon", lw=1.5)
    B["use"] = box(xb, rows[2] - bh / 2, wb, bh, "M3 Kullanım enerjisi", "U-değerleri,\nderece-gün, COP/EER", lw=1.5)
    B["reuse"] = box(xb, rows[3] - bh / 2, wb, bh, "M4 Yeniden kullanım", "n = 1–4, yenileme,\nömür sonu", lw=1.5)
    B["nat"] = box(xb, rows[4] - bh / 2, wb, bh, "M5 Tedarik ölçekleme", "N · v / P,\ntomruk eşdeğeri", lw=1.5)
    for a, b in [("field", "boq"), ("oeko", "lci"), ("clim", "use"), ("stat", "nat")]:
        line([(A[a]["r"], A[a]["cy"]), (B[b]["l"], B[b]["cy"])])
    line([(asm["r"], rows[3]), (B["reuse"]["l"], rows[3])])
    # Monte Carlo
    top, bot = rows[1] + bh / 2, rows[3] - bh / 2
    ax.add_patch(Rectangle((xc, bot), wc, top - bot, fc="white", ec=INK, lw=1.5))
    mc = dict(l=xc, r=xc + wc, t=top, b=bot, cy=(top + bot) / 2, cx=xc + wc / 2)
    ax.text(mc["cx"], top - 3.5, "Monte Carlo", ha="center", va="top")
    ax.text(mc["cx"], top - 9.0, "tipoloji ve\nsenaryo\nbaşına 10 000\nyineleme", ha="center", va="top", linespacing=1.2)
    ax.plot([xc + 3, xc + wc - 3], [mc["cy"] - 6.5, mc["cy"] - 6.5], color=GREEN, lw=0.6)
    ax.text(mc["cx"], bot + 4.0, "Sobol\nindeksleri\n(Saltelli)", ha="center", va="bottom", linespacing=1.2)
    for k in ["boq", "lci", "use", "reuse"]:
        yk = B[k]["cy"]
        line([(B[k]["r"], yk), (bus, yk)], arrow=False)
        dot(bus, yk)
    line([(bus, B["boq"]["cy"]), (bus, B["reuse"]["cy"])], arrow=False)
    line([(bus, mc["cy"]), (mc["l"], mc["cy"])])
    sc = box(xc, rows[0] - bh / 2, wc, bh, "Senaryolar", "S1 Hatay 2023\nS2 merkez iller")
    line([(sc["cx"], sc["b"]), (sc["cx"], mc["t"])])
    D = {}
    D["gwp"] = box(xd, rows[0] - bh / 2, wd, bh, "m²·yıl başına\nGWP", "tipolojiye göre")
    D["mod"] = box(xd, rows[1] - bh / 2, wd, bh, "Modül katkıları", "A1–A3, A4, B6,\nC, D")
    D["be"] = box(xd, rows[2] - bh / 2, wd, bh, "Başabaş noktası", "P(ahşap < çelik)\nve n")
    D["sob"] = box(xd, rows[3] - bh / 2, wd, bh, "Duyarlılık", "birinci ve\ntoplam etki")
    D["sup"] = box(xd, rows[4] - bh / 2, wd, bh, "Ahşap tedariki", "SR, yıllık birim,\nCO₂")
    line([(mc["r"], mc["cy"]), (obus, mc["cy"])], arrow=False)
    dot(obus, mc["cy"])
    line([(obus, D["gwp"]["cy"]), (obus, D["sup"]["cy"])], arrow=False)
    for k in D:
        dot(obus, D[k]["cy"])
        line([(obus, D[k]["cy"]), (D[k]["l"], D[k]["cy"])])
    line([(B["nat"]["r"], B["nat"]["cy"]), (obus, B["nat"]["cy"])], arrow=False)
    # açıklama
    ly = 4.0
    x = 0.5
    for kind, label in [("thin", "veri kaynağı / çıktı"), ("thick", "hesap modülü"), ("dash", "varsayım"),
                        ("arrow", "veri akışı")]:
        if kind == "arrow":
            ax.plot([x, x + 6], [ly, ly], color=INK, lw=LW)
            ax.annotate("", xy=(x + 8, ly), xytext=(x + 6, ly),
                        arrowprops=dict(arrowstyle="-|>,head_length=0.5,head_width=0.22", color=INK, lw=LW))
        else:
            ax.add_patch(Rectangle((x, ly - 2), 8, 4, fc="white", ec=INK, lw=1.5 if kind == "thick" else LW,
                                   ls=(0, (3, 2)) if kind == "dash" else "-"))
        t = ax.text(x + 10, ly, label, va="center")
        fig.canvas.draw()
        bb = t.get_window_extent().transformed(ax.transData.inverted())
        x = bb.x1 + 7
    save(fig, "fig1_method_flow")


# ================================================================== Şekil 2: mimari
def arch():
    L, Wd = fa.L, fa.W
    fig = plt.figure(figsize=(FW * CM, 10.6 * CM))
    Hm = 106.0                                         # figure height in mm, for placing axes
    def ax_mm(x, y, w, h):
        return fig.add_axes([x / 150, y / Hm, w / 150, h / Hm])
    fig.text(0.5 / 150, 1 - 4 / Hm, "a", va="center")
    for j, t in enumerate(TYP):
        a = ax_mm(j * 30, 62, 30, 27)
        fa.axo(a, t)
        a.text(0.5, 1.0, NAME2[t], transform=a.transAxes, ha="center", va="bottom", linespacing=1.15)
    fig.text(0.5 / 150, 1 - 49 / Hm, "b", va="center")
    slots = [(3, 30), (52.5, 30), (102, 30), (3, 0), (52.5, 0)]
    for (x, y), t in zip(slots, TYP):
        a = ax_mm(x, y + 1, 46, 25)
        fa.plan(a, t)
        for txt in list(a.texts):
            txt.remove()
        for s, (px, py) in zip("123", [(2.35, 2.1), (3.3, 1.45), (5.9, 1.5)]):
            a.text(px, py, s, ha="center", va="center")
        dw = sum(l.d for l in {e.name: e for e in fa.boq.typologies()[t]}["wall"].layers) * 1000
        a.text(-0.4, Wd + 0.3, f"{t}, duvar {dw:.0f} mm", va="bottom")
    # oda anahtarı ve ölçek
    fig.text(104 / 150, 25 / Hm, "1 oturma / mutfak\n2 WC / duş\n3 yatak odası", va="top", linespacing=1.3)
    sb = ax_mm(104, 2, 30, 8); sb.set_xlim(0, 2.6); sb.set_ylim(0, 1); sb.axis("off")
    for k in range(2):
        sb.add_patch(Rectangle((k * 1.0 + 0.1, 0.62), 1.0, 0.18, fc=INK if k == 0 else "white", ec=INK, lw=0.5))
    for v, s in [(0.1, "0"), (1.1, "1"), (2.1, "2 m")]:
        sb.text(v, 0.05, s, ha="center" if s != "2 m" else "left", va="bottom")
    save(fig, "fig_architecture")


# ================================================================== Şekil 3: kesitler
def sections():
    import boq
    T = boq.typologies()
    lab = {"steel": "Çelik sac", "pur": "PUR çekirdek", "mineral_wool": "Mineral yün", "wood_fibre": "Ahşap lifi levha",
           "sawn_c24": "C24 kereste", "glulam": "Glulam", "clt": "CLT", "osb": "OSB", "cement_board": "Çimento bağlı levha",
           "pvc_floor": "PVC", "linoleum": "Linolyum", "epdm": "EPDM", "timber_cladding": "Ahşap kaplama"}
    style = {"steel": (STEEL_EDGE, None), "pur": ("#EDEDED", "oo"), "mineral_wool": ("#F7F7F7", "xxxx"),
             "wood_fibre": (TINT2, "...."), "sawn_c24": ("#9CC48F", None), "glulam": ("#7FA978", None), "clt": ("#6E9C67", "----"),
             "osb": ("#C9DEC1", "////"), "cement_board": ("#CFCFCF", None), "pvc_floor": ("#B5B5B5", None),
             "linoleum": ("#D9D2C0", None), "epdm": ("#3A3A3A", None), "timber_cladding": ("#B9D3B1", "||")}
    fig = plt.figure(figsize=(FW * CM, 10.8 * CM))
    gs = fig.add_gridspec(5, 3, left=0.215, right=0.995, top=0.925, bottom=0.27, hspace=0.72, wspace=0.12)
    used = set()
    el_name = {"wall": "Duvar", "roof": "Çatı", "floor": "Döşeme"}
    for i, t in enumerate(TYP):
        for j, el in enumerate(T[t]):
            ax = fig.add_subplot(gs[i, j])
            x = 0.0
            for l in el.layers:
                d = max(l.d, 0.004) * 1000
                c, h = style[l.mat]
                ax.add_patch(plt.Rectangle((x, 0), d, 1, fc=c, ec=INK, lw=0.4, hatch=h))
                used.add(l.mat); x += d
            true_d = sum(l.d for l in el.layers) * 1000
            ax.text(x + 8, 0.5, f"{true_d:.0f} mm\nU = {boq.u_value(el):.2f}", va="center", linespacing=1.1)
            if el.frame_frac:
                ax.text(0, 1.12, f"{lab[el.frame_mat]} %{int(round(el.frame_frac * 100))}", ha="left", va="bottom")
                used.add(el.frame_mat)
            ax.set_xlim(0, 330); ax.set_ylim(0, 1); ax.set_yticks([])
            ax.set_xticks([0, 100, 200])
            for s_ in ("top", "right", "left"):
                ax.spines[s_].set_visible(False)
            if i < 4:
                ax.tick_params(labelbottom=False)
            else:
                ax.set_xlabel("mm", labelpad=1)
            if i == 0:
                ax.set_title(el_name[el.name], loc="left", pad=5)
            if j == 0:
                ax.text(-0.045, 0.5, NAME2[t], transform=ax.transAxes, ha="right", va="center", linespacing=1.15)
    h = [Patch(fc=style[m][0], ec=INK, lw=0.4, hatch=style[m][1], label=lab[m]) for m in lab if m in used]
    fig.legend(handles=h, loc="lower center", ncol=4, bbox_to_anchor=(0.5, 0.0), handlelength=1.6, columnspacing=1.0)
    save(fig, "fig_sections")


# ================================================================== Şekil 4: çalışma alanı
def fmap():
    import json
    from matplotlib.patches import Polygon as MplPolygon
    from matplotlib.colors import BoundaryNorm, ListedColormap
    gj = json.load(open(mf.ROOT / "data/raw/geo/turkiye_provinces_ne10m.geojson"))
    prod = mf.province_production()
    bounds = [0, 50, 150, 300, 600, 2000]
    cmap = ListedColormap(["#F4F8F2", "#DCEBD6", "#B9D6AE", "#86B979", "#4F8E47"])
    normc = BoundaryNorm(bounds, cmap.N)
    Hm = 140.0
    fig = plt.figure(figsize=(FW * CM, Hm / 10 * CM))
    def ax_mm(x, y, w, h):
        return fig.add_axes([x / 150, y / Hm, w / 150, h / Hm])
    ax = ax_mm(0, 92, 92, 44)
    q11 = {mf.norm(n) for n in mf.QUAKE11}
    for f in gj["features"]:
        n = mf.norm(f["properties"]["name"])
        v = prod.get(n)
        for ring in mf.polys(f["geometry"]):
            ax.add_patch(MplPolygon(ring, closed=True, fc=cmap(normc(v)) if v is not None else "#FFFFFF", ec="white", lw=0.35))
    for f in gj["features"]:
        n = mf.norm(f["properties"]["name"])
        for ring in mf.polys(f["geometry"]):
            if n in q11:
                ax.add_patch(MplPolygon(ring, closed=True, fc="none", ec=STEEL_EDGE, lw=0.9, hatch="////", alpha=0.9))
            if n in mf.HUBN:
                ax.add_patch(MplPolygon(ring, closed=True, fc="none", ec=GREEN_DARK, lw=1.3))
    lab_xy = {"antakya": (-2.3, -0.35, "S1 Antakya"), "mugla": (0.5, -0.75, "S2 Muğla"),
              "bolu": (0.3, 0.55, "S2 Bolu"), "balikesir": (0.2, 0.75, "S2 Balıkesir")}
    for site, (lat, lon, _, _) in mf.SITE_XY.items():
        dx, dy, s = lab_xy[site]
        ax.plot(lon, lat, marker="o", ms=4.5, mfc="white", mec=INK, mew=1.0, zorder=5)
        ax.text(lon + dx, lat + dy, s, ha="center", va="center", zorder=6,
                path_effects=[pe.withStroke(linewidth=2.2, foreground="white")])
    ax.set_xlim(25.6, 45.0); ax.set_ylim(35.2, 42.3)
    ax.set_aspect(1 / np.cos(np.radians(39)), anchor="NW")
    ax.axis("off")
    fig.text(0.5 / 150, 1 - 3 / Hm, "a", va="center")
    cax = ax_mm(4, 84, 62, 3)
    cb = matplotlib.colorbar.ColorbarBase(cax, cmap=cmap, norm=normc, orientation="horizontal", ticks=bounds)
    cb.outline.set_linewidth(0.4); cb.ax.tick_params(length=2, pad=1)
    fig.text(4 / 150, 78 / Hm, "Endüstriyel odun üretimi, 2021–2025 ort.\n(bin m$^3$ yıl$^{-1}$)", va="top", linespacing=1.15)
    h = [Patch(fc="none", ec=STEEL_EDGE, hatch="////", lw=0.9, label="2023'te etkilenen 11 il"),
         Patch(fc="none", ec=GREEN_DARK, lw=1.3, label="S2 merkez illeri")]
    fig.legend(handles=h, loc="upper left", bbox_to_anchor=(3 / 150, 68 / Hm), ncol=2, handlelength=1.4, borderaxespad=0)
    # (b) il taraması
    t = pd.read_csv(mf.P / "province_screening.csv")
    rng = np.random.default_rng(3)
    b = ax_mm(112, 76, 36, 58)
    x = t["n_M60"] + rng.uniform(-0.22, 0.22, len(t)); y = t["industrial_roundwood"] / 1000
    o = ~t["hub"]
    b.scatter(x[o], y[o], s=9, color="#C4C4C4", lw=0, zorder=2)
    b.scatter(x[t["hub"]], y[t["hub"]], s=20, color=GREEN_DARK, lw=0, zorder=3)
    off = {"Mugla": (0.4, 40, "left"), "Bolu": (0.4, -110, "left"), "Balikesir": (-0.3, -170, "right")}
    for _, r in t[t["hub"]].iterrows():
        dx, dy, ha = off.get(r.name_ne, (0.3, 60, "left"))
        b.text(r.n_M60 + dx, r.industrial_roundwood / 1000 + dy, r.province, ha=ha, va="bottom")
    for nm, lab, dx, dy, ha in [("Hatay", "Hatay", -0.4, -60, "right"), ("K. Maras", "K.Maraş", 0.0, 90, "center"),
                                ("Kastamonu", "Kastamonu", 0.4, -40, "left")]:
        r = t[t.name_ne == nm].iloc[0]
        b.scatter([r.n_M60], [r.industrial_roundwood / 1000], s=18, marker="s" if nm != "Kastamonu" else "o",
                  facecolor="white" if nm != "Kastamonu" else "#C4C4C4", edgecolor=STEEL_EDGE, lw=0.8, zorder=4)
        b.text(r.n_M60 + dx, r.industrial_roundwood / 1000 + dy, lab, ha=ha, va="bottom")
    b.set_xlabel("M ≥ 6 deprem sayısı\n(100 km, 1900–2026)", linespacing=1.15)
    b.set_ylabel("Endüstriyel odun üretimi\n(bin m$^3$ yıl$^{-1}$)", linespacing=1.15)
    b.set_xlim(-0.6, 11.5); b.set_ylim(-60, 2050)
    b.set_xticks(range(0, 12, 2)); clean(b, "both")
    fig.text(96 / 150, 1 - 3 / Hm, "b", va="center")
    # (c, d) derece-gün
    for k, (key, lab_k, ylab) in enumerate([("hdd", "c", "HDD (K·gün)"), ("cdd", "d", "CDD (K·gün)")]):
        a = ax_mm(16 + k * 76, 20, 52, 34)
        for site, (nm, col, ls, mk) in mf.SITE_STYLE.items():
            d = pd.read_csv(mf.P / f"degree_days_{site}.csv", index_col=0)
            a.plot(d.index, d[key], color=col, lw=1.0, ls=ls, marker=mk, ms=2.4, mfc="white", mec=col, mew=0.7, label=nm)
        a.set_ylabel(ylab); clean(a, "y")
        a.set_xticks([2005, 2010, 2015, 2020, 2024]); a.set_xlabel("Yıl", labelpad=1)
        fig.text((1 + k * 76) / 150, 57 / Hm, lab_k, va="center")
    hl = [Line2D([], [], color=c, lw=1.0, ls=ls, marker=mk, ms=3, mfc="white", mec=c, label=nm)
          for nm, c, ls, mk in mf.SITE_STYLE.values()]
    fig.legend(handles=hl, loc="lower center", ncol=4, bbox_to_anchor=(0.5, 0.0), handlelength=2.2, columnspacing=1.2)
    save(fig, "fig_map_study_area")


# ================================================================== Şekil 5: dağılımlar
def fig2():
    from scipy.stats import gaussian_kde
    fig, axes = plt.subplots(2, 2, figsize=(FW * CM, 10.0 * CM), sharex=True, sharey=True)
    fig.subplots_adjust(left=0.258, right=0.985, top=0.95, bottom=0.19, hspace=0.2, wspace=0.07)
    for ax, (sc, name), lab in zip(axes.ravel(), SC.items(), "abcd"):
        for i, t in enumerate(TYP[::-1]):
            g = mf.load_mc(sc, t)["gwp"].to_numpy()
            fill, edge = mf.fam(t)
            x = np.linspace(np.percentile(g, 0.5), np.percentile(g, 99.5), 300)
            k = gaussian_kde(np.log(g))(np.log(x)) / x
            k = 0.42 * k / k.max()
            ax.fill_between(x, i, i + k, color=fill, lw=0)
            ax.plot(x, i + k, color=edge, lw=0.8)
            q5, q25, q50, q75, q95 = np.percentile(g, [5, 25, 50, 75, 95])
            ax.plot([q5, q95], [i - 0.13] * 2, color=edge, lw=0.8)
            ax.add_patch(plt.Rectangle((q25, i - 0.22), q75 - q25, 0.18, fc="white", ec=edge, lw=0.8))
            ax.plot([q50, q50], [i - 0.22, i - 0.04], color=edge, lw=1.6)
            ax.text(q95 * 1.05, i - 0.13, f"{q50:.0f}", va="center")
        ax.set_xscale("log")
        ax.set_xticks([20, 30, 50, 100, 200]); ax.set_xticklabels(["20", "30", "50", "100", "200"])
        ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
        ax.set_xlim(18, 330)
        ax.set_yticks(range(5)); ax.set_yticklabels([NAME[t] for t in TYP[::-1]])
        ax.set_ylim(-0.45, 4.55)
        ax.set_title(f"{lab}  {name}", loc="left", pad=3)
        clean(ax)
    h = [Patch(fc=STEEL_FILL, ec=STEEL_EDGE, lw=0.8, label="Çelik esaslı"), Patch(fc=TINT2, ec=GREEN, lw=0.8, label="Ahşap esaslı"),
         Line2D([], [], color=STEEL_EDGE, lw=0.8, label="kutu: %25–%75, bıyık: %5–%95, çizgi ve sayı: medyan")]
    fig.supxlabel("Fonksiyonel birim başına GWP-fosil (kg CO$_2$e m$^{-2}$ yıl$^{-1}$, logaritmik ölçek)", x=0.62, y=0.07)
    fig.legend(handles=h, loc="lower center", ncol=3, handlelength=1.4, columnspacing=1.0, bbox_to_anchor=(0.5, -0.01))
    save(fig, "fig2_gwp_distributions")


# ================================================================== Şekil 6: modül katkıları
def fig3():
    m = pd.read_csv(mf.P / "gwp_modules_reuse.csv")
    mods = [("A1A3", "A1–A3 Üretim", GREEN_DARK, None), ("A4", "A4 Taşıma", "#7FA978", None),
            ("REF", "Yenileme", "#B9D3B1", None), ("C", "C1–C4 Ömür sonu", TINT2, None),
            ("B6", "B6 İşletme enerjisi", "#FFFFFF", "////")]
    fig, axes = plt.subplots(2, 2, figsize=(FW * CM, 10.2 * CM), sharey=True, sharex=True)
    fig.subplots_adjust(left=0.258, right=0.975, top=0.95, bottom=0.245, hspace=0.2, wspace=0.07)
    for ax, (sc, name), lab in zip(axes.ravel(), SC.items(), "abcd"):
        d = m[m.scenario == sc].set_index("typology").loc[TYP[::-1]]
        y = np.arange(5)
        left = np.zeros(5)
        for key, txt, col, hatch in mods:
            v = d[key].to_numpy()
            ax.barh(y, v, left=left, height=0.56, color=col, edgecolor="white" if hatch is None else STEEL_EDGE,
                    lw=0.6 if hatch is None else 0.5, hatch=hatch, label=txt)
            left += v
        ax.barh(y, d["D"].to_numpy(), height=0.56, color="white", edgecolor=GREEN, lw=0.6, hatch="....",
                label="D Sistem sınırı dışı")
        for yi, tot in zip(y, left):
            ax.text(tot + 1.5, yi, f"{tot:.0f}", va="center")
        ax.axvline(0, color=STEEL_EDGE, lw=0.6)
        ax.set_yticks(y); ax.set_yticklabels([NAME[t] for t in TYP[::-1]])
        ax.set_title(f"{lab}  {name}", loc="left", pad=3); clean(ax)
        ax.set_xlim(-22, 95); ax.set_xticks([0, 25, 50, 75])
    fig.supxlabel("Medyan GWP-fosil (kg CO$_2$e m$^{-2}$ yıl$^{-1}$)", x=0.62, y=0.125)
    hh, ll = axes[0, 0].get_legend_handles_labels()
    fig.legend(hh, ll, loc="lower center", ncol=3, handlelength=1.6, columnspacing=1.2, bbox_to_anchor=(0.5, -0.01))
    save(fig, "fig3_module_contributions")


# ================================================================== Şekil 7: yeniden kullanım
def fig4():
    m = pd.read_csv(mf.P / "gwp_modules_reuse.csv")
    fig, axes = plt.subplots(1, 2, figsize=(FW * CM, 7.4 * CM), layout="constrained")
    sc = "S1_Hatay"
    d = m[m.scenario == sc].set_index("typology")
    ax = axes[0]
    n = np.arange(1, 5)
    for t in TYP:
        col = STEEL_EDGE if t == "T0" else GREEN
        v = [d.loc[t, f"gwp_n{k}"] for k in n]
        ax.plot(n, v, color=col, lw=1.6 if t == "T0" else 1.1, marker=MARK[t], ms=4.5, mfc="white", mec=col, mew=0.9)
    g0 = mf.load_mc(sc, "T0")
    lo = [np.percentile(g0.gwp[g0.n == k], 5) for k in n]; hi = [np.percentile(g0.gwp[g0.n == k], 95) for k in n]
    ax.fill_between(n, lo, hi, color=STEEL_FILL, alpha=0.6, lw=0, zorder=0)
    # 10 pt etiketler bu yükseklikte üst üste biniyor; tipolojiler alttaki açıklamadaki işaretlerle ayırt edilir
    ax.set_xticks(n); ax.set_xlim(0.8, 4.2)
    ax.set_xlabel("Kullanım sayısı, n"); ax.set_ylabel("Medyan GWP-fosil\n(kg CO$_2$e m$^{-2}$ yıl$^{-1}$)", linespacing=1.15)
    ax.set_title("a  S1 Hatay (gri bant: T0, %5–%95)", loc="left", pad=3); clean(ax, "y")
    ax = axes[1]
    for t in TYP[1:]:
        v = [100 * min(m[(m.scenario == sc2) & (m.typology == t)][f"p_lt_T0_n{j}"].iloc[0] for sc2 in SC) for j in n]
        ax.plot(n, v, color=GREEN, lw=1.0, marker=MARK[t], ms=4, mfc="white", mec=GREEN_DARK, mew=0.8)
    ax.set_ylim(88, 100.8); ax.set_xticks(n); ax.set_xlim(0.8, 4.2)
    ax.set_xlabel("Kullanım sayısı, n"); ax.set_ylabel("T0'dan düşük GWP olasılığı (%)")
    ax.set_title("b  T0 ile eşleştirilmiş karşılaştırma", loc="left", pad=3); clean(ax, "y")
    h = [Line2D([], [], color=STEEL_EDGE if t == "T0" else GREEN, marker=MARK[t], mfc="white",
                mec=STEEL_EDGE if t == "T0" else GREEN, lw=0, ms=4.5, label=NAME[t]) for t in TYP]
    fig.legend(handles=h, loc="outside lower center", ncol=3, handlelength=1.2, columnspacing=1.2)
    save(fig, "fig4_reuse")


# ================================================================== Şekil 8: Sobol
def fig5():
    s = pd.read_csv(mf.P / "sobol.csv")
    s = s[s.scenario == "S1_Hatay"].copy()
    s["factor"] = s["factor"].str.replace("dataset: ", "Dataset: ").str.replace("_", " ")
    ren = {"n": "Kullanım sayısı", "occupancy period": "Kullanım süresi", "dist": "Taşıma mesafesi",
           "lambda": "Isıl iletkenlik", "ach": "Hava değişim oranı", "cop": "Isıtma COP", "eer": "Soğutma EER",
           "climate year": "İklim yılı", "fitout_repl": "İç donatı yenileme", "env_repl": "Kabuk yenileme",
           "wood_recov": "Ahşap geri kazanım payı", "grid": "Şebeke emisyon faktörü", "truck": "Veri seti: kamyon"}
    s["factor"] = s["factor"].replace(ren)
    top = s.groupby("factor")["ST"].max().sort_values(ascending=False)
    keep = top[top >= 0.01].index[::-1]
    fig, ax = plt.subplots(figsize=(FW * CM, 6.8 * CM), layout="constrained")
    y = np.arange(len(keep))
    ax.barh(y, [top[f] for f in keep], height=0.72, color=TINT, lw=0)
    for j, t in enumerate(TYP):
        d = s[s.typology == t].set_index("factor").reindex(keep)
        col = STEEL_EDGE if t == "T0" else GREEN
        ax.errorbar(d["ST"], y + (j - 2) * 0.14, xerr=d["ST_conf"], fmt=MARK[t], ms=3.8,
                    mfc="white" if t != "T0" else STEEL_FILL, mec=col, ecolor=col, elinewidth=0.6, capsize=0, label=NAME[t])
    ax.set_yticks(y); ax.set_yticklabels([mtr.tr(f) for f in keep]); ax.set_xlim(0, 0.85)
    ax.set_xlabel("Toplam etki Sobol indeksi, S$_T$ (çubuk: tipolojiler arası en büyük değer;\n"
                  "çizgi: %95 bootstrap aralığı)", linespacing=1.15)
    clean(ax)
    ax.legend(loc="lower right", handletextpad=0.3, labelspacing=0.25)
    save(fig, "fig5_sobol")


# ================================================================== Şekil 9: tedarik
def fig6():
    r = pd.read_csv(mf.P / "supply_ratios.csv")
    u = pd.read_csv(mf.P / "supply_units_carbon.csv").set_index("typology")
    prods = ["Sawnwood", "Oriented strand board (OSB)", "Particle board", "Medium/high density fibreboard (MDF/HDF)", "Other fibreboard"]
    pl = {"Sawnwood": "Kereste (glulam\nve CLT dahil)", "Oriented strand board (OSB)": "OSB",
          "Particle board": "Yonga levha", "Medium/high density fibreboard (MDF/HDF)": "MDF/HDF",
          "Other fibreboard": "Ahşap lifi\nyalıtım levhası"}
    fig, axes = plt.subplots(1, 2, figsize=(FW * CM, 7.8 * CM), layout="constrained",
                             gridspec_kw=dict(width_ratios=[1.25, 1]))
    ax = axes[0]
    y = np.arange(len(prods))[::-1]
    for j, t in enumerate(TYP):
        d = r[r.typology == t].set_index("product")
        col = STEEL_EDGE if t == "T0" else GREEN
        for k, p in enumerate(prods):
            if p not in d.index:
                continue
            v = d.loc[p, "supply_ratio"] * 100
            yy = y[k] + (j - 2) * 0.14
            if np.isinf(v):
                ax.plot(3000, yy, marker=">", color=col, ms=4.5, mfc="white", mec=col)
            else:
                ax.plot(v, yy, marker=MARK[t], ms=4.5, color=col, mfc="white" if t != "T0" else STEEL_FILL, mec=col, lw=0)
    ax.axvline(100, color=GREEN_DARK, lw=0.8, ls="--")
    ax.text(85, y[0] + 0.45, "bir yıllık\nulusal üretim", ha="right", va="bottom", linespacing=1.1)
    ax.axvspan(1500, 6000, color=TINT, lw=0)
    ax.text(5500, y[0] + 0.45, "yerli\nüretim\nyok", ha="right", va="bottom", linespacing=1.1)
    ax.set_xscale("log"); ax.set_xlim(0.1, 6000)
    ax.set_xticks([0.1, 1, 10, 100, 1000]); ax.set_xticklabels(["0.1", "1", "10", "100", "1 000"])
    ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax.set_yticks(y); ax.set_yticklabels([pl[p] for p in prods]); ax.set_ylim(-0.6, len(prods) + 0.75)
    ax.set_xlabel("209 391 birimin talebi /\nyıllık üretim (%)", linespacing=1.15)
    ax.set_title("a", loc="left", pad=3); clean(ax)
    ax = axes[1]
    wt = TYP[1:]
    F_LO, F_MID, F_HI = 1.57, 1.82, 2.27
    yb = np.arange(4)[::-1]
    v = [u.loc[t, "units_per_year_hubs_logs_upper"] / F_MID / 1000 for t in wt]
    ax.barh(yb, v, height=0.5, color=TINT2, edgecolor=GREEN, lw=0.7)
    lo = [u.loc[t, "units_per_year_hubs_logs_upper"] / F_HI / 1000 for t in wt]
    hi = [u.loc[t, "units_per_year_hubs_logs_upper"] / F_LO / 1000 for t in wt]
    ax.errorbar(v, yb, xerr=[np.array(v) - np.array(lo), np.array(hi) - np.array(v)], fmt="none",
                ecolor=GREEN_DARK, elinewidth=0.7, capsize=1.8, capthick=0.7)
    hubs = [("Muğla", "o"), ("Bolu", "s"), ("Balıkesir", "^")]
    for (hname, mk) in hubs:
        ax.plot([u.loc[t, f"units_per_year_{hname}_logs_upper"] / F_MID / 1000 for t in wt], yb, mk, ms=3.8,
                mfc="white", mec=GREEN_DARK, mew=0.8, label=hname)
    for i, val in enumerate(v):
        ax.text(hi[i] * 1.15, yb[i], f"{val:,.0f}".replace(",", " "), va="center",
                path_effects=[pe.withStroke(linewidth=2.5, foreground="white")])
    ax.axvline(209.391, color=STEEL_EDGE, lw=0.8, ls="--")
    ax.text(209.391 * 0.9, 4.0, "2023\nkurulumu", ha="right", va="center", linespacing=1.1)
    ax.set_xscale("log"); ax.set_xlim(20, 60000)
    ax.set_xticks([100, 1000, 10000]); ax.set_xticklabels(["100", "1 000", "10 000"])
    ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax.set_yticks(yb); ax.set_yticklabels(wt); ax.set_ylim(-0.5, 4.7)
    ax.set_xlabel("Merkez illerin tomruk üretimiyle\nyılda karşılanabilecek birim (bin)", linespacing=1.15)
    ax.set_title("b", loc="left", pad=3); clean(ax)
    h = [Line2D([], [], color=STEEL_EDGE if t == "T0" else GREEN, marker=MARK[t], lw=0, mfc="white", ms=4.5, label=NAME[t]) for t in TYP]
    h += [Line2D([], [], color=GREEN_DARK, marker=mk, lw=0, mfc="white", ms=3.8, label=f"{hn} (b)") for hn, mk in hubs]
    fig.legend(handles=h, loc="outside lower center", ncol=4, handlelength=1.0, columnspacing=1.0)
    save(fig, "fig6_supply")


FIGS = {"fig1": fig1, "arch": arch, "sections": sections, "map": fmap, "fig2": fig2, "fig3": fig3,
        "fig4": fig4, "fig5": fig5, "fig6": fig6}

if __name__ == "__main__":
    for n in sys.argv[1:] or list(FIGS):
        FIGS[n]()
