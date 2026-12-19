# Teil 50: KTM-Modelle aus Motea CH (louis/motea_RT.json) -> gen_PT.json
if __name__ == '__main__':
    raise SystemExit('Bitte scripts/prepare.py ktm aufrufen.')

import re
import gen_yamaha as g

g.BRAND = 'KTM'
g.NAME = {'duke125':'125 Duke','rc125':'RC 125','rc390':'RC 390','adv390':'390 Adventure','duke790':'790 Duke','duke890':'890 Duke','duke990':'990 Duke',
          'superduke':'1290/1390 Super Duke R','sdgt':'1290 Super Duke GT','smt890':'890 SMT','adv790':'790 Adventure','adv1290':'1290/1390 Super Adventure',
          'smc690':'690 SMC R','enduro690':'690 Enduro R'}
g.GEN = {'duke125':2021,'rc125':2022,'rc390':2022,'adv390':2020,'duke790':2023,'duke890':2021,'duke990':2024,'superduke':2020,'sdgt':2019,
         'smt890':2023,'adv790':2023,'adv1290':2021,'smc690':2019,'enduro690':2019}
g.RE = {'duke125':r'(?<!\d)125 ?Duke','rc125':r'RC ?125','rc390':r'RC ?390','adv390':r'(?<!\d)390 ?Adventure','duke790':r'(?<!\d)790 ?Duke',
        'duke890':r'(?<!\d)890 ?Duke','duke990':r'(?<!\d)990 ?Duke','superduke':r'1[23]90 ?Super ?Duke(?! ?GT)','sdgt':r'1290 ?Super ?Duke ?GT',
        'smt890':r'(?<!\d)890 ?SMT','adv790':r'(?<!\d)790 ?Adventure','adv1290':r'1[23]90 ?Super ?Adventure','smc690':r'(?<!\d)690 ?SMC','enduro690':r'(?<!\d)690 ?Enduro'}
TOK = (r"(?:\d{3,4} ?(?i:Super Duke|Super Adventure|Duke|Adventure|SMT|SMC|Enduro)(?: (?:R|S|GT|X|Evo|L|P|ST)\b)*|RC ?\d+|(?i:Duke))")
g.MODTOK = re.compile(r"^(\s*(?:/|,|und|&|-)?\s*" + TOK + r"(?: \d{2,4}(?![\d-]))?\s*(?:\d\d'? ?- ?\d\d'?|\d\d\+|ab \d\d)?)+")

g.CATRE = [(r'Kennzeichen(?!.*Topcase)|Nummernschild','kennzeichen')] + g.CATRE
_st = g.split_title
JUNK = re.compile(r"^(?:(?:/|,|und|&|-|\s)*(?:\d{2,4}\b(?:'? ?- ?\d\d\b'?)?-?|\d\d\+|R\b|S\b|GT\b|X\b|(?i:Evo|Adventure|Enduro|SMC|SMT|Duke)\b|Super Duke|Super Adventure|L\b|ST\b|\d{3,4} ?(?:Super Duke|Super Adventure|Duke|Adventure|SMT|SMC|Enduro|EXC|SX)|RC ?\d+|Duke|Adventure)\s*)+")
def split_title(t, brand):
    pre, rest = _st(t, brand)
    rest = JUNK.sub('', rest).strip(' ,-/')
    return pre, rest
g.split_title = split_title
