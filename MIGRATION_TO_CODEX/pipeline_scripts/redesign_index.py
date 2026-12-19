import re, sys
ROOT = sys.argv[1]
SP = sys.argv[2]
p = ROOT + '/toeffcheck/index.html'
s = open(p, encoding='utf-8').read()
css = open(SP + '/new_style.css', encoding='utf-8').read()

LOGO = ('<svg viewBox="0 0 32 32" aria-hidden="true"><path class="mk" d="M16 2.8 27.4 9.4v13.2L16 29.2 4.6 22.6V9.4z"/>'
        '<path class="ck" d="m10.4 16.3 3.9 3.9 7.3-8.2" fill="none" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/></svg><span>Passform</span>')
BM = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.5 3.5h11v17L12 16.6l-5.5 3.9z"/></svg>'

def rep(old, new, count=1, must=True):
    global s
    n = s.count(old)
    if must and n == 0:
        raise SystemExit('NOT FOUND: ' + old[:90])
    if count == 0:
        s = s.replace(old, new)
    else:
        s = s.replace(old, new, count)

# --- style
s = re.sub(r'<style>.*?</style>', lambda m: '<style>' + css + '</style>', s, count=1, flags=re.S)
css_logo = '.logo .mk{fill:var(--logo,var(--red));stroke:var(--logo,var(--red));stroke-width:2.6;stroke-linejoin:round}.logo .ck{stroke:var(--logo-ink,#fff)}'
rep('.logo .mk{fill:var(--logo,var(--red))}.logo .ck{stroke:var(--logo-ink,#fff)}', css_logo)

# --- head
rep('<title>TöffLegal – Legale Töffteile für die Schweiz</title>',
    '<title>Passform – Motorradteile mit Schweizer Zulassung</title>\n<meta name="claude:search" content="Teilekatalog für Motorräder in der Schweiz. Man wählt Marke und Modell und sieht zu jedem Zubehörteil, ob es eintragungsfrei, eintragungspflichtig oder nicht zugelassen ist, mit Preisvergleich mehrerer Shops. Das Motorrad steht gross auf einer Fläche in Markenfarbe, darunter ein weisser Katalog mit Statusmarken.">\n<link rel="preload" href="fonts/archivo.woff2" as="font" type="font/woff2" crossorigin>')
rep('<meta name="description" content="Welche Töffteile sind in der Schweiz legal und was muss eingetragen werden? Auspuff, Blinker, Spiegel, Lenker und mehr, mit CH-Regeln und Preisvergleich.">',
    '<meta name="description" content="Welche Motorradteile sind in der Schweiz zugelassen und was muss eingetragen werden? Auspuff, Blinker, Spiegel, Lenker und mehr, mit Schweizer Regeln und Preisvergleich.">')
rep('<meta property="og:site_name" content="TöffLegal">', '<meta property="og:site_name" content="Passform">')
rep('<meta property="og:title" content="TöffLegal – Legale Töffteile für die Schweiz">', '<meta property="og:title" content="Passform – Motorradteile mit Schweizer Zulassung">')
rep('<meta property="og:description" content="Welche Töffteile sind in der Schweiz legal und was muss eingetragen werden? Mit CH-Regeln und Preisvergleich.">',
    '<meta property="og:description" content="Welche Motorradteile sind in der Schweiz zugelassen und was muss eingetragen werden? Mit Schweizer Regeln und Preisvergleich.">')

# --- hero
hero = f'''<section class="hero">
  <header class="site"><div class="wrap top"><a class="logo" href="#" aria-label="Passform, zur Startseite">{LOGO}</a><nav><a href="#teile">Teilekatalog</a><a href="#so">So funktioniert es</a><a href="ratgeber/eintragen-toeff-schweiz.html">Ratgeber</a><a href="#merkliste" id="navmerk">Merkliste</a></nav><button class="sbtn" id="sbtn" type="button" aria-label="Alle Teile durchsuchen" title="Alle Teile durchsuchen (Taste /)"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="m15.5 15.5 5 5"/></svg><span>Teile suchen</span></button></div></header>
  <div class="wrap">
    <div class="brands" id="brands" role="group" aria-label="Marke wählen"></div>
    <div class="herogrid">
      <div class="ttl"><h1 id="h1"></h1><p class="lead">Zubehör und Ersatzteile mit geprüftem Zulassungsstatus für die Schweiz. Wähle ein Bauteil am Motorrad und sieh sofort, was eintragungsfrei ist, was eingetragen werden muss und wo es am günstigsten ist.</p></div>
      <div class="photo" id="bike" role="group" aria-label="Motorrad, Bauteile antippen"></div>
      <p class="credit" id="credit"></p>
      <div class="card">
        <h2>Fahrzeug</h2>
        <div class="field"><label for="model">Modell und Baujahr</label><select id="model"></select></div>
        <dl class="spec"><dt>Typengenehmigung</dt><dd id="tg"></dd><dt>Abgasnorm</dt><dd id="euro"></dd><dt>Bauart</dt><dd id="kind"></dd></dl>
        <div class="kstat" id="kstat"></div>
      </div>
    </div>
  </div>
</section>

<main'''
s = re.sub(r'<section class="hero">.*?</section>\s*<main', lambda m: hero, s, count=1, flags=re.S)

# --- how
how = '''<section class="how" id="so">
    <div><h3><b>1</b> Modell wählen</h3><p>Marke, Modell und Baujahr auswählen. Eine Zulassung gilt immer nur für bestimmte Typen und Baujahre. Mit der <a href="#" id="howsearch">Teilesuche</a> findest du ein Teil auch modellübergreifend.</p></div>
    <div><h3><b>2</b> Status prüfen</h3><p>Grün: eintragungsfrei. Gelb: zugelassen, muss aber im Fahrzeugausweis eingetragen werden. Rot: keine Strassenzulassung. Blau: vorab beim Strassenverkehrsamt klären.</p></div>
    <div><h3><b>3</b> Preise vergleichen</h3><p>Angebote mehrerer Shops, bei Bestellungen aus dem Ausland mit geschätzter MWST und Verzollung. Bis zu drei Teile lassen sich direkt nebeneinander vergleichen.</p></div>
    <div><h3><b>4</b> Zur MFK</h3><p>Gemerkte Teile ergeben eine Liste mit Gesamtpreis. Du kannst sie teilen und als <a href="#merkliste" id="howmerk">MFK-Checkliste</a> ausdrucken.</p></div>
  </section>'''
s = re.sub(r'<section class="how" id="so">.*?</section>', lambda m: how, s, count=1, flags=re.S)

rep('Die Markenfarben sind frei nachempfunden, es besteht keine Verbindung zu den Herstellern. Die Töff-Bilder sind KI-generierte Illustrationen.',
    'Die Markenfarben sind frei nachempfunden, es besteht keine Verbindung zu den Herstellern. Die Motorrad-Abbildungen sind KI-generierte Illustrationen.')
rep('<p class="note">Alle Modelle: echte Produkte und Preise', '<p class="note">Alle Modelle: reale Produkte und Preise')

footer = f'''<footer><div class="wrap"><a class="logo" href="#" aria-label="Passform, zum Seitenanfang">{LOGO}</a>
<p>Passform zeigt, welche Motorradteile in der Schweiz zugelassen sind und was eingetragen werden muss. Grundlage ist die asa-Richtlinie 2b. Alle Angaben ohne Gewähr, verbindlich ist das Strassenverkehrsamt deines Kantons.</p>
<p><strong>Partnerlinks:</strong> Einige Links zu Shops sind Partnerlinks. Bei einem Kauf erhält Passform eine kleine Provision. Am Preis ändert sich für dich nichts, und die Einstufung eines Teils hängt nie davon ab.</p>
<p><a href="ratgeber/eintragen-toeff-schweiz.html">Ratgeber</a> · <a href="impressum.html">Impressum</a> · <a href="datenschutz.html">Datenschutz</a></p></div></footer>'''
s = re.sub(r'<footer>.*?</footer>', lambda m: footer, s, count=1, flags=re.S)

rep('<button class="fab" id="fab" hidden>♥ Merkliste <b id="fabn">0</b></button>',
    f'<button class="fab" id="fab" hidden>{BM}Merkliste <b id="fabn">0</b></button>')

# --- JS: wording and markup
rep("const $=s=>document.querySelector(s);", "const BM='" + BM + "';\nconst $=s=>document.querySelector(s);")
rep("{ok:{k:'ok',t:'Legal, kein Eintrag'},warn:{k:'warn',t:'Legal, Eintrag nötig'},no:{k:'no',t:'Nicht zugelassen'},chk:{k:'chk',t:'Regel noch prüfen'}}",
    "{ok:{k:'ok',t:'Eintragungsfrei'},warn:{k:'warn',t:'Eintragungspflichtig'},no:{k:'no',t:'Keine Strassenzulassung'},chk:{k:'chk',t:'Vorabklärung beim StVA'}}")
rep("return{k:'no',t:p.a==='none'?'Nur Rennstrecke':'Keine Zulassung für dein Modell'};return p.ein?{k:'warn',t:'Legal, Eintrag nötig'}:{k:'ok',t:'Legal, kein Eintrag'}",
    "return{k:'no',t:p.a==='none'?'Nur Rennstrecke':'Nicht für dieses Modell zugelassen'};return p.ein?{k:'warn',t:'Eintragungspflichtig'}:{k:'ok',t:'Eintragungsfrei'}")
rep("$('#h1').innerHTML=`Teile für deine <em>${esc(m.s)}</em>, die durch die MFK kommen`;", "$('#h1').textContent=m.s;document.title=`${m.b} ${m.s}: Teile mit Schweizer Zulassung | Passform`;")
rep("${isM(r.p)?'♥':'♡'}</button>", "${BM}</button>")
rep("${isM(p)?'♥ Gemerkt':'♡ Merken'}", "${BM}${isM(p)?'Gemerkt':'Merken'}")
rep("mk.textContent=on?'♥ Gemerkt':'♡ Merken'", "mk.innerHTML=BM+(on?'Gemerkt':'Merken')")
rep("'⇄ Vergleichen'", "'Vergleichen'")
rep("«⇄ Vergleichen»", "«Vergleichen»", 0)
rep("Tippe bei einem Teil auf das Herz ♡, dann erscheint es hier", "Tippe bei einem Teil auf «Merken», dann erscheint es hier")
rep('<label class="tog"><input type="checkbox" id="legal" checked> Nur legal in der CH</label>', '<label class="tog"><input type="checkbox" id="legal" checked> Nur strassenzugelassene Teile</label>')
rep("> Nur legal in der CH</label>", "> Nur strassenzugelassene Teile</label>")
rep('<button data-e="no" aria-pressed="false">Ohne Eintrag</button><button data-e="yes" aria-pressed="false">Mit Eintrag</button>',
    '<button data-e="no" aria-pressed="false">Eintragungsfrei</button><button data-e="yes" aria-pressed="false">Eintragungspflichtig</button>')
rep('<option value="p">Günstigste</option><option value="pd">Teuerste</option><option value="d">Schnellste</option><option value="n">Name A–Z</option>',
    '<option value="p">Preis aufsteigend</option><option value="pd">Preis absteigend</option><option value="d">Lieferzeit</option><option value="n">Name A–Z</option>')
rep('placeholder="Suchen, z. B. Akrapovič oder Slip-on"', 'placeholder="In dieser Kategorie suchen, z. B. Akrapovič"')
rep("ohne Eintrag · ${rows.filter(r=>r.s.k==='warn').length} mit Eintrag", "eintragungsfrei · ${rows.filter(r=>r.s.k==='warn').length} eintragungspflichtig")
rep("<strong>CH-Regel:</strong>", "<strong>Regel in der Schweiz:</strong>")
rep("Alle ${MODELS.length} Töffs", "Alle ${MODELS.length} Modelle")
rep("<span>Dein Töff steht zuoberst.</span>", "<span>Treffer für dein Modell stehen zuoberst.</span>")
rep("${nm===1?'Töff':'Töffs'}", "${nm===1?'Modell':'Modelle'}")
rep("TöffLegal", "Passform", 0)
rep("Meine Töff-Teile", "Meine Teileliste", 0)
rep("$('#credit').textContent='KI-Illustration: Details können vom Originalmodell abweichen.';",
    "$('#credit').textContent='KI-Illustration, Details können vom Originalmodell abweichen.';{const all=fits().filter(p=>!NOCAT[st.model]?.includes(p.c)),S=all.map(status);$('#kstat').innerHTML=`<div><b>${all.length}</b><span>Teile im Katalog</span></div><div class=\"k-ok\"><b>${S.filter(x=>x.k==='ok').length}</b><span>eintragungs&shy;frei</span></div><div class=\"k-warn\"><b>${S.filter(x=>x.k==='warn').length}</b><span>eintragungs&shy;pflichtig</span></div>`}")
# remaining Töff wording inside the app (not the guide titles)
for a, b in [("für deinen Töff-Typ", "für deinen Fahrzeugtyp"), ("deinen Töff-Typ", "deinen Fahrzeugtyp"), ("für deinen Töff", "für dein Motorrad"),
             ("deinen Töff", "dein Motorrad"), ("beim Töff mitführen", "im Fahrzeug mitführen"), ("den Töff vorführen", "das Motorrad vorführen"),
             ("deines Töffs", "deines Motorrads"), ("des Töffs", "des Motorrads"), ("dein Töff", "dein Motorrad"), ("Dein Töff", "Dein Motorrad")]:
    s = s.replace(a, b)
open(p, 'w', encoding='utf-8').write(s)
left = [m.start() for m in re.finditer('Töff', s)]
print('ok; Töff left:', len(left))
for i in left:
    seg = s[max(0, i-60):i+40].replace('\n', ' ')
    if 'ratgeber/' not in seg:
        print('  ', seg)
