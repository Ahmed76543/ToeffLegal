# Arbeitsanleitung für die Module (MT-09 2024, Midnight Cyan / «Cyan Storm»)

Ziel: fotorealistisches, geometrisch korrektes Motorrad. Massstab ist Yamahas eigene 360-Grad-Serie (Render aus CAD-Daten),
die auf 0.4 px kalibriert ist. Wir messen und konstruieren, wir raten nicht.

## Koordinaten
Fahrzeugrahmen in mm: **x vorne, y oben, z rechte Fahrzeugseite** (Fahrersicht), Ursprung am Boden zwischen den Achsen.
Hinterachse (-715, 315), Vorderachse (715, 300). Symmetrieebene z=0. Blender-Umrechnung erledigt `kit.py`.

## Messen (System-Python)
```
PY="/c/Users/ahmed/AppData/Local/Python/pythoncore-3.14-64/python.exe"; cd /c/Töfflegal/studio/opus/src
$PY refcal/measure.py            # Hilfe
$PY refcal/measure.py crop OUT.png 5 900 550 1250 850 4        # Ausschnitt 4-fach, rote Linien = Vollbild-Pixel
$PY refcal/measure.py pick 5 1072 731 980 690                  # Pixel -> 3D-Punkt (Score > 0.8 gut, margin > 0.1 eindeutig)
$PY refcal/measure.py tri 3:1456:808 5:1504:795                # gleiche Stelle in 2+ Bildern -> 3D-Punkt (rms < 1 px)
$PY refcal/measure.py proj 82 400 215                          # 3D-Punkt -> Pixel in allen 36 Bildern (Gegenprobe)
$PY refcal/measure.py epi OUT.png 5:1072:731 2 3               # Suchlinie in Bild 2 für manuelle Zuordnung
$PY refcal/measure.py section OUT.png x 100 8                  # Querschnitt durch die Stereo-Punktwolke
```
Bild 5 = rechte Seite, 14 = hinten, 23 = linke Seite, 32 = vorne, je +10 Grad. Massstab rund 1.4 mm pro Pixel.
Drei Lackfarben (`Midnight_Cyan`, `Icon_Blue`, `Tech_Black`) zeigen dieselbe Geometrie: schwarze Teile mit `gamma` 2 aufhellen.
Vorsicht: Silhouettenkanten runder Körper sind in jedem Bild eine andere Stelle, sie dürfen nicht trianguliert werden.
Auf glattem Lack wandern Spiegelungen: dort Kanten, Fugen, Schrauben, Decals messen und Flächen dazwischen aufspannen.
Weitere Fotos: `references/details/` (Rechercheagent) und `references/yamaha_press/*Static*`, `*Studio*` (nicht kalibriert).
Bilder sind interne Referenz: nie als Textur verwenden.

## Modellieren
Jedes Modul ist `src/<modul>.py` mit `def build(K):`. `K` ist `kit.Kit`. Lies `kit.py` und `sdf.py` ganz, sie sind kurz.
- **Guss-, Schmiede- und dicke Kunststoffteile**: `K.cast(name, f, lo, hi, mat, group, h=.8, tris=…)` mit Formen aus `sdf.py`
  (`prism`, `cyl`, `lathe`, `rib`, `union(k=Radius)`, `cut`, `inter`, `shell`, `polar`, `mirror_z`). Verrundung über `k` und `edge`.
  Voxel h: 0.5–0.8 für sichtbare Feinheiten, 1–1.5 für grosse Teile. Grenzen lo/hi eng setzen.
- **Verkleidung, Tank, Sitz**: `K.grid` spannt eine glatte Fläche durch gemessene Punktreihen (mit Knicklinien), `K.loft`, oder
  `K.add(..., subsurf=2, crease={...}, thick=2.5)`. Wandstärke und umgeschlagene Kanten modellieren, keine papierdünnen Flächen.
- **Drehteile** `K.lathe`/`K.rod`, **Rohre/Kabel/Schläuche** `K.pipe`/`K.hose`, **Blechteile** `K.plate`, **Schrauben** `K.bolt`, `K.clamp`.
- **Schriften/Decals/Embleme**: `K.text`, `K.project(height=…)` projizieren auf vorhandene Flächen.
- Rechts/links: `for d in (1,-1)` oder `mirror=True`. Asymmetrien des Originals unbedingt übernehmen.
- Materialnamen nur aus `materials.SPEC`. Fehlt eines, genau eine Zeile dort ergänzen (Edit-Werkzeug) und im Bericht nennen.
- `fine=True` für Details, die vor allem das MASTER-Modell braucht (Millimeter-Details, innenliegende Teile). Die Web-Stufen nehmen davon nur, was wenige Dreiecke hat und keinen neuen Draw Call braucht (`LEVELS` in `export.py`).
- Objektnamen sprechend, englisch, eindeutig: `engine.clutch_cover`. `group` ist der Web-Knoten (siehe unten).

## Web-Gruppen (Schnittstelle zu accessories.js, Namen exakt so)
`chassis, swingarm, cp3, fork, tank, tail, head, controls, frontWheel, rearWheel, frontAxle, rearAxle, stock_exhaust, stock_chain,
stock_rearDisc` (inkl. Bremssattel und Halter hinten)`, stock_frontDisc, stock_frontFender, stock_rearFender, stock_seat, stock_passengerSeat,
stock_tailLight, stock_plate, stock_rearSignal, stock_frontSignal, stock_handlebar, stock_grip, stock_levers__left, stock_levers__right,
stock_mirror, stock_riderPegs, stock_passengerPegs`
Alles, was beim Ersetzen durch Zubehör verschwinden soll, gehört in die passende `stock_`-Gruppe, alles andere nicht.
Vordere Bremssättel gehören zu `fork`. Schaltereinheiten, Kabel, Display: `controls`.

## Vorschau und Vergleich (Stand 22.12.2026)
```
BL="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; B="--factory-startup --disable-autoexec --python-exit-code 1"
"$BL" -b $B -P src/look.py -- --out x.png --shot 5:780:420:1340:800 --shot 32:900:200:1100:400 --width 640 --cols 4 --samples 14   # Foto | Modell, 50-80 s
"$BL" -b $B -P src/look.py -- --out x.png --build tail --only 'signal*' --shot 11:560:380:760:560       # Teile vorher neu bauen und in den Cache schreiben
"$BL" -b $B -P src/pick.py -- --modules suspension,cockpit --hits 3 35:1087:361       # welches Teil liegt unter dem Bildpunkt
"$BL" -b $B -P src/where.py -- [--cache] [--only 'name*'] [--edges 'name*'] [--ray=x,y,z,dx,dy,dz …]     # Lage der gemeldeten Fehler, offene Kanten, Schnittpunkte einer Linie
"$BL" -b $B -P src/appearance.py -- --cache --samples 6 --frames 5,14,23,29,32,35 --objects 75 [--mat name:key=wert]     # Helligkeit und Farbe je Material und je Objekt gegen die Fotos
"$BL" -b $B -P src/gbuffer.py -- --cache ; python -I src/refcal/silhouette.py --top 45      # Silhouettenfehler je Objekt in mm² und Ort
```
Nach dem Umbenennen oder Entfernen von Objekten das Modul ganz bauen (`scripts/prebuild.py <modul>`), sonst bleiben alte Objekte im Cache.
`src/dev.py` (Einzelmodul mit Überlagerung, `--clay`, freie Kamera) funktioniert weiterhin.

## Werkzeuge im Überblick
| Datei | Zweck |
|---|---|
| `scripts/lint.py` | findet unbekannte Namen, Materialien und Gruppen vor dem Bau |
| `scripts/prebuild.py` | baut veraltete Module mit zwei Prozessen; warnt, wenn eine Fläche an die Grenzen des Rasters stösst |
| `scripts/cycle.sh` | Lint, Bau, Prüfung, Vergleich, Bewertung und Verlauf in einem Lauf |
| `scripts/deliver.sh models\|pictures\|finish` | Web-Stufen mit Zubehörtests, Studiobilder und 360-Grad-Testserie, Lieferordner; fortsetzbar |
| `scripts/viewer_bench.py` | lokaler Server für `scripts/bench/bench.html`: Ladezeit, Draw Calls und Bildzeit im echten Viewer |
| `scripts/viewer_look.py` | stimmt die Materialwerte der Web-Stufen im echten Viewer auf die Pressebilder ab (drei Farben), schreibt `data/web_look.json`; Ablauf im Kopf der Datei |
| `scripts/web_coverage.py` | zeigt das Webmodell alles, was am MASTER sichtbar ist? Findet verlorene und verbogene Teile |
| `scripts/mask_ceiling.py` | höchster Umrisswert, den ein perfektes Modell mit den Masken erreichen könnte |
| `src/sdf.py` | `_sharpen`: Dual Contouring an Kanten, Netzpunkte liegen exakt auf der Kante; `corner_normals`: Normalen je Ecke von der eigenen Seite der Kante |
| `src/signals.py` | ein Blinker für vorne und hinten; nach Änderungen `tail` und `lighting` neu bauen |
| `src/refcal/curves.py` | Kurven in mehreren Bildern verfolgen und triangulieren |
| `src/refcal/silhouette.py` | Umrissfehler je Objekt; Referenzmasken sind festgeschrieben und werden nicht angepasst |
| `src/refcal/colourcal.py`, `variantcal.py`, `envmap.py`, `lightfit.py`, `lightsolve.py` | Farbmessung je Lackfarbe, Spiegelungen, Lichtabgleich (letzte Suche ohne eindeutiges Ergebnis, Licht seither fest) |
| `src/variants.py` | Farbvarianten: nur Materialwerte, gleiche Geometrie; `-- --json` schreibt `data/color_variants.json` |

## Erfahrungen, die Zeit sparen
- Normalen nie an den Ecken eines Dreiecks ablesen, wenn die Dreiecke verschieden gross sind: Die Ecken grosser flacher Dreiecke liegen auf der gerundeten Kante, die flache Seite bekommt fächerförmige Schatten. `src/shade.py` misst die Richtung an drei Punkten im Innern und setzt sie zu den Ecken fort. Wirkung bei gleicher Dreieckszahl: Kettenrad 14 auf 1.4 Grad, Display-Gehäuse 16 auf 2.1 Grad, Lampenmaske 3.7 auf 0.5 Grad (Median).
- Der Viewer zeichnet nur die Vorderseite einer Fläche, Cycles beide. Eine nach innen gedrehte Fläche fällt deshalb in keinem Renderbild auf und fehlt im Viewer (Kühlerfläche, linkes Reifenband, linker Felgenaufkleber, behoben am 23.12.). `validate.py` prüft jetzt jedes Teil an den Stellen, die eine kalibrierte Ansicht sieht («visible parts that face inward»).
- Zwei Flächen mit weniger als 0.3 mm Abstand verdecken sich nach dem Vereinfachen gegenseitig und werden beide gelöscht. Flache Grafik liegt im Export deshalb in jeder Stufe mindestens 0.3 mm über dem Untergrund.
- Punkte ohne Fläche verfälschen die Abstandsmessung in `webmesh.reduce`: Reifenbänder und Zierstreifen blieben dadurch unvereinfacht (26'000 Dreiecke). `kit.project` legt keine solchen Punkte mehr an.
- Die Dreiecke für den Glanz nach den sichtbaren Stellen verteilen (`src/seen.py`), nicht nach der ganzen Fläche: Innenseiten verbrauchten das Budget. Eine Gewichtung im Decimate-Modifier brachte keine Verbesserung.
- `pack_glb.tidy` fasst fast gleiche Normalen am selben Punkt zusammen, speichert gleiche Punkte einmal und ordnet die Dreiecke für den Punktspeicher der Grafikkarte: 14 % kleinere Datei, halb so viele zu berechnende Punkte, kein sichtbarer Unterschied.
- Verdeckte Flächen nie nur an den Eckpunkten prüfen: Ein Rohr, dessen Enden in anderen Teilen stecken, galt im Export als unsichtbar. So fehlten Gabelrohre, Kühlerfläche und Raststifte im Webmodell. `webmesh.seen_between` tastet jetzt die ganze Fläche ab, `scripts/web_coverage.py` prüft jeden Export.
- Beim Vereinfachen von Lackflächen zählt die Flächenrichtung, nicht der Abstand: 0.4 mm Abweichung gaben bis 25 Grad Richtungsfehler und sichtbare Facetten (`webmesh.bend`).
- Materialwerte aus dem Bilderstudio wirken im Viewer der Website zu dunkel oder zu blau. Im Viewer selbst messen (`scripts/viewer_look.py`), Grautöne dabei neutral lassen.
- Umriss eines Rohrs: Mittellinie **und** Radius gemeinsam an Foto-Kanten aller Ansichten anpassen (linearisiert, robust gewichtet, unter 5 s). Der Krümmerbogen passte so auf 0.46 mm (Median aus 871 Kantenpunkten).
- Die Stereo-Punktwolke ist auf glänzendem Metall und Lack falsch; dort nur Umrisse, Fugen, Schrauben und Kanten messen.
- Wandstärken unter zwei Rasterweiten bekommen Löcher. Feldsprünge (`np.where`) geben wellige Wände.
- 16-Bit-PNG wandelt Blender beim Laden in lineare Werte um: mit OpenImageIO lesen. 8-Bit-Indexbilder ohne Dithering speichern.
- `K.mount(..., tol=mm)` erlaubt einen Ankerpunkt, der bewusst nicht auf der Oberfläche liegt (Rohrachse, Sitzmitte).
- Material `Kantenradius` (`materials.EDGE`): Cycles rundet Kanten nur im Bild (Bevel-Knoten), die Geometrie bleibt scharf.
- Wellige Lackflächen haben meist einen falschen Randpunkt als Ursache. Prüfen: Liegen alle Randkurven auf einer glatten Fläche zweiten Grades? Am Scheinwerfer waren es 10 mm Abweichung an einer Stufe, deren Ecken die geglättete Kurve abgeschnitten hatte. Ecken einzeln triangulieren, nur die geraden Stücke mit `refine` nachziehen.
- Klare Abdeckungen (`lens`, `stop`, `smoke`) werfen in Cycles ohne Kaustik vollen Schatten. `studio._clear_covers()` schaltet diesen Schatten ab, sonst sind Tagfahrlicht und Projektor schwarz.
- Nach einer Änderung an grossen Lackflächen die Lichtkarte neu rechnen (`src/gbuffer.py --cache`, dann `src/refcal/envmap.py`) und mit `RIG` in `src/studio.py` vergleichen.

## Qualitätsmassstab
- Kanten, Schrauben, Fugen liegen in mindestens vier Bildern (z. B. 2, 5, 8, 11 bzw. 20, 23, 26, 29, dazu 14 und 32) auf der Referenz, Ziel ≤ 3 mm.
- Keine scharfen CAD-Kanten: jede Kante hat einen Radius. Keine schwebenden Teile: alles sitzt auf Haltern, Schrauben, Naben.
- Keine Durchdringung, die von aussen sichtbar ist. Spaltmasse 1–3 mm. Dicke der Teile realistisch.
- Nichts erfinden: was die Referenzen nicht zeigen, schlicht und plausibel halten und im Bericht als geschätzt nennen.
- Immer die eigene Darstellung ansehen (Read auf das PNG) und selbstkritisch mit der Referenz vergleichen, dann nachbessern.

## Rechner schonen
6 Kerne, knapper Arbeitsspeicher: höchstens zwei Blender-Prozesse gleichzeitig (Sperre in `dev.slot()`), Ausschnitte klein halten, 12–24 Samples reichen für Vergleiche.
Nichts ausserhalb von `studio/opus/` ändern. Modulquellen nicht bearbeiten, während ihr Bau startet.

## Zubehör-Ankerpunkte
`K.mount(id, slot, pos, axis=(0,1,0), forward=(1,0,0), part=None, size=None, note='')` direkt an der eigenen Geometrie setzen
(slot-Namen aus `accessories.js`, part = Objektname ohne Modulpräfix). Immer unbedingt aufrufen. `dev.build` schreibt
`models/cache/<modul>.mounts.json`, `build.py` sammelt alles in `data/mount_points.json` (Fahrzeug-, Web- und accessories.js-Rahmen).
