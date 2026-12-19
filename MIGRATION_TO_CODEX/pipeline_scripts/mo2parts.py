"""Motea CH: Angebote an bestehende Teile hängen oder eigene Teile anlegen.
Liest louis/parts_off.json + louis/fc_parts.json (Ausgabe von fc2parts.py) und louis/mo.json.
Schreibt beide Dateien zurück und louis/mo_parts.json."""
import io, json, re, sys, html
from collections import Counter, defaultdict
ROOT = sys.argv[1]
src = io.open(ROOT + '/fc2parts.py', encoding='utf-8').read()
ns = {'re': re, 'json': json, 'io': io, 'html': html, 'Counter': Counter, 'defaultdict': defaultdict, 'sys': sys}
exec(src[src.index('# Klassifizierer'):src.index('out = defaultdict(list)')].replace("ROOT + '/louis3.py'", repr(ROOT + '/louis3.py')), ns)
cls, judge, toks, nb, KIT, MOD, NEED, LABEL = (ns[k] for k in ('cls', 'judge', 'toks', 'nb', 'KIT', 'MOD', 'NEED', 'LABEL'))

louis = json.load(io.open(ROOT + '/louis/parts_off.json', encoding='utf-8'))
fcp = json.load(io.open(ROOT + '/louis/fc_parts.json', encoding='utf-8'))
mo = json.load(io.open(ROOT + '/louis/mo.json', encoding='utf-8'))

# Modellmuster für Motea-Namen ("passend für Yamaha MT-07 21-24")
MRX = {
 'mt07': r'MT-?07(?![\d])(?!.*Tracer)', 'z900': r'Z ?900(?! ?RS)', 'cb650r': r'CB ?650 ?R\b', 'st765': r'Street Triple(?: 765)?(?: [RS/ ]+| RS| R)?',
 'monster': r'Monster(?: 937| \+| Plus| SP)?', 'gs1300': r'R ?1300 ?GS(?! ?Adv)', 't700': r'T[ée]n[ée]r[ée] ?700', 'adv890': r'890 ?Adventure',
 'duke390': r'390 ?Duke|Duke ?390', 'mt09': r'MT-?09(?!.*Tracer)', 'trident': r'Trident(?: 660)?'}
EXCL = {'monster': r'696|796|821|1200|797|1100|S2R|S4R|M900', 'st765': r'675|\b(0[0-9]|1[0-6])\s*-', 'mt07': r'Tracer|XSR', 'mt09': r'Tracer|XSR', 'z900': r'Z ?900 ?RS'}

SPEC = {'monster': r'Monster 937', 'trident': r'Trident 660', 'st765': r'Street Triple 765', 'gs1300': r'R ?1300 ?GS', 't700': r'T[ée]n[ée]r[ée] ?700',
        'cb650r': r'CB ?650 ?R', 'adv890': r'890 ?Adventure'}
NOPART = re.compile(r'Motorradheber|Montagest[äa]nder|Rangierhilfe|Reifenmontier|Mover|Lenkkopfst[äa]nder|Zeltgarage|Faltgarage|Abdeckplane|Alarm|schloss|Sturzb[üu]geltasche|Schutzb[üu]geltasche|Tankpad|Prismabuchse|Racingadapter|Tragegriff|Tragegurt|Hebelsch[üu]tzer|Garage|Spar-Set|Set:|Smartphone|Quad|mit Tourenscheibe|Rennzelt|Sturzb[üu]gel oben \+|Set Sturzb[üu]gel.*\+', re.I)
def yr_after(n, m):
    mt = re.search(MRX[m], n, re.I)
    if not mt: return None, False
    tail = n[mt.end():mt.end() + 40]
    y = re.search(r'(?:ab |Bj\.? ?)?\b(\d{2}|20\d{2})\s*-\s*(\d{2}|20\d{2})?(?!\d)', tail)
    if not y: y = re.search(r'\bab (20\d{2}|\d{2})\b', tail)
    if not y: return None, True
    a = int(y.group(1)) % 100 + 2000
    b = (int(y.group(2)) % 100 + 2000) if y.lastindex >= 2 and y.group(2) else 2100
    return (a, b), True

def fits(m, name, slug):
    y, hit = yr_after(name, m)
    if not hit: return False, None
    if EXCL.get(m) and re.search(EXCL[m], name, re.I) and not re.search(MRX[m] + r'.{0,25}\b(2[0-6])\s*-', name, re.I): return False, None
    if not y:
        # ohne Baujahr nur bei eindeutiger Modellbezeichnung (keine Generationswechsel-Gefahr)
        return (m in SPEC and re.search(SPEC[m], name, re.I) is not None), None
    gen, need = NEED[m]
    a, b = y
    return (gen - 2 <= a <= need and b >= need), y

BR = ['SW-Motech', 'Hepco & Becker', 'Hepco&Becker', 'GIVI', 'Givi', 'Kappa', 'SHAD', 'Shad', 'R&G', 'Rizoma', 'Puig', 'PUIG', 'Akrapovic', 'Arrow', 'Mivv', 'LeoVince', 'IXIL', 'Ixil', 'Highsider', 'HIGHSIDER',
      'Kellermann', 'Barracuda', 'Bihr', 'Oxford', 'Kriega', 'Ermax', 'MRA', 'K&N', 'DID', 'Brembo', 'EBC', 'TRW', 'Ferodo', 'Galfer', 'V-Trec', 'ConStands', 'Lightech', 'Gilles', 'Evotech', 'Touratech',
      'Wunderlich', 'Isotta', 'Bagster', 'Tourmax', 'JMP', 'Motea', 'MOTEA', 'Moto-Detail', 'GPR', 'Spark', 'Zieger', 'Vparts', 'Free Spirits', 'Daytona', 'Booster', 'Hiplus', 'Craftride', 'Bagtecs',
      'Lone Rider', 'Enduristan', 'Moto Discovery', 'Heed', 'Wingrid', 'Vstrom', 'Hyperpro', 'Wilbers', 'YSS', 'Bitubo', 'Öhlins', 'Ohlins', 'Sprint Filter', 'BMC', 'Pipercross', 'Regina', 'Esjot', 'JT', 'Renthal', 'Supersprox',
      'LSL', 'ABM', 'Gilles Tooling', 'Domino', 'Magura', 'Tommaselli', 'Stomp', 'Eazi-Grip', 'TechSpec', 'Motoskill', 'Kuryakyn', 'Proton', 'Customacces', 'Wrs', 'WRS', 'MRA', 'Powerbronze', 'Dart', 'Zaddox', 'Motoguard', 'MOTO GUARD', 'Moto Guard', 'Airoad', 'Tourtecs', 'XDure', 'XDURE', 'Bagtecs', 'Craftride']
def brand(n):
    for b in sorted(BR, key=len, reverse=True):
        if re.search(r'(?<![A-Za-z])' + re.escape(b) + r'(?![A-Za-z])', n): return {'MOTEA': 'Motea', 'PUIG': 'Puig', 'HIGHSIDER': 'Highsider', 'Givi': 'GIVI', 'Shad': 'SHAD', 'Ixil': 'IXIL', 'Hepco&Becker': 'Hepco & Becker', 'Ohlins': 'Öhlins', 'Wrs': 'WRS', 'MOTO GUARD': 'Motoguard', 'Moto Guard': 'Motoguard', 'XDURE': 'XDure'}.get(b, b)
    return ''

def clean(n):
    n = html.unescape(n or '')
    n = re.sub(r'_\d+$', '', n).strip()
    n = re.sub(r'\s+DPL\w*', '', n)
    return n

pool = defaultdict(list)
for src_ in (louis, fcp):
    for m, arr in src_.items():
        for o in arr: pool[(m, o['c'])].append(o)

best = {}; skipped = Counter()
for x in mo:
    n = clean(x.get('n')); slug = (x['u'].rsplit('/', 1)[-1]).replace('-', ' ')
    v = x.get('v')
    if not n or not v: skipped['leer'] += 1; continue
    c = cls(n)
    if not c: skipped['kategorie'] += 1; continue
    if (' + ' in n or '2er-Set' in n) and c != 'gepaeck': skipped['bundle'] += 1; continue
    if KIT.search(n) or NOPART.search(n): skipped['zubehoer'] += 1; continue
    br = brand(n)
    for m in MOD:
        ok, y = fits(m, n, slug)
        if not ok: continue
        key = (m, x['u'])
        best[key] = dict(m=m, c=c, br=br or 'Motea', n=n, v=v, old=x.get('old'), u=x['u'], img=x.get('img') or '', y=y)

def side(q): return set(re.findall(r'links|rechts|oberer|unterer|vorne|hinten|kurz|lang', q.lower()))
COLW = r'(matt|mattschwarz|schwarz|sw|silber|silbern|rot|blau|gold|grau|titan|orange|grün|carbon|look|klar|getönt|dunkel|hell|rauchgrau|weiss|weiß|chrom|poliert|eloxiert|stark|leicht|starkgetönt|leichtgetönt|graphit|transparent)'
def core(n):
    n = re.sub(r'(passend )?f[üu]r\s+(Yamaha|Kawasaki|Honda|Triumph|Ducati|BMW|KTM).*?(\d{2}\s*-\s*\d{0,2}|$)', ' ', n, flags=re.I)
    n = re.sub(r'\d{4,5}[a-zA-Z]|DPL\w*', ' ', n)
    return re.sub(COLW, ' ', n, flags=re.I)
LINE = lambda t: {x for x in t if re.search(r'[a-z]', x) and re.search(r'\d', x) and len(x) <= 5}
pairs = []
for key, it in best.items():
    tf = toks(core(it['n']), it['br'], it['m'])
    for o in pool.get((it['m'], it['c']), []):
        if nb(o['br']) != nb(it['br']): continue
        to = toks(core(o['n'] + ' ' + (o.get('t') or '')), o['br'], it['m'])
        if not tf or not to or side(it['n']) != side(o['n'] + ' ' + (o.get('t') or '')): continue
        j = len(tf & to) / len(tf | to)
        if LINE(tf) & LINE(to): j = max(j, 0.55)
        ov = o['v'] * (0.94 if o['cur'] == 'EUR' else 1)
        ratio = it['v'] / (ov + 0.01)
        if j >= 0.5 and 0.6 <= ratio <= 1.6: pairs.append((j, key, id(o), o))
pairs.sort(key=lambda p: -p[0]); usedk, usedo = set(), set(); offers = 0
for j, key, oid, o in pairs:
    if key in usedk or oid in usedo: continue
    usedk.add(key); usedo.add(oid); it = best[key]
    o.setdefault('o', []).append(dict(shop='Motea CH', cur='CHF', v=it['v'], url=it['u'], note='Preis inkl. MWST und Zoll'))
    if not o.get('img') and it['img']: o['img'] = it['img']
    offers += 1
    print('  MATCH', it['m'], '|', it['n'][:60], it['v'], '<->', o['n'], o.get('t') or '', o['v'], o['cur'])

MC = {(best[k]['m'], best[k]['c'], re.sub(r'\W+', ' ', core(best[k]['n']).lower()).strip()) for k in usedk}
out = defaultdict(list); seen = set(); CAP = Counter()
best = dict(sorted(best.items(), key=lambda kv: kv[1]['v']))
for key, it in best.items():
    if key in usedk: continue
    if (it['m'], it['c'], re.sub(r'\W+', ' ', core(it['n']).lower()).strip()) in MC: continue
    m, c, br, n = it['m'], it['c'], it['br'], it['n']
    COL = r'\b(matt|mattschwarz|schwarz|sw|silber|silbern|rot|blau|gold|grau|titan|orange|grün|carbon|look|klar|getönt|dunkel|hell|rauchgrau|weiss|weiß|chrom|poliert|eloxiert|moto2|rs|r|dpl\w*|\d+[a-z]|[a-z]{0,3}\d{2,}[a-z]*)\b'
    nn = re.sub(r'(passend )?f[üu]r .*?(\d{2}\s*-\s*\d{0,2}|$)', ' ', n.lower())
    base = (m, c, br, re.sub(r'\W+', ' ', re.sub(COL, ' ', nn)).strip())
    if base in seen: continue
    seen.add(base)
    if CAP[(m, c)] >= (20 if c == 'gepaeck' else 25): continue
    CAP[(m, c)] += 1
    s, a, info = judge(c, n)
    short = re.sub(r'\s*(passend )?f[üu]r\s+(Yamaha|Kawasaki|Honda|Triumph|Ducati|BMW|KTM)\b.*?(\d{2}\s*-\s*(\d{2})?|$)', ' ', n, flags=re.I)
    short = re.sub(r'\s+(Yamaha|Kawasaki|Honda|Triumph|Ducati|BMW|KTM)\s+[\w\- /]+?\d{2}\s*-\s*(\d{2})?', ' ', short)
    short = re.sub(r'(Yamaha|Kawasaki|Honda|Triumph|Ducati|BMW|KTM)\s+[\w /]*?(19|20)\d{2}', ' ', short)
    short = re.sub(r'\s+DPL\w*', '', short)
    short = re.sub(r'\s+\d{4,5}[a-zA-Z]', '', short)
    short = re.sub(r'\s+', ' ', short).strip(' -,') or n
    if br and br != 'Motea': short = re.sub(r'(?<![A-Za-z])' + re.escape(br) + r'(?![A-Za-z])\s*', '', short, flags=re.I).strip(' -,') or short
    chk = '' if it['y'] else ' Baujahr nicht angegeben: Passform im Shop prüfen.'
    yr = f" ({it['y'][0]}–{'' if it['y'][1] == 2100 else it['y'][1]})" if it['y'] else ''
    out[m].append(dict(c=c, br=br, n=short, t=LABEL[m] + yr, fit=[m], a=a, s=s, cur='CHF', v=it['v'], shop='Motea CH', url=it['u'], img=it['img'],
                       info=(info + f" Laut Motea passend für die {LABEL[m]}{yr}. Schweizer Shop, Preis inkl. MWST." + chk).strip()))

json.dump(louis, io.open(ROOT + '/louis/parts_off.json', 'w', encoding='utf-8'), ensure_ascii=False)
json.dump(fcp, io.open(ROOT + '/louis/fc_parts.json', 'w', encoding='utf-8'), ensure_ascii=False)
json.dump(dict(out), io.open(ROOT + '/louis/mo_parts.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('passend:', len(best), ' Angebote an bestehende Teile:', offers, ' eigene Motea-Teile:', sum(map(len, out.values())), ' skip:', dict(skipped))
print({k: len(v) for k, v in out.items()})
print(Counter(o['c'] for v in out.values() for o in v))
