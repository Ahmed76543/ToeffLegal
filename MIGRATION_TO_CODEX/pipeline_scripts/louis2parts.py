import io, json, re, glob, sys
ROOT = sys.argv[1]
items = []
for f in sorted(glob.glob(ROOT + '/louis/chunk*.json')):
    items += json.load(io.open(f, encoding='utf-8'))
import html
def fix(it):
    for k in ('n','vn','vs','br'):
        if it.get(k): it[k]=html.unescape(html.unescape(it[k])).strip()
    nm=(it.get('vn') or it['n'])
    if re.search(r'Blinkerhalter|Scheinwerfer-Halter|Halter für Zusatzscheinwerfer', nm, re.I): return None
    if re.search(r'Krümmerschutz|Hitzeschutz|Scheinwerferschutz|Hebelschützer|Lever Guard|Hebelschutz', nm, re.I): it['c']='sturz'
    return it
items=[x for x in (fix(i) for i in items) if x]
print('items', len(items))

LABEL = {'mt07':'MT-07','z900':'Z900','cb650r':'CB650R','st765':'Street Triple 765','monster':'Monster','gs1300':'R 1300 GS',
         't700':'Ténéré 700','adv890':'890 Adventure','duke390':'390 Duke','mt09':'MT-09','trident':'Trident 660'}
TAX = ' Preis bei Louis inkl. Schweizer MWST und Zoll.'

def has(fl, *ks): return any(k in fl for k in ks)

def judge(it):
    c, n, fl = it['c'], (it.get('vn') or it['n']), it.get('fl', '')
    nl = (n + ' ' + (it.get('vs') or '')).lower()
    eok = has(fl, 'e-gepr', 'e-prüf', 'e-pruf', 'ece', 'e-nummer', 'eg-be')
    abe = 'abe' in fl.split(',') or ' abe' in nl or 'mit abe' in nl
    if c == 'auspuff':
        if has(fl, 'nicht für den stra', 'keine stra', 'ohne zulassung', 'nur für den rennsport'):
            return 'no', 'none', 'Laut Louis ohne Strassenzulassung, nur für abgesperrte Strecken.'
        if has(fl, 'katalysator entf', 'nachrüstkatalysator', 'nachrustkatalysator'):
            return 'ok', 'EG', 'Achtung: Der Original-Katalysator fällt weg. Zugelassen nur zusammen mit dem passenden Nachrüst-Katalysator, der kostet extra. Für die MFK brauchst du eine Lieferantenbestätigung, beim Händler anfragen.'
        if eok or has(fl, 'euro5', 'euro-5', 'mit katalysator'):
            return 'ok', 'EG', 'Laut Louis mit EG-Typgenehmigung bzw. E-Prüfung. dB-Killer drin lassen. Für die MFK brauchst du eine Lieferantenbestätigung, beim Händler anfragen.'
        return 'chk', 'unk', 'Die Zulassung ist auf der Produktseite nicht klar angegeben. Vor dem Kauf nach der EG/ECE-Genehmigung für deinen Töff-Typ fragen.'
    if c in ('blinker', 'licht'):
        if eok: return 'ok', 'E', 'Laut Louis E-geprüft. Prüfzeichen am Teil kontrollieren.'
        return 'chk', 'unk', 'Prüfzeichen auf der Produktseite nicht gefunden. Ohne E-Prüfzeichen ist Beleuchtung in der Schweiz nicht zulässig.'
    if c == 'spiegel':
        if 'montagesatz' in nl or 'montagekit' in nl: return 'ok', 'frei', 'Montagesatz, der Spiegel selbst kommt separat. Jeder Spiegel braucht mind. 69 cm² Fläche.'
        if eok: return 'ok', 'E', 'E-geprüft. Ein E-geprüfter Motorradspiegel hat mind. 69 cm² Fläche.'
        return 'chk', 'unk', 'Spiegelfläche (mind. 69 cm²) und Prüfzeichen vor dem Kauf prüfen.'
    if c == 'lenker':
        return 'warn', 'ABE' if abe else 'EE', 'Eine deutsche ABE gilt in der Schweiz nicht automatisch. Ein Lenker mit anderer Form oder ein Riser muss eingetragen werden, mit Eignungserklärung des Herstellers. Kabel- und Leitungslängen prüfen.'
    if c == 'kennzeichen':
        return 'chk', 'E' if eok else 'unk', ('Kennzeichenleuchte und Rückstrahler laut Louis E-geprüft. ' if eok else 'Prüfzeichen von Leuchte und Rückstrahler kontrollieren. ') + 'Ob der Halter so zulässig ist, beim Strassenverkehrsamt klären.'
    if c == 'hebel':
        return 'warn', 'ABE' if abe else 'EE', 'Zubehör-Hebel sind in der Schweiz Kategorie E: melde- und prüfpflichtig, mit Eignungserklärung des Herstellers. Eine deutsche ABE reicht nicht automatisch.'
    if c == 'fussrasten':
        if re.search(r'rastenanlage|tiefer|höher|hoeher|versetz', nl):
            return 'warn', 'ABE' if abe else 'EE', 'Verändert die Position der Fussraste: Kategorie D, melde- und prüfpflichtig.'
        return 'ok', 'frei', 'Fussrasten an den originalen Befestigungspunkten darfst du ohne Eintrag tauschen (Kategorie A).'
    if c == 'sturz':
        return 'ok', 'frei', 'Sturzschutz ist ohne Eintrag erlaubt (Kategorie A), solange er keine zusätzliche Verletzungsgefahr bildet und nichts verdeckt.'
    if c == 'windschild':
        if re.search(r'touren|touring|tour|adventure|hoch|komfort|comfort|maxi|\bxl\b|big|vario', nl):
            return 'warn', 'ABE' if abe else 'frei', 'Eine hohe Scheibe, über die du nicht leicht hinwegsiehst, ist in der Schweiz melde- und prüfpflichtig (Kategorie D).'
        return 'ok', 'ABE' if abe else 'frei', 'Kleine Scheibe oder Verkleidung: ohne Eintrag erlaubt, solange du leicht darüber hinwegsiehst. Sonst ist sie melde- und prüfpflichtig.'
    if c == 'sitzbank':
        return 'ok', 'frei', 'Sitzbänke darfst du ohne Eintrag ersetzen (Kategorie A). Sie müssen fest montiert sein, Beifahrer-Haltesystem bleibt Pflicht.'
    if c == 'fahrwerk':
        mm = [int(x) for x in re.findall(r'(\d+) ?mm', fl + ' ' + nl)]
        mm = [x for x in mm if 5 <= x <= 150]
        if mm and max(mm) <= 30:
            return 'ok', 'frei', f'Ändert die Höhe um bis zu {max(mm)} mm: bis 30 mm ohne Eintrag erlaubt.'
        return 'warn', 'ABE' if abe else 'EE', ('Ändert die Höhe um ' + str(max(mm)) + ' mm. ' if mm else '') + 'Bis 30 mm ist eine Tieferlegung frei, darüber melde- und prüfpflichtig mit Eignungserklärung des Herstellers.'
    if c == 'staender':
        return 'ok', 'ABE' if abe else 'frei', 'Ein Ständer, der an vorhandenen Punkten verschraubt wird, braucht keinen Eintrag (Kategorie A).'
    if c == 'luftfilter':
        if re.search(r'k&n|high-?performance|sport|race|bmc|pipercross|twin air', (it['br'] + ' ' + nl).lower()):
            return 'chk', 'unk', 'Sport-Luftfilter: Ob Abgas und Geräusch gleich bleiben, ist nicht belegt. Änderungen am Ansaugsystem sind melde- und prüfpflichtig, vorher beim Strassenverkehrsamt fragen.'
        return 'ok', 'frei', 'Ersatzfilter in Originalform: Verschleissteil, kein Umbau.'
    if c == 'kette':
        return 'ok', 'frei', 'Kettensatz in Serienübersetzung: Verschleissteil. Änderst du die Übersetzung um mehr als 8 %, ist das melde- und prüfpflichtig.'
    if c == 'gepaeck':
        return 'chk', 'frei', 'Gepäckträger sind in der asa-Richtlinie nicht einzeln geregelt. Ändern Koffer die Breite, kann es meldepflichtig sein. Frag dein Strassenverkehrsamt.'
    return 'chk', 'unk', ''

# dedupe: per model + product base + variant name, keep cheapest
best = {}
for it in items:
    base = it['href'].split('?')[0]
    key = (it['m'], base, (it.get('vn') or it['n']).lower())
    if key not in best or it['p'] < best[key]['p']:
        it['_more'] = key in best or it.get('_more')
        best[key] = it
    else:
        best[key]['_more'] = True

out = {}
for it in best.values():
    s, a, info = judge(it)
    name = it.get('vn') or it['n']
    t = it.get('vs') or ''
    url = 'https://www.louis-moto.ch' + it['href']
    extra = ' Weitere Farben/Ausführungen im Shop.' if it.get('_more') else ''
    o = dict(c=it['c'], br=it['br'] or '', n=name, t=t, fit=[it['m']], a=a, s=s, cur='EUR', v=round(it['p'], 2), shop='Louis', url=url,
             info=(info + extra + TAX + f" Laut Louis passend für die {LABEL[it['m']]} ({it['yr']}).").strip())
    out.setdefault(it['m'], []).append(o)
for k in out: out[k].sort(key=lambda o: (o['c'], o['v']))
json.dump(out, io.open(ROOT + '/louis/parts.json', 'w', encoding='utf-8'), ensure_ascii=False)
from collections import Counter
print({k: len(v) for k, v in out.items()})
print(Counter(o['s'] for v in out.values() for o in v))
print(Counter(o['c'] for v in out.values() for o in v))
