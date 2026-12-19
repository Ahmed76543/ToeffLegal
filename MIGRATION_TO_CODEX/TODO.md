# TODO – nach Priorität

## P0 – Migration absichern (sofort, vor allem anderen)

1. **Projekt aus dem Sitzungsordner retten.** Der Ordner liegt in einem Arbeitsordner der Claude-App und wird gelöscht, wenn die Sitzung gelöscht wird. Den ganzen Ordner (ohne `upload/`, `u`, `preview_live/` und `toefflegal-upload.zip`, die veraltet sind) in einen eigenen Projektordner kopieren, z. B. `C:\Users\<name>\Projekte\toefflegal`.
2. **Eigenes Git-Repo anlegen** (`git init`) mit der `.gitignore` aus SETUP_GUIDE.md. Heute gibt es keine Projekt-Historie.
3. **Pipeline-Skripte einchecken:** `MIGRATION_TO_CODEX/pipeline_scripts/` nach `scripts/` verschieben. Die Originale im temporären Ordner von Windows können jederzeit verschwinden.
4. **Absolute Pfade in den Skripten ersetzen** (18 Dateien enthalten `C:/Users/ahmed/AppData/…`): `fetch_brand.py` (`L`), `make_preview.py` (`W`, `SP`), `final_*.sh` (`SP`, `A`, `cd …`), `brand_add/add*.py` (`SP`), `gen_*.py` (über `SP = dirname(__file__)` ist das meist schon relativ). Ziel: alles relativ zum Repo-Root bzw. über ein `--root`-Argument.

## P1 – Fehler und Risiken

5. **Falsches Prüfdatum `pd`:** `add48.py`–`add53.py` schreiben fest `pd='09.12.2026'`. Bei Honda, Suzuki, KTM, BMW, Ducati und Triumph müsste das tatsächliche Abrufdatum stehen (13.12., 13.12., 13.12., 17.12., 17.12., 17.12.2026). Betroffen sind die Detailansicht („Preis zuletzt geprüft am …“) und der Bereich „Neu im Katalog“.
6. **Livegang abschliessen** (Inhaber): Domain `toefflegal.ch`, Cloudflare Pages, Search Console nach `ANLEITUNG-LIVEGANG.md`. **Die Anleitung nennt den veralteten Ordner `upload/`. Hochgeladen werden muss der aktuelle Inhalt von `toeffcheck/`.** Die Anleitung entsprechend anpassen.
7. **Typengenehmigungen** der 11 Ursprungsmodelle (`tg:'1YA 123'` usw.) sind vermutlich keine echten Nummern. Der Inhaber hat sich fürs Behalten entschieden („Nein, lassen“, 08.12.2026). Nicht ohne Rückfrage ändern, aber vor dem Livegang nochmals ansprechen.
8. **Fallback-Preise entfernen:** `SHOPS` und der zweite Zweig in `prices()` würden Preise mit Faktoren erfinden, wenn einem Teil die `url` fehlt. Heute ist das nie der Fall; trotzdem entfernen oder durch „Preis im Shop“ ersetzen.
9. **Produktbilder sind Hotlinks** zu Shop-CDNs (Motea, Louis, Wemoto …). Rechte bei der Anmeldung zu den Partnerprogrammen klären. Die Bilder können ohne Vorwarnung wegfallen.
10. **Wechselkurse fest im Code** (`RATE={CHF:1,EUR:.94,GBP:1.08}`, Stand 06.12.2026). Regelmässig aktualisieren.

## P2 – Funktionen, die der Inhaber will

11. **122 Modellfotos einbauen**, sobald der Inhaber sie erzeugt hat (Bilder 12–134 nach `BILDPROMPTS-*.md`, Ablage `Downloads/toeffcheck-bilder/`). Pro Bild: `cut4.py`, 3 WebP-Grössen nach `toeffcheck/img/cut/`, `img` und `hs` in `MODELS` setzen. Stand 19.12.2026: noch keines vorhanden.
12. **Affiliate-Links einbauen**, sobald der Inhaber die Partnerlinks schickt (Awin: POLO CH, MOTEA; Webgains: FC-Moto, motoin; Belboon: Louis). Vorschlag: im Build zentral umschreiben (Mapping Shop → Link-Vorlage), nicht in 3980 Datensätzen von Hand. Dazu `rel="sponsored nofollow"`.
13. **72 Bilder für die Einbau-Anleitungen** (`EINBAU-BILDPROMPTS.md`) einbauen, sobald sie da sind (`toeffcheck/img/einbau/<slug>-<n>.webp`, danach `build_seo.py` laufen lassen).
14. **Schwach abgedeckte Modelle** auffüllen: Suzuki GSX-S125, GSX-R125 und GSX-R1000 (je 1 Teil), BMW R nineT (4). Vorschlag an den Inhaber war, ältere Baujahre zuzulassen (Filter `max(GEN, 2022)` in `gen_yamaha.py`). Noch nicht entschieden.
15. **Mehrere Angebote pro Teil:** heute nur bei 30 von 3980 Teilen (Feld `o`). Abgleich über Hersteller-Artikelnummern.
16. Motor- und Kupplungsteile in kleinen Portionen ergänzen (Entscheid 08.12.2026).
17. Optional: weitere Marken (Aprilia, Husqvarna, Royal Enfield, Moto Guzzi, Harley-Davidson …). Ob gewünscht: **offen**, beim Inhaber nachfragen.

## P3 – Technische Schulden und Verbesserungen

18. **Doppelte Teile-Daten** (`tools/parts.js` und `P_<ID>`-Listen in `tools/build_seo.py`) zusammenführen: `build_seo.py` sollte die Teile aus `toeffcheck/data/*.json` oder einer gemeinsamen JSON-Quelle lesen. Dabei die unterschiedlichen Kategorie-IDs `kennzeichen` / `kennzeichenhalter` vereinheitlichen.
19. `parts.js` (2,9 MB, JS-Quelltext) in reines JSON umwandeln, damit Codex und Skripte es ohne `vm` lesen können.
20. `MODELS`, `BRANDS`, `SEO` aus `index.html` in eine Datendatei auslagern (wird heute per Regex und `vm` aus dem HTML gelesen: `split_parts.js`, `startseite.py`, `patch_*.py`).
21. **Globale Suche** lädt alle 133 JSON-Dateien (3,1 MB). Besser ist ein kleiner Suchindex (`data/search.json` mit id, Name, Modell, Kategorie), der beim Build erzeugt wird.
22. **Deep-Link in den Katalog:** SEO-Seiten verlinken auf `../index.html` ohne Modell. Einen Parameter wie `index.html#m=<id>` oder `?m=<id>` einführen und auswerten.
23. `make_preview.py` und `shadiff.py` werden nur fürs Claude-Artifact gebraucht und können nach der Migration weg (oder bleiben als optionales Vorschau-Tool).
24. Verlorene Hilfsskripte neu schreiben: Font-Subset (`fonttools`, Gewicht 400–800, Breite 100–118, Zeichen aus allen Seiten), `og.jpg`-Generator, Link-Checker.
25. Veraltete Dinge löschen, nach Rückfrage: `upload/`, `u`, `preview_live/`, `toefflegal-upload.zip`, `STAND = '06.12.2026'` in `build_seo.py` aktualisieren.
26. Automatische Prüfung: `audit.py` und `node --check` als Skript bzw. CI-Schritt, und ein Link-Checker ohne Massenabfragen bei gesperrten Shops.
27. Typo- und Encoding-Kontrolle: Alle Dateien sind UTF-8. Unter Windows Python mit `PYTHONIOENCODING=utf-8` starten (sonst erscheinen Umlaute in der Ausgabe kaputt; die Dateien selbst sind korrekt).
