# SETUP_GUIDE

## Voraussetzungen

| Werkzeug | Version (getestet) | Wofür |
|---|---|---|
| Python | 3.14.2 (3.10+ sollte reichen, nicht getestet) | `build_seo.py`, Pipeline, lokaler Webserver |
| Node.js | v24.16.0 (18+ sollte reichen, nicht getestet) | `split_parts.js` |
| Bash | Git Bash unter Windows | `final_*.sh` |
| Python-Pakete (nur für Bilder) | `numpy` 2.5.4, `Pillow` 13.0.0, `scipy` 1.18.1 | `cut4.py` |
| Python-Paket (nur für die Schrift) | `fonttools` 4.69.1 | Font-Subset |

Es gibt keine `package.json` und keine `requirements.txt`. Vorschlag für `requirements.txt` (nur Bild- und Font-Werkzeuge):

```
numpy>=2.0
Pillow>=10.0
scipy>=1.11
fonttools>=4.40
brotli   # nötig, damit fonttools woff2 schreiben kann
```

`brotli` ist **nicht verifiziert**, also nicht geprüft, ob es installiert war. Für woff2-Ausgabe braucht fonttools es normalerweise.

## 1. Projekt in einen dauerhaften Ordner holen

```powershell
robocopy "<SITZUNGSORDNER>" "C:\Projekte\toefflegal" /E /XD upload preview_live u /XF toefflegal-upload.zip
```

Den Sitzungsordner findet man in der Claude-App. Er endet auf `…\scratch-2026-12-05-8514b4`.

Danach `MIGRATION_TO_CODEX\pipeline_scripts` nach `scripts\` verschieben und die absoluten Pfade anpassen (siehe TODO.md, Punkt 4).

## 2. Git einrichten

```powershell
cd C:\Projekte\toefflegal
git init
```

Empfohlene `.gitignore`:

```gitignore
# Build-Ausgaben, die neu erzeugt werden können
preview/
preview_live/
upload/
u
*.zip
# Rohdaten der Shop-Crawls (gross, fremde Inhalte)
scripts/louis/
scripts/gen_P*.json
scripts/*_wip.json
# Python / Node
__pycache__/
*.pyc
node_modules/
# Lokale Einstellungen und Geheimnisse
.env
.env.*
!.env.example
.claude/settings.local.json
# Betriebssystem
Thumbs.db
.DS_Store
```

`toeffcheck/` (die fertige Website, 22 MB) bewusst **einchecken**: Sie ist das Produkt und wird direkt hochgeladen.

## 3. Lokal starten

Der Katalog lädt Daten per `fetch`. Er funktioniert deshalb **nicht** per Doppelklick (`file://`), nur über einen Webserver:

```powershell
python -m http.server 8765 --directory toeffcheck --bind 127.0.0.1
```

Dann http://localhost:8765/ öffnen. Dasselbe ist in `.claude/launch.json` als Konfiguration `toeffcheck` hinterlegt.

## 4. Seiten neu bauen (nach Änderungen an `tools/` oder `index.html`)

Aus dem Projekt-Root:

```powershell
node tools/split_parts.js
```

```powershell
$env:PYTHONIOENCODING='utf-8'; python tools/build_seo.py
```

```powershell
python -I scripts/audit.py toeffcheck
```

`split_parts.js` schreibt `toeffcheck/data/*.json`. `build_seo.py` schreibt alle Unterseiten, `sitemap.xml` und die Bereiche NEU/RG in `index.html`. `audit.py` meldet SEO-Probleme (doppelte Titel, Description >165 Zeichen, kaputte Links); seine letzte Zeile sollte keine Fehler zeigen.

## 5. Neue Marke bzw. neue Modelle hinzufügen (bisheriger Ablauf)

1. `scripts/cfg_<marke>.json` anlegen (`out`, `brand`, `queries`, `slugre`). Dann `python -I scripts/fetch_brand.py scripts/cfg_<marke>.json` ausführen. Das läuft etwa 20–30 Min, bei motea-shop.ch nur gedrosselt. Kann fortgesetzt werden: Der Zwischenstand liegt in `*_wip.json`.
2. `scripts/gen_<marke>.py` anlegen: Kopie eines vorhandenen Generators, mit angepasstem `BRAND`, `NAME`, `GEN`, `RE`, `MODTOK` und `JUNK`.
3. `scripts/patch_<marke>.py` anlegen und **einmal** ausführen (Modelle in `index.html` eintragen). Kurznamen `s` müssen markenübergreifend eindeutig sein.
4. `scripts/brand_add/addNN.py` anlegen (`INFO` mit Slug, Name, Kurzname, Startjahr, Intro-Text).
5. Sicherung: `tools/parts.js` und `tools/build_seo.py` kopieren (als Stand „vor dieser Marke“), damit der Lauf wiederholbar bleibt.
6. Build wie in `final_<marke>.sh`: gen → Sicherung zurückholen → add → split → build_seo → audit.
7. Prüfen:
   - Keine Modellnamen-Reste in den Untertiteln (`t`).
   - Meta-Descriptions ≤165 Zeichen (Audit).
   - Der Marken-Button öffnet ein Modell mit vielen Teilen.

## 6. Modellfoto einbauen

```powershell
python -I scripts/cut4.py <eingabe.png> <ausgabe.webp>
```

Laut Code (`if __name__ == '__main__'`): Argumente `src dst [-d]`. Das Skript skaliert auf 1000 px Breite und speichert ein Bild mit Transparenz. Die Varianten `-720.webp` und `-480.webp` erzeugt es **nicht**; dafür gibt es kein Skript im Projekt (früher von Hand mit Pillow). Ausgabe nach `toeffcheck/img/cut/<id>.webp`. Danach in `MODELS` `img:'img/cut/<id>.webp'` und Hotspots `hs` setzen. Letzter Lauf: 09.12.2026.

## 7. Deployment (Cloudflare Pages, Direct Upload)

Inhalt von `toeffcheck/` hochladen (siehe `ANLEITUNG-LIVEGANG.md`, Schritte 3–5; dort **`toeffcheck/` statt `upload/`** verwenden). `_headers` wird von Cloudflare Pages automatisch gelesen.
Später automatisieren, Option ohne Konto-Daten im Repo: `npx wrangler pages deploy toeffcheck --project-name toefflegal`, mit dem API-Token als Umgebungsvariable (siehe `config.example.env`).

## Umgebungsvariablen

**Heute braucht das Projekt keine.** Es gibt keine API-Keys, Tokens oder Passwörter im Code (geprüft am 19.12.2026 mit einer Suche nach `api_key`, `secret`, `token`, `passw`, `bearer`, `authorization` in `tools/`, `index.html`, Pipeline-Skripten und Konfigurationsdateien: keine Treffer).

`config.example.env` in diesem Ordner zeigt Platzhalter für die Zukunft (Cloudflare-Deploy, Affiliate-IDs).
