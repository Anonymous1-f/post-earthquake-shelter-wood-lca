"""Architectural drawings of the five prototypes: axonometric structural systems (top) and plans (bottom).
Plan: 3.0 m x 7.0 m, two rooms, wet core (WC and shower), kitchen sink; identical fit-out in all typologies."""
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Arc, Circle, Polygon
sys.path.insert(0, str(Path(__file__).resolve().parent))
from style import GREEN, GREEN_DARK, TINT, TINT2, INK, GREY, FONT
import boq

ROOT = Path(__file__).resolve().parents[1]
CM = 1 / 2.54
plt.rcParams.update({"font.family": FONT, "font.size": 7, "text.color": INK})
TYP = ["T0", "T1", "T2", "T3", "T4"]
NAME = {"T0": "T0 Steel container", "T1": "T1 Light timber frame", "T2": "T2 CLT panel",
        "T3": "T3 Glulam post-and-beam", "T4": "T4 Timber–sandwich hybrid"}
STEEL = "#4A4A4A"; WOOD = "#7FA978"; WOOD_D = GREEN_DARK
L, W, H = 7.0, 3.0, 2.6


# ------------------------------------------------------------- axonometric
def iso(x, y, z):
    c, s = np.cos(np.radians(30)), np.sin(np.radians(30))
    return (x + y) * c, (y - x) * s + z


def seg(ax, p, q, **kw):
    a, b = iso(*p), iso(*q)
    ax.plot([a[0], b[0]], [a[1], b[1]], solid_capstyle="butt", **kw)


def face(ax, pts, **kw):
    ax.add_patch(Polygon([iso(*p) for p in pts], closed=True, **kw))


def box_faces(ax, fc_wall, fc_roof, ec=GREY, lw=0.3, alpha=1.0):
    # visible faces: front long wall (y=0), right end wall (x=L), roof (z=H)
    face(ax, [(0, 0, 0), (L, 0, 0), (L, 0, H), (0, 0, H)], fc=fc_wall, ec=ec, lw=lw, alpha=alpha)
    face(ax, [(L, 0, 0), (L, W, 0), (L, W, H), (L, 0, H)], fc=fc_wall, ec=ec, lw=lw, alpha=alpha)
    face(ax, [(0, 0, H), (L, 0, H), (L, W, H), (0, W, H)], fc=fc_roof, ec=ec, lw=lw, alpha=alpha)


def openings_axo(ax):
    for x0, x1, z0, z1 in [(2.6, 3.5, 0, 2.1), (0.6, 1.6, 1.0, 2.1)]:
        face(ax, [(x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)], fc="white", ec=INK, lw=0.4)
    face(ax, [(L, 1.0, 1.0), (L, 2.0, 1.0), (L, 2.0, 2.1), (L, 1.0, 2.1)], fc="white", ec=INK, lw=0.4)


def frame_edges(ax, **kw):
    for (p, q) in [((0, 0, 0), (L, 0, 0)), ((L, 0, 0), (L, W, 0)), ((0, 0, H), (L, 0, H)), ((L, 0, H), (L, W, H)),
                   ((L, W, H), (0, W, H)), ((0, W, H), (0, 0, H)), ((0, 0, 0), (0, 0, H)), ((L, 0, 0), (L, 0, H)),
                   ((L, W, 0), (L, W, H))]:
        seg(ax, p, q, **kw)


def axo(ax, t):
    if t == "T0":
        box_faces(ax, "#EFEFEF", "#E6E6E6")
        for x in np.arange(0.5, L, 0.5):           # corrugation hint
            seg(ax, (x, 0, 0.05), (x, 0, H - 0.05), color="#C8C8C8", lw=0.3)
        openings_axo(ax); frame_edges(ax, color=STEEL, lw=2.2)
    elif t == "T1":
        box_faces(ax, "#F6F9F4", TINT, alpha=1)
        for x in np.arange(0, L + 1e-6, 0.6):
            seg(ax, (x, 0, 0), (x, 0, H), color=WOOD, lw=0.9)
        for y in np.arange(0, W + 1e-6, 0.6):
            seg(ax, (L, y, 0), (L, y, H), color=WOOD, lw=0.9)
        for x in np.arange(0, L + 1e-6, 0.6):
            seg(ax, (x, 0, H), (x, W, H), color=WOOD, lw=0.6)
        for z in (0, H):
            seg(ax, (0, 0, z), (L, 0, z), color=WOOD_D, lw=1.4); seg(ax, (L, 0, z), (L, W, z), color=WOOD_D, lw=1.4)
        openings_axo(ax)
    elif t == "T2":
        box_faces(ax, TINT2, "#CFE2C8", ec=WOOD_D, lw=0.6)
        for x in (2.4, 4.8):
            seg(ax, (x, 0, 0), (x, 0, H), color=WOOD_D, lw=0.7)
            seg(ax, (x, 0, H), (x, W, H), color=WOOD_D, lw=0.7)
        for y in (1.5,):
            seg(ax, (L, y, 0), (L, y, H), color=WOOD_D, lw=0.7)
        openings_axo(ax); frame_edges(ax, color=WOOD_D, lw=1.0)
    elif t == "T3":
        box_faces(ax, "#F6F9F4", TINT, alpha=1)
        for x in (0, 1.5, 3.0, 4.5, 6.0, L):
            seg(ax, (x, 0, 0), (x, 0, H), color=WOOD_D, lw=2.0)
            seg(ax, (x, 0, H), (x, W, H), color=WOOD, lw=1.2)
        seg(ax, (L, W, 0), (L, W, H), color=WOOD_D, lw=2.0)
        for z in (0, H):
            seg(ax, (0, 0, z), (L, 0, z), color=WOOD_D, lw=1.8); seg(ax, (L, 0, z), (L, W, z), color=WOOD_D, lw=1.8)
        openings_axo(ax)
    elif t == "T4":
        # glulam floor chassis under sandwich walls
        face(ax, [(0, 0, -0.25), (L, 0, -0.25), (L, 0, 0), (0, 0, 0)], fc=WOOD, ec=WOOD_D, lw=0.6)
        face(ax, [(L, 0, -0.25), (L, W, -0.25), (L, W, 0), (L, 0, 0)], fc=WOOD, ec=WOOD_D, lw=0.6)
        box_faces(ax, "#EFEFEF", "#E6E6E6")
        openings_axo(ax)
        for p in [(0, 0), (L, 0), (L, W)]:
            seg(ax, (*p, 0), (*p, H), color=STEEL, lw=2.4)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-0.3, 9.0); ax.set_ylim(-4.0, 4.3)


# ------------------------------------------------------------- plan
def plan(ax, t):
    wall = {e.name: e for e in boq.typologies()[t]}["wall"]
    d = sum(l.d for l in wall.layers)
    x0, y0 = -d, -d
    # outer wall band
    ax.add_patch(Rectangle((x0, y0), L + 2 * d, W + 2 * d, fc="#DADADA" if t in ("T0", "T4") else TINT2, ec=INK, lw=0.6))
    ax.add_patch(Rectangle((0, 0), L, W, fc="white", ec=INK, lw=0.5))
    # openings in wall band
    for (a, b, side) in [(2.6, 3.5, "S"), (0.6, 1.6, "S"), (1.0, 2.0, "E")]:
        if side == "S":
            ax.add_patch(Rectangle((a, -d - 0.01), b - a, d + 0.02, fc="white", ec="none"))
            ax.plot([a, a], [-d, 0], color=INK, lw=0.5); ax.plot([b, b], [-d, 0], color=INK, lw=0.5)
        else:
            ax.add_patch(Rectangle((L - 0.01, a), d + 0.02, b - a, fc="white", ec="none"))
            ax.plot([L, L + d], [a, a], color=INK, lw=0.5); ax.plot([L, L + d], [b, b], color=INK, lw=0.5)
    for a, b in [(0.6, 1.6)]:
        ax.plot([a, b], [-d / 2, -d / 2], color=INK, lw=0.4)                        # window glass line
    ax.plot([L + d / 2, L + d / 2], [1.0, 2.0], color=INK, lw=0.4)
    ax.add_patch(Arc((2.6, 0), 1.8, 1.8, theta1=0, theta2=90, color=INK, lw=0.4))   # entrance door swing
    ax.plot([2.6, 2.6], [0, 0.9], color=INK, lw=0.5)
    # structure in walls
    if t in ("T0", "T4"):
        for (px, py) in [(0, 0), (L, 0), (0, W), (L, W)]:
            ax.add_patch(Rectangle((px - 0.08 - (d if px == 0 else 0) * 0, py - 0.08), 0.16, 0.16, fc=STEEL, ec="none"))
    if t == "T1":
        for x in np.arange(0, L + 1e-6, 0.6):
            for yy in (-d, W):
                ax.add_patch(Rectangle((x - 0.0225, yy + (d - 0.095) / 2), 0.045, 0.095, fc=WOOD_D, ec="none"))
        for y in np.arange(0, W + 1e-6, 0.6):
            for xx in (-d, L):
                ax.add_patch(Rectangle((xx + (d - 0.095) / 2, y - 0.0225), 0.095, 0.045, fc=WOOD_D, ec="none"))
    if t == "T2":
        for xx, yy, ww, hh in [(-d, -d, L + 2 * d, 0.08), (-d, W + d - 0.08, L + 2 * d, 0.08), (-d, -d, 0.08, W + 2 * d), (L + d - 0.08, -d, 0.08, W + 2 * d)]:
            pass
        for (xx, yy, ww, hh) in [(0, -0.08, L, 0.08), (0, W, L, 0.08), (-0.08, -0.08, 0.08, W + 0.16), (L, -0.08, 0.08, W + 0.16)]:
            ax.add_patch(Rectangle((xx, yy), ww, hh, fc=WOOD_D, ec="none"))
    if t == "T3":
        for x in (0, 1.5, 3.0, 4.5, 6.0, L):
            for yy in (0, W):
                ax.add_patch(Rectangle((x - 0.06, yy - 0.06), 0.12, 0.12, fc=WOOD_D, ec="none"))
    # partitions (identical)
    pw = 0.08
    ax.add_patch(Rectangle((4.2, 0), pw, 1.1, fc=INK, ec="none")); ax.add_patch(Rectangle((4.2, 1.85), pw, W - 1.85, fc=INK, ec="none"))
    ax.add_patch(Rectangle((3.0, 1.8), pw, 1.2, fc=INK, ec="none")); ax.add_patch(Rectangle((3.0, 1.8), 1.2, pw, fc=INK, ec="none"))
    ax.add_patch(Arc((4.24, 1.1), 1.4, 1.4, theta1=90, theta2=180, color=INK, lw=0.35))
    # fit-out (identical)
    fo = dict(fc=TINT, ec=GREEN, lw=0.5)
    ax.add_patch(Rectangle((0.15, 2.4), 1.6, 0.6, **fo)); ax.add_patch(Circle((0.6, 2.7), 0.16, fc="white", ec=GREEN, lw=0.4))
    ax.add_patch(Rectangle((1.0, 0.7), 1.2, 0.8, **fo))
    ax.add_patch(Rectangle((0.0, 0.3), 0.3, 1.0, **fo))
    ax.add_patch(Rectangle((3.15, 2.35), 0.45, 0.6, fc="white", ec=INK, lw=0.4))                # WC
    ax.add_patch(Rectangle((3.65, 2.05), 0.5, 0.9, fc="white", ec=INK, lw=0.4, hatch="////"))   # shower
    for yy in (0.1, 2.0):
        ax.add_patch(Rectangle((5.0, yy), 2.0, 0.9, **fo))
        ax.add_patch(Rectangle((6.55, yy + 0.15), 0.35, 0.6, fc="white", ec=GREEN, lw=0.4))
    ax.add_patch(Rectangle((4.3, 0.05), 0.6, 1.0, fc=TINT2, ec=GREEN, lw=0.5))
    ax.add_patch(Rectangle((4.3, 1.95), 0.6, 1.0, fc=TINT2, ec=GREEN, lw=0.5))
    ax.text(2.0, 1.95, "living /\nkitchen", ha="center", va="center", fontsize=5.6, color=GREY)
    ax.text(5.9, 1.5, "bedroom", ha="center", va="center", fontsize=5.6, color=GREY)
    ax.text(3.6, 1.62, "WC/shower", ha="center", va="top", fontsize=5.0, color=GREY)
    ax.set_xlim(-0.45, L + 0.45); ax.set_ylim(-0.85, W + 0.3); ax.set_aspect("equal"); ax.axis("off")


def main():
    fig = plt.figure(figsize=(17 * CM, 12.0 * CM))
    for j, t in enumerate(TYP):
        a = fig.add_axes([0.005 + j * 0.199, 0.53, 0.19, 0.40]); axo(a, t)
        a.set_title(NAME[t], fontsize=7.2, loc="center", pad=1)
    for j, t in enumerate(TYP):
        if j < 3:
            a = fig.add_axes([0.02 + j * 0.33, 0.27, 0.30, 0.21])
        else:
            a = fig.add_axes([0.185 + (j - 3) * 0.33, 0.02, 0.30, 0.21])
        plan(a, t)
        dw = sum(l.d for l in {e.name: e for e in boq.typologies()[t]}["wall"].layers)
        a.text(-0.4, W + 0.25, NAME[t], fontsize=6.6, weight="bold", va="bottom")
        a.text(L + 0.4, W + 0.25, f"wall {dw*1000:.0f} mm", fontsize=6.3, va="bottom", ha="right", color=GREY)
    fig.text(0.005, 0.965, "a", weight="bold", fontsize=9); fig.text(0.005, 0.50, "b", weight="bold", fontsize=9)
    # scale bar
    sb = fig.add_axes([0.86, 0.05, 0.12, 0.05]); sb.set_xlim(0, 2.2); sb.set_ylim(0, 1); sb.axis("off")
    for k in range(2):
        sb.add_patch(Rectangle((k, 0.55), 1, 0.15, fc=INK if k == 0 else "white", ec=INK, lw=0.5))
    sb.text(0, 0.2, "0", fontsize=6, ha="center"); sb.text(1, 0.2, "1", fontsize=6, ha="center"); sb.text(2, 0.2, "2 m", fontsize=6, ha="center")
    for ext in ("png", "pdf"):
        fig.savefig(ROOT / "figures" / f"fig_architecture.{ext}", dpi=600)
    print("saved")


if __name__ == "__main__":
    main()
