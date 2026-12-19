# CODEX_INSTRUCTIONS – TöffLegal / Passform

> Tipp: Diese Datei nach der Migration als `AGENTS.md` in den Repo-Root kopieren. Codex liest sie dann automatisch.

## Kontext in einem Satz

Statische Schweizer Website „Passform“ (Domain toefflegal.ch), die für 133 Motorradmodelle zeigt, welche 3980 Zubehörteile nach der asa-Richtlinie 2b eintragungsfrei oder eintragungspflichtig sind. Kein Backend; die Seiten werden mit Python- und Node-Skripten erzeugt.

## Zuerst lesen

1. `PROJECT_OVERVIEW.md`: Ziel, Umfang, Speicherorte
2. `TECHNICAL_ARCHITECTURE.md`: Datenfluss und Build-Ablauf
3. `DATABASE.md`: Felder der Teile und Modelle
4. `TODO.md`: Hier geht es weiter (P0 zuerst)
5. `DECISIONS.md`: Was schon entschieden ist. **Nicht ohne Rückfrage umkehren.**

## Wo wir aufgehört haben (Stand 17.–19.12.2026)

- Letzte abgeschlossene Arbeit: **Triumph-Ausbau** (14 neue Modelle, 257 Teile, 17.12.2026). Damit sind alle 8 Marken ausgebaut.
- Letzte Anfrage des Inhabers: „Fotos einbauen“. **Blockiert**, weil noch keine neuen Fotos in `Downloads/toeffcheck-bilder/` liegen (nur die 11 alten). Sobald der Inhaber Bilder liefert: freistellen, 3 Grössen erzeugen, `img` und `hs` in `MODELS` setzen, neu bauen.
- Danach offen: Migration absichern (P0), falsches `pd`-Datum (P1), Livegang und Affiliate-Links (P1/P2).

## Verbindliche Regeln

### Code und Build

- **Generierte Dateien nie von Hand ändern.** Generiert sind:
  - `toeffcheck/data/*.json`
  - `toeffcheck/<marke>-<modell>/**`
  - `toeffcheck/ratgeber/*.html`
  - `toeffcheck/sitemap.xml`
  - die Bereiche zwischen `<!--NEU-->` und `<!--RG-->` in `toeffcheck/index.html`

  Stattdessen `tools/parts.js`, `tools/build_seo.py`, `tools/*_artikel.py` oder `MODELS` in `index.html` ändern und neu bauen:
  ```
  node tools/split_parts.js
  PYTHONIOENCODING=utf-8 python tools/build_seo.py
  python -I scripts/audit.py toeffcheck
  ```
- Teile stehen **doppelt**: in `tools/parts.js` (Kategorie `kennzeichen`) und in `P_<ID>` in `tools/build_seo.py` (Kategorie `kennzeichenhalter`). Immer beide ändern, oder zuerst TODO Punkt 18 umsetzen.
- Neue Modell-ID: `MODELS` und `SEO` in `index.html`, `MODELS` in `build_seo.py`. Den Kurznamen `s` markenübergreifend eindeutig halten.
- Keine Frameworks, keinen Bundler und kein npm-Paket einführen, ohne zu fragen. Die Seite ist absichtlich reines HTML, CSS und JS.
- Nach jeder Änderung an `index.html` das Skript prüfen: Das inline-`<script>` extrahieren und `node --check` darauf laufen lassen. Danach lokal testen mit `python -m http.server 8765 --directory toeffcheck`.
- Audit-Grenzen: `<title>` ≤70 Zeichen, Meta-Description ≤165 Zeichen, keine doppelten Titel, keine toten internen Links.
- Dateien sind UTF-8. Python unter Windows mit `PYTHONIOENCODING=utf-8` bzw. `-I` starten.
- Python-Code, der heruntergeladene Daten liest, mit `python -I` ausführen.

### Inhalt und Recht

- Regeltexte nur mit Quelle (asa-Richtlinie 2b, Ziffer) und „ohne Gewähr“. Keine Rechtsauskunft erfinden.
- Nie aufnehmen: Auspuffe ohne Katalysator, ECU-Tuning, SLS-Excluder, Artikel nur für die EU, Auspuffe ohne EG/E, Licht ohne E-Zeichen.
- Keine KI-generierten Produktbilder von Shops (Dateinamen mit „remix“, „Image Generation“ oder „ChatGPT“).
- Keine Preise erfinden. Preis, Währung, Shop und URL kommen aus dem Shop; das Datum steht in `pd`.
- Impressum: nur Name, „Schweiz“ und E-Mail, keine Adresse.
- Typengenehmigungen (`tg`) nicht ändern ohne Rückfrage (Entscheid „Nein, lassen“).

### Datenbeschaffung (Web-Zugriffe)

- **Keine Bot-Sperren, CAPTCHAs, Cloudflare- oder Akamai-Prüfungen umgehen.** Louis nur, wenn der Inhaber „Louis nochmals“ sagt. Wemoto und eBay: nicht umgehen.
- Rate-Limits einhalten: motea-shop.ch mindestens 1,5 s Pause pro Anfrage, höchstens 3 parallel, 60 s Pause bei HTTP 429.
- Lange Abrufe im Hintergrund starten und fortsetzbar halten (`*_wip.json`).

### Kommunikation mit dem Inhaber

- **Deutsch**, kurz, klare Statusmeldungen. Er arbeitet gern in Serien („weiter gehts“, „alles auf einmal“).
- Fremde Themen (Schule, Prüfungen, andere Projekte) nicht ansprechen.
- Bilder (Modellfotos, Einbau-Anleitungen) erstellt der Inhaber selbst mit einem KI-Tool. Du lieferst die Prompts (Muster in `BILDPROMPTS-*.md`) und baust die Bilder ein.
- Keine Geheimnisse (API-Keys, Tokens) ins Repo schreiben. Vorlage: `config.example.env` → `.env` (ignoriert).

## Nützliche Stellen im Code

| Was | Wo |
|---|---|
| Modelle, Marken, Kategorien, Regeln | `toeffcheck/index.html`, Konstanten am Anfang des `<script>` (ab Z. 405) |
| Status-Logik | `status(p)` in `index.html` |
| Preis- und Angebotslogik | `prices()`, `offer()`, `chTotal`, `RATE`, `SHOPINFO` |
| Generator der SEO-Seiten | `tools/build_seo.py`: `page()`, Schleife `for M in MODELS`, Sitemap am Ende |
| Ratgeber und Anleitungen | `tools/ratgeber_artikel.py`, `tools/einbau_artikel.py`, `HOWTOS` in `build_seo.py` |
| Startseiten-Bereiche | `tools/startseite.py` |
| Crawler und Generator pro Marke | `scripts/fetch_brand.py`, `scripts/gen_yamaha.py` (Kern), `scripts/gen_<marke>.py` |
| Qualitätsprüfung | `scripts/audit.py` |
| Freistellen von Fotos | `scripts/cut4.py` |

(`scripts/` = bisher `MIGRATION_TO_CODEX/pipeline_scripts/`, nach der Migration verschoben.)

## Definition of Done für Änderungen

1. Build läuft ohne Fehler: `split_parts.js`, `build_seo.py`.
2. `audit.py` ohne neue Befunde.
3. Lokal im Browser geprüft: Marke wechseln, Modell wählen, Kategorie, Detailansicht, Merkliste, Suche, keine Fehler in der Konsole.
4. Hell- und Dunkelmodus sowie Handy-Breite (375 px) angeschaut, wenn das Layout betroffen ist.
5. Kurze Zusammenfassung auf Deutsch an den Inhaber.
