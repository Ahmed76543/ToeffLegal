# Teil 51: BMW-Modelle aus Motea CH (louis/motea_RB.json) -> gen_PB.json
import json, re, os, io, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_yamaha as g

g.BRAND = 'BMW'
g.NAME = {'g310r':'G 310 R','g310gs':'G 310 GS','f900r':'F 900 R','f900xr':'F 900 XR','f800gs':'F 800 GS','f900gs':'F 900 GS','r1250gs':'R 1250 GS',
          's1000rr':'S 1000 RR','s1000r':'S 1000 R','s1000xr':'S 1000 XR','r1250rt':'R 1250 RT / R 1300 RT','rninet':'R nineT / R 12 nineT','r18':'R 18',
          'k1600':'K 1600 GT / GTL / B','r12':'R 12'}
g.GEN = {'g310r':2021,'g310gs':2021,'f900r':2020,'f900xr':2020,'f800gs':2024,'f900gs':2024,'r1250gs':2019,'s1000rr':2019,'s1000r':2021,
         's1000xr':2020,'r1250rt':2019,'rninet':2017,'r18':2020,'k1600':2017,'r12':2024}
g.RE = {'g310r':r'G ?310 ?R\b','g310gs':r'G ?310 ?GS','f900r':r'F ?900 ?R\b','f900xr':r'F ?900 ?XR','f800gs':r'F ?800 ?GS','f900gs':r'F ?900 ?GS',
        'r1250gs':r'R ?1250 ?GS','s1000rr':r'S ?1000 ?RR','s1000r':r'S ?1000 ?R\b','s1000xr':r'S ?1000 ?XR','r1250rt':r'R ?1[23][05]0 ?RT',
        'rninet':r'nine ?T','r18':r'R ?18\b','k1600':r'K ?1600','r12':r'R ?12\b(?! ?nine)'}
TOK = (r"(?:[GFRSKM] ?\d{2,4} ?(?:GS|GTL|GT|RR|RT|XR|R|B)?(?: (?:Adventure|Rallye|Trophy|HP|Sport|Pro|Grand America|Option 719|Classic|Pure|Scrambler|Urban G/S|Racer|S)\b)*|R ?(?:12 )?nine ?T(?: (?:Pure|Scrambler|Urban G/S|Racer|Option 719))?)")
g.MODTOK = re.compile(r"^(\s*(?:/|,|und|&|-)?\s*" + TOK + r"(?: \d{2,4}(?![\d-]))?\s*(?:\d\d'? ?- ?\d\d'?|\d\d\+|ab \d\d)?)+")

g.CATRE = [(r'Kennzeichen(?!.*Topcase)|Nummernschild','kennzeichen')] + g.CATRE
_st = g.split_title
JUNK = re.compile(r"^(?:(?:/|,|und|&|-|\s)*(?:\d{2,4}\b(?:'? ?- ?\d\d\b'?)?-?|\d\d\+|(?i:Adventure|Adv|Rallye|Trophy|HP|Sport|Pro|Pure|Scrambler|Racer|Option 719|Classic|Evo|Nine ?T|Octane|Grand America|Urban G/S)\b|RS\b|GS\b|GTL?\b|RR\b|RT\b|XR\b|R\b|B\b|S\b|[GFRSKM] ?\d{2,4} ?(?:GS|GTL|GT|RR|RT|XR|R|B)?\b|R ?(?:12 )?nine ?T)\s*)+")
def split_title(t, brand):
    pre, rest = _st(t, brand)
    rest = JUNK.sub('', rest).strip(' ,-/')
    return pre, rest
g.split_title = split_title

if __name__ == '__main__':
    R = g.load('motea_RB.json') or g.load('motea_RB_wip.json')
    prods = [x for x in R['P'].values()]
    P = g.motea({m: prods for m in g.NAME})
    P = [tuple(x.replace('ß', 'ss') if isinstance(x, str) and i not in (10, 11) else x for i, x in enumerate(p)) for p in P]
    json.dump(P, io.open(os.path.join(g.SP, 'gen_PB.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    from collections import Counter
    print(len(prods), 'Produkte ->', len(P), Counter(p[0] for p in P))
    if '-v' in sys.argv:
        for p in P: print(' | '.join(map(str, p[:9])))
