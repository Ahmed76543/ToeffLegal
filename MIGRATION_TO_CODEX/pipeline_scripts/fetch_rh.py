# Honda-Produktseiten von Motea CH einlesen (wie pd() im Browser), gedrosselt
import json, io, re, time, html, sys, urllib.request, urllib.error
L = 'C:/Users/ahmed/AppData/Local/Temp/claude/s/072953885659/scratchpad/louis/'
import os
s = io.open(L + ('motea_RH_wip.json' if os.path.exists(L + 'motea_RH_wip.json') else 'motea_RH_part.json'), encoding='utf-8').read()
st = json.loads(s[2:] if s.startswith('x=') else s)
M = re.compile(r'cb-?125-?r|msx-?125|grom|monkey|cb-?500|hornet|cbr-?500|nx-?500|cl-?500|rebel|cmx-?(500|1100)|cbr-?650|cb-?750|transalp|xl-?750|cb-?1000|cbr-?1000|fireblade|cbr-?600-?rr|africa-?twin|crf-?1100|nt-?1100|gold-?wing|gl-?1800')
C = re.compile(r'-(schwarz|rot|blau|orange|gold|silber|titan|grun|gelb|chrom|weiss|klar|getont|stark-getont|dunkel|hell|rauchgrau|matt|glanzend|carbon-look|anthrazit|grau|bronze)(?=-)')
SK = re.compile(r'abdeckplane|handyhalter|smartphone|navi|rucksack|tankrucksack|helm|handschuh|jacke|werkzeug|abdeckhaube|reifenwarmer|ladegerat|batterie|usb|aufkleber|reinig|pflege|spray|alarm|schloss|rampe|beintasche|kettenspray|hupe|relais|spanngurt|steckdose|action')
def ok(u):
    r = [int(m.group(2)) for m in re.finditer(r'-(\d\d)-(\d\d)(?=-)', u)]
    r = [y for y in r if 0 <= y <= 30]
    return not r or max(r) >= 22
k = {}
for u in st['urls']:
    if 'honda' not in u or not M.search(u) or SK.search(u) or not ok(u): continue
    key = re.sub(r'-[a-z]?\d{3,}[a-z]{0,2}(?=-|$)', '', C.sub('', re.sub(r'-(a)?\d+-0$', '', u)))
    k.setdefault(key, u)
us = [u for u in k.values() if u not in st['P']]
print('offen', len(us), flush=True)
def meta(t, n):
    m = re.search(r'<meta[^>]+property="' + re.escape(n) + r'"[^>]*content="([^"]*)"', t) or re.search(r'<meta[^>]+content="([^"]*)"[^>]*property="' + re.escape(n) + '"', t)
    return html.unescape(m.group(1)) if m else ''
def pd(u):
    while True:
        time.sleep(1.5)
        try:
            r = urllib.request.urlopen(urllib.request.Request('https://www.motea-shop.ch/de_ch/' + u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=40)
            t = r.read().decode('utf-8', 'replace'); break
        except urllib.error.HTTPError as e:
            if e.code == 429: time.sleep(60); continue
            raise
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
        if cnt[0] % 50 == 0: save('motea_RH_wip.json'); print(cnt[0], '/', len(us), flush=True)
with cf.ThreadPoolExecutor(3) as ex: list(ex.map(job, us))
save('motea_RH.json'); print('FERTIG', len(st['P']), flush=True)
