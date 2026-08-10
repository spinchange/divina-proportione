"""Build the online reading edition: text/compendium-en.md + plates -> web/divina.html
with every image embedded as a data URI. Design mirrors the 1956 Fontes Ambrosiani
edition: cream leaf, red rubrics, red drop capitals, plates inline at their chapters.
"""
import base64
import io
import json
import re
from pathlib import Path

import pymupdf
from PIL import Image

from build import to_roman

ROMAN_VAL = {'I': 1, 'V': 5, 'X': 10, 'L': 50}


def from_roman(s):
    total = 0
    for a, b in zip(s, s[1:] + " "):
        v = ROMAN_VAL.get(a, 0)
        total += -v if ROMAN_VAL.get(b, 0) > v else v
    return total


def painted_to_pos(v):
    """Painted plate numeral (value) -> plate position in the codex."""
    if 1 <= v <= 40:
        return v + 1
    if v == 41:
        return 1
    if v == 42:
        return 58
    if 43 <= v <= 58:
        return v - 1
    if v == 61:
        return 60
    return None


def pos_to_painted(p):
    """Plate position -> painted numeral string (None where the codex is unclear)."""
    if p == 1:
        return "XLI"
    if 2 <= p <= 41:
        return to_roman(p - 1)
    if 42 <= p <= 57:
        return to_roman(p + 1)
    if p == 58:
        return "XLII"
    if p == 60:
        return "LXI"
    return None

ROOT = Path(__file__).parent
OUT = ROOT / "web" / "divina.html"

# ---------------------------------------------------------------- images
PLATE_NAMES = [
    "Sphera solida",
    "Tetracedron planus solidus", "Tetracedron planus vacuus",
    "Tetracedron abscisus solidus", "Tetracedron abscisus vacuus",
    "Tetracedron elevatus solidus", "Tetracedron elevatus vacuus",
    "Exacedron planus solidus", "Exacedron planus vacuus",
    "Exacedron abscisus solidus", "Exacedron abscisus vacuus",
    "Exacedron elevatus solidus", "Exacedron elevatus vacuus",
    "Exacedron abscisus elevatus solidus", "Exacedron abscisus elevatus vacuus",
    "Octocedron planus solidus", "Octocedron planus vacuus",
    "Octocedron abscisus solidus", "Octocedron abscisus vacuus",
    "Octocedron elevatus solidus", "Octocedron elevatus vacuus",
    "Ycocedron planus solidus", "Ycocedron planus vacuus",
    "Ycocedron abscisus solidus", "Ycocedron abscisus vacuus",
    "Ycocedron elevatus solidus", "Ycocedron elevatus vacuus",
    "Duodecedron planus solidus", "Duodecedron planus vacuus",
    "Duodecedron abscisus solidus", "Duodecedron abscisus vacuus",
    "Duodecedron elevatus solidus", "Duodecedron elevatus vacuus",
    "Duodecedron abscisus elevatus solidus", "Duodecedron abscisus elevatus vacuus",
    "Vigintisex basium planus solidus", "Vigintisex basium planus vacuus",
    "Vigintisex basium elevatus solidus", "Vigintisex basium elevatus vacuus",
    "Septuaginta duarum basium solidum", "Septuaginta duarum basium vacuum",
    "Columna laterata triangula solida", "Columna laterata triangula vacua",
    "Columna laterata quadrangula solida", "Columna laterata quadrangula vacua",
    "Columna laterata pentagona solida", "Columna laterata pentagona vacua",
    "Columna laterata exagona solida", "Columna laterata exagona vacua",
    "Pyramis laterata triangula solida", "Pyramis laterata triangula vacua",
    "Pyramis laterata quadrangula solida", "Pyramis laterata quadrangula vacua",
    "Pyramis laterata pentagona solida", "Pyramis laterata pentagona vacua",
    "Pyramis laterata triangula inequilatera solida",
    "Pyramis laterata triangula inequilatera vacua",
    "Columna rotunda solida", "Pyramis rotunda solida",
    "Pyramis laterata exagona vacua",
]
FIRST_PLATE_PAGE = 184          # 0-based PDF index of plate 1
# chapter roman numeral -> plate positions (1-based) shown at the end of it
PLACEMENT = {
    "XLVIII": range(2, 8), "XLVIIII": range(8, 16), "L": range(16, 22),
    "LI": range(22, 28), "LII": range(28, 36), "LIII": range(36, 40),
    "LIIII": range(40, 42), "LVI": [1], "LVIII": [58], "LVIIII": [42, 43],
    "LX": [44, 45], "LXI": [46, 47, 48, 49], "LXIIII": [59],
    "LXV": list(range(50, 58)) + [60],
}
APPARATUS = {"portrait": 248, "folio1r": 254, "atlantico": 260}
# printed p. 4 (PDF 35): the red measuring line .ab. in the margin — the datum
# for the equestrian statue's height ("36 times the line here present")
ABLINE_PAGE, ABLINE_BOX = 35, (300, 210, 425, 1400)   # at dpi 150


def page_data_uri(doc, index, width=640, quality=60, clip=None, dpi=120):
    """Render a PDF page, crop the dark scan border, resize, return jpeg data URI."""
    pix = doc[index].get_pixmap(dpi=dpi)
    img = Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGB")
    if clip:
        img = img.crop(clip)
        buf = io.BytesIO()
        img.save(buf, "JPEG", quality=quality, optimize=True)
        return ("data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode(),
                img.width, img.height)
    g = img.convert("L")
    bbox = g.point(lambda v: 255 if v > 110 else 0).getbbox()
    if bbox:
        pad = 6
        bbox = (max(0, bbox[0] + pad), max(0, bbox[1] + pad),
                min(img.width, bbox[2] - pad), min(img.height, bbox[3] - pad))
        if bbox[2] - bbox[0] > 100 and bbox[3] - bbox[1] > 100:
            img = img.crop(bbox)
    if img.width > width:
        img = img.resize((width, round(img.height * width / img.width)),
                         Image.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=quality, optimize=True, progressive=True)
    return ("data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode(),
            img.width, img.height)


def figure(uri_wh, caption, cls="plate"):
    uri, w, h = uri_wh
    return (f'<figure class="{cls}"><img src="{uri}" width="{w}" height="{h}" '
            f'loading="lazy" alt="{caption}"><figcaption>{caption}</figcaption></figure>')


# ---------------------------------------------------------------- markdown -> html
def inline(s):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\*(\[[^\]]+\])\*", r'<em class="gloss">\1</em>', s)
    s = re.sub(r"\*(.+?)\*", r"<em>\1</em>", s)
    s = re.sub(r"\[(\d{1,3}[rv])\]", r'<span class="folio">\1</span>', s)
    s = re.sub(r"√(\S+)", r"&radic;\1", s)
    return s


def main():
    md = (ROOT / "text" / "compendium-en.md").read_text(encoding="utf-8")
    doc = pymupdf.open(ROOT / "source" / "De-Divina-Proportione_text.pdf")

    print("embedding images...")
    plates = {i + 1: page_data_uri(doc, FIRST_PLATE_PAGE + i)
              for i in range(60)}
    apparatus = {k: page_data_uri(doc, v, width=720, quality=68)
                 for k, v in APPARATUS.items()}
    abline = page_data_uri(doc, ABLINE_PAGE, quality=72,
                           clip=ABLINE_BOX, dpi=150)

    # split source into preamble / chapters
    parts = re.split(r"^## ", md, flags=re.M)
    preamble = parts[0]
    chapters = []          # (roman, title, body_md)
    for part in parts[1:]:
        head, _, body = part.partition("\n")
        m = re.match(r"Chapter ([IVXL]+)\.?\s*(.*)", head)
        chapters.append((m.group(1), m.group(2).strip(), body.strip()))

    # translator's note = preamble paragraphs after the title/subtitle
    pre_paras = [p.strip() for p in preamble.split("\n\n") if p.strip()]
    subtitle = inline(pre_paras[1].strip("*"))
    note_html = "".join(
        f"<p>{inline(p)}</p>" if not p.startswith("- ") else
        "<ul>" + "".join(f"<li>{inline(li[2:])}</li>"
                         for li in p.splitlines()) + "</ul>"
        for p in pre_paras[2:])

    # ---- marginalia: Pacioli's red plate numerals, recovered by build.py ----
    raw_margins = json.load(open(ROOT / "margins.json", encoding="utf-8"))
    margins = {}                      # (chapter, para) -> [numeral, ...]
    for h in raw_margins:
        if (h["chapter"], h["para"]) == (57, 3):
            continue                  # unverifiable stray
        toks = h["numerals"]
        vals = sorted(from_roman(t) for t in toks)
        med = vals[len(vals) // 2]
        fixed = []
        for t in toks:
            v = from_roman(t)
            if v < med / 2:           # prefix lost by the OCR: try L/XL/X
                cands = [p + t for p in ("L", "XL", "X")]
                best = min(cands, key=lambda c: abs(from_roman(c) - med))
                if abs(from_roman(best) - med) < med / 2:
                    t = best
            fixed.append(t)
        fixed = sorted(set(fixed), key=from_roman)
        margins.setdefault((h["chapter"], h["para"]), []).extend(
            t for t in fixed if t not in margins.get((h["chapter"], h["para"]), []))

    def marginalia_html(nums):
        if not nums:
            return ""
        links = []
        for n in nums:
            pos = painted_to_pos(from_roman(n))
            if pos:
                links.append(f'<a href="#plate-{pos}" title="{PLATE_NAMES[pos-1]}">{n}</a>')
            else:
                links.append(f"<span>{n}</span>")
        return '<span class="marginalia" aria-label="plate references in the margin">' \
               + "".join(links) + "</span>"

    def render_body(body_md, roman, chapno=0):
        paras = [p for p in (q.strip() for q in body_md.split("\n\n")) if p]
        n_plain = sum(1 for p in paras if not p.startswith("> ") and p != "---")
        # clamp margin groups to existing paragraphs (EN merges some IT paragraphs)
        chap_margins = {}
        for (c, pi), nums in margins.items():
            if c == chapno:
                key = min(pi, max(0, n_plain - 1))
                merged = chap_margins.get(key, []) + [
                    n for n in nums if n not in chap_margins.get(key, [])]
                chap_margins[key] = sorted(merged, key=from_roman)
        out, first_done, p_idx = [], False, 0
        for para in body_md.split("\n\n"):
            para = para.strip()
            if not para:
                continue
            if para.startswith("> "):
                q = " ".join(l.lstrip("> ").strip() for l in para.splitlines())
                out.append(f"<blockquote>{inline(q)}</blockquote>")
            elif para == "---":
                out.append("<hr>")
            else:
                text = " ".join(l.strip() for l in para.splitlines())
                cls = ""
                if not first_done and re.match(r"[A-Z]", text):
                    cls = ' class="opener"'
                    first_done = True
                out.append(f"<p{cls}>{marginalia_html(chap_margins.get(p_idx))}{inline(text)}</p>")
                p_idx += 1
                if roman == "I" and "line .ab. shown here" in text:
                    out.append(figure(
                        abline,
                        'The line .ab. &mdash; the measuring datum printed in red '
                        'beside this passage (after the manuscript), captioned '
                        '<em>peso e grandezza del cavallo</em>, &ldquo;weight and '
                        'size of the horse.&rdquo; The statue was to stand '
                        'thirty-six times its length.', "plate abline"))
        return "\n".join(out)

    toc = "\n".join(
        f'<li><a href="#ch-{i+1}"><span class="tn">{r}</span> {inline(t) or "Dedicatory epistle"}</a></li>'
        for i, (r, t, _) in enumerate(chapters))

    sections = []
    for i, (roman, title, body) in enumerate(chapters):
        figs = ""
        if roman == "I":
            figs = figure(apparatus["folio1r"],
                          "The opening of the Ambrosiana codex, folio 1 recto — "
                          "dedication cartouche and Sforza miniature", "plate wide")
            figs = figs + "\n"
        body_html = render_body(body, roman, chapno=i + 1)
        plate_html = ""
        if roman in PLACEMENT:
            ps = list(PLACEMENT[roman])
            items = "\n".join(
                figure(plates[p],
                       f'<span class="pn">Plate {p}'
                       + (f' &middot; Tav.&thinsp;{pos_to_painted(p)}' if pos_to_painted(p) else '')
                       + f'</span> {PLATE_NAMES[p-1]}').replace(
                           '<figure class="plate">',
                           f'<figure class="plate" id="plate-{p}">', 1)
                for p in ps)
            plate_html = f'\n<div class="plates{" solo" if len(ps) == 1 else ""}">{items}</div>'
        sections.append(f"""
<section class="chapter" id="ch-{i+1}">
<header><span class="eyebrow">Chapter {roman}</span>
<h2>{inline(title) or "Dedicatory epistle to Ludovico Maria Sforza"}</h2></header>
{figs}{body_html}{plate_html}
</section>""")

    hero = figure(plates[39],
                  '<span class="pn">Plate 39</span> Vigintisex basium elevatus vacuus '
                  '&mdash; drawn by Leonardo da Vinci', "plate hero-plate")

    about = f"""
<section class="chapter" id="about">
<header><span class="eyebrow">Appendix</span><h2>The manuscript and its author</h2></header>
<p>The text translated here is the <em>Compendium de divina proportione</em> that Luca
Pacioli completed in Milan in December 1498 and presented to Ludovico Sforza, with sixty
polyhedra painted by Leonardo da Vinci. Of the three manuscripts Pacioli had made, two
survive: this one — given to the Biblioteca Ambrosiana in 1637 with the Arconati donation
of Leonardo manuscripts — and a second in Geneva. The printed edition of 1509 added
further treatises but reproduced the plates only as woodcuts. The Italian text followed
here is the 1956 <em>Fontes Ambrosiani</em> transcription of the Ambrosiana codex.</p>
<div class="plates">
{figure(apparatus["portrait"], "Luca Pacioli, in the guise of St&nbsp;Peter Martyr — detail from the altarpiece by Piero della Francesca")}
{figure(apparatus["atlantico"], "Two studies of the twenty-six&ndash;base body by Leonardo da Vinci, Codex Atlanticus, folio 263 recto")}
</div>
</section>"""

    css = """
:root{
  --paper:#f7f2e6; --ink:#2a2118; --rubric:#b23a26; --sepia:#8a6f52;
  --rule:#ddd2bc; --plate-bg:#efe8d6; --soft:#6b5d49;
}
:root:not([data-theme="light"]){ }
@media (prefers-color-scheme: dark){
  :root:not([data-theme="light"]){
    --paper:#201b14; --ink:#e6dcc6; --rubric:#d97757; --sepia:#a98f6d;
    --rule:#3a3325; --plate-bg:#2a2419; --soft:#b3a68c;
  }
}
:root[data-theme="dark"]{
  --paper:#201b14; --ink:#e6dcc6; --rubric:#d97757; --sepia:#a98f6d;
  --rule:#3a3325; --plate-bg:#2a2419; --soft:#b3a68c;
}
*{box-sizing:border-box}
body{
  margin:0; background:var(--paper); color:var(--ink);
  font-family:"Palatino Linotype",Palatino,"Iowan Old Style","Book Antiqua",Georgia,serif;
  font-size:1.05rem; line-height:1.62;
  -webkit-font-smoothing:antialiased;
}
.page{max-width:46rem; margin:0 auto; padding:0 1.25rem 6rem}

/* ---- title ---- */
.titlepage{text-align:center; padding:4.5rem 0 2rem}
.titlepage .over{font-size:.8rem; letter-spacing:.35em; text-transform:uppercase; color:var(--soft)}
h1{
  color:var(--rubric); font-weight:400; letter-spacing:.12em; text-transform:uppercase;
  font-size:clamp(1.7rem,5.5vw,2.7rem); margin:.7rem 0 .4rem; text-wrap:balance;
}
.titlepage .by{font-style:italic; font-size:1.15rem; margin:0 0 .3rem}
.titlepage .src{font-size:.85rem; color:var(--soft); font-style:italic; max-width:32rem; margin:0 auto}
.fleuron{color:var(--rubric); font-size:1.2rem; letter-spacing:.6em; margin:1.6rem 0 0}

/* ---- toc ---- */
details.toc{border-top:1px solid var(--rule); border-bottom:1px solid var(--rule);
  margin:2.5rem 0; padding:.9rem 0}
details.toc summary{cursor:pointer; letter-spacing:.28em; text-transform:uppercase;
  font-size:.82rem; color:var(--rubric); text-align:center; list-style:none}
details.toc summary::-webkit-details-marker{display:none}
details.toc summary:focus-visible{outline:2px solid var(--rubric); outline-offset:4px}
.toc ol{columns:2; column-gap:2.5rem; padding:1.2rem 0 .3rem; margin:0; list-style:none; font-size:.9rem}
.toc li{margin:0 0 .45rem; break-inside:avoid; line-height:1.35}
.toc a{color:var(--ink); text-decoration:none}
.toc a:hover .tn, .toc a:hover{color:var(--rubric)}
.toc .tn{color:var(--rubric); display:inline-block; min-width:2.9em; font-variant-numeric:tabular-nums}
@media (max-width:560px){ .toc ol{columns:1} }

/* ---- apparatus / translator's note ---- */
.apparatus{border:1px solid var(--rule); padding:1.4rem 1.6rem; font-size:.92rem;
  color:var(--soft); margin:2.5rem 0}
.apparatus h3{margin:0 0 .6rem; font-size:.8rem; letter-spacing:.28em;
  text-transform:uppercase; color:var(--rubric); font-weight:400}
.apparatus p{margin:.5rem 0}
.apparatus ul{margin:.5rem 0; padding-left:1.1rem}
.apparatus li{margin:.35rem 0}

/* ---- chapters ---- */
.chapter{margin-top:4rem}
.chapter header{text-align:center; margin-bottom:1.6rem}
.eyebrow{font-size:.78rem; letter-spacing:.35em; text-transform:uppercase; color:var(--sepia)}
h2{color:var(--rubric); font-weight:400; font-size:1.35rem; line-height:1.35;
  margin:.45rem auto 0; max-width:34rem; text-wrap:balance}
.chapter p{margin:0 0 1.05rem; text-align:justify; hyphens:auto; position:relative}
.marginalia{position:absolute; left:100%; top:.15em; margin-left:1.7rem;
  display:flex; flex-direction:column; align-items:flex-start; gap:.18rem;
  font-size:.78rem; letter-spacing:.1em; color:var(--rubric); white-space:nowrap}
.marginalia a, .marginalia span{color:var(--rubric); text-decoration:none}
.marginalia a:hover, .marginalia a:focus-visible{text-decoration:underline}
@media (max-width:62rem){ .marginalia{display:none} }
p.opener::first-letter{
  color:var(--rubric); float:left; font-size:3.2em; line-height:.82;
  padding:.04em .08em 0 0; font-weight:400;
}
blockquote{
  margin:0 0 1.3rem; padding:1rem 1.4rem; border-inline-start:2px solid var(--rubric);
  font-style:italic; color:var(--soft); font-size:.97rem; text-align:left;
}
.folio{color:var(--rubric); font-size:.7em; vertical-align:.18em;
  letter-spacing:.05em; padding:0 .15em; user-select:none}
.gloss{color:var(--soft)}
hr{border:0; border-top:1px solid var(--rule); margin:2rem auto; width:8rem}

/* ---- plates ---- */
.plates{display:grid; grid-template-columns:repeat(auto-fit,minmax(240px,1fr));
  gap:1.6rem; margin:2.2rem 0 .5rem}
.plates.solo{grid-template-columns:minmax(0,26rem); justify-content:center}
figure.plate{margin:0; text-align:center}
figure.plate img{max-width:100%; height:auto; display:block; margin:0 auto;
  background:var(--plate-bg); border:1px solid var(--rule)}
figure.plate figcaption{font-size:.78rem; letter-spacing:.14em; text-transform:uppercase;
  color:var(--soft); margin-top:.6rem; line-height:1.5}
figure.plate .pn{color:var(--rubric); margin-right:.4em}
figure.wide{margin:0 0 2rem}
figure.hero-plate{margin:2.4rem auto 0; max-width:24rem}
figure.abline{margin:1.8rem auto 2.2rem; max-width:30rem}
figure.abline img{max-height:26rem; width:auto; border:0; background:transparent}
figure.abline figcaption{text-transform:none; letter-spacing:.02em; font-size:.85rem;
  font-style:italic; max-width:26rem; margin-inline:auto}
:target{scroll-margin-top:1.5rem}
@media (prefers-reduced-motion: no-preference){ html{scroll-behavior:smooth} }
"""

    html = f"""<title>De Divina Proportione — Pacioli in English</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>{css}</style>
<div class="page">

<header class="titlepage">
<div class="over">Milan &middot; 1498</div>
<h1>De Divina<br>Proportione</h1>
<p class="by">Luca Pacioli &middot; with sixty plates by Leonardo da Vinci</p>
<p class="src">A complete English translation of the Compendium, made from the
Biblioteca Ambrosiana manuscript dedicated to Ludovico Sforza</p>
{hero}
<div class="fleuron">&#10086;</div>
</header>

<details class="toc" open>
<summary>Table of chapters</summary>
<ol>{toc}
<li><a href="#about"><span class="tn">&sect;</span> The manuscript and its author</a></li></ol>
</details>

<aside class="apparatus">
<h3>Translator&rsquo;s note</h3>
{note_html}
<p>On wide screens, red roman numerals in the right margin reproduce Pacioli&rsquo;s
own apparatus: the plate numbers painted in the codex margins, which he explains in
Chapter&nbsp;LXX (&ldquo;you will look in the margin of the book at the number&hellip;
and find that same number where the bodies are figured&rdquo;). Each links to its
plate; the same numeral appears in the plate captions as
&ldquo;Tav.&rdquo;&nbsp;Recovered from the 1956 edition&rsquo;s margins, they are
complete where the scan allowed &mdash; a few were lost to the OCR.</p>
</aside>

{"".join(sections)}
{about}

<footer class="apparatus" style="margin-top:4rem">
<p>Translated from the Italian text of the 1956 <em>Fontes Ambrosiani XXXI</em>
transcription of the Ambrosiana codex (Biblioteca Ambrosiana, Milan); scan via the
Internet Archive. Plates reproduced from the same edition&rsquo;s facsimiles of
Leonardo&rsquo;s drawings. The 1498 text and drawings are in the public domain.</p>
</footer>
</div>"""

    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(html, encoding="utf-8", newline="\n")
    print(f"wrote {OUT} ({len(html)/1e6:.1f} MB)")


if __name__ == "__main__":
    main()
