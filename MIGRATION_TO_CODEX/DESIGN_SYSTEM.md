# DESIGN_SYSTEM – „Passform“

Quelle: CSS in `toeffcheck/index.html` (Z. 19–339), `toeffcheck/seo.css` und `toeffcheck/legal.css` **[verifiziert]**. Die Design-Absicht steht als Kommentar am Anfang des `<style>`-Blocks in `index.html`.

## Leitidee (aus dem Code-Kommentar)

- **Voice:** präzise und selbstsicher, „ein Schweizer Teilekatalog mit der Autorität eines Prüfberichts“.
- **Idee:** wie ein Hersteller-Prospekt. Jedes Motorrad steht auf einer vollen Fläche in seiner Markenfarbe, jedes Teil darunter ist ein Katalogeintrag mit einem klaren Zulassungs-Stempel.
- **Farbe:**
  - Markenfarbe nur als Hero-Fläche.
  - Weisser Katalog-Grund mit fast schwarzer Schrift.
  - **Schweizer Rot nur im Logo.**
  - Grün, Amber, Rot und Blau nur für den Zulassungs-Status.
- **Wünsche des Inhabers:**
  - professionell, „nicht nach KI aussehend“
  - keine Rennstreifen, keine Kursivschrift, keine Schrägen
  - professionelle Beschriftungen
  - kein „Töff“ im Markennamen

## Farben (CSS-Variablen `:root`)

| Variable | Hell | Dunkel | Verwendung |
|---|---|---|---|
| `--bg` | `#ffffff` | `#0f1013` | Seitenhintergrund |
| `--bg2` | `#f4f4f2` | `#17181c` | Flächen |
| `--panel` | `#ffffff` | `#17181c` | Panels |
| `--tile` | `#f3f3f1` | `#ecece9` | Bildkacheln (in beiden Modi hell, damit die Produktfotos passen) |
| `--line` / `--line2` | `#e4e4e0` / `#c9c9c4` | `#2a2c31` / `#3d4047` | Linien |
| `--ink` | `#101114` | `#f2f1ed` | Titel, Haupttext |
| `--txt` | `#2b2d32` | `#d6d5d0` | Fliesstext |
| `--mut` | `#61646b` | `#a3a5ab` | Nebentext |
| `--red` | `#e1251b` | – | Logo (Schweizer Rot) |
| `--acc` / `--on` | Markenfarbe / Text darauf | – | Hero, per JS aus `BRANDS` gesetzt |
| `--ok` / `--okbg` | `#0d7a3e` / `#e2f3e8` | `#5fcf8f` / transparent | Eintragungsfrei |
| `--warn` / `--warnbg` | `#8a5600` / `#fcefd2` | `#e6b85c` | Eintragungspflichtig |
| `--no` / `--nobg` | `#b42318` / `#fde6e3` | `#f07c72` | Keine Strassenzulassung |
| `--chk` / `--chkbg` | `#2b4aa0` / `#e5ebfa` | `#9db5f2` | Vorabklärung beim StVA |

**Markenfarben** (`BRANDS`):

| Marke | Fläche | Text |
|---|---|---|
| Yamaha | `#1a4fc4` | `#fff` |
| Kawasaki | `#6cc43a` | `#0c0e11` |
| KTM | `#ff6a00` | `#0c0e11` |
| Honda | `#e4002b` | `#fff` |
| Suzuki | `#1d4ea3` | `#fff` |
| BMW | `#1c69d4` | `#fff` |
| Triumph | `#c9a55c` | `#0c0e11` |
| Ducati | `#c8102e` | `#fff` |

## Typografie

- **Archivo** (variable Schrift, selbst gehostet unter `fonts/archivo.woff2`): Gewicht 400–800, Breite (`font-stretch`) 100–118 %, `font-display:swap`, als Preload eingebunden.
- Titel (`--fd`): `font-stretch:118%`, Gewicht 700, Zeilenhöhe 1.05, `letter-spacing:-.02em`.
- Text (`--ft`): 16 px, Zeilenhöhe 1.6, `font-stretch:100%`.
- Fallback: `system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif`.
- Logo: 800 / 23 px, Breite 118 %, `letter-spacing:-.035em`.
- Die Schrift ist ein **Subset** aus den Zeichen, die auf der Seite vorkommen. Bei neuen Sonderzeichen muss das Subset neu erzeugt werden (mit fonttools; das alte Skript `mkfont.py` ist verloren).

## Logo

SVG mit rotem Sechseck (`path.mk`, Füllung `--logo` bzw. `--red`) und weissem Haken (`path.ck`), daneben der Text „Passform“. Es kommt dreimal vor: als `favicon.svg`, im Header und im Footer von `index.html` (im Hero in der Textfarbe der Marke) sowie in der Kopfzeile `.bar` der Unterseiten.

## Layout

- Inhaltsbreite: `.wrap{max-width:1240px}`, seitlicher Abstand `max(4vw,16px)`.
- Breakpoints: `1100px`, `860px`, `600px`.
- **Laptop:**
  - Header und Marken-Reiter liegen auf der Markenfarbe.
  - Oben Modellname und Fahrzeug-Panel, darunter links das Motorrad.
  - Katalog-Raster auf Weiss.
- **Handy:** Name, Motorrad, Panel, Filter, Liste. Die Kategorien sind eine klebende Chip-Leiste, die Kacheln kompakt (Bild links), die Detailansicht hat eine feste „Zum Shop“-Leiste.
- „So funktioniert es“ (`#so`): 4 Schritte, 4 Spalten auf dem Desktop, 2 bei 861–1100 px, 1 auf dem Handy.
- Druck: eigene `@media print`-Regeln für die MFK-Checkliste.
- `prefers-reduced-motion`: Animationen werden ausgeschaltet.

## Komponenten (Klassennamen in `index.html`)

| Komponente | Klassen / IDs |
|---|---|
| Hero mit Markenfarbe | `.hero`, `header.site`, `.top`, `.logo`, `.sbtn` (Suche) |
| Marken-Reiter | `.brands`, `.brandbtn[aria-pressed]` |
| Motorrad mit Hotspots / Platzhalter | `drawBike()`, `.nophoto` |
| Fahrzeug-Panel | `#tg`, `#euro`, `#kind` |
| Hauptkategorien als Reiter mit Zähler | `.chip.tab` |
| Unterkategorien als Kacheln | `.chip.subc` (leere gestrichelt) |
| Teile-Kachel | `.item` (fokussierbar), Badge nach Status |
| Detailansicht | „Sheet“ (CSS-Abschnitt `/* Sheet */`) |
| Merkliste | Knopf unten rechts, Bookmark-Symbol `BM` |
| Vergleichsleiste | `#cbar` unten links |
| Ratgeber-Boxen | `.guides`, `.guides.neu` |
| Unterseiten | `.bar` (dunkle Kopfzeile `#101114`), `.cta`, `.kgrp` / `.klist` (gruppierte Kategorieliste) in `seo.css` |

Eckenradien: Pillen `999px` (Buttons, Chips), Karten 6–12 px.

## Wichtige Seiten

| Seite | Funktion |
|---|---|
| `index.html` | Teilekatalog mit allen interaktiven Funktionen |
| `<marke>-<modell>/index.html` | SEO-Übersicht: Kategorien nach 6 Gruppen mit Teile-Zahl, Link zum Katalog |
| `<marke>-<modell>/<kategorie>.html` | SEO-Seite: Regeln, Teile-Tabelle mit Status, FAQ, Quelle |
| `ratgeber/*.html` | Fachartikel und Einbau-Anleitungen mit Werkzeugliste, Schritten und FAQ |
| `impressum.html`, `datenschutz.html` | Rechtstexte (Stil `legal.css`) |
| `404.html` | eigene Fehlerseite |

## Texte und Beschriftungen (verbindlich)

- Status-Texte: **Eintragungsfrei · Eintragungspflichtig · Keine Strassenzulassung · Vorabklärung beim StVA**.
- „Teilekatalog“ (nicht „Teile-Check“), „Merkliste“, „Vergleichen“.
- Schweizer Rechtschreibung: „ss“ statt „ß“, Preise als `CHF 1'234` (`toLocaleString('de-CH')`).
- Fachtexte nennen die Quelle „asa-Richtlinie 2b (2026), Ziff. …“ und „Angaben ohne Gewähr“.

## Modellfotos (Bildregeln)

- KI-generierte Studio-Seitenansicht, Motorrad nach **rechts** gerichtet, reinweisser Hintergrund, Format 4:3. Der Prompt steht in jeder `BILDPROMPTS-*.md`.
- Freistellen mit `pipeline_scripts/cut4.py`: Randflutung, eingeschlossene weisse Flächen in Felgen und Speichen, Farbentmischung der Kanten. Ausgabe als WebP in 3 Breiten (`<id>.webp`, `-720`, `-480`) mit `srcset`.
- Danach Hotspots (`hs`) in `MODELS` von Hand setzen (Prozent-Koordinaten).
- **Keine KI-Produktbilder** von Shops verwenden (Wemoto-Bilder mit „remix“, „Image Generation“ oder „ChatGPT“ im Namen auslassen).
