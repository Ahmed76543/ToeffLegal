# Übergabe an Codex: MT-09 2024 (Opus-Neubau)

Stand: **Zwischenstand vom 22.12.2026, 02:50** (nach der Verfeinerungsrunde, vor dem zweiten Gesamtbau). Diese Datei wird bei jedem grösseren Schritt aktualisiert.
Alles liegt ausschliesslich in `studio/opus/`. Bestehende Website-Dateien und das alte Modell `toeffcheck/img/studio/mt09.glb`
wurden nicht verändert. Nichts ist veröffentlicht, nichts ist committet (`studio/opus/` ist untracked; `references/` und `models/cache/` haben eigene `.gitignore`).

Überblick und Befehle: `README.md`. Genauigkeit: `reports/accuracy.md` (erzeugt). Quellen und Lizenzen: `reports/sources.md`. Abstimmungen zwischen Modulen: `src/OPEN_ITEMS.md`.

## 1. Wichtiger Befund zur Farbe

«Cyan Storm» ist die Farbbezeichnung des **Modelljahrs 2022**. Die MT-09 Standard 2024 (Modellcode BME1) heisst in Europa
**«Midnight Cyan»** (daneben Icon Blue und Tech Black). Das Modell ist in Midnight Cyan aufgebaut, weil die Geometrie und die
Referenzbilder des Modelljahrs 2024 massgebend sind. Der Lack (`graphite`, `rim`, `stripe`) lässt sich ohne Geometrieänderung umstellen.

## 2. Was fertig ist

| Bereich | Stand | Ort |
|---|---|---|
| Referenzen | 108 Bilder der offiziellen 360-Grad-Serie (36 Winkel × 3 Farben, 2000×1125), Studio- und Detailbilder, Factsheet, Bedienungsanleitung | `references/` (nur intern) |
| Kamerakalibrierung | Drehteller-Modell, f = 6693.9 px, Abstand 9879.6 mm, Höhe 1033 mm, Reprojektionsfehler ≈ 0.4 px; Achsen auf 0.5 mm | `src/refcal/camera.json` |
| Stereo-Scan | 1.39 Mio. Punkte; genau an Kanten und Texturen, auf glattem schwarzem Kunststoff 12–16 mm unsicher | `references/cache/cloud.npz` |
| Werkzeuge | SDF-Guss mit wasserdichter Vernetzung, Profile, Drehkörper, Rohre, Schläuche, Schrauben, Decals, Ankerpunkte; Vergleichsrenderer mit Referenzkamera; Messwerkzeuge | `src/kit.py`, `src/sdf.py`, `src/dev.py`, `src/refcal/` |
| 11 Baugruppen | erste Fassung plus eine Verfeinerungsrunde je Baugruppe (Abschnitt 3) | `src/<modul>.py`, Cache `models/cache/` |
| Materialien | 47 PBR-Materialien, Farbabgleich gegen die Referenz (Abschnitt 8) | `src/materials.py`, `data/materials.json` |
| Texturen | prozedurale, nahtlose Karten (eigene Arbeit), 2 CC0-HDRIs von Poly Haven | `src/textures.py`, `textures/` |
| Studio und Renderer | 12 Flächenlichter, Hohlkehle, AgX, Kameravorgaben für 8 Gesamt- und 6 Detailansichten, freigestellte Varianten | `src/studio.py`, `render.py` |
| Pipeline | Gesamtbau, Web-Export mit Quantisierung, Prüfung, Silhouettenvergleich, Berichte | `build.py`, `export.py`, `pack_glb.py`, `validate.py`, `src/refcal/compare.py`, `src/accuracy_report.py`, `src/accessory_map.py` |
| Erster Gesamtstand | MASTER, WEB-Blend und WEB-GLB vom 21.12. (Abschnitt 12); mit der Website getestet | `models/` |

## 3. Baugruppen nach der Verfeinerungsrunde

| Modul | Inhalt | Ergebnis der Verfeinerung | Restabweichung bzw. geschätzt |
|---|---|---|---|
| chassis | Rahmen, Heckrahmen, Rasten, Seitenständer, Schaltung, Kabel | Schwingenplatte folgt dem Kupplungsdeckel (Punktwolke), Halteplatten, Lenkkopfrohr mit Bohrung, Rasten frei, Heckrahmen ab x −450 verjüngt | Querträger (−82, 652), Kabelwege, Heckrahmen-Verjüngung geschätzt (verdeckt) |
| suspension | Gabel, Brücken, Schwinge, Federbein, Umlenkung, Kette | Gabelfuss mit durchgehender Achsbohrung und Radiallaschen, Schwingenenden bis x −750, Kette 110 Glieder, Ritzel (−93.5, 396) | Brückenhöhen ±5 mm, Hugger und Kettenschutz nicht nachgeprüft |
| wheels | Felgen, Reifen mit Profil und Schrift, Achsen, Hülsen | Achsen und Hülsen an Gabel und Schwinge, Mutter rechts, Kopf links | Speichen am Horn ~8–10 mm versetzt |
| brakes | Scheiben 298/245, Sättel, Leitungen, ABS | Sattelumriss nach Bild 5 (≤ 3 mm), Radialbefestigung, Belagstift, Leitungen frei | Augenabstand 100 mm ±8 geschätzt |
| engine | CP3 mit Deckeln, Schrauben, Pumpe, Ölkühler | Ölwanne nach Punktwolke (Sumpf links vorne), Freiräume für Schwinge, Rahmen, Ritzel, Flansche | verdeckte Rückseite ±10–15 mm geschätzt |
| exhaust | Krümmer, Sammler, Kat, Schalldämpfer, Lambdasonden | Flansche an den Kopf, Kat frei von der Ölwanne | linke Kat-Seite geschätzt |
| cooling | Kühler, Lüfter, Schläuche, Verkleidungen, Hupe, Regler | Normalen korrigiert, alle Teile befestigt | Kühlertiefe, Hupe, Leitungen geschätzt |
| bodywork | Tank, Einlässe, Flügel, Decals, Frontkotflügel | Kotflügel neu (Krone ±2 mm), Tank-Oberseite nach Bild 5, Spalt unter der Tank-/Sitzecke geschlossen | Kotflügel hinter der Gabel geschätzt |
| tail | Seitenteile, Sitze, Rücklicht, Kennzeichenhalter, Blinker | Halter mit Flügel, Nase und Klappe als ein Gussteil, 4 Schrauben; Länge ≈ 2084 mm | Rücklichtabdeckung 5–10 mm zu breit |
| cockpit | Lenker, Armaturen, Hebel, Spiegel, TFT, Züge, Zündschloss | Spiegelglas, TFT-Halter, Kabel befestigt; Zündschloss auf dem Tankdeckel | Schaltergehäuse 5–8 mm, Zündschloss-Lage geschätzt |
| lighting | Maske, Projektor, Tagfahrlicht (V unter dem Projektor), Blinker | Maske ≤ 5 mm, 3 mm Gabelfreiraum, Projektor neu | – |

## 4. Was offen ist

- Restkollisionen (in Arbeit): hinterer Hauptbremszylinder in der Schwinge, Kurbelgehäuse ↔ Ritzel und ↔ Rahmenplatte, Regler ↔ Gabelbrücke, Heck ↔ Heckrahmen, Tank innen um den Rahmen freischneiden.
- Zweiter Gesamtbau, Prüfung, Silhouettenvergleich, Web-Export, Website-Test, 4K-Renderings und Freisteller, abschliessende Zahlen in dieser Datei.
- Nicht in dieser Runde: Gabelbrücken-Feinabgleich, Schwinge in der Draufsicht, Speichenversatz, Schaltergehäuse, Rücklichtbreite (`src/OPEN_ITEMS.md` 21, 25, 34).

## 5. Bekannte Abweichungen

- Keine Werkszeichnungen oder CAD-Daten: Das Modell ist nachgebaut und numerisch geprüft, nicht vermessen. Verdeckte Bereiche (Rahmeninnenseiten, Motorrückseite, Kat-Innenseite, Kabel) sind geschätzt und im Code so kommentiert.
- Die Yamaha-360°-Bilder zeigen kein Kennzeichen: Die Gesamtlänge wird ohne Kennzeichen gemessen.
- Ausgleichsbehälter und Ölkühler-Schläuche sind nicht modelliert, weil sie in keiner Referenz belegt sind.
- Einzelne gewollte Überlappungen (Schlauch auf Stutzen, Gewinde in Bohrung, Zündschloss-Zylinder im Tankdeckel) erscheinen in der Durchdringungsprüfung.

## 6. Referenzen und Lizenzen

Vollständig in `reports/sources.md`. Kurz: Die Yamaha-Pressebilder, Detailfotos und Yamaha-Zeichnungen sind **nur interne Vergleichsreferenzen** und dürfen nicht ausgeliefert werden. Ausnahme: ein Wikimedia-Bild (CC BY-SA 4.0). Masse stammen aus Factsheet, Bedienungsanleitung BME-28199-20 und Teilekatalog (nur Zahlenwerte). Texturen sind eigene prozedurale Arbeit, die HDRIs sind CC0 (Poly Haven). Es wurden keine Modelle oder Texturen Dritter übernommen.

## 7. Koordinaten und Einheiten

- Konstruktion in mm: **x vorne, y oben, z rechte Fahrzeugseite** (Fahrersicht), Ursprung am Boden zwischen den Achsen. Hinterachse (−715, 315), Vorderachse (715, 300), Radstand 1430.
- Blender: (x, y, z) mm → (x, −z, y) / 1000 m (Blender +Z oben, −Y rechts).
- glTF (Export mit +Y oben) ergibt den Webrahmen: **+X vorne, +Y oben, +Z rechts**, Meter, Ursprung am Boden zwischen den Achsen.
- `accessories.js` rechnet in mm mit Ursprung unter der Hinterachse (`root.position.x = −0.715`, Skala 0.001): x_accessories = x + 715.

## 8. Objekt-, Gruppen- und Materialnamen

- Blender-Objekte heissen `<modul>.<teil>` (z. B. `engine.clutch_cover`, `brakes.front_caliperR.body`); jedes trägt die Eigenschaft `group` (Web-Gruppe) und genau ein Material. Liste mit Dreiecken, Grenzen und Web-Knoten: `data/components.json`.
- Web-Knoten: flach, `<gruppe>__<material>`, z. B. `stock_exhaust__brushed`, `stock_levers__left__anodised` (`accessories.js` trennt an `__`).
- Gruppen: `chassis, swingarm, cp3, fork, tank, tail, head, controls, frontWheel, rearWheel, frontAxle, rearAxle` und die `stock_`-Gruppen `exhaust, chain, rearDisc, frontDisc, frontFender, rearFender, seat, passengerSeat, tailLight, plate, rearSignal, frontSignal, handlebar, grip, levers__left, levers__right, mirror, riderPegs, passengerPegs`. Neu gegenüber dem alten GLB: `stock_frontDisc`.
- Materialnamen `graphite` (Lack), `rim`, `stripe`, `lcd`, `lens` bleiben, weil `viewer.js` sie anspricht. Alle Materialien mit Farbe, PBR-Werten und Verwendung: `data/materials.json`.
- Farbabgleich (22.12.): `src/refcal/colourcal.py` rendert im Studio-Licht mit der Referenzkamera und vergleicht 18 Messfelder (Bilder 1 und 5). Ergebnis: Studio `light` mit Belichtung −1.4, Hauptlichter 0.6, Umgebung 0.8; `anodised` als Dielektrikum (F0 0.04) statt dunklem Metall, `frame` heller und weniger metallisch, `rubber` heller, `rim`/`stripe` mit weniger Klarlack. Mittlere Helligkeitsabweichung 0.10 → 0.07, Sättigung der Felgen −0.31 → −0.02. `build.py` baut seit diesem Stand alle Materialien aus der aktuellen `materials.SPEC` neu.

## 9. Ankerpunkte

`data/mount_points.json`, erzeugt von `build.py` aus den `K.mount()`-Aufrufen der Module und zwei festen Achspunkten. Je Eintrag: `id`, `slot`, `module`, `part` (Bauteilname, `part_exists`), `position_mm`, `position_web_m`, `position_accessories_mm`, `axis` und `forward` (Einheitsvektoren), `rotation_quat_xyzw` (lokale +Y = Achse, also Schraubrichtung bzw. Flächennormale, lokale +X = vorwärts), `scale` [1, 1, 1], `size` (Gewinde, wo belegt), `note` (Quelle bzw. Schätzung). In der MASTER-Datei zusätzlich als Empties in der Sammlung `mount_points`.

Umbenannt in der Verfeinerung: `plate_holder_bolt0/1_{right,left}` (Kennzeichenhalter). Neu: `front_axle_head`, `rear_axle_end_{right,left}` (rearSlider), `front_caliper_{R,L}_ear_{upper,lower}`, `engine_bracket_bolt_{r,l}{0,1,2}` (frameSlider), `front_fender_bolt{0,1}_{right,left}`.

## 10. Zubehör-Kompatibilität

`accessories/README.md` und `accessories/compatibility.json`, erzeugt von `src/accessory_map.py` (liest `accessories.js` und `fit.js` der Website nur). Stand: 41 Slots, 133 Artikel, 115 sichtbare Varianten; jeder Slot mit Serienteil-Gruppe, Ausblendlogik von `accessories.js` und Ankerpunkten. Hinweise:

- Neue Slots nur im Modell: `frontDisc`, `frontCaliper`, `engineCover` (Ankerpunkte für künftiges Zubehör).
- `frontWing` hat noch keinen Ankerpunkt (`accessories.js` setzt ihn bei accessories-mm (1280, 773, ±89) auf die Maske).
- Hintere Achs-Slider: `accessories.js` setzt z ±157, die Achsaussenflächen liegen rechts bei z +147.1 (Mutter, Gewinde bis 153.2) und links bei −150.5 (Kopf). Vorne liegt der Achskopf links bei z −124.3.
- `frontFender` blendet den Serienkotflügel bewusst nicht aus (Verlängerung).

## 11. Exportparameter (Web)

`export.py --level web`: ausgewertete Meshes ohne Master-Details → fehlerbegrenzte Reduktion mit den Normalen des Originals → ein Mesh je Knoten `<gruppe>__<material>` → Vertex-AO in `COLOR_0` → verdeckte Flächen entfernt → Box-UVs und kachelnde PBR-Karten (WebP) → Blender-glTF-Export (+Y oben, keine Animation, keine Kameras/Lichter) → `pack_glb.py`: `KHR_mesh_quantization` (Positionen int16 mit Knotenskala 1.4, ≈ 0.04 mm Schritt; Normalen int8; UV int16 mit `KHR_texture_transform`; Farben uint8). Erweiterungen: `EXT_texture_webp`, `KHR_materials_clearcoat`, `KHR_materials_emissive_strength`, `KHR_mesh_quantization`, `KHR_texture_transform` (alle vom GLTFLoader der Website unterstützt; kein Draco, kein Meshopt). Weitere Stufen: `--level low,web,high`.

## 12. Dateigrössen und Polygonzahlen (erster Gesamtstand, 21.12.; wird nach dem zweiten Gesamtbau ersetzt)

| Datei | Wert |
|---|---|
| `models/MT09_2024_MASTER.blend` | 828 Objekte, 3.66 Mio. Dreiecke, 131 MB, Texturen gepackt |
| `models/MT09_2024_WEB.glb` | **6.87 MB** (gzip 3.40 MB), 233 822 Dreiecke, 168 Knoten = Draw Calls, 39 Materialien, 34 WebP-Karten (446 kB) |
| `models/MT09_2024_WEB.blend` | Web-Szene vor dem glTF-Export (53 MB) |
| Altes GLB zum Vergleich | 4.73 MB, 202 491 Dreiecke, 191 Knoten |

## 13. Reproduktion

Siehe `README.md`. Kurz (Blender 5.3 im Hintergrund, Hilfsskripte mit System-Python `-I`):

```
BL="C:/Program Files/Blender Foundation/Blender 5.3/blender.exe"; PY="C:/Users/ahmed/AppData/Local/Python/pythoncore-3.14-64/python.exe"
cd studio/opus
"$BL" -b --factory-startup --disable-autoexec --python-exit-code 1 -P build.py            # MASTER (nur geänderte Module neu)
"$BL" -b --factory-startup --disable-autoexec --python-exit-code 1 -P validate.py         # Prüfung -> reports/validation.json
"$PY" -I src/refcal/compare.py                                                            # Silhouetten -> renders/qa/
"$PY" -I src/accuracy_report.py                                                           # reports/accuracy.md
"$BL" -b --factory-startup --disable-autoexec --python-exit-code 1 -P export.py -- --level web
"$BL" -b --factory-startup --disable-autoexec --python-exit-code 1 -P validate.py -- --glb-only
"$PY" -I src/accessory_map.py                                                             # accessories/
"$BL" -b models/MT09_2024_MASTER.blend --factory-startup --disable-autoexec --python-exit-code 1 -P render.py -- --view all
```
Kalibrierung und Stereo-Scan (`src/refcal/bundle.py`, `gauge.py`, `mvs.py`) brauchen die Referenzbilder in `references/yamaha_press/`.

## 14. Website-Integration

- Das neue GLB ersetzt `toeffcheck/img/studio/mt09.glb` 1:1 (gleiche Knoten-, Gruppen- und Materialnamen). Erst nach Codex-Prüfung kopieren; `viewer.js` lädt `./mt09.glb` relativ zu sich selbst.
- **Node-Test `tests/studio.mjs`**: Das GLB enthält WebP-Texturen; der GLTFLoader greift dafür auf `self.URL` zu, das es in Node nicht gibt («self is not defined»). Eine Zeile vor dem Parsen genügt: `globalThis.self ??= globalThis`. Node meldet danach nur «Couldn't load texture», Geometrie und Knoten sind vollständig.
- Neue Gruppe `stock_frontDisc` und neue Slots (Abschnitt 10) sind optional; `accessories.js` braucht keine Änderung.
- Achs-Slider hinten: z in `accessories.js` von ±157 auf die Achsaussenflächen (Abschnitt 10) anpassen, sonst stehen die Slider 7–10 mm ab.

## 15. QA-Ergebnisse (erster Gesamtstand, 21.12.; wird nach dem zweiten Gesamtbau ersetzt)

- `tests/studio.mjs` (Kopie mit Polyfill und neuem GLB): **133 Artikel, 115 sichtbare Varianten, 41 Gruppen, Serie wiederhergestellt** – identisch zum alten Modell.
- Viewer der Website (Kopie von `toeffcheck/` mit ersetztem `mt09.glb`, lokaler HTTP-Server): lädt ohne Konsolenfehler, Kamerafahrt und Licht funktionieren.
- `validate.py`: Höhe 1144.8 (1145), Radstand 1430.0, Achsen und Reifenradien exakt, Lenkerbreite 831 (820 ±15), Spiegel 1295.6 / 871.5. Länge damals 2057.5 (ohne Kennzeichenhalter-Nase). Silhouetten-IoU über 36 Ansichten 0.922, Kantenabstand im Mittel 11 mm (p95 46 mm); Punktwolke zu Modell im Median 4.6 mm. Damals offen: 45 Durchdringungen > 4 mm, 113 schwebende Gruppen, Normalenfehler; in der Verfeinerungsrunde bearbeitet.
