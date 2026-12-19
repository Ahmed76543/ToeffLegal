import io, json, re, sys, html
from collections import Counter, defaultdict
ROOT = sys.argv[1]
sys.path.insert(0, ROOT)
fc = json.load(io.open(ROOT + '/louis/fc.json', encoding='utf-8'))
import os
if os.path.exists(ROOT + '/louis/fc3.json'):
    _u = {x['u'] for x in fc}
    fc += [x for x in json.load(io.open(ROOT + '/louis/fc3.json', encoding='utf-8')) if x['u'] not in _u]
louis = json.load(io.open(ROOT + '/louis/parts.json', encoding='utf-8'))

# Klassifizierer aus louis3.py wiederverwenden
src = io.open(ROOT + '/louis3.py', encoding='utf-8').read()
ns = {'re': re}
exec(src[src.index('X = re.compile'):src.index('seen = set(')], ns)
cls = ns['cls']

# Modell: Muss-Muster, Ausschluss, Jahre (min_start, max_start oder None), Überlappung
MOD = {
 'mt07':   (r'\bMT-?07\b', r'Tracer|XSR', (2021, 2023)),
 'z900':   (r'\bZ ?900\b', r'RS\b|Z900RS|Z 900 RS', (2025, 2026)),
 'cb650r': (r'CB ?650 ?R\b', r'CB ?650 ?F|CB500', (2019, 2025)),
 'st765':  (r'Street Triple', r'675|\(17-|\(13-|\(07-', (2023, 2026)),
 'monster':(r'Monster', r'696|796|821|1200|797|1100|S2R|S4R|M900|SP\b', (2021, 2025)),
 'gs1300': (r'R ?1300 ?GS', r'Adv', (2023, 2026)),
 't700':   (r'T[ée]n[ée]r[ée] ?700', r'World Raid|Rally Edition', (2019, 2025)),
 'adv890': (r'890 ?Adv', r'', (2021, 2024)),
 'duke390':(r'390 ?Duke|Duke ?390', r'', (2024, 2026)),
 'mt09':   (r'\bMT-?09\b', r'Tracer|XSR', (2024, 2026)),
 'trident':(r'Trident', r'', (2021, 2026)),
}
NEED = {'mt07':(2021,2022),'z900':(2025,2025),'cb650r':(2019,2024),'st765':(2023,2023),'monster':(2021,2021),'gs1300':(2023,2023),'t700':(2019,2025),'adv890':(2021,2021),'duke390':(2024,2024),'mt09':(2024,2024),'trident':(2021,2025)}
KIT = re.compile(r'Montage-?Kit|Anbaukit|Anbaumaterial|Montagesatz|Halteplatte|Ergänzung|Ersatz|Adapter|Montageplatte|Reparatur|Dichtung|Plattenhalter|Halter für|Halterung', re.I)
def years(n):
    m = re.search(r'\(?\b(19|20)?(\d{2})\s*-\s*((19|20)?(\d{2}))?\)', n)
    if not m: m = re.search(r'\b(20)(\d{2})\s*-\s*((20)(\d{2}))?\b', n)
    if not m: return None
    a = 2000 + int(m.group(2)) if int(m.group(2)) < 70 else 1900 + int(m.group(2))
    b = (2000 + int(m.group(5))) if m.group(5) else 2100
    return a, b

def fits(model, n):
    rx, ex, (lo, hi) = MOD[model]
    if not re.search(rx, n, re.I): return False, None
    if ex and re.search(ex, n, re.I): return False, None
    y = years(n)
    if not y: return False, None
    a, b = y
    gen, need = NEED[model]
    if not (gen <= a <= need and b >= need): return False, y
    return True, y

def price(pr):
    m = re.search(r"CHF\s*([\d’'.]+)", pr or '')
    return round(float(m.group(1).replace('’', '').replace("'", '')), 2) if m else None

FLAG = re.compile(r'EG-BE|E-gepr[üu]ft|ECE|E-Nummer|e\d+-Pr[üu]f', re.I)
LABEL = {'mt07':'MT-07','z900':'Z900','cb650r':'CB650R','st765':'Street Triple 765','monster':'Monster','gs1300':'R 1300 GS','t700':'Ténéré 700','adv890':'890 Adventure','duke390':'390 Duke','mt09':'MT-09','trident':'Trident 660'}

def judge(c, n):
    nl = n.lower(); ok = bool(FLAG.search(n)); abe = bool(re.search(r'\bABE\b', n))
    if c == 'auspuff':
        return ('ok', 'EG', 'Laut Produktname mit EG/ECE-Genehmigung. Für die MFK brauchst du eine Lieferantenbestätigung.') if ok else ('chk', 'unk', 'Ob der Auspuff eine EG/ECE-Genehmigung für deinen Töff-Typ hat, steht nicht im Produktnamen. Vor dem Kauf beim Shop nachfragen.')
    if c in ('blinker', 'licht'):
        return ('ok', 'E', 'Laut Produktname E-geprüft.') if ok else ('chk', 'unk', 'Ohne E-Prüfzeichen ist Beleuchtung in der Schweiz nicht zulässig. Prüfzeichen im Shop kontrollieren.')
    if c == 'spiegel':
        return ('ok', 'E', 'E-geprüft.') if ok else ('chk', 'unk', 'Spiegelfläche (mind. 69 cm²) und Prüfzeichen vor dem Kauf prüfen.')
    if c in ('lenker', 'hebel'):
        return 'warn', 'ABE' if abe else 'EE', 'Melde- und prüfpflichtig, mit Eignungserklärung des Herstellers. Eine deutsche ABE reicht nicht automatisch.'
    if c == 'kennzeichen':
        return 'chk', 'unk', 'Prüfzeichen von Leuchte und Rückstrahler kontrollieren. Ob der Halter so zulässig ist, beim Strassenverkehrsamt klären.'
    if c == 'fussrasten':
        if re.search(r'rastenanlage|tieferleg|höherleg|versetz', nl): return 'warn', 'EE', 'Verändert die Position der Fussraste: Kategorie D, melde- und prüfpflichtig.'
        return 'ok', 'frei', 'Fussrasten an den originalen Befestigungspunkten darfst du ohne Eintrag tauschen (Kategorie A).'
    if c == 'windschild':
        if re.search(r'touren|touring|hoch|komfort|comfort|maxi|\bxl\b|vario|adventure', nl): return 'warn', 'frei', 'Eine hohe Scheibe, über die du nicht leicht hinwegsiehst, ist melde- und prüfpflichtig (Kategorie D).'
        return 'ok', 'frei', 'Kleine Scheibe: ohne Eintrag erlaubt, solange du leicht darüber hinwegsiehst.'
    if c == 'fahrwerk':
        return 'warn', 'EE', 'Bis 30 mm ist eine Tieferlegung frei, darüber melde- und prüfpflichtig mit Eignungserklärung des Herstellers.'
    if c == 'luftfilter':
        return ('chk', 'unk', 'Sport-Luftfilter: Änderungen am Ansaugsystem sind melde- und prüfpflichtig, vorher beim Strassenverkehrsamt fragen.') if re.search(r'k&n|sport|race|bmc|pipercross|twin air', nl) else ('ok', 'frei', 'Ersatzfilter in Originalform: Verschleissteil.')
    if c == 'bremse':
        if re.search(r'stahlflex|bremsleitung', nl): return 'warn', 'TG', 'Andere Bremsleitungen im ABS-Kreis sind melde- und prüfpflichtig (Kategorie F).'
        if 'scheibe' in nl and re.search(r'wave|contour|racing|floating|schwimmend', nl): return 'warn', 'TG', 'Andere Bauart als das Original: melde- und prüfpflichtig (Kategorie F).'
        return 'ok', 'frei', 'Ersatzteil gleicher Bauart: ohne Eintrag (Kategorie A).'
    if c == 'gepaeck':
        return 'chk', 'frei', 'Gepäcksysteme sind nicht einzeln geregelt. Ändern Koffer die Breite, kann es meldepflichtig sein.'
    if c == 'kette':
        return 'ok', 'frei', 'Kettensatz in Serienübersetzung: Verschleissteil. Mehr als 8 % andere Übersetzung ist melde- und prüfpflichtig.'
    if c == 'sitzbank':
        return 'ok', 'frei', 'Sitzbänke darfst du ohne Eintrag ersetzen (Kategorie A).'
    if c == 'staender':
        return 'ok', 'frei', 'Ein Ständer an vorhandenen Punkten braucht keinen Eintrag (Kategorie A).'
    if c in ('sturz', 'verkleidung'):
        return 'ok', 'frei', 'Ohne Eintrag erlaubt (Kategorie A), solange nichts verdeckt wird und keine scharfen Kanten entstehen.'
    return 'chk', 'unk', ''

def nb(b): return re.sub(r'[^a-z0-9]', '', (b or '').lower().replace('&', '')).replace('hepcobecker', 'hepcobecker')
STOP = set('und mit für fuer f the für schwarz silbern silber black rot blau weiss grau titan carbon edelstahl alu aluminium set kit vorne hinten links rechts paar stück'.split())
def toks(n, brand, model):
    n = n.lower()
    n = re.sub(r'\(.*?\)', ' ', n)
    t = set(re.findall(r'[a-zäöü0-9]{3,}', n))
    t -= STOP; t -= set(re.findall(r'[a-zäöü0-9]{3,}', (brand or '').lower()))
    t -= {'yamaha', 'kawasaki', 'honda', 'triumph', 'ducati', 'bmw', 'ktm', 'street', 'triple', 'monster', 'duke', 'adventure', 'tenere', 'ténéré', 'trident', '660', '700', '765', '890', '390', '900', '650', '1300', '937'}
    return t

BRANDS = ['SW-Motech', 'Hepco & Becker', 'Hepco&Becker', 'GIVI', 'Kappa', 'SHAD', 'R&G', 'Rizoma', 'Evotech Performance', 'Evotech', 'Akrapovic', 'Akrapovič', 'Arrow', 'Mivv', 'SC-Project', 'LeoVince', 'Leovince', 'HIGHSIDER', 'Highsider', 'Kellermann', 'LSL', 'Barracuda', 'Gilles', 'Lightech', 'Bagster', 'K&N', 'DID', 'D.I.D', 'Oxford', 'Touratech', 'Wunderlich', 'Isotta', 'MRA', 'Ermax', 'Puig', 'PUIG', 'Kriega', 'FC-Moto', 'V PARTS', 'Tourmax', 'Bihr', 'Ixil', 'IXIL', 'Brembo', 'TRW', 'EBC', 'Ferodo']
def brand(n):
    for b in BRANDS:
        if n.lower().startswith(b.lower()): return b
    return n.split(' ')[0]

out = defaultdict(list); offers = 0; standalone = 0; skipped = Counter()
lidx = defaultdict(list)
for m, arr in louis.items():
    for o in arr: lidx[(m, o['c'], nb(o['br']))].append(o)
best = {}
for x in fc:
    n = html.unescape(x['n'] or '').strip()
    v = price(x.get('pr'))
    if not v: skipped['preis'] += 1; continue
    c = cls(n)
    if not c: skipped['kategorie'] += 1; continue
    if KIT.search(n): skipped['zubehoerteil'] += 1; continue
    br = brand(n)
    for m in MOD:
        ok, y = fits(m, n)
        if not ok: continue
        base = re.sub(r'\s*-\s*(Schwarz|Silbern|Silber|Rot|Blau|Gold|Grau|Weiss|Titan)\b\.?', '', n)
        key = (m, base.lower())
        if key in best and best[key]['v'] <= v: best[key]['_more'] = True; continue
        best[key] = dict(m=m, c=c, br=br, n=n, v=v, u='https://www.fc-moto.com' + x['u'], img=x.get('img') or '', y=y, _more=key in best)

# Schritt 1: beste Zuordnung je FC-Artikel bestimmen
pairs = []
for key, it in best.items():
    m, c, br, n = it['m'], it['c'], it['br'], it['n']
    tf = toks(n, br, m)
    for o in lidx.get((m, c, nb(br)), []):
        to = toks(o['n'] + ' ' + (o.get('t') or ''), o['br'], m)
        if not tf or not to: continue
        side = lambda q: set(re.findall(r'links|rechts|system|set|oberer|unterer|xl|l|m', q.lower()))
        if side(n) != side(o['n']): continue
        j = len(tf & to) / len(tf | to)
        ratio = it['v'] / (o['v'] * 0.94 / 1.081 + 0.01)
        if j >= 0.6 and 0.6 <= ratio <= 1.6: pairs.append((j, key, id(o), o))
# Schritt 2: jedes Louis-Teil bekommt höchstens ein FC-Angebot, jeder FC-Artikel höchstens ein Louis-Teil
pairs.sort(key=lambda x: -x[0]); usedk, usedo = set(), set()
for j, key, oid, o in pairs:
    if key in usedk or oid in usedo: continue
    usedk.add(key); usedo.add(oid); it = best[key]
    o.setdefault('o', []).append(dict(shop='FC-Moto', cur='CHF', v=it['v'], url=it['u'], note='Preis ohne MWST, Zoll kommt dazu'))
    if not o.get('img') and it['img']: o['img'] = it['img']
    offers += 1
for key, it in best.items():
    if key in usedk: continue
    m, c, br, n = it['m'], it['c'], it['br'], it['n']
    s, a, info = judge(c, n)
    short = re.sub(r'\s*[-.]?\s*(Yamaha|Kawasaki|Honda|Triumph|Ducati|BMW|KTM)\b.*$', '', n).strip(' .-') or n
    short = re.sub('^' + re.escape(br) + r'\s*', '', short, flags=re.I) or short
    yr = f" ({it['y'][0]}–{'' if it['y'][1] == 2100 else it['y'][1]})" if it['y'] else ''
    extra = ' Weitere Farben im Shop.' if it['_more'] else ''
    chk = '' if it['y'] else ' Baujahr im Produktnamen nicht angegeben: Passform im Shop prüfen.'
    out[m].append(dict(c=c, br=br, n=short, t=n, fit=[m], a=a, s=s, cur='CHF', v=it['v'], shop='FC-Moto', url=it['u'], img=it['img'],
                       info=(info + extra + chk + f" Laut FC-Moto passend für die {LABEL[m]}{yr}. Preis ohne Schweizer MWST, Einfuhrabgaben kommen dazu.").strip()))
    standalone += 1

json.dump({k: v for k, v in out.items()}, io.open(ROOT + '/louis/fc_parts.json', 'w', encoding='utf-8'), ensure_ascii=False)
json.dump(louis, io.open(ROOT + '/louis/parts_off.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('offers an Louis-Teile:', offers, ' eigene FC-Teile:', standalone, ' skip:', dict(skipped))
print({k: len(v) for k, v in out.items()})
print(Counter(o['c'] for v in out.values() for o in v))
