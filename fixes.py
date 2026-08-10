"""Editorial corrections applied by build.py, kept separate so every
non-mechanical decision is visible in one place.

OPENING_FIXES: chapter number -> [(bad, good), ...] applied once to that
    chapter's text. Almost all repair the drop-cap damage at chapter openings:
    the 1956 edition opens every chapter with a two-line drop capital which the
    OCR drops, displaces into the second line, or misreads as punctuation.
    Every non-obvious reading below was verified against the page image in
    source/De-Divina-Proportione_text.pdf (see README).
HEADING_FIXES: source line number (0-indexed) -> corrected heading text, for
    chapter headings too garbled for the pattern to catch. (None needed after
    the classifier learned the "Cap." abbreviation and hyphen-split forms.)
FOLIO_FIXES / TEXT_FIXES: global one-shot replacements. Folio repairs carry
    enough context to be unique, because the same OCR misreading (e.g. [sov.])
    stands for different folios at different places.
"""

HEADING_FIXES = {}

OPENING_FIXES = {
    1:  [("SSENDO, EXCELSO DUCA", "ESSENDO, EXCELSO DUCA")],
    2:  [("ROPTER admirari ceperunt philosophari. Vole, P excelso",
          "PROPTER admirari ceperunt philosophari. Vole, excelso")],
    3:  [("uESTO vocabulo mathematico", "QUESTO vocabulo mathematico")],
    4:  [("} fai per men briga, nel sequente è da notare",
          "APRESSO per men briga, nel sequente è da notare")],
    5:  [("| onere del nostro tractato", "PARME del nostro tractato")],
    6:  [("UESTA nostra proportione, excelso Luca",
          "QUESTA nostra proportione, excelso Duca")],
    7:  [("UANDO una linea recta fia divisa", "QUANDO una linea recta fia divisa")],
    8:  [("UESTE cose ben notate", "QUESTE cose ben notate")],
    9:  [("PERCHÈ nel nostro processo spesso acaderà noÉ minare",
          "E PERCHÈ nel nostro processo spesso acaderà nominare")],
    10: [("E quali cose ben notate", "LE quali cose ben notate")],
    11: [("E 'l sirà una quantità", "SE 'l sirà una quantità")],
    12: [("N una quantità fia divisa", "IN una quantità fia divisa")],
    13: [("E una quantità se divide secondo la nostra divina S proportione",
          "SE una quantità se divide secondo la nostra divina proportione")],
    14: [("SG una quantità sia divisa", "SE una quantità sia divisa")],
    15: [("IUNA quantità rationale mai è possibile dividerNI secondo",
          "NIUNA quantità rationale mai è possibile dividerse secondo")],
    16: [("E lato de lo exagono equilatero s'agiogni",
          "SE 'l lato de lo exagono equilatero s'agiogni")],
    17: [("E una linea sia divisa secondo la proportione ha- 'ot el mezzo",
          "SE una linea sia divisa secondo la proportione havente el mezzo")],
    18: [("E nel cerchio se formi el pentagono equilatero ea li suoi",
          "SE nel cerchio se formi el pentagono equilatero e a li suoi")],
    19: [("E una quantità sia divisa secondo la predicta proLena tutti li effecti",
          "SE una quantità sia divisa secondo la predicta proportione, tutti li effecti")],
    20: [("Si l se dividerà el lato", "SE 'l se dividerà el lato")],
    21: [("E 'l se divide una quantità secondo la nostra dicta S proportione",
          "SE 'l se divide una quantità secondo la nostra dicta proportione")],
    22: [("ER lo suo 13° effecto non è poca admiratione che P senza",
          "PER lo suo 13° effecto non è poca admiratione che senza")],
    23: [("INT me pare, excelso Duca", "NON me pare, excelso Duca")],
    24: [("ORA, excelso Duca, la virtù e potentia de l'anMii nostra proportione",
          "HORA, excelso Duca, la virtù e potentia de l'antedicta nostra proportione")],
    25: [("ONVIENSE", "CONVIENSE"),
         ("commo non possino esCi più de cinque tali corpi",
          "commo non possino essere più de cinque tali corpi")],
    26: [("EDUTO e inteso", "VEDUTO e inteso")],
    27: [("EQUITA a demostrare commo se formi el cubo, S qual sia",
          "SEQUITA a demostrare commo se formi el cubo, qual sia")],
    28: [("EL terzo luogo sucede in fabrica el corpo [32r.] de N 8 basi",
          "NEL terzo luogo sucede in fabrica el corpo [32r.] de 8 basi")],
    29: [("APER fare el corpo de 20 basi triangulari equilaai che aponto",
          "SAPER fare el corpo de 20 basi triangulari equilatere che aponto")],
    30: [("APER fare el corpo de 12 basi", "SAPER fare el corpo de 12 basi")],
    31: [("I I lati de li cinque corpi antedicti", "LI lati de li cinque corpi antedicti")],
    32: [("AVENDO inteso la sufficientia de li detti cinque H corpi",
          "HAVENDO inteso la sufficientia de li detti cinque corpi")],
    33: [("TL loro superficie", "LE loro superficie")],
    34: [("an ora chiarire", "SEQUITA ora chiarire")],
    35: [("L detto tetracedron nel cubo se collocarà in quea) sto modo",
          "EL detto tetracedron nel cubo se collocarà in questo modo")],
    36: [("voLENDO l'8 basi cioè octocedron, [47v.] ne lo È exacedron formare",
          "E VOLENDO l'8 basi cioè octocedron, [47v.] ne lo exacedron formare")],
    37: [("È exacedron over cubo, nell'octocedron si farà",
          "LO exacedron over cubo, nell'octocedron si farà")],
    38: [("E la pyramide triangulare equilatera [48r.] cioè teS tracedron",
          "SE la pyramide triangulare equilatera [48r.] cioè tetracedron")],
    39: [("o icocedron, commo s'è detto, ha 12 anguli",
          "LO icocedron, commo s'è detto, ha 12 anguli")],
    40: [("formare, prima quello fabricaremo secondo el ire se vorrà nel duodecedron lo icocedron",
          "QUANDO se vorrà nel duodecedron lo icocedron formare, prima quello fabricaremo secondo el")],
    41: [("E' cubo ancora faremo", "EL cubo ancora faremo")],
    42: [("E nel duodecedron prima el cubo se disponga, S commo",
          "SE nel duodecedron prima el cubo se disponga, commo")],
    43: [("L tetracedron ancora, nel medesimo duodecedron",
          "EL tetracedron ancora, nel medesimo duodecedron")],
    44: [("a el cubo nello icocedron se prima in quello se faccia",
          "FORMASE el cubo nello icocedron se prima in quello se faccia")],
    45: [("oN è dubio: se in lo ditto icocedron se formi N el cubo",
          "NON è dubio: se in lo ditto icocedron se formi el cubo")],
    46: [("NDE, excelso Duca, per le cose discorse",
          "ONDE, excelso Duca, per le cose discorse")],
    47: [("E sopra, commo s'è visto excelso Duca, havemo D ciascuno",
          "DE sopra, commo s'è visto excelso Duca, havemo ciascuno")],
    48: [("I s tetracedron piano", "EL tetracedron piano")],
    49: [("o exacedron o vogliam dir cubo, piano solido ia vacuo",
          "LO exacedron o vogliam dir cubo, piano solido over vacuo")],
    50: [("°OCTOCEDRON piano, solido over vacuo, riceve in * sè 12 lince",
          "L'OCTOCEDRON piano, solido over vacuo, riceve in sè 12 linee")],
    51: [("o icocedron piano, solido over vacuo, contene",
          "LO icocedron piano, solido over vacuo, contene")],
    52: [("L duodecedron piano, solido over vacuo",
          "EL duodecedron piano, solido over vacuo")],
    53: [("N altro corpo, excelso Duca", "UN altro corpo, excelso Duca")],
    54: [("RA questi condecentemente, excelso Duca",
          "TRA questi condecentemente, excelso Duca")],
    55: [("ON me pare, excelso Duca, in dicti corpi più exN tenderme",
          "NON me pare, excelso Duca, in dicti corpi più extenderme")],
    56: [("| sphera per molti è stata diffinita", "LA sphera per molti è stata diffinita")],
    58: [("Vede excelso Duca, a piena notitia", "SEQUITA, excelso Duca, a piena notitia")],
    59: [("°ALTRA spetie over sorte de colonne", "L'ALTRA spetie over sorte de colonne")],
    60: [("pi seconda sorte de le laterate", "LA seconda sorte de le laterate")],
    61: [("N\" terzo luogo sonno le colonne", "NEL terzo luogo sonno le colonne")],
    62: [("ONVENIENTEMENTE ormai el modo a saper meC surare",
          "CONVENIENTEMENTE ormai el modo a saper mesurare")],
    63: [("OSTRATO el muodo a la dimensione de le roM tonde",
          "MOSTRATO el muodo a la dimensione de le rotonde")],
    64: [("EQUITA in ordine, excelso Duca, dover dire",
          "SEQUITA in ordine, excelso Duca, dover dire")],
    65: [("E pyramidi laterate, excelso Duca, sonno",
          "LE pyramidi laterate, excelso Duca, sonno")],
    66: [("A quantità e mesura giusta e precisa, excelso Du- [ ca,",
          "LA quantità e mesura giusta e precisa, excelso Duca,")],
    67: [("NS: 6° del 12°, excelso Duca", "NELLA 6° del 12°, excelso Duca")],
    68: [("Pi le pyramidi corte over scapezze", "PER le pyramidi corte over scapezze")],
    69: [("a ale a doverse dire de la dimensione", "SEGUE a doverse dire de la dimensione")],
    70: [("per dove non è ordine sempre fia confusione",
          "PERCHÈ dove non è ordine sempre fia confusione")],
    71: [("onNO alcuni vocabuli", "SONNO alcuni vocabuli")],
}

FOLIO_FIXES = [
    # positional repairs the sequence-solver cannot reach (verified by context)
    ("la Pros[r.]pectiva da postergare", "la Pros[12r.]pectiva da postergare"),
    ("nel suo 10°, [$or.] nel quale", "nel suo 10°, [80r.] nel quale"),
]

TEXT_FIXES = [
    # ff-ligature misread as ft, systematic throughout
    ("eftect", "effect"),
    ("aftlicta", "afflicta"),

    # --- headings whose opening line was absorbed into the previous chapter
    # (restored from the page images) ---
    ("d'appellare. Del primo effecto de una linea divisa secondo la no- "
     "## Capitulo VII. stra proportione.",
     "d'appellare.\n\n## Capitulo VII. Del primo effecto de una linea divisa "
     "secondo la nostra proportione."),
    ("fa manifesto. De lo icocedron piano, solido over vacuo; e de lo absciso, "
     "solido over vacuo: e de lo elevato, solido over ## Capitulo LI. vacuo.",
     "fa manifesto.\n\n## Capitulo LI. De lo icocedron piano, solido over vacuo; "
     "e de lo absciso, solido over vacuo; e de lo elevato, solido over vacuo."),
    ("se recomanda. Commo se habino retrovare tutti li dicti corpi ordinatamente "
     "commo sonno posti in questo facti in prospectiva; e ancora le lor forme "
     "materiali secondo la ## Capitulo LXX. lor tavola particulare posta patente "
     "in publico. [83v.]",
     "se recomanda.\n\n## Capitulo LXX. Commo se habino retrovare tutti li dicti "
     "corpi ordinatamente commo sonno posti in questo facti in prospectiva; e "
     "ancora le lor forme materiali secondo la lor tavola particulare posta "
     "patente in publico. [83v.]"),

    # --- Latin dedication heading noise ---
    ("“$< EXCELLENTISSIMO 2 PRINCIPI", "EXCELLENTISSIMO PRINCIPI"),

    # --- drop-cap damage in the sub-entries of the corpi chapters (48-54);
    # readings verified on the page images or by the chapters' own formula ---
    ("absciso. L tetracedron scapezzo o vogliam dire absciso",
     "absciso. EL tetracedron scapezzo o vogliam dire absciso"),
    ("[De lo elevato solido.] L tetracedron elevato o vogliam dir pontuto",
     "[De lo elevato solido.] EL tetracedron elevato o vogliam dir pontuto"),
    ("De lo scapezzo o absciso. o exacedron scapezzo over absciso",
     "De lo scapezzo o absciso. LO exacedron scapezzo over absciso"),
    ("De lo elevato. I° exacedron elevato", "De lo elevato. LO exacedron elevato"),
    ("[De lo absciso elevato solido.] O exacedron absciso elevato, solido over "
     "vacuo, [i ha linee over lati o coste 72",
     "[De lo absciso elevato solido.] LO exacedron absciso elevato, solido over "
     "vacuo, ha linee over lati o coste 72"),
    ("[Del tagliato piano solido. ] | °OCTOCEDRON absciso over tagliato",
     "[Del tagliato piano solido.] L'OCTOCEDRON absciso over tagliato"),
    ("[De lo elevato solido overo vacuo.] *'OCTOCEDRON elevato",
     "[De lo elevato solido overo vacuo.] L'OCTOCEDRON elevato"),
    ("[De lo absciso piano solido.] I° icocedron absciso piano",
     "[De lo absciso piano solido.] LO icocedron absciso piano"),
    ("Del solido elevato. o icocedron elevato, solido over vacuo, in sè ha E 90 linee",
     "Del solido elevato. LO icocedron elevato, solido over vacuo, in sè ha 90 linee"),
    ("[De lo elevato solido.] L duodecedron elevato",
     "[De lo elevato solido.] EL duodecedron elevato"),
    ("Del scapezzo elevato. L duodecedron absciso elevato",
     "Del scapezzo elevato. EL duodecedron absciso elevato"),
    ("[Del solido over vacuo elevato.] E' 26 basi solido over vacuo",
     "[Del solido over vacuo elevato.] EL 26 basi solido over vacuo"),

    # --- drop-cap damage in the Capitulo LXXI glossary entries
    # (verified on pp. 138-140) ---
    ("[De la ypothesi.] p= la ypothesi se deve intendere",
     "[De la ypothesi.] PER la ypothesi se deve intendere"),
    ("Che sia ypotumissa in geometria.] ian la ypotumissa in tutte le figure",
     "Che sia ypotumissa in geometria. PER la ypotumissa in tutte le figure"),
    ("ORAUSTO se intende una linea recta quale con- ( raro le extremità",
     "CORAUSTO se intende una linea recta quale congiongni le extremità"),
    (" ono de la pyramide vol dir", " CONO de la pyramide vol dir"),
    ("De la corda pentagonica. f Der pentagonica over pentagonale",
     "De la corda pentagonica. CORDA pentagonica over pentagonale"),
    ("Perpendiculare. A perpendiculare vol dire una linea recta elevata Li situata,",
     "Perpendiculare. LA perpendiculare vol dire una linea recta elevata o situata,"),
    ("Catheto. ( bioca importa el medesimo", "Catheto. CATHETO importa el medesimo"),
    ("Del diametro. IAMETRO propriamente, se intende nel cerchio DU linea recta",
     "Del diametro. DIAMETRO propriamente, se intende nel cerchio una linea recta"),
    ("Del paralelogrammo. ARALELOGRAMMO se intende",
     "Del paralelogrammo. PARALELOGRAMMO se intende"),
    ("IAGONALE principalmente se intende una linea D recta",
     "DIAGONALE principalmente se intende una linea recta"),
    ("ENTRO propriamente fia dicto, nel cerchio, quel api medio",
     "CENTRO propriamente fia dicto, nel cerchio, quel ponto medio"),
    ("Saetta. cinese: fia dicta quella linea recta",
     "Saetta. SAETTA fia dicta quella linea recta"),

    # --- drop-cap damage in paragraphs inside chapters (Euclid definitions,
    # "Demostratione" paragraphs) ---
    ("suoi extremi. NTESO comme la nostra proportione",
     "suoi extremi. INTESO comme la nostra proportione"),
    ("fa la sphera. PHERA fia quel che contene",
     "fa la sphera. SPHERA fia quel che contene"),
    ("[Del tetracedron in la sphera aponto.] ICO adonca, ditto corpo doverse",
     "[Del tetracedron in la sphera aponto.] DICO adonca, ditto corpo doverse"),
    ("doverse così formare: D cioè prima se prenda",
     "doverse così formare: cioè prima se prenda"),
    ("Demostratione de dicta diffinitione. OMMO sia el semicirculo .c. facto "
     "sopra la linea (° .ab.,",
     "Demostratione de dicta diffinitione. COMMO sia el semicirculo .c. facto "
     "sopra la linea .ab.,"),

    # --- figure-caption noise embedded mid-word (p. 87) ---
    ("cioè a quella inteIIl IIII coscia —_— VII VIII VIHI riore che",
     "cioè a quella interiore che"),
    # OCR'd page number embedded across a page turn (p. 56/57)
    ("continua over $6 congiongni", "continua over congiongni"),
    # "io" misread as "10" in the epistle close
    ("particularmente 10, indegno e misero peccatore",
     "particularmente io, indegno e misero peccatore"),
]
