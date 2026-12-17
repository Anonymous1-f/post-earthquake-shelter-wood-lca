"""Check that the raw open-data files needed for the analysis are present.

Usage:  python src/check_inputs.py
Each entry lists the folder under data/raw/, a filename pattern and what the
file is used for. The script reports what is found and what is still missing.
"""
from pathlib import Path
import glob

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"

REQUIRED = [
    ("oekobaudat", "*.csv",
     "ÖKOBAUDAT generic datasets (GWP-total, GWP-biogenic, modules A1-A3, C3, C4, D)"),
    ("faostat", "Forestry_E_All_Data*",
     "FAOSTAT Forestry Production and Trade, Türkiye: sawnwood, OSB, particleboard, MDF"),
    ("ogm", "*.xls*",
     "OGM forestry statistics: industrial roundwood production (table 3.2, by province)"),
    ("climate", "*antakya*.csv",
     "Daily 2 m air temperature, Antakya (36.20 N, 36.16 E) for heating/cooling degree-days"),
    ("climate", "*mugla*.csv",
     "Daily 2 m air temperature, Muğla (37.22 N, 28.36 E) for heating/cooling degree-days"),
    ("climate", "*bolu*.csv",
     "Daily 2 m air temperature, Bolu (40.73 N, 31.61 E) for heating/cooling degree-days"),
    ("climate", "*balikesir*.csv",
     "Daily 2 m air temperature, Balıkesir (39.65 N, 27.89 E) for heating/cooling degree-days"),
    ("seismic", "usgs_comcat*.csv",
     "USGS ComCat earthquake catalogue, M >= 5, 1900-2026 (province screening)"),
    ("geo", "turkiye_provinces_ne10m.geojson",
     "Natural Earth admin-1 provinces of Türkiye (province screening, maps)"),
    ("afad", "*.pdf",
     "Official AFAD source for container numbers (e.g. Strategic Plan 2024-2028)"),
]


def main() -> int:
    missing = 0
    for folder, pattern, use in REQUIRED:
        hits = sorted(glob.glob(str(RAW / folder / pattern), recursive=False))
        hits += sorted(glob.glob(str(RAW / folder / pattern.upper())))
        status = "OK     " if hits else "MISSING"
        if not hits:
            missing += 1
        print(f"[{status}] data/raw/{folder}/{pattern:<24} {use}")
        for h in sorted(set(hits)):
            print(f"           -> {Path(h).name}")
    print(f"\n{len(REQUIRED) - missing}/{len(REQUIRED)} inputs present.")
    return 1 if missing else 0


if __name__ == "__main__":
    raise SystemExit(main())
