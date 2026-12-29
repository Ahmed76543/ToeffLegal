Das Modell ersetzt das alte ohne Codeänderung. Für einen genauen Sitz des Zubehörs sind in `toeffcheck/img/studio/accessories.js` diese Zahlen anzupassen. Alle Angaben in mm im Rahmen von `accessories.js`, z positiv = rechts.

| Gruppe | heute in `accessories.js` | am Modell gemessen (Ankerpunkt) |
|---|---|---|
| `tankRing` | Mitte x 774, Höhe 1003–1016, 6 Schrauben auf Radius 50 | Mitte (796.8, 998, 0), Achse (0.074, 0.997, 0), **5** × M5 auf Radius 46.4 bei 0, ±65 und ±130 Grad, Ringdurchmesser 109 (`tank_filler_centre`) |
| `rearSlider` | Beginn z ±139 | Achsenden z +149.6 und −165.5 (`rear_axle_end_*`) |
| `frontSlider` | Beginn z ±115 | Achsenden z ±121 (`front_axle_*`), passt |
| `frameSlider` | (969, 495, ±166) | rechts (981.8, 512.8, 220), links (983.0, 526.4, −186), M12 × 1.25 (`frame_arm_bolt_*`) |
| `crashBar`, Rahmenseite | vorne (955, 492, ±178), hinten (528, 447, ±171) und (554, 536, ±163) | vorne wie `frame_arm_bolt_*`; hinten (548.2, 515.2, ±172) (`frame_rear_upper_bolt_*`) |
| `engineGuard` | rechts (644, 436, 226), links (747, 380, −226) | Kupplungsdeckel (650.2, 454.3, 256), Generatordeckel (762.3, 390.0, −241.6) (`clutch_cover_centre`, `alternator_cover_centre`) |
| `drainPlug` | (788, 211 bis 227, 130 bis 152), Achse zur Seite | (820, 175, −58.5), Achse **nach vorne**, M14 × 1.5: die Schraube sitzt tief an der Vorderseite der Wanne (`oil_drain_plug`) |
| `plate` | Halter ab (−58, 859, ±34) | Schrauben (43.0, 797.2, ±26) und (−20.0, 793.2, ±30), M6 (`plate_holder_bolt*`) |
| `rearSignal` | Beginn z ±122 bis ±129 | (−246, 773, ±73.5), M10 (`rear_signal_*`) |
| `tailLight` | – | Halter (−42, 872, ±40), M5 (`tail_light_mount_*`) |
| `riser` | z ±44 | Klemmschrauben z ±50.5, vorne (1097.8, 1036.6), hinten (1052.5, 1015.5) (`riser_bolt_*`) |
| `screen` | – | Halter (1248.9, 950, ±41.8), M5 (`screen_mount_*`) |
| `chain` | Kettenlinie z −120 | Kettenlinie z −113, Ritzel (621.5, 396), 16 und 45 Zähne (`chain_*`) |
| `exhaust`, Endtopf mit Verbindungsrohr | Anschluss für Rohr 64 | Rohr am Anschluss **79** aussen, Mitte (859.2, 199.6, 13.9) (`exhaust_link_joint`) |
| `mirror` | – | Gewinde (1018.2, 1091.2, 171.4) und (1012.5, 1089.6, −171.6), M10 × 1.25 (`mirror_thread_*`) |
| `passengerPegs` | – | Halterschrauben (311, 642, ±98), Rastenachse (263, 534, ±222) (`passenger_bracket_bolt_*`, `passenger_peg_pivot_*`) |
| `frontSignal` | – | (1127.1, 719.3, ±200.5) (`front_signal_*`) |
| `forkSeal` | – | (1337.3, 497.0, ±105.2), Achse (−0.418, 0.909, 0) (`fork_seal_*`) |
| `sideRack` | – | Heckverkleidung (220.6, 699.5, ±121), M6; Heckrahmen (601, 663, ±110), M10 × 1.25 (`side_rack_*`, `subframe_rail_bolt_*`) |
| `standFoot` | Fuss am Boden | Seitenständer ist eingeklappt wie auf den Pressebildern, Fuss (380, 252, −196) (`stand_foot`) |
| `reservoir` | – | Deckelmitte (1054.5, 1147.3, 133.3), Deckel Ø 59 (`reservoir_cap_centre`) |

`fit.js` (automatisches Einrasten) funktioniert mit dem neuen Modell in allen Gruppen; der Test der Website prüft das.

**Messung aller sichtbaren Zubehörteile** (`scripts/accessory_fit.py`, Bericht `reports/accessory_fit.json`): kleinster Abstand jeder zusammenhängenden Baugruppe zum Motorrad, einmal mit dem alten und einmal mit dem neuen Modell. {{fit}}

Weitere Punkte für Codex:

- **Schattenfleck am Boden:** `contact()` in `viewer.js` malt mit `shade(195,91,13,4,.72)` den Schatten eines ausgeklappten Seitenständers. Bei beiden Modellen ist der Ständer eingeklappt, der Fleck liegt also lose am Boden. Die Zeile entfernen.
- `viewer.js` lädt `./mt09.glb`. Für Telefone kann dort `MT09_2024_MOBILE.glb` geladen werden, zum Beispiel bei `matchMedia('(max-width: 700px)')`. Knoten und Materialien sind gleich.
- Der Farbwähler braucht nur `color_variants.json` (Abschnitt 4), kein weiteres Modell.
- Nach dem Einbau `node tests/studio.mjs` ausführen und Hell- und Dunkelmodus sowie 375 px prüfen.
