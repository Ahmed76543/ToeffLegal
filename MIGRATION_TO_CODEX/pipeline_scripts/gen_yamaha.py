# Teil 46: neue Yamaha-Modelle aus Motea CH (+ Wemoto UK) erzeugen
# Eingabe: louis/motea_R.json (Browser-Sammlung), louis/wemoto_W.json (optional)
# Ausgabe: P-Liste als json (gen_P.json) fuer add46.py
import json, re, sys, os, io, subprocess, time
SP = os.path.dirname(os.path.abspath(__file__))
def load(n):
    f = os.path.join(SP, 'louis', n)
    if not os.path.exists(f): return {}
    s = io.open(f, encoding='utf-8').read().strip()
    if s.startswith('x='): s = s[2:]
    return json.loads(s)

NAME = {'mt125':'MT-125','r125':'YZF-R125','xsr125':'XSR125','mt03':'MT-03','r3':'YZF-R3','xsr700':'XSR700','tracer7':'Tracer 7',
        'r7':'YZF-R7','xsr900':'XSR900','xsr900gp':'XSR900 GP','tracer9':'Tracer 9','r9':'YZF-R9','mt10':'MT-10','r1':'YZF-R1'}
GEN = {'mt125':2020,'r125':2019,'xsr125':2021,'mt03':2020,'r3':2019,'xsr700':2022,'tracer7':2020,'r7':2021,'xsr900':2022,'xsr900gp':2024,'tracer9':2021,'r9':2025,'mt10':2022,'r1':2020}
RE = {'mt125':r'MT[- ]?125','r125':r'(?<![a-z])(YZF[- ]?)?R[- ]?125(?!\d)','xsr125':r'XSR[- ]?125','mt03':r'MT[- ]?03','r3':r'(?<![a-z])(YZF[- ]?)?R[- ]?3\b',
      'xsr700':r'XSR[- ]?700','tracer7':r'Tracer[- ]?(7\b|700)','r7':r'(?<![a-z])(YZF[- ]?)?R[- ]?7\b','xsr900':r'XSR[- ]?900(?![- ]?GP)','xsr900gp':r'XSR[- ]?900[- ]?GP',
      'tracer9':r'Tracer[- ]?(9\b|900)','r9':r'(?<![a-z])(YZF[- ]?)?R[- ]?9\b','mt10':r'MT[- ]?10\b','r1':r'(?<![a-z])(YZF[- ]?)?R[- ]?1\b(?!\d)'}
CATRE = [(r'Wasserkühler|Radiator','motor'),(r'Tasche|Koffer|Topcase|Gepäck|Tankring|Seitenträger|Träger|Brücke','gepaeck'),(r'Auspuff|Schalldämpfer|Krümmer|Endtopf','auspuff'),
 (r'Kennzeichenleuchte|Kennzeichenbeleuchtung','licht'),(r'Blinker','blinker'),(r'Spiegel','spiegel'),
 (r'Hebelschützer|Handprotektor|Handschützer|Sturz|Crash|Motorschutz|Rahmenschutz|Achs|Kühler|Schwingenschutz|Fersenschutz|Rahmenkappe','sturz'),
 (r'Hebel','hebel'),(r'Lenker|Griff','lenker'),(r'Kennzeichen|Nummernschild','kennzeichen'),(r'Scheinwerfer|Rücklicht|Leuchte|Licht','licht'),
 (r'Fu(ß|ss)raste|Raste','fussrasten'),(r'Scheibe|Windschild|Windschutz|Deflektor','windschild'),(r'Sitz|Sozius|Haltegriff','sitzbank'),
 (r'Federbein|Tieferleg|Gabel|Lenkungsdämpfer','fahrwerk'),(r'Ständer','staender'),(r'Luftfilter','luftfilter'),(r'Kupplung','kupplung'),
 (r'Öl|Motordeckel|Zündkerze|Deckel','motor'),(r'Kette|Ritzel|Kettenrad','kette'),(r'Brems','bremse'),
 (r'Spoiler|Kotflügel|Verkleidung|Abdeckung|Tankpad|Tank ?pad|Seitendeckel|Spritzschutz','verkleidung')]
SKIP = re.compile(r'Abdeckplane|Steckschl|Action ?Cam|Smartphone|Handyhalter|Navi|Rampe|Kettenbürste|Kettenschloss|schloss|Rucksack|RDKS|Reifendruck|Hupe|USB|Steckdose|Relais|Ladegerät|Batterie|Helm|Handschuh|Jacke|Werkzeug|Alarm|Rangierhilfe|Spanngurt|Wippe|Hitzeschutzfolie|Reinigung|Pflege|Spray|Aufkleber|Sticker|Zusatzscheinwerfer|Set:|Thermometer|Lenkeruhr|Uhr |Flaschenhalter|Reifenrep|Pannen|Adapterkabel|Lauflicht|Werkstattmatte|Halter für|Montageständer Set|Lenkertasche|Tankrucksack|Regen|Kettenspray|Abdeckhaube|Garage|Motorradabdeckung|Sitzkissen|140x100|Beintasche|Aufbock|Innentasche|Airoad Set', re.I)
CAP = {'gepaeck':3,'staender':2}
BRANDS = ['Zaddox','Lumitecs','Puig','ConStands','Constands','Bagtecs','Tourtecs','Motoguard','Craftride','V-Trec','BS-Motoparts','Ermax','Givi','GIVI','SW-Motech','Rizoma','LSL','Hepco & Becker','Kappa','Shad','SHAD','Barracuda','Highsider','Kellermann','Oxford','R&G','Evotech','Akrapovic','Akrapovič','LeoVince','Leovince','Arrow','SC-Project','Mivv','MIVV','Remus','Ixil','IXIL','Bos','GPR','Termignoni','Yoshimura','EBC','K&N','BMC','DID','JT','Wunderlich','MRA','Powerbronze','Dart','Sprintfilter','Hiflo','Motogadget','Lightech','Gilles','CNC Racing','Bonamici','Tecnosel','Domino','ProGrip','Progrip','Oxford','Kriega','Enduristan','Moto-Detail','Tarozzi','Isotta','Polo','Probrake','TRW','Brembo','Ferodo','Lucas','Wilbers','YSS','Hyperpro','Öhlins','Ohlins','Bitubo','Matris','Andreani','Motopro','Booster','Cycra','Acerbis','Polisport','Rtech','Tuff','Zieger','Booster','Kedo']
BRAND = 'Yamaha'
OTHER = 'BMW|Honda|Kawasaki|Yamaha|Suzuki|KTM|Ducati|Triumph|Aprilia|Husqvarna|Benelli|CF ?Moto|Harley|MV Agusta|Moto Guzzi|Royal Enfield|Voge|Kymco|Piaggio|Vespa|SYM|Peugeot|Zontes|QJ|Keeway|Brixton|Mash|Hyosung|Indian|Gilera|Derbi|Rieju|Beta|Sherco|GasGas'
YR = re.compile(r'\b(19|20)\d\d\b')

def brand_of(t):
    for b in BRANDS:
        if re.search(r'(?<![\w-])' + re.escape(b) + r'(?![\w-])', t, re.I):
            return {'Constands':'ConStands','GIVI':'Givi','SHAD':'Shad','IXIL':'Ixil','MIVV':'Mivv','Leovince':'LeoVince','Progrip':'ProGrip','Ohlins':'Öhlins','Akrapovic':'Akrapovič','BS-Motoparts':'V-Trec'}.get(b, b)
    return ''

MODTOK = re.compile(r"^(\s*(?:/|,|und|&|-)?\s*(?:(?i:MT|XSR|YZF-?R?|Tracer|TDM|FZS?|FJR|Niken|Ténéré|Tenere|XJ6?|Fazer)[- ]?[0-9A-Za-z]*|R[- ]?\d+)(?: \d{2,4}(?![\d-]))?(?: (?:GP|SP|GT|Legacy|SE|Sport|Heritage|ABS|Tracer|S2)\b)*\s*(?:\d\d'? ?- ?\d\d'?|\d\d\+|ab \d\d)?)+")
def split_title(t, brand):
    t = re.sub(r'\s+', ' ', t).strip()
    m = re.search(r'\s*(Passend |passend |kompatibel mit )?(f(ü|u)r )?(die |- )?' + BRAND + r'\s+', t, re.I)
    if m:
        pre, post = t[:m.start()].strip(), t[m.end():]
    else:
        pre, post = t, ''
    mm = MODTOK.match(post)
    rest = post[mm.end():].strip() if mm else post
    if not pre:  # "Passend für Yamaha X 20-25 Produktname"
        pre, rest = rest, ''
    if brand:
        rest = re.sub(r'(?<![\w-])' + re.escape(brand) + r'(?![\w-])', '', rest, flags=re.I).strip()
        pre = re.sub(r'^' + re.escape(brand) + r'\s+', '', pre, flags=re.I).strip()
    rest = re.sub(r"^'?-?\d\d'\s*", '', re.sub(r'\s+', ' ', rest)).strip(' ,-/')
    pre = pre.strip(' ,-/')
    return pre, rest

def yrs(r):
    y = [int(x.group(0)) for x in YR.finditer(r)]
    return (min(y), max(y)) if y else None

SH = ' Schweizer Shop, Preis inkl. MWST mit aktuellem Motea-Rabattcode.'
def texts(c, s, a, n, t, fl, mname, yr):
    fit = f' Laut Motea passend für die {mname} {yr[0]}–{yr[1]}.' if yr[1] < 2026 else f' Laut Motea passend für die {mname} ab {yr[0]}.'
    if c == 'auspuff':
        return 'Laut Motea mit EG-Typgenehmigung bzw. E-Prüfung. dB-Killer drin lassen und die Lieferantenbestätigung für die MFK verlangen.' + fit + SH, 'EG-Typgenehmigung, kein Eintrag'
    if c == 'blinker':
        if s == 'ok': return 'Laut Motea mit E-Prüfzeichen. Blinker paarweise gleich und symmetrisch montieren, Abstand gemäss Vorschrift. Bei LED braucht es oft ein passendes Relais.' + fit + SH, 'E-geprüft, kein Eintrag'
        return 'Blinker brauchen in der Schweiz ein E-Prüfzeichen (11 vorne, 12 hinten). Der Shop nennt keines: vor dem Kauf nachfragen.' + fit + SH, 'E-Zeichen prüfen'
    if c == 'spiegel':
        if s == 'ok': return 'Laut Motea ECE-geprüft. Ab Inverkehrsetzung 15.01.2017 braucht jeder Spiegel mindestens 69 cm² Fläche, und die Sicht nach hinten darf nicht verdeckt sein.' + fit + SH, 'E-geprüft, kein Eintrag'
        return 'Rückspiegel brauchen in der Schweiz ein E-Prüfzeichen. Der Shop nennt keines: am Spiegelglas oder beim Händler kontrollieren.' + fit + SH, 'E-Zeichen prüfen'
    if c == 'licht':
        return 'Laut Motea mit E-Prüfzeichen. Beleuchtung ist in der Schweiz nur mit Prüfzeichen zulässig.' + fit + SH, 'E-geprüft'
    if c == 'kennzeichen':
        return 'Der Kennzeichenhalter selbst ist nicht eigens geregelt. Kennzeichenleuchte und Rückstrahler brauchen ein Prüfzeichen, und das Schild muss gut lesbar bleiben. Vor dem Kauf beim Strassenverkehrsamt nachfragen.' + fit + SH, 'Prüfzeichen von Leuchte und Rückstrahler kontrollieren'
    if c == 'hebel':
        ab = ' Die deutsche ABE ersetzt sie nicht automatisch.' if a == 'ABE' else ''
        return 'Zubehör-Hebel sind in der Schweiz Kategorie E: melde- und prüfpflichtig, mit Eignungserklärung des Herstellers.' + ab + fit + SH, 'Melde- und prüfpflichtig, mit Eignungserklärung des Herstellers'
    if c == 'lenker':
        if s == 'warn': return 'Lenkererhöhungen und andere Lenker sind melde- und prüfpflichtig, mit Eignungserklärung des Herstellers. Kabel- und Leitungslängen prüfen.' + fit + SH, 'Melde- und prüfpflichtig'
        if re.search(r'Heiz', n + t, re.I): return 'Heizgriffe ersetzen die Seriengriffe. Kein Eintrag nötig, Kabel sauber verlegen.' + fit + SH, 'kein Eintrag'
        if re.search(r'Lenkerend', n, re.I): return 'Lenkerenden ersetzen nur die originalen Endstücke. Kein Eintrag, solange die Lenkerbreite gleich bleibt und nichts scharfkantig vorsteht.' + fit + SH, 'kein Eintrag'
        return 'Griffe und Kleinteile am Lenker sind ohne Eintrag erlaubt, solange nichts scharfkantig vorsteht.' + fit + SH, 'kein Eintrag'
    if c == 'fussrasten':
        return 'Fussrasten an den originalen Befestigungspunkten darfst du ohne Eintrag tauschen (Kategorie A).' + fit + SH, 'Fussrasten an den originalen Befestigungspunkten darfst du ohne Eintrag tauschen (Kategorie A)'
    if c == 'sturz':
        return 'Sturzschutz ist ohne Eintrag erlaubt (Kategorie A), solange er keine zusätzliche Verletzungsgefahr bildet und nichts verdeckt.' + fit + SH, 'Sturzschutz ist ohne Eintrag erlaubt (Kategorie A), solange er keine zusätzliche Verletzungsgefahr bildet und nichts verdeckt'
    if c == 'windschild':
        if s == 'ok': return 'Kleine Scheibe oder Verkleidung: ohne Eintrag erlaubt, solange du leicht darüber hinwegsiehst.' + fit + SH, 'Kleine Scheibe: ohne Eintrag erlaubt, solange du leicht darüber hinwegsiehst'
        return 'Ob eine Scheibe eingetragen werden muss, hängt von der Höhe ab: Siehst du leicht darüber hinweg, ist sie frei. Eine hohe Scheibe, durch die du hindurchschaust, ist melde- und prüfpflichtig.' + fit + SH, 'Höhe entscheidet: beim Strassenverkehrsamt klären'
    if c == 'sitzbank':
        return 'Sitzbänke und Sitzteile darfst du ohne Eintrag ersetzen (Kategorie A). Sie müssen fest sitzen, und für den Beifahrer braucht es einen Haltegriff oder -riemen.' + fit + SH, 'Sitzbänke darfst du ohne Eintrag ersetzen (Kategorie A)'
    if c == 'fahrwerk':
        return 'Fahrwerksänderungen sind melde- und prüfpflichtig, ausser bei einer Tieferlegung bis 30 mm. Du brauchst eine Eignungserklärung des Herstellers.' + fit + SH, 'Melde- und prüfpflichtig'
    if c == 'staender':
        return 'Ein Ständer, der an vorhandenen Punkten verschraubt wird oder nur in der Werkstatt dient, braucht keinen Eintrag.' + fit + SH, 'kein Eintrag'
    if c == 'luftfilter':
        if s == 'ok': return 'Ersatzfilter in Originalform im originalen Luftfilterkasten: Wartung, kein Umbau. Kein Eintrag.' + fit + SH, 'kein Eintrag'
        return 'Sport-Luftfilter: Ob Abgas und Geräusch gleich bleiben, ist nicht belegt. Vorher beim Strassenverkehrsamt fragen.' + fit + SH, 'Vorher beim Strassenverkehrsamt fragen'
    if c in ('kupplung', 'motor', 'kette', 'bremse'):
        return 'Ersatz- und Anbauteil ohne Einfluss auf Abgas, Geräusch oder Bremswirkung: kein Eintrag nötig.' + fit + SH, 'kein Eintrag'
    if c == 'verkleidung':
        return 'Spoiler, Kotflügel, Tankpads und Verkleidungsteile sind ohne Eintrag erlaubt (Kategorie A), solange sie keine scharfen Kanten haben und nichts verdecken.' + fit + SH, 'Ohne Eintrag erlaubt (Kategorie A), solange nichts verdeckt wird und keine scharfen Kanten entstehen'
    if c == 'gepaeck':
        return 'Gepäcksysteme sind in der asa-Richtlinie nicht einzeln geregelt. Ändern sie die Breite des Motorrads deutlich, frag vorher beim Strassenverkehrsamt nach.' + fit + SH, 'Gepäcksysteme sind nicht einzeln geregelt'
    raise ValueError(c)

def motea(R):
    out = []
    for mid, lst in R.items():
        if mid not in NAME: continue
        rex = re.compile(RE[mid], re.I); T = max(GEN[mid], 2022)
        cand = []
        for x in lst:
            if x.get('err') or not x.get('t') or not x.get('p'): continue
            t = x['t']
            if SKIP.search(t): continue
            rows = [r.strip() for r in re.split(r' (?=(?:' + OTHER + r') )', ' ' + (x.get('rows') or '').replace(' ; ', ' '))]
            rows = [r for r in rows if r.startswith(BRAND) and rex.search(r)]
            good = [y for y in map(yrs, rows) if y and y[1] >= T]
            if not good: continue
            c = next((k for r, k in CATRE if re.search(r, t, re.I)), None)
            if not c: continue
            fl = set((x.get('fl') or '').split(','))
            if 'NO' in fl: continue
            s, a = 'ok', 'frei'
            if c == 'auspuff':
                if not ({'EG', 'E'} & fl): continue
                a = 'EG'
            elif c == 'licht':
                if 'E' not in fl: continue
                a = 'E'
            elif c in ('blinker', 'spiegel'):
                if 'E' in fl: a = 'E'
                else: s, a = 'chk', 'unk'
            elif c == 'kennzeichen': s = 'chk'
            elif c == 'hebel': s, a = 'warn', ('ABE' if 'ABE' in fl else 'unk')
            elif c == 'lenker':
                if re.search(r'Erhöhung|Riser|Lenkererh|Lenkerumbau|Superbike|Lenker-Kit|Lenkerkit|Lenkerstange|Rohrlenker|Stummellenker|Clip[- ]?On', t, re.I) and not re.search(r'Windschild|Scheibe|Spoiler', t, re.I): s, a = 'warn', 'EE'
            elif c == 'windschild':
                if not re.search(r'Naked|Sport|Fly|Racing|Cockpit|Windabweiser|Deflektor', t, re.I): s = 'chk'
            elif c == 'fahrwerk': s, a = 'warn', 'EE'
            elif c == 'luftfilter':
                if re.search(r'Sport|Racing|offen|Pilz|Tuning', t, re.I): s = 'chk'
            elif c == 'gepaeck': s = 'chk'
            yr = sorted(good, key=lambda y: -y[1])[0]
            cand.append(dict(mid=mid, c=c, s=s, a=a, p=float(x['p']), t=t, u=x['u'], img=x['img'], yr=yr))
        cand.sort(key=lambda o: (-o['yr'][1], o['p']))
        seen, by = set(), {}
        for o in cand:
            key = o['c'] + '|' + re.sub(r'\s+', ' ', re.sub(r'\b(schwarz|rot|blau|orange|gold|silber|titan|grün|grun|gelb|chrom|weiß|weiss|carbon look|getönt|klar|rauchgrau|dunkel|hell|DPL\w*)\b', '', re.sub(r'\b[A-Za-z]{0,3}\d{3,}[A-Za-z]{0,2}\b', '', o['t']), flags=re.I))
            if key in seen: continue
            seen.add(key); by[o['c']] = by.get(o['c'], 0) + 1
            if by[o['c']] > CAP.get(o['c'], 4): continue
            br = brand_of(o['t'])
            n, rest = split_title(o['t'], br)
            mname = NAME[mid]
            t = (rest + ', ' if rest else '') + f'für {mname}'
            info, short = texts(o['c'], o['s'], o['a'], n, rest, '', mname, o['yr'])
            out.append((mid, o['c'], br or 'Motea', n[:80], t[:90], o['a'], o['s'], round(o['p'], 2), 'CHF', 'Motea CH',
                        'https://www.motea-shop.ch/de_ch/' + o['u'], 'https://www.motea-shop.ch/media/catalog/product/cache/f9369e8515a17e31934ddf7fd386d7d2/' + o['img'], info, short))
    return out

# --- Wemoto ---
WU = ' Wemoto (UK): Preis in GBP inkl. UK-MwSt., ohne Schweizer MWST und Zoll.'
AI = re.compile(r'remix|Image%20Generation|Image Generation|ChatGPT|Screenshot|Gemini|dall', re.I)
def wemoto(W):
    out = []
    for mid, d in W.items():
        base = d['base']; mname = NAME[mid]
        if base.startswith('/'): base = 'https://www.wemoto.com' + base
        L = f' Laut Shop für die {mname} 2024.' + WU
        seen = {}
        for line in d['res']:
            f = [x.strip() for x in line.split(' | ')]
            if len(f) < 6: continue
            slug, h1, price, code, brand, img = f[:6]
            if not price or not img or AI.search(img) or 'no-image' in img or 'placeholder' in img.lower(): continue
            try: v = float(price.replace(',', ''))
            except: continue
            br = brand or 'Wemoto'
            br = {'JT Sprockets':'JT','D.I.D':'DID'}.get(br, br)
            h = h1
            def add(c, n, t, info, short, s='ok', a='frei'):
                k = c + n
                if seen.get(k): return
                seen[k] = 1
                out.append((mid, c, br, f'{n} ({code})' if code else n, t, a, s, v, 'GBP', 'Wemoto', base + slug, img, info + L, short))
            if 'brake-pads' in slug:
                pos = 'vorne' if 'front' in slug else 'hinten' if 'rear' in slug else ''
                sint = 'Sinter-' if re.search(r'sinter|hh', slug) else ''
                add('bremse', f'{sint}Bremsbeläge {pos}'.strip(), 'Ersatz-Bremsbeläge', 'Bremsbeläge sind Verschleissteile. Mit ECE-R90-Zulassung braucht es keinen Eintrag.', 'kein Eintrag')
            elif 'brake-disc' in slug:
                pos = 'vorne' if 'front' in slug else 'hinten' if 'rear' in slug else ''
                if re.search(r'wave|contour|petal', slug): continue
                add('bremse', f'Bremsscheibe {pos}'.strip(), 'Ersatzscheibe in Seriengrösse', 'Bremsscheibe in Seriengrösse ist ein Ersatzteil, kein Umbau. Achte auf die ECE-R90-Kennzeichnung und tausche die Beläge mit.', 'kein Eintrag')
            elif re.search(r'chain-and-sprocket|chain-kit', slug):
                add('kette', 'Kettensatz', 'Kette, Ritzel und Kettenrad', 'Kettensatz in Serienübersetzung: Verschleissteil. Änderst du die Übersetzung um mehr als 8 %, ist das melde- und prüfpflichtig. Zähnezahl vor dem Kauf mit deinem Serien-Kettensatz vergleichen.', 'kein Eintrag (Serienübersetzung)')
            elif 'sprocket' in slug:
                pos = 'Ritzel vorne' if 'front' in slug else 'Kettenrad hinten' if 'rear' in slug else 'Ritzel'
                add('kette', pos, 'in Serien-Zähnezahl', 'Ritzel/Kettenrad in Serien-Zähnezahl ist ein Verschleissteil: kein Eintrag. Wer die Zähnezahl ändert, rechnet die Übersetzung nach (über 8 % meldepflichtig).', 'kein Eintrag (Serienübersetzung)')
            elif 'chain-slider' in slug:
                add('kette', 'Kettenschleifer Schwinge', 'Ersatzteil', 'Kettenschleifer schützt die Schwinge: Verschleissteil, kein Eintrag.', 'kein Eintrag')
            elif 'air-filter' in slug:
                if re.search(r'k-n|kn-|k&n|bmc|sprint|race', slug): continue
                add('luftfilter', 'Ersatz-Luftfilter', 'Filter in Originalform', 'Ersatzfilter in Originalform im originalen Luftfilterkasten: Wartung, kein Umbau. Kein Eintrag.', 'kein Eintrag')
            elif 'oil-filter' in slug:
                add('motor', 'Ölfilter', 'Ersatz-Ölfilter', 'Ölfilter ist ein Verschleissteil für den Ölwechsel: kein Eintrag.', 'kein Eintrag')
            elif 'spark-plug' in slug:
                ir = 'Iridium-' if 'iridium' in slug else ''
                add('motor', f'{ir}Zündkerze', 'Ersatz-Zündkerze', 'Zündkerze in Serien-Wärmewert ist ein Verschleissteil: kein Eintrag.', 'kein Eintrag')
            elif 'clutch' in slug:
                n = 'Kupplungsfedern' if 'spring' in slug else 'Kupplungszug' if 'cable' in slug else 'Kupplungs-Reibscheiben' if re.search(r'friction|plate', slug) else 'Kupplungssatz'
                add('kupplung', n, 'Ersatzteil gleicher Bauart', 'Kupplungsteile gleicher Bauart sind Verschleissteile. Der Tausch ist eine Reparatur, kein Eintrag nötig.', 'kein Eintrag')
            elif re.search(r'fork-(seal|oil-seal)', slug):
                add('fahrwerk', 'Gabel-Simmerringe', 'Dichtringe für die Gabel', 'Simmerringe sind Verschleissteile beim Gabelservice: kein Eintrag. Gabelöl gleich mitwechseln.', 'kein Eintrag')
            elif 'fork-dust' in slug:
                add('fahrwerk', 'Gabel-Staubkappen', 'Ersatzteil', 'Staubkappen schützen die Gabeldichtungen: Verschleissteil, kein Eintrag.', 'kein Eintrag')
            elif slug.startswith('steering'):
                add('fahrwerk', 'Lenkkopflager', 'Ersatzlager', 'Lenkkopflager gleicher Bauart sind ein Ersatzteil: kein Eintrag.', 'kein Eintrag')
            elif slug == 'side-stand':
                add('staender', 'Seitenständer', 'Ersatzteil in Originalform', 'Seitenständer in Originalform an den vorhandenen Befestigungspunkten: Ersatzteil, kein Eintrag.', 'kein Eintrag')
            elif slug == 'seat-complete':
                add('sitzbank', 'Sitzbank komplett', 'Ersatz in Originalform', 'Sitzbank in Originalform: Ersatzteil, kein Eintrag.', 'kein Eintrag')
            elif 'footrest-casting' in slug:
                add('fussrasten', 'Fussrastenhalter', 'Ersatzteil in Originalform', 'Fussrastenhalter in Originalform an den originalen Befestigungspunkten: Ersatzteil, kein Eintrag.', 'kein Eintrag')
            elif 'tanklock' in slug:
                add('gepaeck', 'Givi Tanklock-Flansch', 'Adapter für Tankrucksack', 'Gepäcksysteme sind in der asa-Richtlinie nicht einzeln geregelt.', 'Gepäcksysteme sind nicht einzeln geregelt', s='chk')
    return out

if __name__ == '__main__':
    R = load('motea_R.json'); W = load('wemoto_W.json')
    R2 = load('motea_R2.json')
    for k, v in R2.items():
        R.setdefault(k, []).extend(v)
    if 'xsr900' in R2:
        R.setdefault('xsr900gp', []).extend(R2['xsr900'])
    P = [tuple(x.replace('ß', 'ss') if isinstance(x, str) and i not in (10, 11) else x for i, x in enumerate(p)) for p in motea(R) + wemoto(W)]
    json.dump(P, io.open(os.path.join(SP, 'gen_P.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    from collections import Counter
    print(len(P), Counter(p[0] for p in P))
    if '-v' in sys.argv:
        for p in P: print(' | '.join(map(str, p[:9])))
