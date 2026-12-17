"""Figure 1: orthogonal method workflow in journal-green tints (17 cm wide, 600 dpi)."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import sys; sys.path.insert(0, str(Path(__file__).resolve().parent))
from style import GREEN, TINT, TINT2, INK, FONT

OUT = Path(__file__).resolve().parents[1] / "figures"
OUT.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": FONT, "font.size": 7.2, "text.color": INK})

W, H = 170.0, 112.0                      # drawing space in mm
fig = plt.figure(figsize=(W / 25.4, H / 25.4))
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
LW = 0.8


def box(x, y, w, h, title, body="", lw=LW, dash=False, fill="white"):
    ax.add_patch(Rectangle((x, y), w, h, fc=fill, ec=INK, lw=lw,
                           ls=(0, (3, 2)) if dash else "-", joinstyle="miter"))
    cy = y + h / 2
    if body:
        ax.text(x + w / 2, cy + 2.0, title, ha="center", va="center", weight="bold")
        ax.text(x + w / 2, cy - 2.4, body, ha="center", va="center", linespacing=1.15)
    else:
        ax.text(x + w / 2, cy, title, ha="center", va="center", weight="bold")
    return dict(x=x, y=y, w=w, h=h, l=x, r=x + w, t=y + h, b=y, cy=cy, cx=x + w / 2)


def line(pts, arrow=True):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=INK, lw=LW, solid_capstyle="butt", solid_joinstyle="miter")
    if arrow:
        (x0, y0), (x1, y1) = pts[-2], pts[-1]
        ax.annotate("", xy=(x1, y1), xytext=(x0 + 0.85 * (x1 - x0), y0 + 0.85 * (y1 - y0)),
                    arrowprops=dict(arrowstyle="-|>,head_length=0.55,head_width=0.25",
                                    color=INK, lw=LW, shrinkA=0, shrinkB=0))


def dot(x, y):
    ax.plot([x], [y], "o", ms=3.0, color=GREEN, zorder=5)


# column headers
for x, w, t in [(2, 36, "OPEN DATA"), (48, 44, "CALCULATION MODULES"),
                (104, 24, "SIMULATION"), (138, 30, "OUTPUTS")]:
    ax.text(x + w / 2, H - 3.0, t, ha="center", va="center", weight="bold", fontsize=7.6, color=GREEN)
    ax.plot([x, x + w], [H - 5.6, H - 5.6], color=GREEN, lw=0.8)

# rows (y centres) shared by data and module columns
rows = [94, 77, 60, 43, 26]
bh = 12.0
# data column
A = {}
A["field"] = box(2, rows[0] - bh / 2, 36, bh, "Unit specification, AFAD", "geometry and fit-out\n(stated assumptions)")
A["oeko"] = box(2, rows[1] - bh / 2, 36, bh, "ÖKOBAUDAT", "generic EN 15804\ndatasets")
A["clim"] = box(2, rows[2] - bh / 2, 36, bh, "NASA POWER", "daily T2M, four\nprovinces, 2005–2024")
A["stat"] = box(2, rows[4] - bh / 2, 36, bh, "FAOSTAT, OGM, USGS", "wood output, seismicity,\nunits deployed (AFAD)")
# module column
B = {}
B["boq"] = box(48, rows[0] - bh / 2, 44, bh, "M1 Bill of quantities", "5 typologies + fit-out module", fill=TINT)
B["lci"] = box(48, rows[1] - bh / 2, 44, bh, "M2 Inventory mapping", "A1–A3, A4, C1–C4, D; biogenic C", fill=TINT)
B["use"] = box(48, rows[2] - bh / 2, 44, bh, "M3 Use-phase energy", "U-values, degree-days, COP/EER", fill=TINT)
B["reuse"] = box(48, rows[3] - bh / 2, 44, bh, "M4 Reuse and end of life", "n = 1–4, refurbishment, EoL routes", fill=TINT)
B["nat"] = box(48, rows[4] - bh / 2, 44, bh, "M5 Supply scaling", "N · v / P, roundwood equivalent", fill=TINT)

# data -> modules (straight horizontal)
for a, b in [("field", "boq"), ("oeko", "lci"), ("clim", "use"), ("stat", "nat")]:
    line([(A[a]["r"], A[a]["cy"]), (B[b]["l"], B[b]["cy"])])
# assumptions feed M4 (dashed box)
asm = box(2, rows[3] - bh / 2 + 1.5, 36, bh - 3, "Model assumptions", "", dash=True)
line([(asm["r"], rows[3]), (B["reuse"]["l"], rows[3])])

# modules -> collector bus -> Monte Carlo
bus = 99.0
mc = box(104, rows[3] - bh / 2, 24, rows[1] + bh / 2 - (rows[3] - bh / 2), "", lw=1.2, fill=TINT2)
ax.text(mc["cx"], mc["t"] - 6, "Monte Carlo", ha="center", va="center", weight="bold")
ax.text(mc["cx"], mc["t"] - 13, "10 000 iterations\nper typology\nand scenario", ha="center", va="center", linespacing=1.15)
ax.plot([mc["l"] + 3, mc["r"] - 3], [mc["cy"] - 3, mc["cy"] - 3], color=GREEN, lw=0.6)
ax.text(mc["cx"], mc["b"] + 9, "Sobol indices\n(Saltelli sampling)", ha="center", va="center", linespacing=1.15)
for k in ["boq", "lci", "use", "reuse"]:
    yk = B[k]["cy"]
    line([(B[k]["r"], yk), (bus, yk)], arrow=False)
    dot(bus, yk)
line([(bus, B["boq"]["cy"]), (bus, B["reuse"]["cy"])], arrow=False)
line([(bus, mc["cy"]), (mc["l"], mc["cy"])])
dot(bus, mc["cy"])

# scenarios box above Monte Carlo
sc = box(104, rows[0] - bh / 2, 24, bh, "Scenarios", "S1 Hatay 2023\nS2 hub provinces")
line([(sc["cx"], sc["b"]), (sc["cx"], mc["t"])])

# outputs
D = {}
oy = [94, 77, 60, 43, 26]
D["gwp"] = box(138, oy[0] - bh / 2, 30, bh, "GWP per m²·year", "by typology, 90% interval")
D["mod"] = box(138, oy[1] - bh / 2, 30, bh, "Module contributions", "A1–A3, A4, B6, C, D")
D["be"] = box(138, oy[2] - bh / 2, 30, bh, "Reuse break-even", "P(wood < steel) vs n")
D["sob"] = box(138, oy[3] - bh / 2, 30, bh, "Sensitivity", "first- and total-order")
D["sup"] = box(138, oy[4] - bh / 2, 30, bh, "Wood supply and storage", "SR, units per year, CO₂")
obus = 133.0
line([(mc["r"], mc["cy"]), (obus, mc["cy"])], arrow=False)
dot(obus, mc["cy"])
line([(obus, D["gwp"]["cy"]), (obus, D["sup"]["cy"])], arrow=False)
for k in ["gwp", "mod", "be", "sob", "sup"]:
    dot(obus, D[k]["cy"])
    line([(obus, D[k]["cy"]), (D[k]["l"], D[k]["cy"])])
# M5 also feeds supply output directly along the bottom
line([(B["nat"]["r"], B["nat"]["cy"]), (obus, B["nat"]["cy"])], arrow=False)

# legend
ly = 6.0
ax.add_patch(Rectangle((2, ly - 2), 6, 4, fc="white", ec=INK, lw=LW))
ax.text(9.5, ly, "data source / output", va="center")
ax.add_patch(Rectangle((38, ly - 2), 6, 4, fc=TINT, ec=INK, lw=LW)); ax.text(45.5, ly, "module", va="center")
ax.add_patch(Rectangle((60, ly - 2), 6, 4, fc="white", ec=INK, lw=LW, ls=(0, (3, 2))))
ax.text(67.5, ly, "assumption set", va="center")
ax.plot([84, 92], [ly, ly], color=INK, lw=LW)
ax.annotate("", xy=(94, ly), xytext=(92, ly), arrowprops=dict(arrowstyle="-|>,head_length=0.55,head_width=0.25", color=INK, lw=LW))
ax.text(96, ly, "data flow", va="center")
dot(116, ly); ax.text(118.5, ly, "junction", va="center")

for ext in ("png", "pdf"):
    fig.savefig(OUT / f"fig1_method_flow.{ext}", dpi=600)
print("saved")
