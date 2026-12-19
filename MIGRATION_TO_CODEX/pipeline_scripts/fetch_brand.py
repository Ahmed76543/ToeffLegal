# Motea CH: Suche + Produktseiten fuer eine Marke (Python, gedrosselt, 3 Threads)
# Aufruf: python -I fetch_brand.py <cfg.json>   cfg: {out, brand, queries:[...], slugre}
import json, io, re, time, html, sys, os, urllib.request, urllib.error, urllib.parse
L = 'C:/Users/ahmed/AppData/Local/Temp/claude/s/072953885659/scratchpad/louis/'
CFG = json.load(io.open(sys.argv[1], encoding='utf-8'))
WIP = L + CFG['out'].replace('.json', '_wip.json')
st = json.load(io.open(WIP, encoding='utf-8')) if os.path.exists(WIP) else {'urls': {}, 'done': {}, 'P': {}}
def get(u):
    for k in range(4):
        time.sleep(1.5)
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=25).read().decode('utf-8', 'replace')
        except urllib.error.HTTPError as e:
            if e.code == 429: time.sleep(60); continue
            raise
        except Exception:
            if k == 3: raise
            time.sleep(5)
    raise RuntimeError('429 dauerhaft')
B = 'https://www.motea-shop.ch/de_ch/'
for q in CFG['queries']:
    if st['done'].get('q:' + q): continue
    seen = set()
    for p in range(1, 6):
        t = get(B + 'catalogsearch/result/?q=' + urllib.parse.quote(CFG['brand'] + ' ' + q) + '&p=' + str(p))
        it = re.findall(r'class="product-item-link"\s*href="([^"]+)"\s*>\s*([^<]*)', t)
        nw = 0
        for u, n in it:
            if u in seen: continue
            seen.add(u); nw += 1; st['urls'][u.replace(B, '')] = html.unescape(n.strip())
        if not nw or len(it) < 24: break
    st['done']['q:' + q] = 1
    print('suche', q, len(st['urls']), flush=True)
io.open(WIP, 'w', encoding='utf-8').write(json.dumps(st, ensure_ascii=False))
M = re.compile(CFG['slugre'])
BR = CFG['brand'].lower()
C = re.compile(r'-(schwarz|rot|blau|orange|gold|silber|titan|grun|gelb|chrom|weiss|klar|getont|stark-getont|dunkel|hell|rauchgrau|matt|glanzend|carbon-look|anthrazit|grau|bronze)(?=-)')
SK = re.compile(r'abdeckplane|handyhalter|smartphone|navi|rucksack|tankrucksack|helm|handschuh|jacke|werkzeug|abdeckhaube|reifenwarmer|ladegerat|batterie|usb|aufkleber|reinig|pflege|spray|alarm|schloss|rampe|beintasche|kettenspray|hupe|relais|spanngurt|steckdose|action')
def ok(u):
    r = [int(m.group(2)) for m in re.finditer(r'-(\d\d)-(\d\d)(?=-)', u)]
    r = [y for y in r if 0 <= y <= 30]
    return not r or max(r) >= 22
k = {}
for u in st['urls']:
    if BR not in u or not M.search(u) or SK.search(u) or not ok(u): continue
    key = re.sub(r'-[a-z]?\d{3,}[a-z]{0,2}(?=-|$)', '', C.sub('', re.sub(r'-(a)?\d+-0$', '', u)))
    k.setdefault(key, u)
us = [u for u in k.values() if u not in st['P']]
print('offen', len(us), flush=True)
def meta(t, n):
    m = re.search(r'<meta[^>]+property="' + re.escape(n) + r'"[^>]*content="([^"]*)"', t) or re.search(r'<meta[^>]+content="([^"]*)"[^>]*property="' + re.escape(n) + '"', t)
    return html.unescape(m.group(1)) if m else ''
def pd(u):
    t = get(B + u)
    i = t.find('<body'); b = t[i:] if i >= 0 else t
    b = re.sub(r'<(script|style|header|footer|nav)\b.*?</\1>', ' ', b, flags=re.S | re.I)
    b = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', b)))
    fi = b.find('Passt an folgende Bikes:'); fit = ''
    if fi >= 0:
        fit = b[fi + 24:b.find('Downloads', fi)].replace('Hersteller Name Baujahr', '').strip()
    di = b.find('Ähnliche Artikel')
    desc = b[:di if di > 0 else 3000].replace('ECE-geprüft & MFK-frei', '')
    fl = []
    if re.search(r'E[- ]?Prüfzeichen|E-geprüft|E-Kennzeichen|ECE[- ]?R\d|ECE[- ]?(Zulassung|geprüft|Prüf)|\bECE\b', desc, re.I): fl.append('E')
    if re.search(r'\bABE\b', desc): fl.append('ABE')
    if re.search(r'EG-ABE|EG-Betriebserlaubnis|EG-Typ|e\d{1,2}\*\d', desc, re.I): fl.append('EG')
    if re.search(r'nicht für den Straßenverkehr|nicht im Straßenverkehr|ohne Straßenzulassung|nur für den Rennsport|Racing only|keine Straßenzulassung', desc, re.I): fl.append('NO')
    img = re.sub(r'.*/cache/[^/]+/', '', meta(t, 'og:image'))
    return dict(u=u, t=meta(t, 'og:title'), p=meta(t, 'product:price:amount'), img=img, rows=fit, fl=','.join(fl))
def save(n):
    io.open(L + n, 'w', encoding='utf-8').write(json.dumps(st, ensure_ascii=False))
import threading, concurrent.futures as cf
lock = threading.Lock(); cnt = [0]
def job(u):
    try: r = pd(u)
    except Exception as e: r = dict(u=u, err=str(e))
    with lock:
        st['P'][u] = r; cnt[0] += 1
        if cnt[0] % 50 == 0: save(WIP.replace(L, '')); print(cnt[0], '/', len(us), flush=True)
with cf.ThreadPoolExecutor(3) as ex: list(ex.map(job, us))
save(CFG['out']); print('FERTIG', len(st['P']), flush=True)
