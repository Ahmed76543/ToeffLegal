# TöffLegal · Passform

## Projekt und verbindliche Entscheidungen

- Antworte kurz auf Deutsch mit Schweizer Rechtschreibung. Für lokale Abläufe gilt `ENTWICKLUNG.md`. Als historischen Kontext zuerst `MIGRATION_TO_CODEX/PROJECT_OVERVIEW.md`, `DECISIONS.md`, `DESIGN_SYSTEM.md` und `TODO.md` im Übergabeordner lesen. Vor Änderungen den aktuellen Code und Git-Status prüfen.
- Behalte den Markennamen Passform, die vorläufige Domain toefflegal.ch, die Markenfarben im Hero, das sechseckige Logo, Archivo, die vier Statusfarben, die Hauptgruppen und den Hell- und Dunkelmodus bei. Keine neuen Frameworks, Bundler oder npm-Pakete ohne Rückfrage.
- Statische Website mit HTML, CSS, Vanilla JavaScript, Python und Node. `toeffcheck/` ist der vollständige Stand. `preview/`, `preview_live/`, `upload/` und die alte ZIP-Datei sind historische Varianten. Nur bei einem ausdrücklichen Auftrag veröffentlichen.
- `MIGRATION_TO_CODEX/` ist das unveränderte Archiv. Ausschliesslich die aktiven Skripte in `scripts/` für den laufenden Betrieb verwenden. Historische `final_*.sh`, `patch_*.py`, `add*.py` und Vorschauprogramme im Archiv können Dateien überschreiben oder löschen.

## Quellen und Generierung

- Modelle, Marken, Kategorien, Regeln und SEO-Zuordnung stehen in `toeffcheck/index.html`. Modell-ID und Kurzname müssen eindeutig sein. Bei neuen Modellen auch `MODELS` in `tools/build_seo.py` pflegen.
- Die Teile stehen in `tools/parts.js` und den `P_`-Listen in `tools/build_seo.py`. Beide Seiten jeder Änderung prüfen. Die Kategorie `kennzeichen` heisst auf den SEO-Seiten `kennzeichenhalter`. Abweichungen im Altbestand zuerst fachlich klären.
- Die erzeugten Dateien unter `data/`, in den Modellordnern, unter `ratgeber/` und `sitemap.xml` sowie die markierten Blöcke NEU und RG in `toeffcheck/index.html` nur über die Generatoren aktualisieren. Quellen für Artikel und Startseite sind `tools/ratgeber_artikel.py`, `tools/einbau_artikel.py`, `tools/startseite.py` und `tools/build_seo.py`.
- Vor dem Übernehmen von Änderungen einen isolierten Build erstellen. Nach dem Übernehmen `scripts/build.py --check` ausführen. Bei Änderungen der Importe zusätzlich `scripts/verify_imports.py` mit den lokalen Referenzdaten prüfen. Die historische Reproduktion bestätigt keine Preise oder Zulassungen.
- Bei Änderungen der Oberfläche über einen lokalen HTTP-Server Marke, Modell, Kategorien, Details, Merkliste, Vergleich, Suche und Konsole prüfen. Bei Layoutänderungen zusätzlich 375 px, Desktop sowie Hell- und Dunkelmodus prüfen. Titel höchstens 70, Beschreibungen höchstens 165 Zeichen. Keine doppelten Titel oder defekten internen Links.

## Daten und Inhalte

- Regelangaben mit konkreter Quelle und Ziffer der asa-Richtlinie 2b sowie «Angaben ohne Gewähr» versehen. Ungeklärte Passform oder Zulassung offen ausweisen. Typengenehmigungen ausschliesslich nach Rückfrage ändern. Die bisherigen Vorgaben zum Impressum beibehalten.
- Keine neuen De-Cat-Produkte, ECU-Tuning, SLS-Excluder, EU-exklusiven Artikel, Auspuffe ohne EG/E oder Licht ohne E-Zeichen aufnehmen. Keine erfundenen Preise, Prüfzeitpunkte, Produktbilder oder Verfügbarkeiten. Shop-Produktbilder mit Hinweisen auf KI-Generierung auslassen. Der Inhaber liefert Modell- und Einbaubilder anhand der vorhandenen Prompts.
- Keine Umgehung von Zugriffssperren oder CAPTCHAs. Louis nur auf ausdrückliche neue Anweisung «Louis nochmals» und dann nur die offenen Einzelprüfungen. Bei Motea ausschliesslich den Schweizer Shop nutzen, mindestens 1,5 Sekunden Abstand pro Anfrage und maximal drei parallele Anfragen, bei HTTP 429 mindestens 60 Sekunden pausieren. Keine parallelen Abrufläufe.
- Heruntergeladene Daten mit isoliertem Python (`-I`) verarbeiten. Rohdaten, Zwischenstände, Zugangsdaten und lokale Konfiguration bleiben ausserhalb der Versionsverwaltung. Keine ungeprüften Importe in den Katalog übernehmen.
