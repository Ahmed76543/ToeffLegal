# Übergabe an einen neuen Chat

Stand: 23.12.2026. Projekt: TöffLegal / Passform, 3D-Modell der Yamaha MT-09 Standard 2024. Diese Datei ersetzt die Fassung von 03:30 (jetzt in `checkpoints/legacy_20261222/`).

**Zum Weiterarbeiten zuerst `RESUME.md` lesen.** Zahlen stehen immer in `reports/quality.md`, offene Punkte in `src/OPEN_ITEMS.md`, der Ablauf in `README.md`, die Übergabe an Codex in `HANDOVER_TO_CODEX.md`.

## 1. Was gewünscht ist

Der neue Wunsch vom 22.12.2026 im Wortlaut:

> Make me a handover file because I want to move to a new chat with a better and newer model. I want that model, Opus 5.6, to improve everything in our workflow and system to make a better quality output and also fix every problem that it can find. Make sure to add the destination of the project folders as well. And tell me which folder I should add to the chat.

Der ausführliche Auftrag gilt weiter und liegt wörtlich im Projekt:

- `briefs/brief_2_2026-12-22.md`: der aktuelle Auftrag mit 17 Abschnitten (Qualitätszyklus, Geometrie, Materialien, Studio White und Grey, drei Farben, ULTRA/HIGH/MOBILE, 360°-Serie, `delivery/`, Abschlusskriterien).
- `briefs/brief_1_2026-12-20.md`: der ursprüngliche Auftrag (Zubehör, Ankerpunkte, Lizenzen, Übergabe an Codex).

**Umfang, am 22.12.2026 vom Nutzer entschieden: nur das 3D-Modell.** Auf die Frage, ob der neue Chat auch Website-Dateien ändern darf, war die Antwort «Nur 3D-Modell». Verbesserungen an Ablauf und System betreffen damit `studio/opus`. Die Website-Dateien bleiben unverändert, nötige Anpassungen dort werden in `HANDOVER_TO_CODEX.md` für Codex beschrieben.

## 2. Ordner

| Pfad | Inhalt |
|---|---|
| `C:\Töfflegal` | Projektordner und Git-Repository, Zweig `codex/mt09-aufnahmen`, kein Remote. `AGENTS.md` mit den Projektregeln liegt hier. **Diesen Ordner im neuen Chat öffnen.** |
| `C:\Töfflegal\studio\opus` | Arbeitsordner für das 3D-Modell, alle folgenden relativen Pfade beziehen sich darauf |
| `C:\Töfflegal\toeffcheck` | Aktive Website |
| `C:\Töfflegal\toeffcheck\img\studio` | Three.js-Viewer: `viewer.js`, `accessories.js`, `fit.js`, `main.js`, `mt09.glb` |
| `C:\Töfflegal\tests` | `studio.mjs` (Modell und Zubehör), `garage.mjs` |
| `C:\Töfflegal\tools`, `C:\Töfflegal\scripts` | Generatoren, Build und Prüfungen der Website, beschrieben in `C:\Töfflegal\ENTWICKLUNG.md` |
| `C:\Töfflegal\studio` | Älteres Studio-Modell `mt09.blend` / `mt09.py` und dessen Dokumentation |
| `C:\Töfflegal\MIGRATION_TO_CODEX` | Archiv, laut `AGENTS.md` unverändert lassen |
| `C:\Users\ahmed\.claude\projects\C--T-fflegal\36dd6a80-7d74-4a30-81e3-320da5b2be33.jsonl` | Vollständiger Verlauf dieses Chats (35 MB, gezielt durchsuchen) |

`studio/opus/` ist **nicht in Git**: nichts davon ist committet. Ein neuer Worktree enthält den Ordner deshalb nicht, der neue Chat muss direkt in `C:\Töfflegal` laufen. `references/` und `models/cache/` sind zusätzlich per `.gitignore` ausgeschlossen.

Im Arbeitsordner:

| Pfad | Inhalt |
|---|---|
| `src/*.py` | 11 Baugruppen (`wheels, brakes, chassis, suspension, engine, exhaust, cooling, bodywork, lighting, cockpit, tail`), Baukasten `kit.py`, `sdf.py`, Materialien `materials.py`, Licht `studio.py` |
| `src/DEV_GUIDE.md` | Koordinaten, Messwerkzeuge, Modellierregeln |
| `src/OPEN_ITEMS.md` | offene Punkte am Modell und Grenzen der Messung |
| `src/refcal/` | Kamerakalibrierung und Vergleichswerkzeuge |
| `build.py`, `validate.py`, `quality.py`, `export.py`, `render.py` | Bau, Prüfung, Qualitätsvergleich, Webexport, Studiobilder |
| `models/` | `MT09_2024_MASTER.blend`, Web-Stufen `MT09_2024_WEB_MOBILE.glb`, `MT09_2024_WEB.glb` (HIGH), `MT09_2024_WEB_ULTRA.glb`, Modul-Caches |
| `checkpoints/` | Beste Stände (`reports/best.json` nennt den aktuellen), `legacy_20261222/` mit den früheren Skripten und der ersten Fassung dieser Datei |
| `references/yamaha_press/` | 36 Drehbilder je Farbe, Studio- und Detailbilder. Nur intern verwenden, nicht ausliefern |
| `references/handover_2026-12-22/` | Sieben Vergleichsbilder zu Abschnitt 4 |
| `reports/`, `data/`, `accessories/` | Messwerte, Masse, Ankerpunkte, Zubehör-Kompatibilität |
| `scripts/` | `cycle.sh` (bauen und prüfen), `deliver.sh` (Exporte, Bilder, Tests, Lieferung), Prüf- und Hilfsprogramme |
| `delivery/` | Lieferordner für Codex mit `manifest.json` |

## 3. Was in der zweiten Runde gemacht wurde

- Neue Werkzeuge: Bild-Modell-Vergleich (`src/look.py`), Umrissfehler je Bauteil (`src/gbuffer.py`, `src/refcal/silhouette.py`), Farb- und Helligkeitsvergleich je Bauteil (`src/appearance.py`), Punkt-Abfragen (`src/pick.py`, `src/where.py`), Farbabgleich aller drei Lackierungen (`src/refcal/variantcal.py`).
- Netze mit exakten Kanten (`src/sdf.py`), automatische Reparatur beim Zusammenbau, Kantenlicht in den Materialien, neu abgestimmtes Studiolicht.
- Fast alle sichtbaren Baugruppen nachgemessen oder neu gebaut: Tank, Scheinwerfer, Lenker, Bremsen, Schwinge, Kettenschutz, Auspuff, Ölwanne, Kühlung, Heck.
- Drei Farben mit einer Geometrie (`src/variants.py`), drei Web-Stufen, Studiobilder in Weiss und Grau, 360-Grad-Serie (`turntable.py`), Lieferordner mit Prüfsummen.

## 4. Was als Nächstes sinnvoll ist

1. Volle 360-Grad-Serie rendern (Befehl in `HANDOVER_TO_CODEX.md`, Abschnitt 5).
2. Die offenen Punkte in `src/OPEN_ITEMS.md`, zuerst die mit «mittel».
3. Einbau in die Website durch Codex nach `HANDOVER_TO_CODEX.md`, Abschnitt 6.

## 5. Umgebung

- Windows 11, Ryzen 5 7540U, Radeon 740M, 14.7 GB RAM, davon oft nur 2–3 GB frei. Eine Prüfung belegt rund 4 GB. `src/dev.py` lässt höchstens zwei Blender-Prozesse zu, `validate.py` nur einen.
- Blender 5.3.1, Python 3.14.2 (numpy, scipy, PIL), Node 24.16.0. In Blenders Python fehlen scipy und PIL. `python3` hängt sich auf.
- Freier Speicher auf C: rund 35 GB. Die volle 360-Grad-Serie braucht laut Testserie deutlich weniger (Werte in `HANDOVER_TO_CODEX.md`, Abschnitt 5).
- Brief 2 wünscht parallele Spezialisten. Bisher brauchte ein Agent 250'000–370'000 Tokens, das 5-Stunden-Limit wurde dabei dreimal erreicht. Vorgesehen, aber nicht gestartet, war diese Aufteilung ohne Dateikonflikte: `cockpit` + `lighting`, `bodywork` + `tail`, `chassis` + `suspension`, `engine` + `cooling` + `exhaust`, `wheels` + `brakes`.

## 6. Vorgaben aus den Aufträgen

Die Regeln aus `AGENTS.md` lädt der neue Chat automatisch. Aus Brief 2 gelten zusätzlich:

- «Du hast meine Zustimmung, innerhalb deines Arbeitsverzeichnisses eigenständig weiterzuarbeiten.» Keine Rückfrage pro Schritt, kurze Fortschrittsmeldungen.
- Blender nur headless, keine Desktop-Screenshots oder Mausautomatisierung.
- Nichts veröffentlichen, keine Assets kaufen, keine bestehenden Projektdateien löschen, keine Arbeiten von Codex überschreiben.
- Knotennamen, Materialnamen, Koordinaten und Ankerpunkte für die 133 Zubehörartikel erhalten und bei jedem Export testen.
- Keine erfundenen Messwerte. Offizielle, fotografisch rekonstruierte und geschätzte Masse unterscheiden.
- Bei einem Nutzungslimit den Stand sichern und die Fortsetzung in `RESUME.md` beschreiben.
