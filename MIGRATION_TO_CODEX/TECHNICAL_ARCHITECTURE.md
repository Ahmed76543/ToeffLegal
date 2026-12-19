# TECHNICAL_ARCHITECTURE

## Überblick

```
 Shops (motea-shop.ch, früher Louis, FC-Moto, Wemoto, KTM Direct, Motomania, eBay …)
        │  pipeline_scripts/fetch_brand.py  (HTTP-Crawl, gedrosselt)
        ▼
 Rohdaten  scratchpad/louis/motea_R*.json          (nicht im Projekt)
        │  gen_<marke>.py  (Parsing, Kategorie, Zulassungs-Status, Baujahr-Filter)
        ▼
 gen_P*.json  →  brand_add/addNN.py  ──►  tools/parts.js      (Teile-Datenbank, eine Wahrheit für den Katalog)
                                     └──►  tools/build_seo.py  (P_<MODELL>-Listen + MODELS mit Intro-Texten)
 patch_<marke>.py ──────────────────────►  toeffcheck/index.html  (MODELS + SEO-Map)
        │
        ├─ node tools/split_parts.js        →  toeffcheck/data/<id>.json   (133 Dateien)
        ├─ python tools/build_seo.py        →  toeffcheck/<marke>-<modell>/*.html, ratgeber/*.html, sitemap.xml,
        │                                      Bereiche NEU/RG in index.html (startseite.py)
        ├─ python audit.py toeffcheck       →  Qualitätsprüfung
        └─ python make_preview.py           →  preview/ (nur fürs Claude-Artifact)
        ▼
 Statisches Hosting (geplant: Cloudflare Pages, Ordner toeffcheck/ bzw. eine Kopie davon)
```

Es gibt **kein Backend, keine Datenbank, keine API, keine Authentifizierung und keine Zahlungsfunktion**. Alle Daten sind statische JSON- und HTML-Dateien **[verifiziert]**.

## Frontend: `toeffcheck/index.html`

Eine einzige Datei mit inline `<style>` (Z. 19–339) und inline `<script>` (Z. 405–808), in einen Block `{ … }` gekapselt.

### Konstanten (Konfiguration im Code)

| Name | Inhalt |
|---|---|
| `BRANDS` | Markenfarbe und Textfarbe pro Marke, z. B. `Yamaha:['#1a4fc4','#fff']` |
| `MODELS` | 133 Objekte `{id,b,n,s,tg,e,k,img,hs}`, siehe DATABASE.md |
| `KIND` | Bauart: `small`=125er (A1), `naked`, `sport`, `retro`, `tour`, `adv`, `cruiser`; bildet die `<optgroup>`s im Modell-Select |
| `CATS` | 20 Kategorien `{id,n}` |
| `GROUPS` | 6 Hauptgruppen mit Unterkategorien (Motor & Auspuff, Licht & Kennzeichen, Cockpit & Sitz, Schutz & Verkleidung, Fahrwerk & Bremsen, Gepäck) |
| `RULES` | Regeltext und Quelle (asa 2b, Ziffer, Kategorie A–G) pro Kategorie |
| `NOCAT` | Ausgeblendete Kategorien pro Modell: `{gs1300:['kette']}` (Kardan) |
| `SEO` | Modell-ID → Slug der SEO-Seite (für den Link „Mehr zu diesem Modell“) |
| `RATE` | Umrechnung `{CHF:1,EUR:.94,GBP:1.08}`, **fest im Code**, Stand 06.12.2026 |
| `SHOPINFO` | Shop → Land, Versand, Lieferzeit; `z:1` = Preis schon verzollt (Louis) |
| `chTotal` | Ausland-Schätzung: Preis × 1,081 + CHF 20, wenn der Shop nicht in der CH ist und nicht verzollt |
| `SHOPS` | Fallback mit Faktoren (Polo, MOTEA, FC-Moto) für Teile **ohne** `url`. Wird bei den heutigen Daten nie benutzt, weil alle 3980 Teile eine URL haben. Achtung: Er würde Preise erfinden, besser entfernen. |
| `CMP` | 6 Such-Links für den Preisvergleich (Galaxus, POLO, FC-Moto, Motea CH, Ricardo, Amazon) |
| `AZ` | Bezeichnung der Zulassungsart (`EE`, `EG`, `E`, `TG`, `OEM`, `none`, `ABE`, `frei`, `unk`) |
| `HT` | Kategorie → Einbau-Anleitung (`ratgeber/einbau-*.html`) |
| `CHK_DOC`, `CHK_SELF` | Texte der MFK-Checkliste |

### Zustand und Laden

- `st = {model, cat, legal, e, q, sort}` ist der UI-Zustand. Nur `model` wird gespeichert, in `localStorage['toeffcheck']`.
- `load(id)` lädt `fetch('data/'+id+'.json')` mit Cache `CACHE`. **Läuft nur über einen Webserver**, `file://` blockiert `fetch`.
- `setModel(id)` (async): wechselt das Modell, lädt die Teile, ruft `drawBike()` und `render()`.
- `status(p)`: nimmt `p.s` (`ok|warn|no|chk`) und macht daraus Badge-Klasse und Text.
- `prices(p)` und `offer(o)`: bauen die Angebotsliste aus dem Hauptangebot plus `p.o[]` und sortieren nach CHF-Total.

### Wichtige Funktionen

| Funktion | Zweck |
|---|---|
| `drawBike()` | Hero: Foto mit Hotspots (`hs`) oder Platzhalter `.nophoto` |
| `render()` | Gruppen-Reiter, Unterkategorie-Kacheln, Teile-Liste, Filter |
| `openPart(i)` / `closePart()` | Detailansicht (Dialog) mit Angeboten, Regel, Einbau-Link; Escape schliesst |
| `openSearch()`, `gsIndex()`, `gsRender()`, `gsPick()` | Globale Suche. Lädt beim ersten Öffnen **alle 133 JSON-Dateien (3,1 MB)**. Taste `/` öffnet sie. |
| `toggleM()`, `openMerk()`, `mSave()`, `mShare()`, `mImport()`, `mText()`, `mBadge()` | Merkliste in `localStorage['toefflegal-merk']`, Teilen per `#merk=…` |
| `printCheck()` | MFK-Checkliste drucken (`@media print`, eine A4-Seite pro Töff) |
| `toggleVG()`, `openVG()`, `vShare()`, `vImport()`, `vText()`, `vgBar()` | Vergleich von höchstens 3 Teilen (`VGMAX`), Teilen per `#vg=…` |
| `pkey(m,p)` | Stabiler Teile-Schlüssel `modell~FNV-Hash(url|name)` für Merkliste und Vergleich |

### Routing und Seitenstruktur

- **Katalog:** nur `index.html`. Kein Router, Modellwechsel per `<select>` und Marken-Buttons.
- Hash-Routen: `#merk=<modell>~<hash>,…` (Merkliste importieren) und `#vg=…` (Vergleich), beide auch per `hashchange`; Anker `#teile`, `#so`, `#neu`.
- **SEO-Seiten:**
  - `/<marke>-<modell>/` mit `index.html`
  - `/<marke>-<modell>/<kategorie>.html` (Achtung: Die Datei heisst `kennzeichenhalter.html`, die Kategorie-ID im Katalog `kennzeichen`)
  - `/ratgeber/<slug>.html`
  - `/impressum.html`, `/datenschutz.html`, `/404.html`
- Links von SEO-Seiten in den Katalog gehen auf `../index.html` **ohne Modell-Parameter**. Das Modell wird dort nicht vorausgewählt (siehe TODO.md).

## Generator: `tools/build_seo.py`

- Konstanten: `ROOT = ../toeffcheck`, `DOMAIN = 'https://toefflegal.ch'`, `STAND = '06.12.2026'`, `SRC` (asa-Quelle).
- `RULES` hier mit eigenen Schlüsseln (`'kennzeichenhalter'` statt `'kennzeichen'`), dazu `ORDER` und `BADGE`.
- `P_<ID>`-Listen: Tupel `(kategorie, marke, 'Name (Untertitel)', 'CUR 123.45', status, kurzinfo, shop, url)`.
- `MODELS = [dict(slug, name, m, jahre, gilt, intro, P=P_<ID>, …)]`. Daraus entstehen für jedes Modell eine Übersichtsseite und Kategorieseiten. Kategorien ohne Teile bekommen keine Seite, ausser den ersten 6 aus `ORDER`.
- `page(path, title, desc, body, crumbs, jsonld, src)` ist das gemeinsame HTML-Gerüst, mit Canonical-Link, OG-Tags, `legal.css?v=4` und `seo.css?v=4`.
- Am Ende: Ratgeber (`exec` von `ratgeber_artikel.py`), Einbau-Anleitungen (`HOWTOS`, `exec` von `einbau_artikel.py`), Sitemap und `startseite.py`.
- Bilder der Einbau-Anleitungen werden nur eingebunden, wenn `img/einbau/<name>-<schritt>.webp` existiert. Heute existiert keines.

## Datenpipeline: `pipeline_scripts/`

Kompletter Ablauf einer Marke (`final_triumph.sh` als Beispiel):

```bash
set -e
(cd $SP && python -I gen_triumph.py)                  # Rohdaten → gen_PTR.json
cp $SP/parts_pre53.js tools/parts.js                  # Stand VOR dieser Marke zurückholen (macht den Lauf wiederholbar)
cp $SP/build_seo_pre53.py tools/build_seo.py
python -I $A/add53.py                                 # Teile + SEO-Listen anhängen
node tools/split_parts.js
PYTHONIOENCODING=utf-8 python tools/build_seo.py
python -I $SP/audit.py toeffcheck
python -I $SP/make_preview.py
```

Vorher läuft einmal `patch_<marke>.py`, das die Modelle in `index.html` einträgt, und `fetch_brand.py cfg_<marke>.json` für die Rohdaten.
Die Sicherungen `parts_pre46.js … parts_pre54.js` und `build_seo_pre*.py` liegen nur im temporären Ordner und sind **nicht** kopiert. `parts_pre54` und `build_seo_pre54` entsprechen dem heutigen Stand von `tools/`.

### Regeln im Generator (`gen_yamaha.py`, von allen Marken genutzt)

- Kategorie über die Regex-Liste `CATRE`. Ein Kennzeichen-Treffer (ohne Topcase) steht vorne.
- Unpassendes fliegt raus über `SKIP` (z. B. Abdeckplane, Navi, Batterie, Helm …). `CAP` begrenzt Gepäck auf 3 und Ständer auf 2 pro Modell.
- **Baujahr-Filter:** Das Endjahr der Passform muss ≥ max(Startjahr der Modellgeneration, 2022) sein.
- Status, Grundwert `ok`/`frei`:
  - Teile mit dem Shop-Flag `NO` werden weggelassen.
  - Auspuff nur mit dem Flag `EG` oder `E`, sonst weggelassen.
  - Licht nur mit `E`, sonst weggelassen.
  - Blinker und Spiegel ohne `E` = `chk`.
  - Kennzeichenhalter und Gepäck = `chk`.
  - Hebel = `warn`.
  - Fahrwerk = `warn` (`EE`).
  - Sportluftfilter = `chk`.
  - Lenker-Riser und Lenker-Umbauten = `warn`.
- `JUNK` und `MODTOK` entfernen Modellnamen und Baujahre aus den Untertiteln.

## Externe Dienste und Integrationen

| Dienst | Verwendung | Status |
|---|---|---|
| motea-shop.ch | Hauptquelle der Teile (2730 von 3980), Produktbilder werden direkt vom Shop-Server geladen (Hotlink) | aktiv |
| Louis (louis-moto.ch) | 691 Teile, Bilder von `cdn2.louis.de` | **gesperrt** (Akamai „Access Denied“ nach Massenabfrage, 07.12.2026). Nicht umgehen. |
| Wemoto (UK) | 236 Teile | zeigte später eine Cloudflare-Prüfung. Nicht umgehen. |
| FC-Moto, KTM Direct (UK), Motomania, Kellermann, eBay u. a. | Einzelteile | eBay blockt Suchen nach wenigen Abfragen. Nicht umgehen. |
| Cloudflare Pages | geplantes Hosting, `_headers` vorbereitet | **[nicht verifiziert]**, ob eingerichtet |
| Affiliate (Awin: POLO CH, MOTEA; Webgains: FC-Moto, motoin; Belboon: Louis) | geplant | nicht eingebaut |
| Google Fonts | entfernt am 07.12.2026, Schrift selbst gehostet | – |
| Analytics / Tracking | keines vorhanden | – |

## Deployment und Hosting

- Statisch: Der Inhalt von `toeffcheck/` ist die fertige Website. `_headers` (Cloudflare-Pages-Format):
  - Alle Seiten: `nosniff`, `Referrer-Policy`, `X-Frame-Options: SAMEORIGIN`
  - `/img/*`: 30 Tage Cache
  - `/data/*`: 1 h Cache
  - `/fonts/*`: 1 Jahr, immutable
- Anleitung: `ANLEITUNG-LIVEGANG.md`. Sie verweist noch auf den **veralteten** Ordner `upload/`. Hochladen muss man heute `toeffcheck/`.
- Claude-Artifact: nur eine Vorschau. Die Kategorieseiten der 122 neuen Modelle fehlen dort, weil `make_preview.py` sie wegen des Limits von 512 Dateien weglässt.
- Kein CI/CD, keine Tests ausser `audit.py`.
