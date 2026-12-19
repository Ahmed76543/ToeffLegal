# Teil 53: Triumph-Modelle aus Motea CH (louis/motea_RTR.json) -> gen_PTR.json
import json, re, os, io, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_yamaha as g

g.BRAND = 'Triumph'
g.NAME = {'speedtriple':'Speed Triple 1200','daytona660':'Daytona 660','tigersport660':'Tiger Sport 660','tigersport800':'Tiger Sport 800',
          'tiger900':'Tiger 900','tiger1200':'Tiger 1200','speed400':'Speed 400','scrambler400':'Scrambler 400 X','speedtwin900':'Speed Twin 900',
          'speedtwin1200':'Speed Twin 1200','bonneville':'Bonneville T100 / T120','scrambler1200':'Scrambler 900 / 1200','bobber':'Bonneville Bobber',
          'rocket3':'Rocket 3'}
g.GEN = {'speedtriple':2021,'daytona660':2024,'tigersport660':2022,'tigersport800':2025,'tiger900':2020,'tiger1200':2022,'speed400':2024,
         'scrambler400':2024,'speedtwin900':2019,'speedtwin1200':2019,'bonneville':2017,'scrambler1200':2019,'bobber':2017,'rocket3':2019}
g.RE = {'speedtriple':r'Speed ?Triple(?! ?1050)','daytona660':r'Daytona ?660','tigersport660':r'Tiger ?Sport ?660','tigersport800':r'Tiger ?Sport ?800',
        'tiger900':r'Tiger ?(900|850)','tiger1200':r'Tiger ?1200','speed400':r'Speed ?400','scrambler400':r'Scrambler ?400',
        'speedtwin900':r'Speed ?Twin ?900|Street ?Twin','speedtwin1200':r'Speed ?Twin(?! ?900)','bonneville':r'Bonneville ?T1[02]0|(?<![\w-])T1[02]0\b',
        'scrambler1200':r'Scrambler ?(900|1200)|Street ?Scrambler','bobber':r'Bobber','rocket3':r'Rocket ?(3|III)\b'}
TOK = (r"(?:(?i:Speed Triple|Speed Twin|Street Twin|Street Scrambler|Street Triple|Tiger Sport|Tiger|Daytona|Trident|Scrambler|Speed|Bonneville|Thruxton|Rocket)(?: ?(?:\d{3,4}|III|3|T1[02]0))?(?: (?:RS|RR|R|S|X|XC|XCx|XCa|XR|XRx|XRT|GT|Pro|Rally|Explorer|Lowride|Black|TFC|Speedmaster|Bobber|Black|GT Pro|Rally Pro)\b)*|T1[02]0)")
g.MODTOK = re.compile(r"^(\s*(?:/|,|und|&|-)?\s*" + TOK + r"(?: \d{2,4}(?![\d-]))?\s*(?:\d\d'? ?- ?\d\d'?|\d\d\+|ab \d\d)?)+")

g.CATRE = [(r'Kennzeichen(?!.*Topcase)|Nummernschild','kennzeichen')] + g.CATRE
_st = g.split_title
JUNK = re.compile(r"^(?:(?:/|,|und|&|-|\s)*(?:\d{2,4}\b(?:'? ?- ?\d\d\b'?)?-?|\d\d\+|RS\b|RR\b|R\b|S\b|X\b|XC\w*\b|XR\w*\b|XE\b|GT\b|T1[02]0\b|(?i:Pro|Rally|Explorer|Lowride|Black|TFC|Speedmaster|Bobber|Sport|Speed Triple|Speed Twin|Street Twin|Street Scrambler|Tiger|Daytona|Trident|Scrambler|Speed|Bonneville|Thruxton|Rocket|Evo)\b)\s*)+")
def split_title(t, brand):
    pre, rest = _st(t, brand)
    rest = JUNK.sub('', rest).strip(' ,-/')
    return pre, rest
g.split_title = split_title

if __name__ == '__main__':
    R = g.load('motea_RTR.json') or g.load('motea_RTR_wip.json')
    prods = [x for x in R['P'].values()]
    P = g.motea({m: prods for m in g.NAME})
    P = [tuple(x.replace('ß', 'ss') if isinstance(x, str) and i not in (10, 11) else x for i, x in enumerate(p)) for p in P]
    json.dump(P, io.open(os.path.join(g.SP, 'gen_PTR.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    from collections import Counter
    print(len(prods), 'Produkte ->', len(P), Counter(p[0] for p in P))
    if '-v' in sys.argv:
        for p in P: print(' | '.join(map(str, p[:9])))
