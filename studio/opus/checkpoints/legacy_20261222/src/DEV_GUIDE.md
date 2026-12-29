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
- `fine=True` für Details, die nur das MASTER-Modell braucht (Millimeter-Details, innenliegende Teile).
- Objektnamen sprechend, englisch, eindeutig: `engine.clutch_cover`. `group` ist der Web-Knoten (siehe unten).

## Web-Gruppen (Schnittstelle zu accessories.js, Namen exakt so)
`chassis, swingarm, cp3, fork, tank, tail, head, controls, frontWheel, rearWheel, frontAxle, rearAxle, stock_exhaust, stock_chain,
stock_rearDisc` (inkl. Bremssattel und Halter hinten)`, stock_frontDisc, stock_frontFender, stock_rearFender, stock_seat, stock_passengerSeat,
stock_tailLight, stock_plate, stock_rearSignal, stock_frontSignal, stock_handlebar, stock_grip, stock_levers__left, stock_levers__right,
stock_mirror, stock_riderPegs, stock_passengerPegs`
Alles, was beim Ersetzen durch Zubehör verschwinden soll, gehört in die passende `stock_`-Gruppe, alles andere nicht.
Vordere Bremssättel gehören zu `fork`. Schaltereinheiten, Kabel, Display: `controls`.

## Vorschau und Vergleich
```
BL="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
"$BL" -b --factory-startup --python-exit-code 1 -P dev.py -- engine --shot 5:840:530:1220:860:2 --shot 2:... --out SCRATCH/x.png 2>&1 | grep -v "^$\|Fra:\|Warn\|WARN"
```
Ergebnis: Referenz | Modell | Überlagerung im exakt gleichen Bildausschnitt. `--only 'muster*'` baut nur passende Objekte neu und nimmt
den Rest aus dem Modul-Cache (`models/cache/<modul>.blend`), `--h 2` grobe Voxel für schnelle Tests, `--with chassis,wheels` zeigt Nachbarteile,
`--clay` neutrales Grau zur Formkontrolle, `--cam ex:ey:ez:tx:ty:tz:brennweite[:w:h]` freie Kamera, `--nobuild` nur rendern.
Am Schluss einmal vollständig ohne `--only` und mit `--h 1` bauen, damit der Cache stimmt.

## Qualitätsmassstab
- Kanten, Schrauben, Fugen liegen in mindestens vier Bildern (z. B. 2, 5, 8, 11 bzw. 20, 23, 26, 29, dazu 14 und 32) auf der Referenz, Ziel ≤ 3 mm.
- Keine scharfen CAD-Kanten: jede Kante hat einen Radius. Keine schwebenden Teile: alles sitzt auf Haltern, Schrauben, Naben.
- Keine Durchdringung, die von aussen sichtbar ist. Spaltmasse 1–3 mm. Dicke der Teile realistisch.
- Nichts erfinden: was die Referenzen nicht zeigen, schlicht und plausibel halten und im Bericht als geschätzt nennen.
- Immer die eigene Darstellung ansehen (Read auf das PNG) und selbstkritisch mit der Referenz vergleichen, dann nachbessern.

## Zusammenarbeit
Mehrere Agenten arbeiten gleichzeitig auf 6 Kernen und knappem RAM: höchstens EIN Blender-Prozess pro Agent, keine Hintergrundläufe,
Ausschnitte klein halten, 16–24 Samples reichen. Nur die eigenen Dateien ändern. `kit.py`, `sdf.py`, `dev.py`, `refcal/` nicht ändern
(Fehler dort im Bericht melden). Nichts ausserhalb von `studio/opus/` anfassen, kein git.
Zwischenbilder in den eigenen Scratch-Ordner.

## Zubehör-Ankerpunkte
`K.mount(id, slot, pos, axis=(0,1,0), forward=(1,0,0), part=None, size=None, note='')` direkt an der eigenen Geometrie setzen
(slot-Namen aus `accessories.js`, part = Objektname ohne Modulpräfix). Immer unbedingt aufrufen. `dev.build` schreibt
`models/cache/<modul>.mounts.json`, `build.py` sammelt alles in `data/mount_points.json` (Fahrzeug-, Web- und accessories.js-Rahmen).
