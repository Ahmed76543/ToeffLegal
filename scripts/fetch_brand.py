"""Motea CH. Nur ein explizit freigegebener Online-Lauf ruft Shopdaten ab."""
import argparse
import concurrent.futures as cf
import html
import json
from pathlib import Path
import re
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
from prepare import LOCAL, run_name

B = 'https://www.motea-shop.ch/de_ch/'
gate = threading.Lock()
next_request = 0.0


def wait_for_slot():
    global next_request
    while True:
        with gate:
            now = time.monotonic()
            remaining = next_request - now
            if remaining <= 0:
                next_request = now + 1.5
                return
        time.sleep(remaining)


def backoff():
    global next_request
    with gate:
        next_request = max(next_request, time.monotonic() + 60)


def get(u):
    if not u.startswith(B):
        raise ValueError('Keine Anfrage ausserhalb des Schweizer Shops.')
    for k in range(4):
        wait_for_slot()
        try:
            request = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(request, timeout=25) as response:
                return response.read().decode('utf-8', 'replace')
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise
            backoff()
        except (OSError, TimeoutError):
            if k == 3:
                raise
            time.sleep(5)
    raise RuntimeError('429 dauerhaft')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('config', choices=sorted(p.name for p in SCRIPTS.glob('cfg_*.json')))
    parser.add_argument('--run', type=run_name, required=True)
    parser.add_argument('--online', action='store_true', help='Live-Abruf ausdrücklich aktivieren')
    args = parser.parse_args()
    if args.run.lower() == 'uebernahme':
        parser.error('Der gesicherte Lauf ist schreibgeschützt.')
    CFG = json.loads((SCRIPTS / args.config).read_text(encoding='utf-8'))
    if not re.fullmatch(r'motea_R[A-Z]+[.]json', CFG['out']):
        parser.error('Ungültiger Dateiname in der Konfiguration.')
    if not args.online:
        parser.error('Kein Shopabruf ohne --online.')
    folder = LOCAL / 'imports' / args.run / 'louis'
    folder.mkdir(parents=True, exist_ok=True)
    final = folder / CFG['out']
    if final.exists():
        parser.error('Dieser Lauf ist abgeschlossen. Bitte neuen Laufnamen wählen.')
    wip = final.with_name(final.stem + '_wip.json')
    st = json.loads(wip.read_text(encoding='utf-8')) if wip.exists() else {'urls': {}, 'done': {}, 'P': {}, 'config': CFG}
    if st.get('config') != CFG:
        parser.error('Konfiguration geändert. Bitte neuen Laufnamen wählen.')

    def checkpoint():
        partial = wip.with_suffix('.tmp')
        partial.write_text(json.dumps(st, ensure_ascii=False), encoding='utf-8')
        partial.replace(wip)

    for q in CFG['queries']:
        if st['done'].get('q:' + q): continue
        seen = set()
        for p in range(1, 6):
            t = get(B + 'catalogsearch/result/?q=' + urllib.parse.quote(CFG['brand'] + ' ' + q) + '&p=' + str(p))
            it = re.findall(r'class="product-item-link"\s*href="([^"]+)"\s*>\s*([^<]*)', t)
            nw = 0
            for u, n in it:
                if not u.startswith(B) or u in seen: continue
                seen.add(u); nw += 1; st['urls'][u.replace(B, '')] = html.unescape(n.strip())
            if not nw or len(it) < 24: break
        st['done']['q:' + q] = 1
        print('suche', q, len(st['urls']), flush=True)
        checkpoint()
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
    us = [u for u in k.values() if u not in st['P'] or st['P'][u].get('err')]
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

    def job(u):
        try:
            return pd(u)
        except Exception as exc:
            return dict(u=u, err=str(exc))

    with cf.ThreadPoolExecutor(3) as pool:
        for count, product in enumerate(pool.map(job, us), 1):
            st['P'][product['u']] = product
            if count % 50 == 0:
                checkpoint()
                print(count, '/', len(us), flush=True)
    checkpoint()
    errors = sum(bool(p.get('err')) for p in st['P'].values())
    if errors or not st['P']:
        sys.exit(f'{errors} Abruffehler bei {len(st["P"])} Produkten. Zwischenstand bleibt erhalten.')
    wip.rename(final)
    print('FERTIG', len(st['P']), final)


if __name__ == '__main__':
    main()
