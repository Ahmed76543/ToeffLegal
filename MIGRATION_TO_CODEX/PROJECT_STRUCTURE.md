# PROJECT_STRUCTURE

Alle Angaben sind am 19.12.2026 im Dateisystem geprüft. Pfade gelten relativ zum Projektordner (dem Ordner mit `toeffcheck/` und `tools/`).

## Oberste Ebene

```
./
├── toeffcheck/              QUELLE + vollständiger Build der Website (2028 Dateien, 22 MB) ← das eigentliche Produkt
├── tools/                   Generator-Skripte und Teile-Datenbank (6 Dateien, 4,2 MB)
├── preview/                 Gekürzter Build fürs Claude-Artifact (427 Dateien) – wird von make_preview.py erzeugt
├── preview_live/            Veraltete Kopie (13.12.2026), wird nicht mehr benutzt
├── upload/                  VERALTETER Deploy-Ordner (Stand 09.12.2026, nur Yamaha+Kawasaki = 43 Modelle)
├── u -> upload              Symlink auf upload/ (Hilfslink, kann weg)
├── toefflegal-upload.zip    VERALTETES ZIP (08.12.2026)
├── .claude/launch.json      Startkonfiguration für den lokalen Testserver (Claude Desktop)
├── ANLEITUNG-LIVEGANG.md    Schritt-für-Schritt Domain + Cloudflare Pages (Stand 06.12.2026)
├── EINBAU-BILDPROMPTS.md    KI-Bild-Prompts für die 9 Einbau-Anleitungen (72 Bilder, noch nicht erstellt)
├── BILDPROMPTS-<MARKE>.md   8 Dateien: KI-Bild-Prompts für die Modellfotos (Bilder 12–134, noch nicht erstellt)
└── MIGRATION_TO_CODEX/      diese Übergabe-Dokumentation + Kopie der Pipeline-Skripte
```

## toeffcheck/ (die Website)

```
toeffcheck/
├── index.html               Single-Page-App „Teilekatalog“: HTML + CSS (Z. 19–339) + JS (Z. 405–808), 112 KB
│                            enthält MODELS (133 Modelle), BRANDS, CATS, GROUPS, RULES, SEO-Map, die ganze Logik
├── data/<modell-id>.json    133 Dateien, Teile pro Modell (3,1 MB), ERZEUGT von tools/split_parts.js
├── <marke>-<modell>/        133 Ordner (z. B. yamaha-mt-07/, triumph-tiger-900/), ERZEUGT von build_seo.py
│   ├── index.html           Modell-Übersicht (Kategorien nach 6 Gruppen, mit Teile-Zahl)
│   └── <kategorie>.html     eine Seite pro Kategorie mit Teilen (z. B. auspuff.html, kennzeichenhalter.html)
├── ratgeber/                20 Artikel, ERZEUGT von build_seo.py (+ ratgeber_artikel.py, einbau_artikel.py)
├── img/cut/<id>.webp        11 freigestellte Modellfotos, je in 3 Grössen (<id>.webp, -720, -480)
├── img/og.jpg               Vorschaubild für Social Media
├── fonts/archivo.woff2      Archivo, selbst gehostet, gesubsettet (66 KB)
├── seo.css                  Stil der generierten Unterseiten (48 Zeilen), eingebunden als ?v=4
├── legal.css                Grundstil der Unterseiten und Rechtstexte (19 Zeilen), ?v=4
├── impressum.html, datenschutz.html, 404.html
├── favicon.svg              Logo (rotes Sechseck mit weissem Haken)
├── sitemap.xml              1850 URLs, ERZEUGT von build_seo.py
├── robots.txt               erlaubt alles, verweist auf die Sitemap
└── _headers                 Cloudflare-Pages-Header (Sicherheit + Cache)
```

**Wichtig:** Ausser `index.html`, `seo.css`, `legal.css`, `impressum.html`, `datenschutz.html`, `404.html`, `favicon.svg`, `_headers`, `robots.txt`, `fonts/` und `img/` ist alles in `toeffcheck/` **generiert**. Nicht von Hand ändern, sondern über `tools/` neu erzeugen.

## tools/ (Generatoren, im Projekt)

| Datei | Zweck |
|---|---|
| `parts.js` (2,9 MB) | **Teile-Datenbank.** JS-Array `PARTS=[…]` mit 3980 Objekten, dazu Hilfskonstanten (`ALL`, `NK`, `AD`, `REAL` …). Kommentarblöcke wie „// Teil 53 (17.12.2026): Triumph-Modelle“ zeigen, woher die Teile stammen. |
| `split_parts.js` | `node tools/split_parts.js`: liest `MODELS` aus `toeffcheck/index.html` und `PARTS` aus `parts.js` und schreibt pro Modell `toeffcheck/data/<id>.json` |
| `build_seo.py` (1,3 MB) | Erzeugt alle statischen Unterseiten und `sitemap.xml`. Enthält eigene Kopien von `RULES`, die Teile-Listen pro Modell (`P_MT07`, `P_TRIUMPH…`) und `MODELS` (slug, name, intro). Lädt per `exec()`: `ratgeber_artikel.py`, `einbau_artikel.py`, `startseite.py` |
| `ratgeber_artikel.py` | 10 Ratgeber-Artikel als Daten (`ARTIKEL`), Funktion `artikel_seiten()`. Der 11. Artikel, `ratgeber/eintragen-toeff-schweiz.html`, steht direkt in `build_seo.py`. |
| `einbau_artikel.py` | Ergänzt 8 Einbau-Anleitungen zu `HOWTOS`. Die neunte, Heckblinker Atto DF, steht direkt in `build_seo.py`. |
| `startseite.py` | Füllt in `toeffcheck/index.html` die Bereiche `<!--NEU-->` („Neu im Katalog“) und `<!--RG-->` (Ratgeber-Liste) |

**Doppelte Datenhaltung (technische Schuld):** Die Teile stehen zweimal: in `tools/parts.js` (für den Katalog) **und** in den `P_<MODELL>`-Listen in `build_seo.py` (für die SEO-Seiten). Die Brand-Add-Skripte schreiben in beide.

## MIGRATION_TO_CODEX/pipeline_scripts/ (Kopie aus dem temporären Ordner)

Diese Dateien lagen **nur** in `%TEMP%\claude\s\072953885659\scratchpad\` bzw. eine Ebene darüber. Sie sind hier unverändert kopiert.

| Datei(en) | Zweck |
|---|---|
| `fetch_brand.py` + `cfg_<marke>.json` | Lädt bei motea-shop.ch Suche und Produktseiten einer Marke (urllib, 3 Threads, 1,5 s Pause, 60 s Pause bei HTTP 429, Timeout 25 s). Ergebnis: `louis/motea_R*.json`, mit Zwischenstand `*_wip.json` |
| `gen_yamaha.py` | Kern-Generator: Titel-Parsing, Kategorie per Regex (`CATRE`), Zulassungs-Status (EG/E/ABE …), Baujahr-Filter, Bereinigung der Untertitel. Schreibt `gen_P*.json` |
| `gen_kawa/honda/suzuki/ktm/bmw/ducati/triumph.py` | Importieren `gen_yamaha` als `g` und überschreiben `BRAND`, `NAME`, `GEN`, `RE`, `MODTOK`, `JUNK` und `CATRE` |
| `patch_<marke>.py` | Fügt neue Modelle in `MODELS` und in die `SEO`-Map von `toeffcheck/index.html` ein |
| `brand_add/add46.py … add53.py` | Hängen die Teile an `tools/parts.js` an und legen `P_<ID>`-Listen und Modell-Dicts in `tools/build_seo.py` an. Enthalten die Intro-Texte (`INFO`) pro Modell. |
| `final_<marke>.sh` | Kompletter Build einer Marke (siehe TECHNICAL_ARCHITECTURE.md) |
| `audit.py` | SEO- und Qualitätsprüfung aller HTML-Seiten: Titel, Description ≤165, Duplikate, Links, `alt`, JSON-LD |
| `make_preview.py` | Baut `preview/` für das Artifact (≤512 Dateien), `assert len(drop) == 122` |
| `shadiff.py` | Vergleicht `preview/` per sha256 mit der Dateiliste des Artifacts (nur Claude-spezifisch) |
| `cut4.py` | Stellt Modellfotos frei (numpy, PIL, scipy), auch die weissen Flächen in Felgen und Speichen |
| `cutout.ps1` | Ältere Freistellung (System.Drawing), durch `cut4.py` ersetzt |
| `louis2parts.py`, `fc2parts.py`, `mo2parts.py`, `merge2.py`, `mergeparts.py` | Alte Pipeline (06.–08.12.) für Louis, FC-Moto und Motea. Eingabedaten nicht mehr vorhanden. |
| `fetch_rh.py` | Älterer Honda-Abruf, durch `fetch_brand.py` ersetzt |
| `recv.py` | Kleiner lokaler Server, der Browser-Exporte per Form-POST annahm (alte Sammelmethode) |
| `redesign_index.py` | Einmal-Skript des Redesigns vom 08.12.2026 |

**Nicht mehr auffindbar:** `mkfont.py` (Font-Subset mit fonttools), `og3.py` (og.jpg mit Pillow), `louis3.py`, `top20.json` und `lc/check.js` (Link-Check) werden im Memory erwähnt, liegen aber nicht mehr im temporären Ordner.

**Nicht kopiert (Rohdaten, 13 MB):** `scratchpad/louis/motea_R*.json`. Das sind gecrawlte Shop-Rohdaten. Sie sind schon in `tools/parts.js` verarbeitet und für den Weiterbetrieb nicht nötig.

## Sprachen, Frameworks, Abhängigkeiten [verifiziert]

| Bereich | Technik |
|---|---|
| Frontend | Reines HTML, CSS und Vanilla-JavaScript (ES2020+, `async/await`, `fetch`, Template-Strings). **Kein Framework, kein Bundler, kein npm-Paket.** |
| Generatoren | Python 3, nur Standardbibliothek (`html`, `json`, `os`, `re`, `glob`, `datetime`). Getestet mit Python 3.14.2 |
| Daten aufteilen | Node.js, nur eingebaute Module (`fs`, `path`, `vm`). Getestet mit v24.16.0 |
| Bilder freistellen | Python mit `numpy` (2.5.4), `Pillow` (13.0.0) und `scipy` (1.18.1) |
| Font-Subset | `fonttools` (4.69.1), Skript fehlt aber |
| Shell | Bash (Git Bash) für die `final_*.sh`-Skripte |
| Kein `package.json`, kein `requirements.txt` | Es gibt keine Abhängigkeitsdatei; Beispiel in SETUP_GUIDE.md |
