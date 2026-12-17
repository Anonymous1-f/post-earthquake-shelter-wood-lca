"""Download the open data used in the study into data/raw/.

Run on a computer with normal internet access (Python 3.9+, standard library only):
    python download_data.py
Automatic:  NASA POWER daily temperature (Antakya, Muğla, Bolu, Balıkesir), USGS earthquake
            catalogue, FAOSTAT Forestry bulk file.
Manual:     ÖKOBAUDAT CSV, OGM forestry statistics, AFAD Strategic Plan (instructions printed).
Finally runs src/check_inputs.py to report what is present.
"""
import subprocess, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw"

SITES = {"antakya": (36.20, 36.16), "mugla": (37.22, 28.36),
         "bolu": (40.73, 31.61), "balikesir": (39.65, 27.89)}
START, END = "20050101", "20241231"
POWER = ("https://power.larc.nasa.gov/api/temporal/daily/point?parameters=T2M&community=RE"
         "&longitude={lon}&latitude={lat}&start={start}&end={end}&format=CSV")
USGS = ("https://earthquake.usgs.gov/fdsnws/event/1/query?format=csv&starttime=1900-01-01"
        "&endtime=2026-12-31&minmagnitude=5&minlatitude=35.5&maxlatitude=42.7"
        "&minlongitude=25.5&maxlongitude=45&orderby=time-asc")
FAOSTAT = "https://bulks-faostat.fao.org/production/Forestry_E_All_Data_(Normalized).zip"

MANUAL = f"""
---------------------------------------------------------------------------
Manual downloads (save into the folders shown):

1) ÖKOBAUDAT  ->  {RAW / 'oekobaudat'}
   https://www.oekobaudat.de/en/service/downloads.html
   Download the CSV file of the latest database release (not the ILCD/XML archive).
   If it comes as a ZIP, unzip it so that the .csv file sits in the folder.

2) OGM forestry statistics  ->  {RAW / 'ogm'}
   https://www.ogm.gov.tr/tr/e-kutuphane/resmi-istatistikler
   Download the 2025 table files. The file "03 ORMANLARIN ÜRETİM KAPASİTESİ VE
   FONKSİYONLARI" is a ZIP archive named *.zip.xls; extract it into a folder
   {RAW / 'ogm'}/x_2025 - 03 ORMANLARIN ÜRETİM KAPASİTESİ VE FONKSİYONLARI/ . Table 3.2
   (industrial roundwood by province) is used for the province screening.

3) Natural Earth admin-1 provinces: data/raw/geo/turkiye_provinces_ne10m.geojson is
   included in the repository (Natural Earth, public domain).

4) AFAD Strategic Plan 2024-2028 (PDF)  ->  {RAW / 'afad'}
   From the AFAD website (Kurumsal > Stratejik Plan). Used only for the official
   number of containers and container cities.
---------------------------------------------------------------------------
"""


def fetch(url, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 1000:
        print(f"[skip] {dest.name} already present")
        return True
    print(f"[get ] {url}")
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "shelter-lca/1.0"})
        with urllib.request.urlopen(req, timeout=300) as r, open(dest, "wb") as f:
            while chunk := r.read(1 << 20):
                f.write(chunk)
        print(f"[ ok ] {dest.relative_to(ROOT)} ({dest.stat().st_size / 1e6:.1f} MB)")
        return True
    except Exception as e:
        print(f"[FAIL] {e}\n       Download it in the browser and save it as {dest}")
        dest.unlink(missing_ok=True)
        return False


def main():
    for site, (lat, lon) in SITES.items():
        fetch(POWER.format(lat=lat, lon=lon, start=START, end=END),
              RAW / "climate" / f"nasa_power_t2m_daily_{site}_{START[:4]}_{END[:4]}.csv")
    fetch(USGS, RAW / "seismic" / "usgs_comcat_M5_turkiye_1900_2026.csv")
    fetch(FAOSTAT, RAW / "faostat" / "Forestry_E_All_Data_(Normalized).zip")
    print(MANUAL)
    subprocess.run([sys.executable, str(ROOT / "src" / "check_inputs.py")])


if __name__ == "__main__":
    main()
