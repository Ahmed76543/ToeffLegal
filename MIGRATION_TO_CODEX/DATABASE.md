# DATABASE

Es gibt **keine Datenbank** (kein SQL, kein Server). Die „Datenbank“ besteht aus statischen Dateien **[verifiziert]**:

| Speicher | Inhalt | Wahrheit oder abgeleitet? |
|---|---|---|
| `tools/parts.js` | `PARTS = [ … ]`, 3980 Teile-Objekte | **Wahrheit** für den Katalog |
| `MODELS` in `toeffcheck/index.html` | 133 Modelle | **Wahrheit** für die Modelle |
| `toeffcheck/data/<id>.json` | Teile pro Modell | abgeleitet (`split_parts.js`) |
| `P_<ID>` und `MODELS` in `tools/build_seo.py` | Teile-Tupel und Seitentexte pro Modell | **zweite Wahrheit** für die SEO-Seiten (doppelt gepflegt) |
| Browser-localStorage | Auswahl, Merkliste | nur beim Nutzer |

## Teil (Objekt in `parts.js` und `data/*.json`)

Beispiel (gekürzt, echtes Objekt aus `data/mt07.json`):

```json
{"c":"auspuff","br":"Leo Vince","n":"LeoVince Auspuffkappe","t":"MT-07/TRACER 14-","fit":["mt07"],
 "a":"unk","s":"chk","cur":"EUR","v":203.15,"shop":"Louis",
 "url":"https://www.louis-moto.ch/de/…","img":"https://cdn2.louis.de/…","info":"Die Zulassung ist … nicht klar angegeben …"}
```

| Feld | Typ | Pflicht | Bedeutung | Vorkommen |
|---|---|---|---|---|
| `c` | string | ja | Kategorie-ID aus `CATS` (`auspuff`, `blinker`, `spiegel`, `lenker`, `kennzeichen`, `licht`, `hebel`, `fussrasten`, `sturz`, `windschild`, `sitzbank`, `fahrwerk`, `staender`, `luftfilter`, `kette`, `gepaeck`, `bremse`, `verkleidung`, `kupplung`, `motor`) | 3980 |
| `br` | string | ja | Hersteller des Teils | 3980 |
| `n` | string | ja | Produktname | 3980 |
| `t` | string | ja | Untertitel / Ausführung (Modellnamen werden beim Erzeugen entfernt) | 3980 |
| `fit` | string[] | ja | Modell-IDs. In `parts.js` können es mehrere sein, in `data/<id>.json` steht immer nur `[id]`. | 3980 |
| `a` | string | ja | Art der Zulassung: `frei` 2771, `ABE` 571, `E` 294, `unk` 115, `EE` 80, `EG` 72, `OEM` 56, `none` 13, `TG` 8 (Bezeichnungen in `AZ`) | 3980 |
| `s` | string | ja | Status: `ok` 2354, `chk` 979, `warn` 636, `no` 11 | 3980 |
| `cur` | string | ja | Währung `CHF` 2791, `EUR` 884, `GBP` 305 | 3980 |
| `v` | number | ja | Preis in `cur` | 3980 |
| `shop` | string | ja | Shop-Name; Schlüssel für `SHOPINFO` (Motea CH 2730, Louis 691, Wemoto 236, FC-Moto 61, eBay 48 …) | 3980 |
| `url` | string | ja | Produktseite (noch **kein** Affiliate-Link) | 3980 |
| `img` | string | nein | Produktbild-URL (Hotlink) | 3960 |
| `info` | string | ja | Erklärtext für die Detailansicht | 3980 |
| `pd` | string `TT.MM.JJJJ` | nein | „Preis zuletzt geprüft am“. `09.12.2026` 2459, `08.12.2026` 224, `07.12.2026` 107, fehlt 1190 | 2790 |
| `o` | object[] | nein | Zusatzangebote `{shop,cur,v,url,lz?,d?}` | 30 |
| `lz`, `d` | string, number | nein | Lieferzeit-Text und Tage (Sortierung „schnellste Lieferung“) | 1 |
| `howto` | string | nein | Link auf eine Einbau-Anleitung | 1 |

**Bekannter Datenfehler:** Die Skripte `add48.py`–`add53.py` setzen fest `pd='09.12.2026'`. Bei Honda, Suzuki, KTM, BMW, Ducati und Triumph (gesammelt vom 13. bis 17.12.2026) ist das Datum deshalb falsch.

### Wie der Status entsteht

- `s` ist der angezeigte Status. Wenn `s` fehlt, rechnet `status()` noch mit den Altfeldern `p.ok` und `p.ein`. Heute haben alle Teile `s`.
- Abbildung auf die Anzeige: `ok` → Eintragungsfrei, `warn` → Eintragungspflichtig, `no` → Keine Strassenzulassung, `chk` → Vorabklärung beim StVA.

## Modell (Objekt in `MODELS`, `toeffcheck/index.html`)

```js
{id:'mt07', b:'Yamaha', n:'MT-07 (2021–2024)', s:'MT-07', tg:'1YA 123', e:'Euro 5', k:'naked',
 img:'img/cut/mt07.webp', hs:{auspuff:[33.3,75.6,'b'], blinker:[80,61.7,'l'], …}}
```

| Feld | Bedeutung |
|---|---|
| `id` | eindeutige Kurz-ID; Dateiname in `data/` und Schlüssel in `fit` |
| `b` | Marke, Schlüssel in `BRANDS` |
| `n` | Anzeigename mit Baujahr |
| `s` | Kurzname; muss **markenübergreifend eindeutig** sein, sonst gibt es doppelte SEO-Titel (Fehler „Scrambler“ Ducati/Triumph vom 17.12.2026) |
| `tg` | Typengenehmigung; leer bei 122 Modellen (siehe FEATURES) |
| `e` | Abgasnorm (`Euro 5` / `Euro 5+`) |
| `k` | Bauart-Schlüssel aus `KIND` |
| `img` | Pfad zum freigestellten Foto, sonst `''` |
| `hs` | Hotspots: Kategorie → `[x%, y%, Position der Beschriftung 'l'|'r'|'t'|'b']` |

Zusatz: `SEO` (id → Slug) und `NOCAT` (id → ausgeblendete Kategorien).

## SEO-Modell in `tools/build_seo.py`

```python
# (kategorie, marke, 'Name (Untertitel)', 'WÄHRUNG Preis', status, kurzinfo, shop, url) – echter erster Eintrag:
P_MT07 = [ ('bremse','EBC','Sinter-Bremsbeläge vorne FA252HH (AC8637) (Bremsbeläge vorne, Preis pro Satz)','GBP 31.75','ok','kein Eintrag','Wemoto','https://www.wemoto.com/…'), … ]
MODELS = [ dict(slug='yamaha-mt-07', name='Yamaha MT-07', m='MT-07', jahre='ab Baujahr 2021', gilt='Gilt für die MT-07 ab Baujahr 2021 (Euro 5).', intro='…', P=P_MT07), … ]
```

Achtung: In `build_seo.py` heisst die Kategorie `kennzeichenhalter`, in `parts.js` heisst sie `kennzeichen` (die Add-Skripte übersetzen das).

## Browser-Speicher (localStorage)

| Schlüssel | Inhalt |
|---|---|
| `toeffcheck` | `{"model":"<id>"}` – zuletzt gewähltes Modell |
| `toefflegal-merk` | Array von Schnappschüssen der gemerkten Teile, Schlüssel `pkey = modell~FNV-Hash(url|name)` |

Der Vergleich (`VG`) wird nicht gespeichert, er lebt nur in der URL (`#vg=`).

## Wichtige Zusammenhänge

- Neue Modell-ID → in `MODELS`, `SEO`, `build_seo.MODELS` **und** `make_preview.py` (Zähler `drop`) eintragen.
- Teile ändern → `parts.js` **und** die passende `P_<ID>`-Liste in `build_seo.py` anpassen, danach `split_parts.js` und `build_seo.py` laufen lassen.
- Das „Neu im Katalog“ auf der Startseite gruppiert nach dem neuesten `pd`. Der Fehler oben wirkt sich deshalb auch dort aus („Stand 09.12.2026: 2459 neue oder geprüfte Teile“).
