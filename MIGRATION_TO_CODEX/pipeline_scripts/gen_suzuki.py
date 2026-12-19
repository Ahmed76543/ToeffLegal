# Teil 49: Suzuki-Modelle aus Motea CH (louis/motea_RS.json) -> gen_PS.json
import json, re, os, io, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_yamaha as g

g.BRAND = 'Suzuki'
g.NAME = {'gsxs125':'GSX-S125','gsxr125':'GSX-R125','sv650':'SV650','gsx8s':'GSX-8S','gsxs950':'GSX-S950','gsxs1000':'GSX-S1000','katana':'Katana',
          'gsx8t':'GSX-8T / 8TT','gsx8r':'GSX-8R','gsxr1000':'GSX-R1000','hayabusa':'Hayabusa','gsxs1000gt':'GSX-S1000GT','vstrom650':'V-Strom 650',
          'vstrom800':'V-Strom 800','vstrom1050':'V-Strom 1050','drz4':'DR-Z4S / DR-Z4SM'}
g.GEN = {'gsxs125':2021,'gsxr125':2021,'sv650':2021,'gsx8s':2023,'gsxs950':2021,'gsxs1000':2021,'katana':2019,'gsx8t':2025,'gsx8r':2024,
         'gsxr1000':2017,'hayabusa':2021,'gsxs1000gt':2022,'vstrom650':2017,'vstrom800':2023,'vstrom1050':2020,'drz4':2025}
g.RE = {'gsxs125':r'GSX[- ]?S[- ]?125','gsxr125':r'GSX[- ]?R[- ]?125','sv650':r'SV[- ]?650','gsx8s':r'GSX[- ]?8[- ]?S\b','gsxs950':r'GSX[- ]?S[- ]?950',
        'gsxs1000':r'GSX[- ]?S[- ]?1000(?![- ]?(GT|F))','katana':r'Katana','gsx8t':r'GSX[- ]?8[- ]?TT?\b','gsx8r':r'GSX[- ]?8[- ]?R\b',
        'gsxr1000':r'GSX[- ]?R[- ]?1000','hayabusa':r'Hayabusa|GSX[- ]?1300[- ]?R','gsxs1000gt':r'GSX[- ]?S[- ]?1000[- ]?GT',
        'vstrom650':r'V[- ]?Strom[- ]?650|DL[- ]?650','vstrom800':r'V[- ]?Strom[- ]?800|DL[- ]?800','vstrom1050':r'V[- ]?Strom[- ]?1050|DL[- ]?1050',
        'drz4':r'DR[- ]?Z[- ]?4'}
TOK = (r"(?:(?i:GSX)[- ]?(?:S|R|8)?[- ]?\d*\w*(?:[- ](?:GT\+?|GX|TT|T|S|R|DE|XT)\b)*|(?i:SV)[- ]?\d+\w*|(?i:V-?Strom)(?: \d+)?|DL[- ]?\d+\w*|(?i:Katana)|(?i:Hayabusa)|DR-?Z\d*\w*)")
g.MODTOK = re.compile(r"^(\s*(?:/|,|und|&|-)?\s*" + TOK + r"(?: \d{2,4}(?![\d-]))?(?: (?:GT\+?|GX|DE|XT|ABS|SE|TT|SM|S)\b)*\s*(?:\d\d'? ?- ?\d\d'?|\d\d\+|ab \d\d)?)+")

g.CATRE = [(r'Kennzeichen(?!.*Topcase)|Nummernschild','kennzeichen')] + g.CATRE
_st = g.split_title
JUNK = re.compile(r"^(?:(?:/|,|und|&|-|\s)*(?:\d{2,4}\b(?:'? ?- ?\d\d\b'?)?-?|\d\d\+|GT\+?|GX|DE|XT|ABS|SE|TT|SM|S\b|R\b|F\b|(?:GSX|SV|DL|GSF|GSR|VZ|VL|AN|UH)[- ]?[A-Z]?[- ]?\d+\w*|V-?Strom(?: \d+)?|Katana|Hayabusa|Bandit|Burgman)\s*)+")
def split_title(t, brand):
    pre, rest = _st(t, brand)
    rest = JUNK.sub('', rest).strip(' ,-/')
    return pre, rest
g.split_title = split_title

if __name__ == '__main__':
    R = g.load('motea_RS.json') or g.load('motea_RS_wip.json')
    prods = [x for x in R['P'].values()]
    P = g.motea({m: prods for m in g.NAME})
    P = [tuple(x.replace('ß', 'ss') if isinstance(x, str) and i not in (10, 11) else x for i, x in enumerate(p)) for p in P]
    json.dump(P, io.open(os.path.join(g.SP, 'gen_PS.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    from collections import Counter
    print(len(prods), 'Produkte ->', len(P), Counter(p[0] for p in P))
    if '-v' in sys.argv:
        for p in P: print(' | '.join(map(str, p[:9])))
