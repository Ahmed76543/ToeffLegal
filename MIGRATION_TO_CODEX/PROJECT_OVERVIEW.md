# PROJECT_OVERVIEW – TöffLegal / „Passform“

Stand der Bestandsaufnahme: 19.12.2026, aus den Dateien im Projektordner, dem Claude-Code-Memory und dem Gesprächsverlauf (05.–17.12.2026).
Kennzeichnung: **[verifiziert]** = im Code oder in Dateien geprüft · **[nicht verifiziert]** = nur aus Memory/Verlauf bekannt, nicht technisch bestätigt.

## Was ist das Projekt?

Eine **statische Website** (kein Backend), die für Motorräder in der Schweiz zeigt, welche Zubehör- und Ersatzteile
- **eintragungsfrei** sind,
- **eintragungspflichtig** sind (Eintrag im Fahrzeugausweis nötig),
- **keine Strassenzulassung** haben oder
- vorab beim Strassenverkehrsamt (StVA) geklärt werden müssen.

Grundlage der Regeln ist die **asa-Richtlinie 2b (Ausgabe 2026)**. Die Ziffern stehen pro Kategorie in `RULES` in `toeffcheck/index.html` und in `tools/build_seo.py` **[verifiziert]**.

Geldverdienen soll die Seite über **Affiliate-Links** (Partnerprogramme von Shops). Die Partnerlinks sind **noch nicht eingebaut**: Alle Shop-Links sind normale Produkt-URLs **[verifiziert]**.

| Punkt | Wert |
|---|---|
| Projektname (intern) | TöffLegal; Ordnername `toeffcheck` (alter Name) |
| Markenname auf der Seite | **Passform** (seit 08.12.2026, Wunsch: kein „Töff“ im Namen) |
| Geplante Domain | `toefflegal.ch`. Canonical-URLs, Sitemap und `robots.txt` zeigen darauf **[verifiziert]**. Ob die Domain gekauft ist und die Seite läuft: **[nicht verifiziert]**, im Verlauf gibt es dazu keine Bestätigung. |
| Hosting-Plan | Cloudflare Pages, Ordner hochladen (`ANLEITUNG-LIVEGANG.md`) |
| Vorschau | Claude-Artifact https://claude.ai/artifact/RPRkD1xdumWzB4X1C9zcQn, letzte Version `1797527122-7bd9` (17.12.2026). Das ist nur eine Vorschau mit gekürztem Inhalt (Limit 512 Dateien). Codex kann sie nicht aktualisieren. |
| Sprache | Deutsch (Schweiz, `lang="de-CH"`, „ss“ statt „ß“) |
| Betreiber laut Impressum | Vor- und Nachname, „Schweiz“, E-Mail `kontakt@toefflegal.ch`. Bewusst ohne Strassenadresse. |

## Umfang heute [verifiziert, gezählt am 19.12.2026]

| Kennzahl | Wert |
|---|---|
| Marken | 8: Yamaha 17, Honda 20, Kawasaki 19, KTM 16, Suzuki 16, Triumph 16, BMW 15, Ducati 14 Modelle |
| Modelle | 133 (`MODELS` in `toeffcheck/index.html`) |
| Teile-Einträge | 3980 (pro Modell gezählt, in `toeffcheck/data/*.json`) |
| Statische HTML-Seiten | 1853 in `toeffcheck/` (Modellseiten, Kategorieseiten, 20 Ratgeber, Impressum, Datenschutz, 404) |
| Sitemap-URLs | 1850 |
| Modelle mit Foto | 11 von 133 (`img/cut/*.webp`). Die übrigen 122 zeigen einen Platzhalter (`.nophoto`). |
| Kategorien | 20 in 6 Gruppen (`CATS`, `GROUPS`) |

## Hauptfunktionen (Details in FEATURES.md)

1. **Teilekatalog** (`toeffcheck/index.html`):
   - Marke → Modell wählen, Teile nach Gruppe und Kategorie anzeigen, Status-Badge.
   - Detailansicht mit Shop-Angeboten und Preisen in CHF (Ausland-Schätzung: +8,1 % MWST und CHF 20).
2. **Merkliste:** im Browser gespeichert (localStorage), teilbar per Link, MFK-Checkliste zum Drucken.
3. **Teile-Vergleich:** bis zu 3 Teile, teilbar per Link.
4. **Globale Teilesuche** über alle Modelle (Taste `/`).
5. **Statische SEO-Seiten:** pro Modell und Kategorie, mit FAQ-JSON-LD. Erzeugt von `tools/build_seo.py`.
6. **Ratgeber:** 11 Fachartikel und 9 Einbau-Anleitungen unter `toeffcheck/ratgeber/`.

## Wo das Projekt liegt (wichtig für die Migration)

- **Projektordner:** ein Arbeitsordner der Claude-Desktop-App (`…/Claude-Data/…/scratch-workspaces/…/scratch-2026-12-05-8514b4`). **Er wird gelöscht, wenn die Claude-Sitzung gelöscht wird.** Vor der Migration in einen eigenen Ordner kopieren (siehe SETUP_GUIDE.md).
- **Datenpipeline (Sammeln und Erzeugen der Teile):** lag nur im temporären Ordner von Claude (`%TEMP%\claude\s\072953885659\scratchpad`). Kopien liegen jetzt in `MIGRATION_TO_CODEX/pipeline_scripts/`. Diese Skripte enthalten **fest eingetragene absolute Pfade** (siehe TODO.md).
- **Kein eigenes Git-Repository:** Der Ordner liegt in einem Git-Repo, das das ganze Benutzerverzeichnis umfasst (`C:/Users/ahmed`). Dort ist er nicht eingecheckt, und es gibt keine Projekt-Historie. Ein eigenes Repo muss neu angelegt werden.

## Ziele des Inhabers (aus dem Verlauf)

- Langfristiges eigenes Software-Projekt, etwa 10 h pro Woche, wenig Konkurrenz, anfangs einige hundert CHF pro Monat.
- „Alles für jedes Modell“: möglichst viele Modelle und Teile, mehrere Shops pro Teil (günstigster Preis, schnellste Lieferung), Filter „legal / eintragungspflichtig“.
- Professionelles, „nicht nach KI aussehendes“ Design.
