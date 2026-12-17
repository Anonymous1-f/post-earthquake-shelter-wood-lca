"""Turkish versions of all article figures for the Journal of the Faculty of Engineering and
Architecture of Gazi University (Gazi Üniversitesi Mühendislik Mimarlık Fakültesi Dergisi).

Journal rules applied: labels in Turkish, Times New Roman, no bold, black text, decimal comma,
no frame, PNG at 300 dpi. The drawing code is reused from make_figures.py, fig1_method_flow.py and
fig_architecture.py unchanged; text is translated as it is set, so layouts are computed with the
Turkish strings. Output: figures/tr/<name>_tr.png

    python src/make_figures_tr.py
"""
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.text as mtext
import matplotlib.figure as mfigure
from matplotlib.font_manager import FontProperties

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
OUT = ROOT / "figures" / "tr"
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(SRC))

import style
style.FONT = "Times New Roman"
style.GREY = "#000000"
style.INK = "#000000"

SCALE = float(__import__("os").environ.get("FIG_TR_SCALE", "1.2"))   # text enlargement

# ------------------------------------------------------------------ translation table
EXACT = {
    "OPEN DATA": "Açık veri", "CALCULATION MODULES": "Hesap modülleri", "SIMULATION": "Benzetim",
    "OUTPUTS": "Çıktılar", "module": "modül", "Wall": "Duvar", "Roof": "Çatı", "Floor": "Döşeme",
    "Year": "Yıl", "Glulam": "Glulam", "Linoleum": "Linolyum",
    "Number of deployments": "Kullanım sayısı", "Occupancy period": "Kullanım süresi",
    "Transport distance": "Taşıma mesafesi", "Thermal conductivity": "Isıl iletkenlik",
    "Air change rate": "Hava değişim oranı", "Heating COP": "Isıtma COP", "Cooling EER": "Soğutma EER",
    "Climate year": "İklim yılı", "Fit-out replacement": "İç donatı yenileme",
    "Envelope replacement": "Kabuk yenileme", "Wood recovery share": "Ahşap geri kazanım payı",
    "Grid emission factor": "Şebeke emisyon faktörü", "Dataset: truck": "Veri seti: kamyon",
    "Dataset: steel": "Veri seti: çelik", "Dataset: mineral wool": "Veri seti: mineral yün",
    "Dataset: wood fibre": "Veri seti: ahşap lifi levha", "Dataset: pur": "Veri seti: PUR",
    "Dataset: osb": "Veri seti: OSB", "Dataset: clt": "Veri seti: CLT", "Dataset: glulam": "Veri seti: glulam",
    "Dataset: sawn c24": "Veri seti: C24 kereste", "Dataset: particleboard": "Veri seti: yonga levha",
    "Dataset: mdf": "Veri seti: MDF", "Dataset: cement board": "Veri seti: çimento bağlı levha",
    "Dataset: pvc floor": "Veri seti: PVC zemin", "Dataset: linoleum": "Veri seti: linolyum",
    "Dataset: epdm": "Veri seti: EPDM", "Dataset: timber cladding": "Veri seti: ahşap kaplama",
}
# substring replacements, longest first
SUB = [
    ("Box: 25th-75th percentile, whisker: 5th-95th, bar: median (value at right)",
     "Kutu: %25–%75, bıyık: %5–%95, çizgi: medyan (değer sağda)"),
    ("GWP-fossil per functional unit (kg CO$_2$e m$^{-2}$ year$^{-1}$, log scale)",
     "Fonksiyonel birim başına GWP-fosil (kg CO$_2$e m$^{-2}$ yıl$^{-1}$, logaritmik ölçek)"),
    ("Total-order Sobol index, S$_T$ (bars: maximum across typologies; lines: 95% bootstrap interval)",
     "Toplam etki Sobol indeksi, S$_T$ (çubuk: tipolojiler arası en büyük değer; çizgi: %95 bootstrap aralığı)"),
    ("Demand of 209 391 units as % of annual production (2020–2024 mean)",
     "209 391 birimin talebi / yıllık üretim (%)"),
    ("Industrial roundwood, 2021–2025 mean (thousand m$^3$ year$^{-1}$)",
     "Endüstriyel odun üretimi, 2021–2025 ort. (bin m$^3$ yıl$^{-1}$)"),
    ("Industrial roundwood\n(thousand m$^3$ year$^{-1}$)", "Endüstriyel odun üretimi\n(bin m$^3$ yıl$^{-1}$)"),
    ("Median GWP-fossil (kg CO$_2$e m$^{-2}$ year$^{-1}$)", "Medyan GWP-fosil (kg CO$_2$e m$^{-2}$ yıl$^{-1}$)"),
    ("S1 Hatay: median by reuse level (grey band: T0, 5th-95th)",
     "S1 Hatay (gri bant: T0, %5–%95)"),
    ("Paired comparison with T0 (lowest of the four scenarios)",
     "T0 ile eşleştirilmiş karşılaştırma (en düşük senaryo)"),
    ("Units per year from hub log output (thousand)", "Yılda karşılanabilecek birim (bin)"),
    ("Probability of lower GWP than T0 (%)", "T0'dan düşük GWP olasılığı (%)"),
    ("Earthquakes M ≥ 6 within 100 km, 1900–2026", "100 km içinde M ≥ 6 deprem sayısı, 1900–2026"),
    ("mm (layers under 4 mm drawn at 4 mm)", "mm"),
    ("geometry and fit-out\n(stated assumptions)", "geometri ve iç donatı\n(belirtilen varsayımlar)"),
    ("wood output, seismicity,\nunits deployed (AFAD)", "odun üretimi, depremsellik,\nkurulan birim (AFAD)"),
    ("10 000 iterations\nper typology\nand scenario", "tipoloji ve senaryo\nbaşına 10 000\nyineleme"),
    ("one year of national\nproduction", "bir yıllık ulusal\nüretim"),
    ("Sobol indices\n(Saltelli sampling)", "Sobol indeksleri\n(Saltelli)"),
    ("daily T2M, four\nprovinces, 2005–2024", "günlük T2M, dört il,\n2005–2024"),
    ("generic EN 15804\ndatasets", "jenerik EN 15804\nveri setleri"),
    ("S1 Hatay 2023\nS2 hub provinces", "S1 Hatay 2023\nS2 merkez iller"),
    ("units deployed\nin 2023", "2023\nkurulumu"),
    ("no domestic\nproduction", "yerli üretim\nyok"),
    ("11 provinces affected in 2023", "2023'te etkilenen 11 il"),
    ("n = 1–4, refurbishment, EoL routes", "n = 1–4, yenileme, ömür sonu"),
    ("A1–A3, A4, C1–C4, D; biogenic C", "A1–A3, A4, C1–C4, D; biyojenik C"),
    ("5 typologies + fit-out module", "5 tipoloji + iç donatı modülü"),
    ("N · v / P, roundwood equivalent", "N · v / P, tomruk eşdeğeri"),
    ("U-values, degree-days, COP/EER", "U-değerleri, derece-gün, COP/EER"),
    ("by typology, 90% interval", "tipolojiye göre, %90 aralık"),
    ("Sawnwood (incl. glulam, CLT)", "Kereste (glulam ve CLT dahil)"),
    ("Wood-fibre insulation board", "Ahşap lifi yalıtım levhası"),
    ("Number of deployments, n", "Kullanım sayısı, n"),
    ("M4 Reuse and end of life", "M4 Yeniden kullanım, ömür sonu"),
    ("Unit specification, AFAD", "Birim tanımı, AFAD"),
    ("Wood supply and storage", "Ahşap tedariki"),
    ("SR, units per year, CO₂", "SR, yıllık birim, CO₂"),
    ("D Beyond system boundary", "D Sistem sınırı dışı"),
    ("T3 Glulam post-and-beam", "T3 Glulam kolon-kiriş"),
    ("T4 Timber–sandwich hybrid", "T4 Ahşap-sandviç hibrit"),
    ("T1 Light timber frame", "T1 Hafif ahşap karkas"),
    ("T3 Glulam post-beam", "T3 Glulam kolon-kiriş"),
    ("T4 Timber-sandwich", "T4 Ahşap-sandviç"),
    ("T0 Steel container", "T0 Çelik konteyner"),
    ("B6 Operational energy", "B6 İşletme enerjisi"),
    ("M2 Inventory mapping", "M2 Envanter eşleştirme"),
    ("M3 Use-phase energy", "M3 Kullanım evresi enerjisi"),
    ("M1 Bill of quantities", "M1 Metraj"),
    ("M5 Supply scaling", "M5 Tedarik ölçekleme"),
    ("Module contributions", "Modül katkıları"),
    ("first- and total-order", "birinci ve toplam etki"),
    ("P(wood < steel) vs n", "P(ahşap < çelik) ve n"),
    ("data source / output", "veri kaynağı / çıktı"),
    ("Cement-bonded board", "Çimento bağlı levha"),
    ("Model assumptions", "Model varsayımları"),
    ("C1-C4 End of life", "C1–C4 Ömür sonu"),
    ("S2 hub provinces", "S2 merkez illeri"),
    ("Reuse break-even", "Başabaş noktası"),
    ("GWP per m²·year", "m²·yıl başına GWP"),
    ("Wood-fibre board", "Ahşap lifi levha"),
    ("Timber cladding", "Ahşap kaplama"),
    ("assumption set", "varsayım"),
    ("living /\nkitchen", "oturma /\nmutfak"),
    ("A1-A3 Product", "A1–A3 Üretim"),
    ("Particleboard", "Yonga levha"),
    ("Mineral wool", "Mineral yün"),
    ("Refurbishment", "Yenileme"),
    ("A4 Transport", "A4 Taşıma"),
    ("Steel-based", "Çelik esaslı"),
    ("Wood-based", "Ahşap esaslı"),
    ("Steel sheet", "Çelik sac"),
    ("C24 timber", "C24 kereste"),
    ("Sensitivity", "Duyarlılık"),
    ("Scenarios", "Senaryolar"),
    ("WC/shower", "WC/duş"),
    ("data flow", "veri akışı"),
    ("junction", "bağlantı noktası"),
    ("PUR core", "PUR çekirdek"),
    ("bedroom", "yatak odası"),
    ("K·day", "K·gün"),
]
RX = [(re.compile(r"(\d+)% of area"), r"alanın %\1'i"),
      (re.compile(r"^wall (\d+) mm$"), r"duvar \1 mm")]


def tr(s):
    if not isinstance(s, str) or not s:
        return s
    if s in EXACT:
        s = EXACT[s]
    else:
        for a, b in SUB:
            if a in s:
                s = s.replace(a, b)
        for rx, b in RX:
            s = rx.sub(b, s)
    if "$" not in s:
        s = re.sub(r"(?<=\d)\.(?=\d)", ",", s)          # decimal comma
    s = re.sub(r"(?<=\d) (?=\d{3}\b)", ".", s)          # thousands: 209 391 -> 209.391
    return s


# ------------------------------------------------------------------ matplotlib hooks
_set_text = mtext.Text.set_text
mtext.Text.set_text = lambda self, s: _set_text(self, tr(s if s is None else str(s)))
mtext.Text.get_color = lambda self: "#000000"
FontProperties.get_weight = lambda self: "normal"
_size = FontProperties.get_size_in_points
FontProperties.get_size_in_points = lambda self: _size(self) * SCALE
FontProperties.get_family = lambda self: ["Times New Roman"]
plt.rcParams.update({"mathtext.fontset": "stix", "xtick.color": "#000000", "ytick.color": "#000000",
                     "axes.edgecolor": "#000000"})

_savefig = mfigure.Figure.savefig


def savefig(self, fname, *a, **kw):
    p = Path(fname)
    if p.suffix.lower() != ".png":
        return
    kw["dpi"] = 300
    target = OUT / f"{p.stem}_tr.png"
    _savefig(self, target, *a, **kw)
    print("saved", target.name)


mfigure.Figure.savefig = savefig


def main():
    import make_figures as mf
    # map colours come from province_screening.csv (same OGM 2021-2025 means), so the raw OGM
    # workbook is not needed
    import pandas as pd
    t = pd.read_csv(mf.P / "province_screening.csv")
    mf.province_production = lambda: {mf.norm(n): v / 1000 for n, v in zip(t.name_ne, t.industrial_roundwood)}
    plt.rcParams.update({"font.family": "Times New Roman", "xtick.color": "#000000", "ytick.color": "#000000",
                         "axes.edgecolor": "#000000", "mathtext.fontset": "stix"})
    SCALE0 = SCALE
    LOW = {"fig1", "map", "fig4", "fig6"}
    names = sys.argv[1:] or ["fig1", "arch", "sections", "map", "fig2", "fig3", "fig4", "fig5", "fig6"]
    for n in names:
        if n == "fig1":
            globals()["SCALE"] = 1.0
            import fig1_method_flow  # noqa: F401  (draws and saves on import)
        elif n == "arch":
            import fig_architecture
            fig_architecture.main()
        else:
            globals()["SCALE"] = 1.0 if n in LOW else SCALE0
            {"sections": mf.fig_sections, "map": mf.fig_map, "fig2": mf.fig2, "fig3": mf.fig3,
             "fig4": mf.fig4, "fig5": mf.fig5, "fig6": mf.fig6}[n]()
        plt.close("all")
        globals()["SCALE"] = SCALE0


if __name__ == "__main__":
    main()
