"""Extract the 60 color facsimile plates (Leonardo's polyhedra) from the
1956 Fontes Ambrosiani PDF into plates/, named from the edition's own
"Riassunto dei corpi" (pp. 149-151), whose order matches the plates 1:1.

PDF indexes 184-243 hold the plates. The sphere comes first, unnumbered;
tavola I is the tetracedron planus solidus, so tavola numeral = position - 1.
Verified by spot-checks: index 200 = OCTOCEDRON PLANVS VACVVS (pos. 17,
red numeral XVI); index 211 = DVODECEDRON PLANVS SOLIDVS (pos. 28, XXVII).
"""
import pymupdf
from pathlib import Path

from build import to_roman

NAMES = [
    "SPHERA SOLIDA",
    "TETRACEDRON PLANUS SOLIDUS", "TETRACEDRON PLANUS VACUUS",
    "TETRACEDRON ABSCISUS SOLIDUS", "TETRACEDRON ABSCISUS VACUUS",
    "TETRACEDRON ELEVATUS SOLIDUS", "TETRACEDRON ELEVATUS VACUUS",
    "EXACEDRON PLANUS SOLIDUS", "EXACEDRON PLANUS VACUUS",
    "EXACEDRON ABSCISUS SOLIDUS", "EXACEDRON ABSCISUS VACUUS",
    "EXACEDRON ELEVATUS SOLIDUS", "EXACEDRON ELEVATUS VACUUS",
    "EXACEDRON ABSCISUS ELEVATUS SOLIDUS", "EXACEDRON ABSCISUS ELEVATUS VACUUS",
    "OCTOCEDRON PLANUS SOLIDUS", "OCTOCEDRON PLANUS VACUUS",
    "OCTOCEDRON ABSCISUS SOLIDUS", "OCTOCEDRON ABSCISUS VACUUS",
    "OCTOCEDRON ELEVATUS SOLIDUS", "OCTOCEDRON ELEVATUS VACUUS",
    "YCOCEDRON PLANUS SOLIDUS", "YCOCEDRON PLANUS VACUUS",
    "YCOCEDRON ABSCISUS SOLIDUS", "YCOCEDRON ABSCISUS VACUUS",
    "YCOCEDRON ELEVATUS SOLIDUS", "YCOCEDRON ELEVATUS VACUUS",
    "DUODECEDRON PLANUS SOLIDUS", "DUODECEDRON PLANUS VACUUS",
    "DUODECEDRON ABSCISUS SOLIDUS", "DUODECEDRON ABSCISUS VACUUS",
    "DUODECEDRON ELEVATUS SOLIDUS", "DUODECEDRON ELEVATUS VACUUS",
    "DUODECEDRON ABSCISUS ELEVATUS SOLIDUS",
    "DUODECEDRON ABSCISUS ELEVATUS VACUUS",
    "VIGINTISEX BASIUM PLANUS SOLIDUS", "VIGINTISEX BASIUM PLANUS VACUUS",
    "VIGINTISEX BASIUM ELEVATUS SOLIDUS", "VIGINTISEX BASIUM ELEVATUS VACUUS",
    "SEPTUAGINTA DUARUM BASIUM SOLIDUM", "SEPTUAGINTA DUARUM BASIUM VACUUM",
    "COLUMNA LATERATA TRIANGULA SOLIDA", "COLUMNA LATERATA TRIANGULA VACUA",
    "COLUMNA LATERATA QUADRANGULA SOLIDA", "COLUMNA LATERATA QUADRANGULA VACUA",
    "COLUMNA LATERATA PENTAGONA SOLIDA", "COLUMNA LATERATA PENTAGONA VACUA",
    "COLUMNA LATERATA EXAGONA SOLIDA", "COLUMNA LATERATA EXAGONA VACUA",
    "PYRAMIS LATERATA TRIANGULA SOLIDA", "PYRAMIS LATERATA TRIANGULA VACUA",
    "PYRAMIS LATERATA QUADRANGULA SOLIDA", "PYRAMIS LATERATA QUADRANGULA VACUA",
    "PYRAMIS LATERATA PENTAGONA SOLIDA", "PYRAMIS LATERATA PENTAGONA VACUA",
    "PYRAMIS LATERATA TRIANGULA INEQUILATERA SOLIDA",
    "PYRAMIS LATERATA TRIANGULA INEQUILATERA VACUA",
    "COLUMNA ROTUNDA SOLIDA", "PYRAMIS ROTUNDA SOLIDA",
    "PYRAMIS LATERATA EXAGONA VACUA",
]
FIRST_PAGE = 184  # 0-based PDF index of the sphere plate

def main():
    assert len(NAMES) == 60
    root = Path(__file__).parent
    out = root / "plates"
    out.mkdir(exist_ok=True)
    doc = pymupdf.open(root / "source" / "De-Divina-Proportione_text.pdf")
    manifest = ["# Plates — I Corpi Regolari (Leonardo da Vinci)", "",
                "Facsimiles from the 1956 Fontes Ambrosiani XXXI edition of the "
                "Ambrosiana codex, in codex order (the unnumbered sphere opens "
                "the series). The `nominal` column is position - 1; the red "
                "numeral painted in the codex matches it for most plates but "
                "diverges late in the series (the last plate is painted LXI, "
                "not LVIIII) — trust position and name, not the numeral.", "",
                "| # | nominal | name | PDF index | file |", "|---|---|---|---|---|"]
    for pos, name in enumerate(NAMES, start=1):
        idx = FIRST_PAGE + pos - 1
        rn = to_roman(pos - 1) if pos > 1 else "—"
        slug = name.lower().replace(" ", "-")
        fn = f"{pos:02d}_{slug}.jpg"
        pix = doc[idx].get_pixmap(dpi=150)
        pix.save(out / fn, jpg_quality=88)
        manifest.append(f"| {pos} | {rn} | {name} | {idx} | {fn} |")
    (out / "README.md").write_text("\n".join(manifest) + "\n", encoding="utf-8")
    print(f"wrote 60 plates + README.md to {out}")

if __name__ == "__main__":
    main()
