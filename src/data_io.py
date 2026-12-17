"""Loaders for the open datasets. Column detection is tolerant because export
formats change between releases; check the printed diagnostics after the first run."""
import re
from pathlib import Path
import numpy as np
import pandas as pd

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"


def _read_csv_any(path, **kw):
    for enc in ("utf-8-sig", "cp1252", "latin-1"):
        for sep in (";", ",", "\t"):
            try:
                df = pd.read_csv(path, sep=sep, encoding=enc, low_memory=False, **kw)
                if df.shape[1] > 3:
                    return df
            except Exception:
                continue
    raise ValueError(f"cannot parse {path}")


def _col(df, *patterns, required=True):
    for p in patterns:
        for c in df.columns:
            if re.search(p, str(c), flags=re.I):
                return c
    if required:
        raise KeyError(f"no column matching {patterns}; columns: {list(df.columns)[:60]}")
    return None


# ------------------------------------------------------------------ ÖKOBAUDAT
# Search patterns per model material (German and English dataset names).
# These are first drafts: refine them after inspecting the real file (see report_matches).
PATTERNS = {
    "steel":         r"(stahlblech|baustahl|stahlprofil|steel sheet|structural steel|cold.?formed)",
    "pur":           r"(PUR|PIR|polyurethan).*(sandwich|dämm|insulation|hartschaum)",
    "mineral_wool":  r"(mineralwolle|glaswolle|steinwolle|mineral wool|glass wool|stone wool)",
    "wood_fibre":    r"(holzfaserdämm|wood fibre insulation|holzfaser.*platte)",
    "sawn_c24":      r"(konstruktionsvollholz|schnittholz nadelholz|bauschnittholz|sawn timber|solid structural timber)",
    "glulam":        r"(brettschichtholz|glued laminated|glulam)",
    "clt":           r"(brettsperrholz|cross.?laminated|CLT)",
    "osb":           r"(OSB)",
    "particleboard": r"(spanplatte|particle ?board)",
    "mdf":           r"(MDF|mitteldichte faserplatte)",
    "cement_board":  r"(zementgebundene|cement.?bonded)",
    "pvc_floor":     r"(PVC.*(boden|floor))",
    "linoleum":      r"(linoleum)",
    "epdm":          r"(EPDM)",
    "timber_cladding": r"(schnittholz nadelholz|bauschnittholz|sawn timber|fassadenschalung)",
    "truck":         r"(lkw|lorry|truck).*(diesel|euro|transport)",
}


def load_oekobaudat(path=None) -> pd.DataFrame:
    path = path or sorted((RAW / "oekobaudat").glob("*.csv"))[0]
    df = _read_csv_any(path)
    c = dict(
        uuid=_col(df, r"^UUID$"),
        name_de=_col(df, r"Name \(de\)", r"^Name$"),
        name_en=_col(df, r"Name \(en\)", required=False),
        typ=_col(df, r"^Typ", r"type", required=False),
        unit=_col(df, r"Bezugseinheit", r"reference unit", r"declared unit"),
        refsize=_col(df, r"Bezugsgr", r"reference size", required=False),
        rho=_col(df, r"Rohdichte", r"gross density", r"density", required=False),
        area_w=_col(df, r"Flaechengewicht", r"area weight", required=False),
        conf=_col(df, r"Konformit", r"conformity", required=False),
        category=_col(df, r"Kategorie \(en\)", r"category", required=False),
        scen=_col(df, r"^Szenario$", r"scenario", required=False),
        conv=_col(df, r"Umrechnungsfaktor|Umrechungsfaktor", r"conversion factor", required=False),
        module=_col(df, r"^Modul", r"module"),
        gwp_tot=_col(df, r"GWPtotal", r"GWP.?total", r"^GWP$"),
        gwp_fos=_col(df, r"GWPfossil", r"GWP.?fossil", required=False),
        gwp_bio=_col(df, r"GWPbiogenic", r"GWP.?biogen", required=False),
    )
    out = pd.DataFrame({k: df[v] for k, v in c.items() if v is not None})
    for k in ("gwp_tot", "gwp_fos", "gwp_bio", "rho", "conv", "refsize", "area_w"):
        if k in out:
            out[k] = pd.to_numeric(out[k].astype(str).str.replace(",", "."), errors="coerce")
    out["module"] = out["module"].astype(str).str.replace(" ", "").str.upper()
    out["name"] = out["name_de"].astype(str) + " | " + out.get("name_en", "").astype(str)
    print(f"ÖKOBAUDAT: {out['uuid'].nunique()} datasets, columns mapped: { {k: v for k, v in c.items() if v} }")
    return out


def candidates(okb: pd.DataFrame, material: str, typ_filter=r"generic|generisch|average|durchschnitt|representative|repräsentativ") -> pd.DataFrame:
    """One row per matching dataset with GWP per declared unit and module."""
    pat = PATTERNS[material]
    m = okb["name"].str.contains(pat, case=False, regex=True, na=False)
    if typ_filter and "typ" in okb:
        g = okb["typ"].astype(str).str.contains(typ_filter, case=False, regex=True)
        if (m & g).any():
            m &= g
    sub = okb[m]
    piv = sub.pivot_table(index=["uuid", "name", "unit"], columns="module",
                          values=[c for c in ("gwp_tot", "gwp_fos", "gwp_bio") if c in sub], aggfunc="first")
    piv.columns = [f"{a}_{b}" for a, b in piv.columns]
    meta = sub.groupby("uuid")[[c for c in ("rho", "conv", "refsize") if c in sub]].first()
    return piv.reset_index().merge(meta, left_on="uuid", right_index=True, how="left")


def report_matches(okb, path=RAW.parent / "processed" / "oekobaudat_matches.csv"):
    rows = []
    for mat in PATTERNS:
        cand = candidates(okb, mat)
        cand.insert(0, "material", mat)
        rows.append(cand)
        print(f"{mat:16s} {len(cand):3d} candidate datasets")
    allc = pd.concat(rows, ignore_index=True)
    allc.to_csv(path, index=False)
    return allc


# ------------------------------------------------------------------ NASA POWER
def load_power(site: str) -> pd.DataFrame:
    path = sorted((RAW / "climate").glob(f"*{site.lower()}*.csv"))[0]
    lines = Path(path).read_text(encoding="utf-8", errors="ignore").splitlines()
    start = next((i + 1 for i, l in enumerate(lines) if "-END HEADER-" in l), 0)
    df = pd.read_csv(path, skiprows=start)
    df.columns = [c.strip().upper() for c in df.columns]
    if "DOY" in df:
        date = pd.to_datetime(df["YEAR"].astype(str), format="%Y") + pd.to_timedelta(df["DOY"] - 1, unit="D")
    else:
        date = pd.to_datetime(dict(year=df["YEAR"], month=df["MO"], day=df["DY"]))
    t = df["T2M"].replace(-999, np.nan)
    return pd.DataFrame({"date": date, "t2m": t}).dropna()


def degree_days(daily: pd.DataFrame) -> pd.DataFrame:
    """Eurostat definitions: HDD = 18 - Tm if Tm <= 15 °C; CDD = Tm - 21 if Tm >= 24 °C."""
    t = daily["t2m"]
    d = daily.assign(hdd=np.where(t <= 15, 18 - t, 0.0), cdd=np.where(t >= 24, t - 21, 0.0),
                     year=daily["date"].dt.year)
    yr = d.groupby("year")[["hdd", "cdd"]].sum()
    n = d.groupby("year").size()
    return yr[n >= 360]


# ------------------------------------------------------------------ FAOSTAT
FAO_ITEMS = {
    "sawnwood": r"^Sawnwood, coniferous$|^Sawnwood$",
    "osb": r"Oriented strand board",
    "particleboard": r"^Particle board$",
    "mdf": r"MDF|Medium/high density fibreboard",
    "fibreboard_insulation": r"Other fibreboard",
    "industrial_roundwood": r"^Industrial roundwood$",
}


def load_faostat(country="Türkiye", years=range(2019, 2024)) -> pd.DataFrame:
    folder = RAW / "faostat"
    zips = sorted(folder.glob("Forestry_E_All_Data*.zip"))
    if zips:
        import zipfile
        z = zipfile.ZipFile(zips[0])
        name = [n for n in z.namelist() if n.endswith(".csv") and "Normalized" in n or n.endswith("All_Data_(Normalized).csv")]
        name = name or [n for n in z.namelist() if n.endswith(".csv") and "Flag" not in n]
        df = pd.read_csv(z.open(name[0]), encoding="latin-1", low_memory=False)
    else:
        df = _read_csv_any(sorted(folder.glob("Forestry_E_All_Data*.csv"))[0])
    df = df[df["Area"].str.contains(r"T(ü|u)rk", regex=True, na=False)]
    df = df[(df["Element"] == "Production") & df["Year"].isin(list(years))]
    out = {}
    for key, pat in FAO_ITEMS.items():
        s = df[df["Item"].str.contains(pat, regex=True, na=False)]
        out[key] = dict(mean=s.groupby("Year")["Value"].sum().mean(), unit=s["Unit"].iloc[0] if len(s) else None,
                        items="; ".join(sorted(s["Item"].unique())))
    return pd.DataFrame(out).T


# ------------------------------------------------------------------ curated candidate sets
GOOD_TYPES = ("generic dataset", "average dataset", "representative dataset")
CURATED = {
    # material: (regex on English name, extra allowed types)
    "steel": (r"^Structural Steel: Sections and merchant bars|^Hot-dip galvanized Structural Steel|^Steel sheet hot dip galvanized"
              r"|^Steel sheet \(20|^Steel sheet \(0\.3-30mm\)|^Galvanized steel profile|^Profiled sheets made of steel"
              r"|^PregyMetal - Z100", ()),
    "pur": (r"^PUR rigid foam$|^PU thermal insulation boards made of block foam", ()),
    "mineral_wool": (r"^Mineral wool \((facade|pitched roof|partition walls|floor|flat roof) insulation\)"
                     r"|^Mineral wool insulation \((low|medium) bulk density range\)", ()),
    "wood_fibre": (r"Wood fiber insulation - dry process|^Wood fibre board \(wet process\)|wood fiber insulation board", ()),
    "sawn_c24": (r"^KVH structural timber|^Solid construction timber \(generic|^Structural finger jointed solid timber$"
                 r"|^Rubner Sawn Timber|^EGGER sawn timber", ()),
    "timber_cladding": (r"^Solid construction timber \(generic|^Rubner Sawn Timber|^EGGER sawn timber", ()),
    "glulam": (r"^Glued laminated timber|^Laminated timber planks", ()),
    "clt": (r"cross.?laminated timber", ()),
    "osb": (r"Oriented Strand Board|^EGGER OSB", ("specific dataset",)),
    "particleboard": (r"^Particle board - (raw|melamine coated) \(German average\)|^Chipboard \(generic\)"
                      r"|^Eurospan Raw Chipboard|^Particleboard \(raw\)", ()),
    "mdf": (r"^Medium density fibreboard \(German average\)|^Medium Density Fibreboards EGGER|^Unilin Medium Density", ()),
    "cement_board": (r"^Cement bound particle board", ("specific dataset",)),
    "pvc_floor": (r"^PVC floor covering", ()),
    "linoleum": (r"^Linoleum$", ()),
    "epdm": (r"^EPDM roof sheets|^EPDM roofing and sealing membranes", ()),
    "truck": (r"^Truck$|^Truck-trailer$", ()),
}
C_MODULES = ("C1", "C2", "C3", "C4")


def curated_candidates(okb: pd.DataFrame, densities: dict) -> pd.DataFrame:
    """Per-kg GWP factors for every curated dataset (one row per dataset).
    Values per declared unit are converted with: kg -> 1; m3 -> density; m2 -> area weight or
    conversion factor. Several C3/C4 scenarios of one dataset are averaged."""
    a2 = okb[okb["conf"].astype(str).str.contains("A2", na=False)]
    rows = []
    for mat, (pat, extra) in CURATED.items():
        sel = a2[a2["name_en"].astype(str).str.contains(pat, case=False, regex=True, na=False)
                 & a2["typ"].isin(GOOD_TYPES + tuple(extra))]
        for uuid, g in sel.groupby("uuid"):
            r0 = g.iloc[0]
            unit = str(r0["unit"]).strip().lower(); ref = r0["refsize"] if r0["refsize"] > 0 else 1.0
            if mat == "truck":
                per = 1.0 / ref * 1000          # declared per 1000 kg·km -> per t·km
            elif unit == "kg":
                per = 1.0 / ref
            elif unit == "m3":
                rho = r0["rho"] if pd.notna(r0["rho"]) and r0["rho"] > 0 else densities.get(mat)
                per = 1.0 / (ref * rho)
            elif unit == "qm":
                w = r0["conv"] if pd.notna(r0["conv"]) and r0["conv"] > 0 else r0.get("area_w")
                if not (pd.notna(w) and w > 0):
                    continue
                per = 1.0 / (ref * w)
            else:
                continue
            def mod(col, mods):
                v = g[g["module"].isin(mods)].groupby("module")[col].mean()
                return float(v.sum()) if len(v) else np.nan
            a13 = mod("gwp_fos", ("A1-A3",))
            if np.isnan(a13):
                a13 = mod("gwp_fos", ("A1", "A2", "A3"))
            rho_ds = r0["rho"] if (unit == "m3" and pd.notna(r0["rho"]) and r0["rho"] > 0) else np.nan
            rows.append(dict(material=mat, uuid=uuid, name=r0["name_en"], type=r0["typ"], unit=r0["unit"], rho_ds=rho_ds,
                             a13_fos=(a13 if mat != "truck" else mod("gwp_fos", ("A4",))) * per,
                             a13_bio=mod("gwp_bio", ("A1-A3",)) * per,
                             c_fos=mod("gwp_fos", C_MODULES) * per, c_bio=mod("gwp_bio", C_MODULES) * per,
                             d=mod("gwp_tot", ("D",)) * per, a13_tot=mod("gwp_tot", ("A1-A3",)) * per))
    return pd.DataFrame(rows)


WOOD = ("sawn_c24", "timber_cladding", "glulam", "clt", "osb", "particleboard", "mdf", "wood_fibre")


def quality_control(cand: pd.DataFrame, densities: dict, tol=0.4, bio_range=(-1.9, -1.2)):
    """Exclude datasets whose density or biogenic uptake is inconsistent with the product modelled.
    Wood products: declared density required and within ±40% of the design density; A1-A3
    GWP-biogenic per kg must lie in [-1.9, -1.2] kg CO2e/kg (carbon content of wood, EN 16449).
    Returns (kept, excluded) with an exclusion reason."""
    reason = pd.Series("", index=cand.index)
    for i, r in cand.iterrows():
        if r["material"] in WOOD:
            if not (r["rho_ds"] > 0):
                reason[i] = "no declared density"
            elif abs(r["rho_ds"] / densities[r["material"]] - 1) > tol:
                reason[i] = f"density {r['rho_ds']:.0f} kg/m3 outside ±40% of design value"
            elif not (bio_range[0] <= r["a13_bio"] <= bio_range[1]):
                reason[i] = f"biogenic uptake {r['a13_bio']:.2f} kg CO2e/kg outside physical range"
    cand = cand.assign(excluded=reason)
    num = ["a13_bio", "c_fos", "c_bio", "d"]
    kept = cand[cand.excluded == ""].copy()
    kept[num] = kept[num].fillna(0.0)
    # quantity basis: per m3 using the dataset density for m3-declared products, design density otherwise
    kept["rho_used"] = [r if r > 0 else densities.get(m, np.nan) for r, m in zip(kept["rho_ds"], kept["material"])]
    return kept, cand[cand.excluded != ""]
