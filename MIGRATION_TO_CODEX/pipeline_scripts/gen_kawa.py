# Teil 47: Kawasaki-Modelle aus Motea CH (louis/motea_RK.json) -> gen_PK.json
import json, re, os, io, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_yamaha as g

g.BRAND = 'Kawasaki'
g.NAME = {'ninja125':'Ninja 125','z125':'Z125','ninja500':'Ninja 500','z500':'Z500','elim500':'Eliminator 500','ninja650':'Ninja 650',
          'z650':'Z650','z650rs':'Z650RS','versys650':'Versys 650','z900rs':'Z900RS','zx4rr':'Ninja ZX-4RR','zx6r':'Ninja ZX-6R',
          'zx10r':'Ninja ZX-10R','ninja1000sx':'Ninja 1000SX','zh2':'Z H2','versys1000':'Versys 1000','w800':'W800','vulcans':'Vulcan S'}
g.GEN = {'ninja125':2019,'z125':2019,'ninja500':2024,'z500':2024,'elim500':2024,'ninja650':2020,'z650':2020,'z650rs':2022,'versys650':2022,
         'z900rs':2018,'zx4rr':2023,'zx6r':2019,'zx10r':2021,'ninja1000sx':2020,'zh2':2020,'versys1000':2019,'w800':2019,'vulcans':2015}
g.RE = {'ninja125':r'Ninja[- ]?125','z125':r'(?<![\w-])Z[- ]?125','ninja500':r'Ninja[- ]?500','z500':r'(?<![\w-])Z[- ]?500',
        'elim500':r'Eliminator','ninja650':r'Ninja[- ]?650','z650':r'(?<![\w-])Z[- ]?650(?![- ]?RS)','z650rs':r'(?<![\w-])Z[- ]?650[- ]?RS',
        'versys650':r'Versys[- ]?650','z900rs':r'(?<![\w-])Z[- ]?900[- ]?RS','zx4rr':r'ZX[- ]?4R','zx6r':r'ZX[- ]?6R|ZX[- ]?636',
        'zx10r':r'ZX[- ]?10R','ninja1000sx':r'Ninja[- ]?1[01]00[- ]?SX|Z[- ]?1000[- ]?SX','zh2':r'(?<![\w-])Z[- ]?H2',
        'versys1000':r'Versys[- ]?1[01]00','w800':r'(?<![\w-])W[- ]?800','vulcans':r'Vulcan[- ]?(S\b|650)'}
TOK = (r"(?:(?i:Ninja)(?:[- ](?:ZX-?\d+\w*|\d+\w*|H2\w*|e-1))?|ZX-?\d+\w*|(?i:Versys)(?:[- ]?X)?(?:[- ]?\d+)?|(?i:Vulcan)(?: S\b| \d+)?"
       r"|(?i:Eliminator)(?: \d+)?|Z ?H2|Z ?\d+\w*|W ?\d+\w*|H2\w*|ER-?\d\w*)")
g.MODTOK = re.compile(r"^(\s*(?:/|,|und|&|-)?\s*" + TOK + r"(?: \d{2,4}(?![\d-]))?(?: (?:RS|SX|SE|RR|Tourer|Performance|ABS|Café|Cafe|Plus|Sport|Grand Tourer)\b)*\s*(?:\d\d'? ?- ?\d\d'?|\d\d\+|ab \d\d)?)+")

_st = g.split_title
JUNK = re.compile(r"^(?:(?:/|,|und|&|-|\s)*(?:\d{2,4}\b(?:'? ?- ?\d\d\b'?)?-?|\d\d\+|SE|SX|RS|S\b|R\b|Cafe|Café|e(?= /)|Z ?H2|H2|SX|Tourer|Performance|ABS)\s*)+")
def split_title(t, brand):
    pre, rest = _st(t, brand)
    rest = JUNK.sub('', rest).strip(' ,-/')
    return pre, rest
g.split_title = split_title

if __name__ == '__main__':
    R = g.load('motea_RK.json')
    prods = list(R['P'].values()) if 'P' in R else []
    # jedes Produkt gegen jedes Modell pruefen (motea() filtert per Fitment-Zeile)
    P = g.motea({m: prods for m in g.NAME})
    P = [tuple(x.replace('ß', 'ss') if isinstance(x, str) and i not in (10, 11) else x for i, x in enumerate(p)) for p in P]
    json.dump(P, io.open(os.path.join(g.SP, 'gen_PK.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    from collections import Counter
    print(len(prods), 'Produkte ->', len(P), Counter(p[0] for p in P))
    if '-v' in sys.argv:
        for p in P: print(' | '.join(map(str, p[:9])))
