"""Province screening for scenario S2 (Section 2.9).

Two open indicators are computed for the 81 provinces of Türkiye:
  wood      mean annual industrial roundwood production 2021-2025 (OGM, 2025, table 3.2); provinces
            absent from the table are taken as zero;
  seismic   number of earthquakes of M >= 6.0 within 100 km of the province centroid, 1900-2026
            (USGS ComCat; used as a historical exposure indicator, not as a hazard estimate).
Provinces are ranked on both indicators and the ranks are added (main specification). To test whether
the choice depends on the settings, the ranking is repeated for 18 specifications (radius 50/100/150 km,
magnitude threshold 5.5/6.0/6.5, catalogue start 1900/1950). A province becomes a hub if it is among the
five best in more than half (at least 10 of 18) of the specifications.

python src/screening.py
"""
import glob, re, json
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, OUT = ROOT / "data" / "raw", ROOT / "data" / "processed"
OGM_YEARS = range(2021, 2026)
TR_TOTAL = "TR"
_TR = str.maketrans("çğıöşüÇĞİÖŞÜâîû", "cgiosuCGIOSUaiu")
ALIAS = {"kmaras": "kahramanmaras", "kinkkale": "kirikkale", "zinguldak": "zonguldak", "afyon": "afyonkarahisar"}


def norm(s):
    k = re.sub(r"[^a-z]", "", str(s).translate(_TR).lower())
    return ALIAS.get(k, k)


def ogm_all():
    """Province production from OGM table 3.2 (NUTS-3 rows), in m3 per year."""
    f = glob.glob(str(RAW / "ogm" / "x_*" / "*" / "*3.2 *"))[0]
    df = pd.read_excel(f, sheet_name=0, header=None)
    hdr = df.iloc[6]
    tot = {int(hdr[c]): c for c in range(2, 16)}
    logs = {int(hdr[c]): c for c in range(17, 31)}
    rows = df[df[0].astype(str).str.match(r"^TR\d{3}$|^TR$")]
    num = lambda r, cols: pd.to_numeric(r[[cols[y] for y in OGM_YEARS]].astype(str).str.replace(" ", ""), errors="coerce").mean()
    out = pd.DataFrame({"code": rows[0].values, "province": rows[1].values,
                        "industrial_roundwood": [num(r, tot) for _, r in rows.iterrows()],
                        "logs": [num(r, logs) for _, r in rows.iterrows()]})
    out["key"] = out.province.map(norm)
    return out


def centroids():
    g = json.load(open(RAW / "geo" / "turkiye_provinces_ne10m.geojson"))
    rows = []
    for f in g["features"]:
        p, geom = f["properties"], f["geometry"]
        polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
        ring = np.array(max(polys, key=lambda pl: len(pl[0]))[0])
        x, y = ring[:, 0], ring[:, 1]
        a = x[:-1] * y[1:] - x[1:] * y[:-1]
        A = a.sum() / 2
        rows.append(dict(plate=p["iso_3166_2"], name_ne=p["name"], key=norm(p["name"]),
                         lon=((x[:-1] + x[1:]) * a).sum() / (6 * A), lat=((y[:-1] + y[1:]) * a).sum() / (6 * A)))
    return pd.DataFrame(rows)


def hav(lat1, lon1, lat2, lon2):
    p = np.pi / 180
    a = np.sin((lat2 - lat1) * p / 2) ** 2 + np.cos(lat1 * p) * np.cos(lat2 * p) * np.sin((lon2 - lon1) * p / 2) ** 2
    return 12742 * np.arcsin(np.sqrt(a))


def count(cent, eq, radius, mmin, since):
    e = eq[(eq.mag >= mmin) & (eq.year >= since)]
    return np.array([(hav(r.lat, r.lon, e.latitude.values, e.longitude.values) <= radius).sum() for r in cent.itertuples()])


def main():
    og = ogm_all()
    nat = og[og.code == TR_TOTAL].iloc[0]
    og = og[og.code != TR_TOTAL]
    og.drop(columns="key").to_csv(OUT / "ogm_province_production.csv", index=False)
    cent = centroids()
    eq = pd.read_csv(RAW / "seismic" / "usgs_comcat_M5_turkiye_1900_2026.csv", usecols=["time", "latitude", "longitude", "mag"])
    eq["year"] = pd.to_datetime(eq.time, utc=True).dt.year
    t = cent.merge(og[["key", "province", "industrial_roundwood", "logs"]], on="key", how="left")
    t[["industrial_roundwood", "logs"]] = t[["industrial_roundwood", "logs"]].fillna(0.0)
    t["share_pct"] = 100 * t.industrial_roundwood / nat.industrial_roundwood
    for m in (5.5, 6.0, 7.0):
        t[f"n_M{m:.1f}".replace(".", "")] = count(cent, eq, 100, m, 1900)
    t["rank_wood"] = t.industrial_roundwood.rank(ascending=False, method="average")
    t["rank_seismic"] = t["n_M60"].rank(ascending=False, method="average")
    t["rank_sum"] = t.rank_wood + t.rank_seismic
    # robustness over 18 specifications
    top5 = {}
    for R in (50, 100, 150):
        for M in (5.5, 6.0, 6.5):
            for since in (1900, 1950):
                n = count(cent, eq, R, M, since)
                s = t.industrial_roundwood.rank(ascending=False) + pd.Series(n).rank(ascending=False)
                for k in t.assign(s=s.values).sort_values("s").key.head(5):
                    top5[k] = top5.get(k, 0) + 1
    t["top5_count_of_18"] = t.key.map(top5).fillna(0).astype(int)
    t["hub"] = t.top5_count_of_18 > 9      # more than half of the 18 specifications
    t = t.sort_values("rank_sum")
    t.drop(columns="key").to_csv(OUT / "province_screening.csv", index=False)
    pd.set_option("display.width", 200)
    print(t[["plate", "name_ne", "province", "n_M60", "industrial_roundwood", "share_pct", "rank_wood", "rank_seismic",
             "rank_sum", "top5_count_of_18", "hub"]].head(12).round(2).to_string(index=False))
    print("hubs:", t[t.hub].province.tolist())


if __name__ == "__main__":
    main()
