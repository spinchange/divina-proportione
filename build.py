"""Build a clean, translation-ready master of Pacioli's De Divina Proportione
from the archive.org OCR of the 1956 Fontes Ambrosiani XXXI edition.

Reads  source/De-Divina-Proportione_djvu.txt
Writes text/compendium-it.md   (clean Italian master)
       report.md               (everything that needed/needs editorial judgment)

Line ranges below are 0-indexed into the source file.
Editorial corrections live in fixes.py (applied by name).
"""
import re
import sys
from pathlib import Path

from fixes import HEADING_FIXES, OPENING_FIXES, FOLIO_FIXES, TEXT_FIXES

SRC = Path(__file__).parent / "source" / "De-Divina-Proportione_djvu.txt"
OUT = Path(__file__).parent / "text" / "compendium-it.md"
REPORT = Path(__file__).parent / "report.md"

TAVOLA = (202, 1007)      # "TAVOLA DE LA PRESENTE OPERA" .. CARTE LXXXVII entry
DEDICA = (1017, 1028)     # Latin dedication heading (serves as Capitulo I heading)
BODY = (1054, 7396)       # "SSENDO, EXCELSO DUCA..." .. colophon

ROMAN = re.compile(r"^[IVXLC]+$")
# a "page number" block: digits, or digit-lookalike OCR soup, short
PAGENUM = re.compile(r"^[\dIlOoSs$zZgG]{1,4}$")
HEADING_TAIL = re.compile(r"(?:[A-Za-z€(]a?p[il1|]?[tf][uovn][il1|]?[oe0]|\bCap\.)\s+\S{1,12}[.,]?\s*$")
FOLIO = re.compile(r"\[[^\]\[]{1,8}\]")
NOISE = re.compile(r"^[^A-Za-zÀ-ÿ]*$|^[—\-=~_.,'\"`^*+|/\\()<>{}\s]{4,}$")


def blocks_of(lines, lo, hi):
    """Group contiguous non-blank lines into (first_line_no, [lines]) blocks."""
    out, cur, start = [], [], None
    for i in range(lo, hi):
        s = lines[i].strip()
        if s:
            if not cur:
                start = i
            cur.append(s)
        elif cur:
            out.append((start, cur))
            cur = []
    if cur:
        out.append((start, cur))
    return out


def dehyphenate(text):
    return re.sub(r"(\w)-\s+(\w)", r"\1\2", text)


QUOTES = "['‘’\"“”]"


def flexi(pattern):
    """Compile a literal fix pattern tolerating quote-glyph and space variants."""
    parts = []
    for ch in pattern:
        if ch in "'‘’\"“”":
            parts.append(QUOTES)
        elif ch == " ":
            parts.append(r"\s+")
        else:
            parts.append(re.escape(ch))
    return re.compile("".join(parts))


def apply_fix(text, bad, good, count=1):
    """Replace `bad` with `good`; returns (text, n_applied)."""
    return flexi(bad).subn(good, text, count)


def classify(lineno, blk):
    text = " ".join(blk)
    if ROMAN.fullmatch(text):
        return "roman", text
    if PAGENUM.fullmatch(text.replace(" ", "")):
        return "pagenum", text
    if NOISE.fullmatch(text):
        return "noise", text
    if len(text) < 12 and FOLIO.fullmatch(text.rstrip(".")):
        return "folio", text
    deh = dehyphenate(text)
    # a folio marker glued after the heading hides the "Capitulo N." tail
    core = re.sub(r"(\s*\[[^\]]{1,8}\])+\s*$", "", deh)
    m = HEADING_TAIL.search(core)
    if m and len(core) < 300:
        tailnum = core.rstrip(" .,").split()[-1]
        if re.search(r"[IVXLl1|]", tailnum) and not re.search(r"\d°", tailnum):
            return "heading", deh
    if lineno in HEADING_FIXES:
        return "heading", HEADING_FIXES[lineno]
    return "text", text


def to_roman(n):
    """Pacioli's usage: subtractive tens (XL) but additive units (IIII, VIIII)."""
    tens = ["", "X", "XX", "XXX", "XL", "L", "LX", "LXX", "LXXX", "XC"]
    units = ["", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "VIIII"]
    return tens[n // 10] + units[n % 10]


def flow(paragraph_source):
    """Join block texts, dehyphenate, and split into paragraphs at capitulum marks."""
    joined = dehyphenate(" ".join(paragraph_source))
    joined = re.sub(r"\s+", " ", joined).strip()
    # capitulum sign: OCR renders the red Ꞓ as €; make each one start a paragraph
    parts = [p.strip() for p in joined.split("€") if p.strip()]
    return "\n\n".join(("¶ " + p if i > 0 or joined.lstrip().startswith("€") else p)
                       for i, p in enumerate(parts))


def main():
    lines = SRC.read_text(encoding="utf-8").splitlines()
    report = ["# Cleanup report", ""]

    # ---------------- tavola ----------------
    # Pacioli's own chapter table: entries are "CAPITULO <numeral> <page>"
    # followed by the summary. Renumber sequentially (OCR numerals are
    # unreliable), drop printed-page tokens, keep summaries verbatim.
    tav_blocks = blocks_of(lines, *TAVOLA)
    tav_out, tavseq = [], 0
    for lineno, blk in tav_blocks:
        kind, text = classify(lineno, blk)
        if kind in ("pagenum", "noise", "roman"):
            continue
        # OCR debris from the tavola's ruled layout: mostly dashes/symbols
        if sum(c.isalpha() for c in text) < 0.5 * len(text.replace(" ", "")):
            continue
        m = re.match(r"^(CAPITULO|CARTE)\s+\S{1,10}(?:\s+\S{1,4})?\s*(.*)$", text, re.S)
        if m:
            if m.group(1) == "CAPITULO":
                tavseq += 1
                head = f"**Capitulo {to_roman(tavseq)}**"
            else:
                head = "**Carte LXXXVII**"
            rest = re.sub(r"^[^A-Za-zÀ-ÿ¶€]+", "", m.group(2).strip())
            rest = flow([rest]) if rest else ""
            tav_out.append(head + ("\n\n" + rest if rest else ""))
        else:
            tav_out.append(flow([text]))
    tavola_md = "\n\n".join(tav_out)
    # in the tavola the small capitulum sign often OCRs as a bare "c" or "©"
    tavola_md = re.sub(r"(?<=[\s.])c\s+(?=[A-Z])", "¶ ", tavola_md)
    tavola_md = tavola_md.replace("© ", "¶ ")

    # ---------------- dedication ----------------
    ded_blocks = blocks_of(lines, *DEDICA)
    dedica_md = dehyphenate(" ".join(" ".join(b) for _, b in ded_blocks))

    # ---------------- body ----------------
    body_blocks = blocks_of(lines, *BODY)
    chapters = []          # list of dicts: heading, source blocks
    cur = {"heading": None, "src": [], "line": BODY[0]}
    for lineno, blk in body_blocks:
        kind, text = classify(lineno, blk)
        if kind in ("pagenum", "noise"):
            continue
        if kind == "roman":
            # a red plate numeral from the margin: keep as a sentinel so its
            # position survives into the flowed text, extracted later
            cur["src"].append("⟦" + text + "⟧")
            continue
        if kind == "heading":
            # a bare "Capitulo N." block: its title line sits in the previous
            # text block, separated by a blank line in the OCR
            bare = re.sub(HEADING_TAIL, "", text).strip()
            if len(bare) < 3 and cur["src"] and len(cur["src"][-1]) < 130 \
                    and cur["src"][-1].rstrip().endswith("."):
                text = cur["src"].pop() + " " + text
            chapters.append(cur)
            cur = {"heading": dehyphenate(text), "src": [], "line": lineno}
        else:
            cur["src"].append(text)
    chapters.append(cur)

    n_head = sum(1 for c in chapters if c["heading"])
    report += [f"Body heading blocks found: {n_head} (expect 70: Cap II-LXXI)", ""]

    # ---- printed-page anchoring: TOC says which printed page each chapter
    # starts on; page-number blocks in the OCR say which printed page each
    # source line falls on. Mismatches localize missing headings exactly.
    TOC_PAGES = {2: 5, 3: 15, 4: 18, 5: 20, 6: 23, 7: 23, 8: 27, 9: 30,
                 10: 31, 11: 32, 12: 33, 13: 34, 14: 35, 15: 36, 16: 36,
                 17: 37, 18: 37, 19: 39, 20: 40, 21: 41, 22: 43, 23: 45,
                 24: 46, 25: 47, 26: 50, 27: 51, 28: 53, 29: 55, 30: 61,
                 31: 67, 32: 73, 33: 75, 34: 77, 35: 78, 36: 78, 37: 79,
                 38: 79, 39: 80, 40: 80, 41: 81, 42: 82, 43: 82, 44: 83,
                 45: 83, 46: 84, 47: 85, 48: 86, 49: 88, 50: 90, 51: 92,
                 52: 94, 53: 97, 54: 99, 55: 103, 56: 107, 57: 108, 58: 113,
                 59: 115, 60: 116, 61: 117, 62: 119, 63: 121, 64: 123,
                 65: 125, 66: 127, 67: 128, 68: 131, 69: 132, 70: 136, 71: 138}
    pageat = {}   # source line -> printed page (from clean numeric page blocks)
    for lineno, blk in body_blocks:
        t = " ".join(blk).strip()
        if re.fullmatch(r"\d{1,3}", t):
            pageat[lineno] = int(t)
    anchors = sorted(pageat.items())

    def printed_page(srcline):
        best = None
        for ln, pg in anchors:
            if ln <= srcline:
                best = pg
            else:
                break
        return best

    report.append("| assigned | TOC page | page at heading | delta |")
    report.append("|---|---|---|---|")
    for idx, ch in enumerate(chapters):
        capno = idx + 1
        if capno == 1 or not ch["heading"]:
            continue
        toc = TOC_PAGES.get(capno)
        got = printed_page(ch["line"])
        flag = "" if (toc and got and abs(got - toc) <= 2) else "  <-- CHECK"
        report.append(f"| {capno} ({to_roman(capno)}) | {toc} | {got} |{flag} |")
    report.append("")

    # sequence-renumber: first chapter (epistle) is Capitulo I
    out_md = []
    report_openings = ["", "## Chapter openings (check drop-caps)", ""]
    for idx, ch in enumerate(chapters):
        capno = idx + 1
        roman = to_roman(capno)
        if ch["heading"]:
            head_txt = re.sub(r"(?:[A-Za-z]ap[il1]t[uo][il1]o|\bCap\.)\s+\S{1,12}[.,]?"
                              r"\s*((?:\[[^\]]{1,8}\]\s*)*)$", r"\1", ch["heading"]).strip()
            head_txt = re.sub(r"(?<=\w)[.\s]+$", ".", head_txt)
            title = f"Capitulo {roman}. {head_txt}"
        else:
            title = ("Capitulo I. [Epistola dedicatoria a Ludovico Maria Sforza]"
                     if idx == 0 else f"Capitulo {roman}.")
        body_text = flow(ch["src"])
        # per-chapter editorial fixes (drop-caps etc.)
        for bad, good in OPENING_FIXES.get(capno, []):
            body_text, n = apply_fix(body_text, bad, good)
            if not n:
                report.append(f"- OPENING_FIX for cap {capno} did not apply: {bad!r}")
        out_md.append(f"## {title}\n\n{body_text}")
        label = (ch["heading"] or "")[-28:].replace("\n", " ")
        report_openings.append(f"- **{roman}** (src line {ch['line']+1}, label `...{label}`): "
                               f"`{body_text[:70].replace(chr(10),' / ')}`")

    # ---------------- global text fixes + folio normalization ----------------
    full = "# De Divina Proportione\n\n"
    full += ("*Luca Pacioli, Compendium de divina proportione — Milan, 1498 "
             "(Biblioteca Ambrosiana ms.; text of the 1956 Fontes Ambrosiani XXXI "
             "transcription, OCR-cleaned).*\n\n"
             "*¶ marks the capitulum sign (Ꞓ) of the source; [Nr.]/[Nv.] are folio "
             "breaks of the Ambrosiana manuscript, moved to the nearest word "
             "boundary where the break fell mid-word.*\n\n")
    full += "# Tavola de la presente opera\n\n" + tavola_md + "\n\n"
    body_md = "\n\n".join(out_md) + "\n"
    # the Latin dedication heading belongs at the top of Capitulo I
    body_md = body_md.replace(
        "## Capitulo I. [Epistola dedicatoria a Ludovico Maria Sforza]\n\n",
        "## Capitulo I. [Epistola dedicatoria a Ludovico Maria Sforza]\n\n"
        "> " + dedica_md + "\n\n", 1)
    full += body_md

    # editorial bracket closers OCR'd as a bar: "solido.|" -> "solido.]"
    full = re.sub(r"(?<=[a-zà-ù])\.\s*\|", ".]", full)

    for bad, good in FOLIO_FIXES + TEXT_FIXES:
        full, n = apply_fix(full, bad, good, count=0)
        if not n:
            report.append(f"- fix did not apply: {bad!r}")

    # margin plate-numbers (roman) that leaked into the text stream: record
    # their positions (chapter, paragraph) for the web edition's marginalia,
    # then strip them.  Three shapes: sentinel-wrapped standalone blocks,
    # runs glued inside a word ("sonXVII XVIII ... no" = "sonno"), and
    # free-standing runs between sentences.
    margin_hits = []

    def _coords(pos):
        chap = full.count("## Capitulo", 0, pos)
        start = full.rfind("## Capitulo", 0, pos)
        para = full.count("\n\n", start, pos) - 1  # heading block offset
        return chap, max(0, para)

    def _norm(tok):
        tok = tok.replace("H", "II")
        return tok if re.fullmatch(r"[IVXL]+", tok) else None

    def _record(pos, toks):
        toks = [t for t in (_norm(t) for t in toks) if t]
        fixed = []
        for t in toks:
            if fixed and t == fixed[-1]:
                t = t + "I"          # OCR collapsed XXIII/XXIIII etc.
            fixed.append(t)
        if fixed:
            chap, para = _coords(pos)
            margin_hits.append({"chapter": chap, "para": para, "numerals": fixed})

    for m in re.finditer(r"(?:⟦[IVXL]+⟧\s*)+", full):
        _record(m.start(), re.findall(r"⟦([IVXL]+)⟧", m.group(0)))
    full = re.sub(r"\s*⟦[IVXL]+⟧\s*", " ", full)
    for m in re.finditer(r"([a-zà-ù])((?:[IVXH]{2,8}\s+){2,})(?=[a-zà-ù])", full):
        _record(m.start(), m.group(2).split())
    full = re.sub(r"([a-zà-ù])(?:[IVXH]{2,8}\s+){2,}(?=[a-zà-ù])", r"\1", full)
    for m in re.finditer(r"(?<=[.\s])((?:[IVXH]{2,8}\s+){3,})(?=[\[A-Z])", full):
        _record(m.start(), m.group(1).split())
    full = re.sub(r"(?<=[.\s])(?:[IVXH]{2,8}\s+){3,}(?=[\[A-Z])", "", full)
    full = re.sub(r"  +", " ", full)

    # margin numerals verified directly on the page images but unrecoverable
    # from the OCR (eaten by earlier OCR damage / editorial fixes):
    # p.87-88 of the print, chapters XLVIII-XLVIIII.
    margin_hits += [
        {"chapter": 48, "para": 0, "numerals": ["I", "II"]},
        {"chapter": 48, "para": 1, "numerals": ["III", "IIII", "V"]},
        {"chapter": 49, "para": 0, "numerals": ["VII", "VIII", "VIIII"]},
    ]
    # discard hits before the corpi chapters — roman blocks there are OCR
    # debris, not plate references
    margin_hits = [h for h in margin_hits if h["chapter"] >= 26]
    merged = {}
    for h in sorted(margin_hits, key=lambda h: (h["chapter"], h["para"])):
        merged.setdefault((h["chapter"], h["para"]), [])
        for n in h["numerals"]:
            if n not in merged[(h["chapter"], h["para"])]:
                merged[(h["chapter"], h["para"])].append(n)
    margin_hits = [{"chapter": c, "para": p, "numerals": ns}
                   for (c, p), ns in sorted(merged.items())]

    import json
    (Path(__file__).parent / "margins.json").write_text(
        json.dumps(margin_hits, indent=1), encoding="utf-8")
    # drop-capital-era misreads: "che '1" -> "che 'l"; lone "s" -> 5
    full = re.sub(r"(['’‘])1(?=\s)", r"\1l", full)
    full = re.sub(r"(?<=[\s(])s(?=[\s.,;)])", "5", full)
    full = full.replace("$", "5")

    # ---------------- folio marker repair (body only) ----------------
    # The Ambrosiana ms. folios run 1r..87v in strict order; OCR garbles the
    # digits with a small consistent confusion set. Resolve each garbled token
    # to the reading that keeps the sequence monotonic.
    DIG = {c: {c} for c in "0123456789"}
    DIG.update({'s': {'5', '8', '1', '6'}, 'S': {'5', '8'}, '$': {'5', '8'},
                'o': {'0', '9', '6'}, 'O': {'0', '9', '6'},
                'r': {'1'}, 'i': {'1'}, 'l': {'1'}, 'I': {'1'}, 't': {'1'},
                '|': {'1'}, 'z': {'2', '7'}, 'Z': {'2', '7'}, 'g': {'9'},
                'a': {'2', '3', '4'}, 'A': {'2', '3', '4'}, 'e': {'6'}, 'm': {'1'}})
    body_start = full.find("## Capitulo I.")
    tokens = []
    for m in re.finditer(r"\[([^\]\s]{1,4}?)([rv])[.,)]*\]", full[body_start:]):
        opts, ok = {''}, True
        for ch in m.group(1):
            if ch in DIG:
                opts = {p + d for p in opts for d in DIG[ch]}
            else:
                ok = False
                break
        if not ok:
            continue
        vals = {int(x) for x in opts if x and 1 <= int(x) <= 87}
        if vals:
            side_off = 0.5 if m.group(2) == 'v' else 0.0
            cands = sorted(v + side_off for v in vals)
            tokens.append([body_start + m.start(), m.group(0), cands, None])
    # pass 1: unambiguous tokens are anchors
    for t in tokens:
        if len(t[2]) == 1:
            t[3] = t[2][0]
    # pass 2: resolve ambiguous tokens between surrounding anchors
    for i, t in enumerate(tokens):
        if t[3] is not None:
            continue
        lo = max((u[3] for u in tokens[:i] if u[3] is not None), default=0.0)
        hi = min((u[3] for u in tokens[i + 1:] if u[3] is not None), default=87.5)
        pick = next((c for c in t[2] if lo <= c <= hi), None)
        if pick is None:
            report.append(f"- folio unresolved: {t[1]} (between {lo} and {hi})")
        t[3] = pick
    for pos, tok, _, val in reversed(tokens):
        if val is None:
            continue
        new = f"[{int(val)}{'v' if val % 1 else 'r'}.]"
        full = full[:pos] + new + full[pos + len(tok):]
    bad_anchor = [(t[1], t[3]) for a, b in zip(tokens, tokens[1:])
                  for t in [b] if a[3] and b[3] and b[3] < a[3]]
    for tok, v in bad_anchor:
        report.append(f"- folio anchor out of order: {tok} -> {v}")

    # move folio markers out of the middle of words: "sacri[9r.]ficio" -> "[9r.] sacrificio"
    full = re.sub(r"(\w+)(\[\d{1,3}[rv]\.\])(\w+)", r"\2 \1\3", full)
    # same when OCR also inserted a space after the marker: "in[55r.] tellecto"
    full = re.sub(r"(\w+)\[(\d{1,2}[rv])\.\]\s+([a-zà-ùìéè]+)", r"[\2.] \1\3", full)

    # ---------------- folio sequence check (body only; tavola keeps its
    # roman foliation raw) ----------------
    folios = re.findall(r"\[(\d{1,3})([rv])\.\]", full[full.find("## Capitulo I."):])
    seq_report = ["", "## Folio marker sequence", ""]
    prev = 0.0
    for num, side in folios:
        val = int(num) + (0.5 if side == "v" else 0.0)
        flag = "  <-- out of order" if val < prev else ""
        if flag:
            seq_report.append(f"- [{num}{side}.]{flag}")
        prev = max(prev, val)
    odd = re.findall(r"\[[^\]]{1,8}\]", full)
    nonstandard = [m for m in odd if not re.fullmatch(r"\[\d{1,3}[rv]\.\]", m)
                   and not re.fullmatch(r"\[(de|d'|cosa|regulari|illustre)[^\]]*\]", m)]
    seq_report.append(f"\nTotal folio markers: {len(folios)}; "
                      f"non-standard bracket tokens: {sorted(set(nonstandard))}")

    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(full, encoding="utf-8", newline="\n")
    REPORT.write_text("\n".join(report + report_openings + seq_report),
                      encoding="utf-8", newline="\n")
    print(f"chapters: {len(chapters)}  headings: {n_head}")
    print(f"wrote {OUT}  ({len(full)} chars)")
    print(f"wrote {REPORT}")


if __name__ == "__main__":
    main()
