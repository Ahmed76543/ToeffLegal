# Yamaha MT-09 2024 (Standard) – prozedurales 3D-Modell

Fotorealistisches, konfigurierbares 3D-Modell der Yamaha MT-09 Standard, Modelljahr 2024, Farbe **Midnight Cyan** (EU-Farbe 2024; «Cyan Storm» ist die Farbe des Modelljahrs 2022, siehe `reports/sources.md`). Alles entsteht programmatisch mit Blender 5.3 im Hintergrundmodus und Python (bpy); es gibt keine Handarbeit in der Blender-Oberfläche.

Übergabe an die Website und Stand der Arbeit: **`HANDOVER_TO_CODEX.md`**. Genauigkeit: `reports/accuracy.md`. Quellen und Lizenzen: `reports/sources.md`.

## Ordner

| Pfad | Inhalt |
|---|---|
| `build.py` | baut das MASTER-Modell aus den Modulen in `src/` (Cache je Modul), repariert doppelte und verdrehte Flächen, schreibt `data/components.json`, `data/materials.json`, `data/mount_points.json` |
| `export.py`, `pack_glb.py` | MASTER → Web-Stufen `ultra`, `web` (HIGH) und `mobile` (Reduktion mit Grenze für Abstand und Glanz, Knoten `<gruppe>__<material>`, Vertex-AO, Materialwerte aus `data/web_look.json`, Lack nach sichtbarer Flächenrichtung (`src/seen.py`), gleiche Punkte nur einmal, WebP, KHR_mesh_quantization) |
| `validate.py` | automatische Prüfung: Masse, Achsen, Normalen, offene Kanten, Duplikate, schwebende Teile, Durchdringungen, Z-Fighting, Symmetrie, Materialien, Gruppen, Ankerpunkte, Punktwolke, GLB |
| `quality.py` | Zielwerte, Verlauf in `reports/history/`, bester Stand, `reports/quality.md` |
| `render.py` | Studiobilder: weisses Studio, graues Studio, freigestellt, drei Farben |
| `turntable.py` | 360-Grad-Serie mit fester Kamera, jederzeit fortsetzbar |
| `src/kit.py`, `src/sdf.py` | Werkzeugkasten: Profile, Drehkörper, Rohre, Schrauben, implizite Modellierung (SDF); das Netz folgt scharfen Kanten exakt, jede Kante bekommt die Normalen ihrer eigenen Fläche |
| `src/<modul>.py` | Baugruppen: chassis, suspension, wheels, brakes, engine, exhaust, cooling, bodywork, tail, lighting, cockpit; `signals.py` = Blinker für vorne und hinten |
| `src/materials.py`, `src/textures.py`, `src/variants.py` | PBR-Materialien, prozedurale Texturen, Farbvarianten |
| `src/studio.py` | Licht, Hintergründe, Schatten, Kameravorgaben |
| `src/look.py`, `src/dev.py` | schnelle Vergleichsbilder Foto neben Modell |
| `src/pick.py`, `src/where.py` | welches Teil liegt unter einem Bildpunkt, welches entlang einer Linie; Lage gemeldeter Fehler |
| `src/refcal/` | Kamerakalibrierung, Silhouetten- und Farbvergleich, Messwerkzeuge |
| `src/appearance.py`, `src/gbuffer.py` | Helligkeit, Farbe und Innenkanten gegen die Fotos, je Material oder je Objekt |
| `src/accessory_map.py`, `src/accuracy_report.py` | erzeugen `accessories/` und `reports/accuracy.md` |
| `scripts/` | `cycle.sh` (kompletter Prüflauf), `deliver.sh` (Exporte, Bilder, Tests, Lieferordner), `prebuild.py`, `lint.py`, `site_test.py`, `accessory_fit.py` (Sitz des Zubehörs), `viewer_bench.py` (Messung im Viewer), `viewer_look.py` (Farben im Viewer), `web_coverage.py` (Vollständigkeit der Web-Stufen), `mask_ceiling.py` (Obergrenze der Umrissmessung), `web_images.py`, `make_delivery.py` |
| `models/`, `data/`, `textures/`, `renders/`, `reports/` | Ergebnisse; `models/cache/` = Zwischenstände je Modul |
| `references/` | interne Vergleichsbilder, **nicht ausliefern** |
| `delivery/` | fertiges Paket für Codex, erzeugt von `scripts/make_delivery.py` |

## Ablauf

Blender: `"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"` (unten `blender`), immer mit `-b --factory-startup --disable-autoexec --python-exit-code 1`. Python für Hilfsskripte: das System-Python mit numpy, scipy und PIL, immer mit `-I`.

Kompletter Prüflauf (Lint, geänderte Module, MASTER, Prüfung, Farbvergleich, Silhouetten, Bewertung; 4 bis 8 Minuten):

```powershell
bash scripts/cycle.sh "Beschreibung der Änderung"
```

Alle Module neu bauen (rund 12 Minuten):

```powershell
python -I scripts/prebuild.py --all
```

Web-Stufe exportieren, GLB prüfen, Zubehör auf einer Kopie der Website testen:

```powershell
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P export.py -- --level web
```

```powershell
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P validate.py -- --glb-only
```

```powershell
python -I scripts/site_test.py models/MT09_2024_WEB.glb
```

Studiobilder (`--style white|grey`, `--colour midnight_cyan|icon_blue|tech_black`):

```powershell
blender -b models/MT09_2024_MASTER.blend --factory-startup --disable-autoexec --python-exit-code 1 -P render.py -- --view all --size 3840x2160 --samples 256 --style white --out renders/white
```

360-Grad-Serie (setzt eine angefangene Serie fort, `--minutes` begrenzt die Laufzeit):

```powershell
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P turntable.py -- --colours midnight_cyan,icon_blue,tech_black --step 1 --minutes 240
```

Lieferordner erzeugen und prüfen:

```powershell
python -I scripts/make_delivery.py
```

- `build.py` baut nur Module neu, deren Quelle neuer als ihr Cache ist. Nach Änderungen an `kit.py` oder `sdf.py` alle Module neu bauen, nach `signals.py` die Module `tail` und `lighting`.
- Vergleichsbild einer Stelle: `blender … -P src/look.py -- --shot 5:600:300:1400:900 --out bild.png` (Frame:links:oben:rechts:unten im Pressebild).
- Gleichzeitig laufen höchstens zwei Blender-Prozesse dieses Projekts (Sperre in `src/dev.py`).
- Referenzmasken, Kamera und Messmethode werden nie angepasst, um Kennzahlen zu verbessern.

## Koordinaten

- Modell (Bike-Rahmen, mm): x vorwärts, y oben, z zur rechten Fahrerseite; Ursprung am Boden in der Mitte zwischen den Achsen. Hinterachse (−715, 315), Vorderachse (715, 300).
- Blender: (x, y, z) mm → (x, −z, y) / 1000 m. glTF (+Y oben) ergibt wieder den Bike-Rahmen in Metern.
- `accessories.js` der Website: mm mit Ursprung unter der Hinterachse (x + 715).

## Grenzen

Das Modell ist nach Pressebildern, Detailfotos und Handbuchdaten nachgebaut und numerisch geprüft, aber nicht vermessen. Verdeckte Bereiche sind geschätzt. Die Yamaha-Bilder dienen nur intern zum Vergleich und dürfen nicht ausgeliefert werden.
