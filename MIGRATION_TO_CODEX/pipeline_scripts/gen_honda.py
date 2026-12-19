# Teil 48: Honda-Modelle aus Motea CH (louis/motea_RH.json) -> gen_PH.json
import json, re, os, io, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_yamaha as g

g.BRAND = 'Honda'
g.NAME = {'cb125r':'CB125R','grom':'MSX125 Grom','monkey':'Monkey 125','cb500f':'CB500 Hornet / CB500F','cbr500r':'CBR500R','nx500':'NX500 / CB500X',
          'cl500':'CL500','rebel500':'Rebel 500','cbr650r':'CBR650R','hornet750':'CB750 Hornet','transalp':'XL750 Transalp','cb1000hornet':'CB1000 Hornet',
          'cb1000r':'CB1000R','fireblade':'CBR1000RR-R Fireblade','cbr600rr':'CBR600RR','africatwin':'CRF1100L Africa Twin','nt1100':'NT1100',
          'rebel1100':'Rebel 1100','goldwing':'Gold Wing'}
g.GEN = {'cb125r':2021,'grom':2021,'monkey':2018,'cb500f':2022,'cbr500r':2022,'nx500':2022,'cl500':2023,'rebel500':2020,'cbr650r':2021,
         'hornet750':2023,'transalp':2023,'cb1000hornet':2025,'cb1000r':2021,'fireblade':2020,'cbr600rr':2024,'africatwin':2020,'nt1100':2022,
         'rebel1100':2021,'goldwing':2018}
g.RE = {'cb125r':r'CB[- ]?125[- ]?R\b','grom':r'MSX[- ]?125|Grom','monkey':r'Monkey|Z[- ]?125[- ]?MA','cb500f':r'CB[- ]?500[- ]?(F\b|Hornet)|Hornet[- ]?500',
        'cbr500r':r'CBR[- ]?500','nx500':r'NX[- ]?500|CB[- ]?500[- ]?X','cl500':r'CL[- ]?500','rebel500':r'(Rebel|CMX)[- ]?500',
        'cbr650r':r'CBR[- ]?650[- ]?R','hornet750':r'(CB[- ]?)?750[- ]?Hornet|Hornet[- ]?750','transalp':r'Transalp|XL[- ]?750',
        'cb1000hornet':r'(CB[- ]?)?1000[- ]?Hornet|Hornet[- ]?1000','cb1000r':r'CB[- ]?1000[- ]?R(?!R)\b','fireblade':r'CBR[- ]?1000[- ]?RR|Fireblade',
        'cbr600rr':r'CBR[- ]?600[- ]?RR','africatwin':r'Africa[- ]?Twin|CRF[- ]?1[01]00','nt1100':r'NT[- ]?1100','rebel1100':r'(Rebel|CMX)[- ]?1100',
        'goldwing':r'Gold[- ]?Wing|GL[- ]?1800'}
TOK = (r"(?:(?i:CBR|CB|CL|NX|NT|XL|CRF|GL|CMX|MSX|VFR|NC|X-ADV)[- ]?\d+\w*(?:[- ](?:RR-R|RR|R|F|X|L|V|SP|DCT|Hornet)\b)*"
       r"|(?i:Rebel)(?: \d+)?|(?i:Monkey)(?: \d+)?|(?i:Grom)|(?i:Transalp)|(?i:Africa Twin)|(?i:Fireblade)|(?i:Gold ?Wing)|(?i:Hornet)(?: \d+)?)")
g.MODTOK = re.compile(r"^(\s*(?:/|,|und|&|-)?\s*" + TOK + r"(?: \d{2,4}(?![\d-]))?(?: (?:SP|SE|ABS|DCT|Adventure Sports|Adventure|Sports|Tour|Bagger|ES|Neo Sports Café|Cafe|Café|Fireblade|Hornet|Transalp|Africa Twin)\b)*\s*(?:\d\d'? ?- ?\d\d'?|\d\d\+|ab \d\d)?)+")

g.CATRE = [(r'Kennzeichen(?!.*Topcase)|Nummernschild','kennzeichen')] + g.CATRE
_st = g.split_title
JUNK = re.compile(r"^(?:(?:/|,|und|&|-|\s)*(?:\d{2,4}\b(?:'? ?- ?\d\d\b'?)?-?|\d\d\+|SP|SE|ABS|DCT|ES|S\b|R\b|RR\b|F\b|X\b|Adventure Sports|Adventure|Sports|Tour|Hornet|Fireblade|Neo Sports Caf(?:e|é)|Integra|X-ADV(?: \d+)?|ADV(?: \d+)?|(?:CBR?|CB|CL|CRF|MSX|NC|PCX|SH|VFR|NT|XL|GL|CMX|Forza) ?\d+\w*(?: [A-Z]{1,2}\b)?|Grom|Monkey|Rebel|Transalp|Africa Twin|Gold ?Wing)\s*)+")
def split_title(t, brand):
    pre, rest = _st(t, brand)
    rest = JUNK.sub('', rest).strip(' ,-/')
    return pre, rest
g.split_title = split_title

if __name__ == '__main__':
    R = g.load('motea_RH.json') or g.load('motea_RH_wip.json')
    prods = [x for x in R['P'].values()]
    P = g.motea({m: prods for m in g.NAME})
    P = [tuple(x.replace('ß', 'ss') if isinstance(x, str) and i not in (10, 11) else x for i, x in enumerate(p)) for p in P]
    json.dump(P, io.open(os.path.join(g.SP, 'gen_PH.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    from collections import Counter
    print(len(prods), 'Produkte ->', len(P), Counter(p[0] for p in P))
    if '-v' in sys.argv:
        for p in P: print(' | '.join(map(str, p[:9])))
