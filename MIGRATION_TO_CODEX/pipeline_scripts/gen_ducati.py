# Teil 52: Ducati-Modelle aus Motea CH (louis/motea_RD.json) -> gen_PD.json
import json, re, os, io, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_yamaha as g

g.BRAND = 'Ducati'
g.NAME = {'scrambler':'Scrambler 800','sfv2':'Streetfighter V2','sfv4':'Streetfighter V4','paniv2':'Panigale V2','paniv4':'Panigale V4',
          'supersport':'SuperSport 950','mtsv2':'Multistrada V2 / 950','mtsv4':'Multistrada V4','desertx':'DesertX','diavel':'Diavel V4',
          'xdiavel':'XDiavel','hyper950':'Hypermotard 950','hyper698':'Hypermotard 698 Mono'}
g.GEN = {'scrambler':2015,'sfv2':2022,'sfv4':2020,'paniv2':2020,'paniv4':2018,'supersport':2021,'mtsv2':2019,'mtsv4':2021,'desertx':2022,
         'diavel':2019,'xdiavel':2016,'hyper950':2019,'hyper698':2024}
g.RE = {'scrambler':r'Scrambler(?! ?1100)','sfv2':r'Streetfighter ?V2','sfv4':r'Streetfighter ?V4','paniv2':r'Panigale ?V2|Panigale ?9[05]9',
        'paniv4':r'Panigale ?V4','supersport':r'Super ?Sport','mtsv2':r'Multistrada ?(V2|950)','mtsv4':r'Multistrada ?V4',
        'desertx':r'Desert ?X','diavel':r'(?<!X)Diavel','xdiavel':r'XDiavel|X ?Diavel','hyper950':r'Hypermotard ?9[35]0','hyper698':r'Hypermotard ?698'}
TOK = (r"(?:(?i:Scrambler|Streetfighter|Panigale|Super ?Sport|Multistrada|Desert ?X|X ?Diavel|Diavel|Hypermotard|Monster)(?: ?(?:V2|V4|\d{3,4}))?(?: (?:S|SP|SP2|R|RS|Pikes Peak|Rally|Lamborghini|Icon|Full Throttle|Nightshift|Café Racer|Desert Sled|Urban Enduro|Mono|Dark|Black Star|Nero|RVE|Grand Tour|Discovery|Travel|Enduro)\b)*)")
g.MODTOK = re.compile(r"^(\s*(?:/|,|und|&|-)?\s*" + TOK + r"(?: \d{2,4}(?![\d-]))?\s*(?:\d\d'? ?- ?\d\d'?|\d\d\+|ab \d\d)?)+")

g.CATRE = [(r'Kennzeichen(?!.*Topcase)|Nummernschild','kennzeichen')] + g.CATRE
_st = g.split_title
JUNK = re.compile(r"^(?:(?:/|,|und|&|-|\s)*(?:\d{2,4}\b(?:'? ?- ?\d\d\b'?)?-?|\d\d\+|V2\b|V4\b|S\b|SP2?\b|R\b|RS\b|(?i:Pikes Peak|Rally|Night ?Shift|Sport|Lamborghini|Icon|Full Throttle|Nightshift|Café Racer|Cafe Racer|Desert Sled|Urban Enduro|Mono|Dark|Black Star|Nero|RVE|Grand Tour|Discovery|Travel|Enduro|Evo|Scrambler|Streetfighter|Panigale|Super ?Sport|Multistrada|Desert ?X|X ?Diavel|Diavel|Hypermotard|Monster)\b)\s*)+")
def split_title(t, brand):
    pre, rest = _st(t, brand)
    rest = JUNK.sub('', rest).strip(' ,-/')
    return pre, rest
g.split_title = split_title

if __name__ == '__main__':
    R = g.load('motea_RD.json') or g.load('motea_RD_wip.json')
    prods = [x for x in R['P'].values()]
    P = g.motea({m: prods for m in g.NAME})
    P = [tuple(x.replace('ß', 'ss') if isinstance(x, str) and i not in (10, 11) else x for i, x in enumerate(p)) for p in P]
    json.dump(P, io.open(os.path.join(g.SP, 'gen_PD.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    from collections import Counter
    print(len(prods), 'Produkte ->', len(P), Counter(p[0] for p in P))
    if '-v' in sys.argv:
        for p in P: print(' | '.join(map(str, p[:9])))
