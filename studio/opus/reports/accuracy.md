# Genauigkeit des Modells Yamaha MT-09 2024 (Standard)

Erzeugt am 23.12.2026 01:09 von `src/accuracy_report.py` aus `reports/validation.json` (Stand der Prüfung: 2026-12-22 21:01).

**Einordnung.** Das Modell ist nach öffentlich zugänglichen Referenzen nachgebaut und numerisch gegen diese geprüft. Es ist **keine** vermessene 1:1-Kopie: Für verdeckte Bereiche (Rahmeninnenseiten, Motorrückseite, Kat-Innenseite, Kabelführung) gibt es keine Referenz; dort sind die Masse geschätzt und im Quellcode so markiert. Werkszeichnungen oder CAD-Daten von Yamaha lagen nicht vor.

## Methode

- **Referenz:** 36 Pressebilder der Yamaha-360°-Ansicht (2000 × 1125 px, 10°-Schritte), nur intern verwendet (siehe `reports/sources.md`).
- **Kamerakalibrierung:** Brennweite 6693.9 px, Abstand 9879.6 mm, Höhe 1033.0 mm, Restfehler der Achs- und Konturpunkte ≈ 0,4 px (≈ 0,6 mm am Motorrad). Massstab über den offiziellen Radstand 1430 mm.
- **Punktwolke:** Mehrbild-Stereo aus denselben Bildern, rund 1,4 Mio. Punkte. Genau (≈ 1 mm) an Kanten und Texturen, auf glattem schwarzem Kunststoff 12–16 mm unsicher.
- **Silhouetten:** Modell mit derselben Kamera gerendert und mit dem freigestellten Referenzbild verglichen (IoU, Kantenabstand in mm).
- **Masse:** Offizielle Werte aus Factsheet und Bedienungsanleitung (`data/dimensions.json`), automatisch am Modell gemessen (`validate.py`).

## Masse

| Mass | Referenz | Status | Modell | Abweichung | Prüfung |
|---|---:|---|---:|---:|:-:|
| Gesamtlänge (ohne Kennzeichen) | 2'090.0 | offiziell | 2'084.2 | -5.8 | ok |
| Gesamtbreite am Lenker | 820.0 | offiziell | 831.3 | +11.3 | ok |
| Gesamthöhe ohne Spiegel | 1'145.0 | offiziell | 1'147.3 | +2.3 | ok |
| Radstand | 1'430.0 | offiziell | 1'430.0 | +0.0 | ok |
| Sitzhöhe (Näherung) | 825.0 | offiziell | 807.7 | -17.3 | prüfen |
| Bodenfreiheit | 140.0 | offiziell | 141.1 | +1.1 | ok |
| Bremsscheibe vorne Ø | 298.0 | offiziell | 298.0 | +0.0 | ok |
| Bremsscheibe hinten Ø | 245.0 | offiziell | 245.0 | +0.0 | ok |
| Lenkkopfwinkel (°) | 24.7 | offiziell | 24.7 | +0.0 | ok |
| Gabel-Innenrohr Ø | 41.0 | offiziell | 41.0 | +0.0 | ok |
| Reifen vorne Ø (2 × Radius) | 599.8 | geschätzt | 600.0 | +0.2 | ok |
| Reifen hinten Ø (2 × Radius) | 629.8 | geschätzt | 630.0 | +0.2 | ok |
| Spiegeloberkante | 1'290.0 | geschätzt | 1'297.0 | +7.0 | ok |
| Spiegelbreite aussen | 880.0 | geschätzt | 870.9 | -9.1 | ok |

Achsen: hinten (−715, 315), vorne (715, 300) mm aus der Kalibrierung; beide Achsen liegen im Modell exakt dort.

## Silhouetten gegen die 36 Referenzansichten

Mittel: IoU 0.961, mittlerer Kantenabstand 6.8 mm, 95-%-Wert 35.6 mm.

| Bild | Ansicht | IoU | Kante Mittel mm | Kante 95 % mm |
|---:|---|---:|---:|---:|
| 01 | 320° ab rechts | 0.966 | 7.4 | 42.0 |
| 02 | 330° ab rechts | 0.964 | 7.8 | 44.7 |
| 03 | 340° ab rechts | 0.963 | 7.8 | 43.9 |
| 04 | 350° ab rechts | 0.961 | 7.3 | 44.3 |
| 05 | rechts | 0.958 | 6.8 | 43.6 |
| 06 | 10° ab rechts | 0.963 | 6.9 | 43.0 |
| 07 | 20° ab rechts | 0.964 | 7.6 | 47.6 |
| 08 | 30° ab rechts | 0.965 | 7.7 | 43.9 |
| 09 | 40° ab rechts | 0.967 | 7.6 | 41.4 |
| 10 | 50° ab rechts | 0.967 | 6.6 | 33.5 |
| 11 | 60° ab rechts | 0.965 | 5.6 | 26.4 |
| 12 | 70° ab rechts | 0.966 | 5.9 | 29.1 |
| 13 | 80° ab rechts | 0.948 | 5.3 | 23.8 |
| 14 | hinten | 0.934 | 5.5 | 23.6 |
| 15 | 100° ab rechts | 0.947 | 6.2 | 27.2 |
| 16 | 110° ab rechts | 0.960 | 8.2 | 42.6 |
| 17 | 120° ab rechts | 0.961 | 8.2 | 37.6 |
| 18 | 130° ab rechts | 0.962 | 8.0 | 42.3 |
| 19 | 140° ab rechts | 0.962 | 8.1 | 42.7 |
| 20 | 150° ab rechts | 0.966 | 7.0 | 41.1 |
| 21 | 160° ab rechts | 0.962 | 7.6 | 43.9 |
| 22 | 170° ab rechts | 0.963 | 7.4 | 45.9 |
| 23 | links | 0.961 | 6.4 | 37.1 |
| 24 | 190° ab rechts | 0.965 | 5.0 | 21.3 |
| 25 | 200° ab rechts | 0.969 | 6.2 | 29.7 |
| 26 | 210° ab rechts | 0.968 | 7.7 | 42.0 |
| 27 | 220° ab rechts | 0.968 | 8.2 | 41.3 |
| 28 | 230° ab rechts | 0.968 | 6.3 | 33.4 |
| 29 | 240° ab rechts | 0.967 | 9.7 | 45.9 |
| 30 | 250° ab rechts | 0.966 | 5.6 | 27.3 |
| 31 | 260° ab rechts | 0.953 | 4.5 | 17.2 |
| 32 | vorne | 0.944 | 4.3 | 14.8 |
| 33 | 280° ab rechts | 0.952 | 4.7 | 18.0 |
| 34 | 290° ab rechts | 0.966 | 5.9 | 27.8 |
| 35 | 300° ab rechts | 0.966 | 7.3 | 40.1 |
| 36 | 310° ab rechts | 0.965 | 5.8 | 30.8 |

Bildvergleiche: `renders/qa/silhouette_XX.png` (grau = beide, rot = nur Referenz, blau = nur Modell).

## Abstand Punktwolke → Modell je Baugruppe

| Baugruppe | Median mm | 75 % | 90 % | Anteil < 3 mm | Anteil < 5 mm | Punkte |
|---|---:|---:|---:|---:|---:|---:|
| alle | 3.5 | 7.3 | 11.6 | 45 % | 61 % | – |
| Tank, Kotflügel, Verkleidung | 3.9 | 8.3 | 15.3 | 42 % | 59 % | 8079 |
| Bremsen | 1.9 | 4.5 | 8.2 | 64 % | 78 % | 2776 |
| Rahmen, Fussrasten | 3.7 | 6.7 | 11.0 | 42 % | 62 % | 6077 |
| Cockpit, Lenker | 4.7 | 8.6 | 12.5 | 36 % | 52 % | 17152 |
| Kühler | 2.7 | 6.3 | 9.6 | 53 % | 68 % | 1565 |
| Motor | 3.8 | 7.1 | 12.1 | 43 % | 61 % | 2164 |
| Auspuff | 5.4 | 9.6 | 14.0 | 30 % | 47 % | 5027 |
| Licht, Maske | 4.4 | 9.8 | 15.3 | 40 % | 53 % | 3053 |
| ohne Zuordnung | 60.0 | 60.0 | 60.0 | 0 % | 0 % | 14 |
| Gabel, Schwinge, Federbein | 3.4 | 7.0 | 10.4 | 47 % | 62 % | 7859 |
| Heck, Sitz | 4.1 | 8.0 | 11.6 | 40 % | 57 % | 11741 |
| Räder | 2.5 | 5.7 | 9.6 | 55 % | 71 % | 24493 |

Auf glatten schwarzen Flächen (Tankseiten, Heck, Kühlerverkleidung) liegt die Punktwolke selbst 12–16 mm daneben; dort sind die Silhouetten massgebend.

## Geometrie und Topologie

| Prüfung | Ergebnis | Grenze |
|---|---|---|
| lowest point mm | ok: 0.0 | 0 ±3 |
| closed parts with inverted normals | ok: 0 | – |
| parts with inconsistent face winding | prüfen: 8 Einträge | – |
| parts with open edges | prüfen: 263 | – |
| duplicate parts | ok: 0 | – |
| degenerate triangles (area < 0.001 mm2 or edge < 0.0001 mm) | prüfen: 851 | – |
| objects with non-unit scale | ok: 0 | – |
| missing textures | ok: 0 | – |
| floating components (gap > 1.6 mm) | ok: 0 | – |
| visible floating components | ok: 0 | – |
| z-fighting: coincident parallel faces of different parts | ok: 0 | – |
| interpenetration between modules > 4 mm | ok: 0 | – |
| unintended interpenetrations > 4 mm | ok: 0 | – |
| unintended visible interpenetrations > 4 mm | ok: 0 | – |
| tank symmetry mm (95 %, visible surface) | ok: 0.03 | 1.5 |
| materials known to SPEC | ok: "all" | – |
| web groups present | ok: "all" | – |
| unexpected groups | ok: "none" | – |
| master triangles | ok: 4925815 | 8000000.0 |
| master file MB | ok: 151.0 | – |
| mount points next to the bike | ok: "all" | 12 mm unless stated |
| mount points next to their named part | ok: "all" | 15 mm unless stated |
| stereo cloud to model: median mm | prüfen: [3.55, 7.34, 11.62, 14.28, 0.448, 0.612] | 3 |

## Geschätzte Masse

Diese Werte sind nicht belegt, sondern aus Bildern oder Vergleichsmodellen abgeleitet: front_tyre_outer_diameter_mm = 599.8, rear_tyre_outer_diameter_mm = 629.8, front_axle_diameter_mm = 22, rear_axle_diameter_mm = 28, rear_axle_nut_thread = M24, swingarm_pivot_nut_thread = M18, steering_stem_nut_thread = M28, front_caliper_bolt_thread = M10, rear_disc_bolt_thread = M8, handlebar_clamp_bolt = M8 x 30, exhaust_flange_nut_thread = M8, handlebar_clamp_diameter_mm = 28.6, handlebar_end_diameter_mm = 22.2, handlebar_overall_width_mm = 820, mirror_outer_width_mm = 880, mirror_top_height_mm = 1290, mirror_thread = M10 x 1.25, tft_housing_width_mm = 185, fork_leg_spacing_mm = 207.

## Bekannte Abweichungen und offene Abstimmungen

15 Punkte, laufend gepflegt in `src/OPEN_ITEMS.md`. Erledigte Punkte sind dort als erledigt markiert.

