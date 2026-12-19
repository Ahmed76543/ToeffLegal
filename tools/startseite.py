# Startseite: Bereich "Neu hinzugefügt" und Ratgeber-Liste automatisch füllen.
# Wird am Ende von build_seo.py per exec() ausgeführt (braucht ROOT, MODELS, RULES, ORDER, ARTIKEL, HOWTOS, e).
import json, re, glob, datetime

def _startseite():
    ip = os.path.join(ROOT, 'index.html')
    html = open(ip, encoding='utf-8').read()
    seo = dict(re.findall(r"(\w+):'([a-z0-9-]+)'", re.search(r'const SEO=\{([^}]*)\}', html).group(1)))
    byslug = {M['slug']: M for M in MODELS}
    CAT = {'kennzeichen': 'kennzeichenhalter'}

    # Teile mit dem neuesten Prüfdatum, gruppiert nach Modell und Kategorie
    rows = []
    for f in glob.glob(os.path.join(ROOT, 'data', '*.json')):
        mid = os.path.splitext(os.path.basename(f))[0]
        for p in json.load(open(f, encoding='utf-8')):
            if p.get('pd'):
                rows.append((datetime.datetime.strptime(p['pd'], '%d.%m.%Y'), mid, CAT.get(p['c'], p['c'])))
    if not rows:
        return
    neu = max(r[0] for r in rows)
    grp = {}
    for d, mid, k in rows:
        if d == neu:
            grp[(mid, k)] = grp.get((mid, k), 0) + 1
    total = sum(grp.values())
    top = sorted(grp.items(), key=lambda x: (-x[1], ORDER.index(x[0][1]) if x[0][1] in ORDER else 99))[:12]
    links = []
    for (mid, k), n in top:
        slug = seo.get(mid)
        M = byslug.get(slug)
        if not M or k not in M.get('av', []):
            continue
        links.append(f'<a href="{slug}/{k}.html">{e(M["name"])} · {e(RULES[k]["name"])}</a> <small>+{n}</small>')
    art = ARTIKEL[-2:][::-1]
    neu_html = (f'<!--NEU--><section class="guides neu" id="neu"><h2>Neu im Katalog</h2>'
                f'<p>Stand {neu:%d.%m.%Y}: {total} neue oder geprüfte Teile.</p>'
                f'<p>{" · ".join(links)}</p>'
                f'<p>Neue Ratgeber: ' + ' · '.join(f'<a href="{A["slug"]}">{e(A["title"])}</a>' for A in art) + '</p>'
                f'</section><!--/NEU-->')

    KURZ = {'heckblinker-atto-df':'Heck-Blinker','spiegel-lenkerende':'Spiegel','sturzpads':'Sturzpads','kennzeichenhalter':'Kennzeichenhalter','hebel':'Hebel','auspuff-endtopf':'Auspuff-Endtopf','windschild':'Windschild','luftfilter':'Luftfilter','kettensatz':'Kettensatz'}
    def _k(H):
        st = os.path.splitext(os.path.basename(H['slug']))[0].replace('einbau-', '')
        return KURZ.get(st, H['title'])
    einbau = ' · '.join(f'<a href="{H["slug"]}">{e(_k(H))}</a>' for H in HOWTOS)
    rg_html = ('<!--RG--><section class="guides"><h2>Ratgeber</h2>'
               '<p><a href="ratgeber/eintragen-toeff-schweiz.html">Töff umbauen: Was muss in der Schweiz eingetragen werden?</a></p>'
               f'<p>Einbau-Anleitungen: {einbau}</p>'
               + ''.join(f'<p><a href="{A["slug"]}">{e(A["title"])}</a></p>' for A in ARTIKEL) + '<!--/RG-->')

    if '<!--NEU-->' in html:
        html = re.sub(r'<!--NEU-->.*?<!--/NEU-->', lambda m: neu_html, html, flags=re.S)
    else:
        html = html.replace('<section class="guides">', neu_html + '\n  <section class="guides">', 1)
    if '<!--RG-->' in html:
        html = re.sub(r'<!--RG-->.*?<!--/RG-->', lambda m: rg_html, html, flags=re.S)
    else:
        html = re.sub(r'<section class="guides"><h2>Ratgeber</h2>.*?(?=\n)', lambda m: rg_html, html, count=1, flags=re.S)
    open(ip, 'w', encoding='utf-8').write(html)
    print(f'Startseite: {len(links)} Neu-Links, {len(ARTIKEL)} Ratgeber')

_startseite()
