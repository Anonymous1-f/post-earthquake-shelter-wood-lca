"""Parametric bill of quantities, U-values and stored biogenic CO2 for the five typologies.

Material properties are typical design values (EN ISO 10456 type tables) used for
dimensioning only; in the life cycle model densities are replaced by the values
declared in the selected ÖKOBAUDAT datasets. Items marked ASSUMED are to be
confirmed with field data or the AFAD technical specification.
"""
from dataclasses import dataclass, field
import pandas as pd

# ------------------------------------------------------------------ geometry (ASSUMED)
L, B, HC = 7.0, 3.0, 2.6               # plan length, width, clear height (m)
DOOR = (0.9, 2.1)                      # one door
WINDOWS = [(1.0, 1.0), (1.0, 1.0)]     # two windows
AF = L * B                             # floor area, 21 m2
V = AF * HC                            # internal volume
PERIM = 2 * (L + B)
A_OPEN = DOOR[0] * DOOR[1] + sum(w * h for w, h in WINDOWS)
A_WALL = PERIM * HC - A_OPEN
A_ROOF = AF
A_FLOOR = AF
U_WINDOW, U_DOOR = 2.8, 2.0            # same openings in all typologies (ASSUMED)

# ------------------------------------------------------------------ materials
# key: (lambda W/mK, density kg/m3, is_wood, product group for FAOSTAT scaling)
MAT = {
    "steel":           (50.0, 7850, False, None),
    "pur":             (0.024, 40, False, None),
    "mineral_wool":    (0.035, 30, False, None),
    "wood_fibre":      (0.040, 150, True, "fibreboard_insulation"),
    "sawn_c24":        (0.13, 420, True, "sawnwood"),
    "glulam":          (0.13, 470, True, "glulam"),
    "clt":             (0.13, 470, True, "clt"),
    "osb":             (0.13, 600, True, "osb"),
    "particleboard":   (0.14, 650, True, "particleboard"),
    "mdf":             (0.14, 750, True, "mdf"),
    "cement_board":    (0.23, 1250, False, None),
    "pvc_floor":       (0.17, 1400, False, None),
    "linoleum":        (0.17, 1200, False, None),
    "epdm":            (0.25, 1150, False, None),
    "timber_cladding": (0.13, 450, True, "sawnwood"),
}
RSI_WALL, RSI_ROOF, RSI_FLOOR, RSE, RSE_VENT = 0.13, 0.10, 0.17, 0.04, 0.13

# switches used only by src/sensitivity.py (defaults reproduce the main analysis)
STEEL_FRAME_KG = 1500.0      # steel frame of the container floor (ASSUMED)
SHEATHING = "osb"            # board used for sheathing in T1, T3, T4; "particleboard" tests the OSB bottleneck


@dataclass
class Layer:
    mat: str
    d: float                      # thickness (m) or equivalent thickness for framing
    frame: bool = False           # belongs to framing path only


@dataclass
class Element:
    name: str
    area: float
    rsi: float
    layers: list
    frame_frac: float = 0.0       # area fraction of framing path
    frame_mat: str = ""
    frame_depth: float = 0.0
    ventilated: bool = False      # outer layer behind ventilated cavity (ignored in U)
    extra: dict = field(default_factory=dict)   # point masses kg {mat: kg}


def u_value(e: Element) -> float:
    rse = RSE_VENT if e.ventilated else RSE
    layers = [l for l in e.layers if not (e.ventilated and l is e.layers[-1])]
    r_cav = e.rsi + rse + sum(l.d / MAT[l.mat][0] for l in layers)
    if e.frame_frac <= 0:
        return 1 / r_cav
    # framing path: insulation layer replaced by framing member
    r_frm = e.rsi + rse
    for l in layers:
        if MAT[l.mat][0] < 0.06 and abs(l.d - e.frame_depth) < 1e-6:
            r_frm += e.frame_depth / MAT[e.frame_mat][0]
        else:
            r_frm += l.d / MAT[l.mat][0]
    return e.frame_frac / r_frm + (1 - e.frame_frac) / r_cav


def element_quantities(e: Element) -> dict:
    """Volumes (m3) by material for one element, framing included."""
    q = {}
    for l in e.layers:
        share = (1 - e.frame_frac) if (e.frame_frac and abs(l.d - e.frame_depth) < 1e-6 and MAT[l.mat][0] < 0.06) else 1.0
        q[l.mat] = q.get(l.mat, 0) + e.area * l.d * share
    if e.frame_frac:
        q[e.frame_mat] = q.get(e.frame_mat, 0) + e.area * e.frame_frac * e.frame_depth
    for m, kg in e.extra.items():
        q[m] = q.get(m, 0) + kg / MAT[m][1]
    return q


# ------------------------------------------------------------------ typologies
def typologies() -> dict:
    sandwich = [Layer("steel", 0.0005), Layer("pur", 0.05), Layer("steel", 0.0005)]       # ASSUMED core
    sandwich_roof = [Layer("steel", 0.0005), Layer("pur", 0.06), Layer("steel", 0.0005)]   # ASSUMED
    steel_frame_kg = STEEL_FRAME_KG
    T = {}
    T["T0"] = [
        Element("wall", A_WALL, RSI_WALL, sandwich),
        Element("roof", A_ROOF, RSI_ROOF, sandwich_roof),
        Element("floor", A_FLOOR, RSI_FLOOR, [Layer("pvc_floor", 0.002), Layer("cement_board", 0.018),
                                               Layer("mineral_wool", 0.05)], extra={"steel": steel_frame_kg}),
    ]
    T["T1"] = [
        Element("wall", A_WALL, RSI_WALL, [Layer("osb", 0.012), Layer("mineral_wool", 0.095), Layer("osb", 0.012)],
                frame_frac=0.13, frame_mat="sawn_c24", frame_depth=0.095),
        Element("roof", A_ROOF, RSI_ROOF, [Layer("osb", 0.018), Layer("mineral_wool", 0.12), Layer("osb", 0.012),
                                           Layer("epdm", 0.0015)], frame_frac=0.10, frame_mat="sawn_c24", frame_depth=0.12),
        Element("floor", A_FLOOR, RSI_FLOOR, [Layer("linoleum", 0.0025), Layer("osb", 0.018), Layer("mineral_wool", 0.12),
                                               Layer("osb", 0.012)], frame_frac=0.10, frame_mat="sawn_c24", frame_depth=0.12),
    ]
    T["T2"] = [
        Element("wall", A_WALL, RSI_WALL, [Layer("clt", 0.08), Layer("wood_fibre", 0.06), Layer("timber_cladding", 0.019)],
                ventilated=True),
        Element("roof", A_ROOF, RSI_ROOF, [Layer("clt", 0.10), Layer("wood_fibre", 0.08), Layer("epdm", 0.0015)]),
        Element("floor", A_FLOOR, RSI_FLOOR, [Layer("linoleum", 0.0025), Layer("clt", 0.10), Layer("wood_fibre", 0.04)]),
    ]
    post_beam_frac = 0.15     # posts every 1.5 m plus top and bottom beams, 120 x 120 mm
    T["T3"] = [
        Element("wall", A_WALL, RSI_WALL, [Layer("osb", 0.015), Layer("wood_fibre", 0.10), Layer("osb", 0.015)],
                frame_frac=post_beam_frac, frame_mat="glulam", frame_depth=0.10,
                extra={"glulam": 0.12 * 0.12 * 0.02 * PERIM * HC * 470}),   # posts project beyond infill
        Element("roof", A_ROOF, RSI_ROOF, [Layer("osb", 0.018), Layer("wood_fibre", 0.12), Layer("osb", 0.012),
                                           Layer("epdm", 0.0015)], frame_frac=0.10, frame_mat="glulam", frame_depth=0.12),
        Element("floor", A_FLOOR, RSI_FLOOR, [Layer("linoleum", 0.0025), Layer("osb", 0.018), Layer("wood_fibre", 0.12),
                                               Layer("osb", 0.012)], frame_frac=0.10, frame_mat="glulam", frame_depth=0.12),
    ]
    T["T4"] = [
        Element("wall", A_WALL, RSI_WALL, sandwich, extra={"steel": 4 * HC * 25.0}),   # steel corner posts, 25 kg/m ASSUMED
        Element("roof", A_ROOF, RSI_ROOF, sandwich_roof),
        Element("floor", A_FLOOR, RSI_FLOOR, [Layer("pvc_floor", 0.002), Layer("osb", 0.018), Layer("mineral_wool", 0.12),
                                               Layer("osb", 0.012)], frame_frac=0.12, frame_mat="glulam", frame_depth=0.12),
    ]
    if SHEATHING != "osb":
        for els in T.values():
            for e in els:
                for l in e.layers:
                    if l.mat == "osb":
                        l.mat = SHEATHING
    return T


def fitout() -> dict:
    """Interior fit-out (identical for all typologies), m3 by material. ASSUMED inventory."""
    pb = 0.018
    panels = {
        "wardrobe x2 (1.0 x 0.6 x 2.0 m)": 2 * (2 * 0.6 * 2.0 + 2 * 1.0 * 0.6 + 1.0 * 2.0 + 2 * 0.95 * 0.58),
        "beds x2 (0.9 x 2.0 m, frame and base)": 2 * (0.9 * 2.0 + 2 * 2.0 * 0.3 + 2 * 0.9 * 0.3),
        "kitchen base unit 1.6 m": 1.6 * 0.6 * 2 + 3 * 0.6 * 0.85 + 1.6 * 0.85,
        "table and shelving": 1.2 * 0.8 + 3 * 1.0 * 0.3,
    }
    a_pb = sum(panels.values())
    a_mdf = 2 * 1.0 * 2.0 + 1.6 * 0.75          # wardrobe doors and kitchen fronts
    return {"particleboard": a_pb * pb, "mdf": a_mdf * 0.016}, panels


def summarise() -> pd.DataFrame:
    T = typologies()
    fo, _ = fitout()
    rows = []
    for t, els in T.items():
        q = {}
        for e in els:
            for m, v in element_quantities(e).items():
                q[m] = q.get(m, 0) + v
        # cutting waste on boards and panels, 5%
        q = {m: v * (1.05 if MAT[m][2] or m in ("pur", "mineral_wool") else 1.0) for m, v in q.items()}
        u = {e.name: u_value(e) for e in els}
        H = (sum(u_value(e) * e.area for e in els) + U_DOOR * DOOR[0] * DOOR[1]
             + U_WINDOW * sum(w * h for w, h in WINDOWS))
        qt = dict(q)
        for m, v in fo.items():
            qt[m] = qt.get(m, 0) + v
        wood_v = sum(v for m, v in qt.items() if MAT[m][2])
        mass = sum(v * MAT[m][1] for m, v in qt.items())
        steel = qt.get("steel", 0) * MAT["steel"][1]
        co2 = stored_co2(qt)
        rows.append(dict(typology=t, U_wall=u["wall"], U_roof=u["roof"], U_floor=u["floor"],
                         HT_W_per_K=H, mass_kg=mass, steel_kg=steel, wood_m3=wood_v,
                         wood_m3_shell=sum(v for m, v in q.items() if MAT[m][2]), stored_CO2_kg=co2))
    return pd.DataFrame(rows).set_index("typology")


def quantities(t: str, with_fitout=True) -> dict:
    q = {}
    for e in typologies()[t]:
        for m, v in element_quantities(e).items():
            q[m] = q.get(m, 0) + v
    q = {m: v * (1.05 if MAT[m][2] or m in ("pur", "mineral_wool") else 1.0) for m, v in q.items()}
    if with_fitout:
        for m, v in fitout()[0].items():
            q[m] = q.get(m, 0) + v
    return q


def stored_co2(q: dict, moisture=12.0, cf=0.5) -> float:
    """EN 16449: P_CO2 = 44/12 * cf * rho_w * V_w / (1 + w/100). Resin share of panels ignored here."""
    return sum(44 / 12 * cf * MAT[m][1] * v / (1 + moisture / 100) for m, v in q.items() if MAT[m][2])


if __name__ == "__main__":
    pd.set_option("display.width", 160)
    df = summarise()
    print(df.round(3))
    ref = df.loc["T0", "U_wall"]
    print("\nwall U relative to T0:", (df["U_wall"] / ref).round(3).to_dict())
    for t in ["T0", "T1", "T2", "T3", "T4"]:
        print(t, {m: round(v, 3) for m, v in quantities(t).items()})
