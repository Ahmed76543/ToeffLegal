# Offene Abstimmungen zwischen den Modulen (Stand 21.12.2026, aus den Agentenberichten)

| Nr | Betrifft | Punkt | Zuständig |
|---|---|---|---|
| 1 | cooling | Wasserpumpen-Einlass jetzt gemessen: Stutzenende (212, 451, −213), Richtung (1, 0, 0), aussen Ø 27. `PUMP_IN` in cooling.py noch alt (195, 410, −172) | cooling |
| 2 | chassis | Motorhalteschrauben (rechts u. a. bei (264.6, 513.1, 218.2)) und Halteplatte Kopf–Rahmen (Schrauben bei (73–131, 639–661, 170–180)) fehlen, danach frameSlider-Punkte | chassis |
| 3 | chassis | Schaltpedal, Schaltstange mit Quickshifter fehlen | chassis |
| 4 | cooling | Kühlmittel-Ausgleichsbehälter vorn rechts, Kühlwasserschläuche zum Ölkühler fehlen | cooling |
| 5 | engine | Ritzelmitte vorne als K.mount (slot chain) fehlt | engine |
| 6 | wheels / suspension | Achsdistanzhülsen an die Innenflächen von Gabelfüssen und Schwinge anpassen (z-Werte von suspension) | wheels |
| 7 | brakes / suspension | Bremsleitung am Gabelfuss und Verteiler (455, 665, 0) abgleichen | brakes |
| 8 | exhaust | Krümmerflansche (245.5, 518.0, z 87/0/−87), Richtung (0.639, −0.769, 0) sind geschätzt, ±10 mm; Bosse am Kopf passen | exhaust |
| 9 | materials | `sidewall` heller/glänzender, damit die Reifenschrift sichtbar ist | materials |
| 10 | cockpit / lighting | Lichtbild vorne entspricht noch nicht dem Original (zwei eckige Projektoren im Modell), Maske ±5 mm, Finnen 5–8 mm zu tief | lighting |
| 11 | tail | Kennzeichenhalter: Flügel und Klappe unter dem Rücklicht fehlen (bis 30 mm), Rücklichtabdeckung 5–10 mm zu breit | tail |
| 12 | cooling / bodywork | Seitliche Kühlerabdeckungen (cooling) und seitliche Einlassabdeckungen (bodywork, sideWing) auf Doppelungen prüfen | beide |
| 13 | engine | Abschliessender Volllauf ohne --only | engine |
| 14 | chassis | Lenkkopfrohr: HEAD_A (506.2, 690) ragt 70 mm in die untere Gabelbrücke, Rohr muss oberhalb y ≈ 765 (an der Gabelachse) enden | chassis |
| 15 | chassis | Geschätzter Querträger (−215, 578, r 21) schneidet die Feder des Federbeins bei y 585–620 | chassis |
| 16 | bodywork | Kotflügelstreben bei z ±79.5, gemessene Kotflügelschrauben aussen am Gabelfuss bei z ±124.7, Augen (689.2, 474.5) und (708.3, 423.3), Fläche z ±119 | bodywork |
| 17 | brakes | Sattelaugen bei 143.5° und 196° prüfen; untere Radiallasche (567.5, 241) ist unter dem Sattel als Steg sichtbar | brakes |
| 18 | materials | Rundreflektor `amber` an der Gabel rendert schwarz | materials |
| 19 | suspension | Neuer Ankerpunkt-Slot `frontCaliper`, nicht in accessories.js: in der Übergabe erwähnen | Übergabe |
| 20 | engine / suspension | Ritzelmitte aus Kette (−109.1, 392, −113) liegt 3 mm neben der Deckelmitte im Motor | engine |
| 21 | suspension | Feinabgleich Gabelbrücken, Schwingen-Draufsicht, Kettenschutz gegen Bild 14 und 32; Hugger ±10 mm | suspension |
| 22 | tail / chassis | tail.py importiert RAIL und STRUT aus chassis.py (subframe_sdf, Querschnitte abgeschrieben): bei Änderungen am Heckrahmen nachziehen. side_strip beult sich bei x ≈ −645 bis 21 mm aus | tail, chassis |
| 23 | Validierung | Stereo-Punktwolke liegt auf glattem schwarzem Kunststoff 12–16 mm daneben (Heck-Agent), an Texturen und Kanten ~1 mm: Punktwolken-Abstände dort nicht als Modellfehler werten | Bericht |
| 24 | tail / bodywork | Spalt unter der Tank-/Sitzecke (x −150…−120, y 730–760) in Bild 5, Referenz geschlossen | bodywork, chassis |
| 25 | tail | Rücklichtabdeckung 5–10 mm zu breit (Bild 14), Unterseite vorne grob (Bild 11), Sitzbreiten gegen Bild 2/8/11 | tail |
| 26 | Website | Achs-Slider hinten: accessories.js setzt z ±157, Modell-Aussenflächen rechts z +147.1 (Mutter, Gewindeende 153.2), links z −150.5 (Achskopf). Mutter rechts, Kopf links (Bild 5). Vorne: Achskopf links bei z −124.3 | Codex |
| 27 | suspension / wheels | Gabelfuss aussen geschlossen (Bohrung bis z ±125, Hülse bis ±129.7): Vorderachs-Kopf 4.9 mm im Fuss; Laschen LUG_UP/LUG_LO an die neuen Sattel-Anlageflächen (621.9, 368.1) / (603.6, 269.8) verlegen; Schwingenenden um die Achse fehlen, Kettenspanner schweben | suspension |
| 28 | wheels / brakes | Erledigt: Achsen, Distanzhülsen, Sattelumriss (≤ 3 mm in Bild 5), Radialaugen 100 mm (geschätzt ±8), Belagstift, Leitungen, Verteiler (452, 688, 0). Neue Ankerpunkte front_axle_head, rear_axle_end_*, front_caliper_*_ear_* | – |
| 29 | bodywork | Erledigt: Frontkotflügel neu (Krone ±2 mm, Spitze < 1 mm, Reifenabstand ≥ 14.9 mm), Tank-Oberseite nach Bild 5, Spalt unter Tank-/Sitzecke geschlossen, Gabelbrücken-Kollision 0, Winding stark reduziert, Punkt 12 ohne Doppelung | – |
| 30 | chassis / bodywork | Rahmen steckt im Tank bei x 212–340, y 795–844, |z| 140–212 (tank.body 20 mm, fin 25.6, wing 11.8, front_panel 7.7); Stelle in der Referenz verdeckt | chassis, sonst Tank innen freischneiden |
| 31 | cockpit | Zündschloss auf die Deckelfläche gesetzt (y 1004.5, geschätzt), Zylinder 12 mm im Tank (gewollt, Bohrung im Deckel nicht modelliert) | – |
| 32 | chassis / suspension | Erledigt: Schwingenplatte folgt dem Kupplungsdeckel, Halteplatten nach Wolke, Lenkkopfrohr mit Bohrung, Querträger (−82, 652) geschätzt, Rasten frei, Heckrahmen ab x −450 verjüngt (geschätzt), Gabelfuss plan z ±121/±78 mit Radiallaschen, Schwingenenden bis x −750, Kette 110 Glieder (passt zu dimensions.json), Ritzel (−93.5, 396). Doppelter hinterer Hauptbremszylinder in chassis entfernt. Neue Ankerpunkte engine_bracket_bolt_* (frameSlider) | – |
| 33 | brakes / engine / cooling / tail / bodywork | Restkollisionen: rear_master in Schwinge, Kurbelgehäuse ↔ Ritzel 12.2 und ↔ Rahmenplatte 7.6, Regler ↔ Gabelbrücke 8.3, tail mit chassis.subframe_sdf(), Tank innen um den Rahmen freischneiden | in Arbeit |
| 34 | chassis / suspension | Nicht gemacht: Punkt 21 (Gabelbrücken ±5 mm, Schwinge in Draufsicht, Kettenschutz, Hugger); verdeckte Kleinkontakte 4–8 mm (Raste/Federrückholer, pass_bracket, Seitenständer, Schaltpedal, Kettenglieder am Drehpunkt) | später |
| 35 | brakes / engine / cooling / tail / bodywork | Erledigt (Punkt 33): Hauptbremszylinder aussen an der Schwinge hinter dem Fersenschutz, Sattelkörper frei, Ritzelkammer r 49.5, Gehäuse hinter der Rahmenplatte, Regler (444, 657, 68), tail nutzt chassis.subframe_sdf(), Tank innen um den Rahmen freigeschnitten (Aussenfläche ≤ 0.36 mm verändert) | – |
| 36 | suspension / chassis / tail / brakes / cooling | Rest laut Agent: swingarm.cover_R doppelt zu heel_guard_R (entfernen?), brake_pedal_arm auf z ≈ 177, harness_rear_R ↔ reservoir_cap 5.1, rear_caliper.bracket ↔ rear.collarR 5.1, under_tray-Schrauben e5 ↔ subframe 10.7, side_panel ↔ subframe 4.6, rider_seat ↔ tank.body 9.3, liner_airbox ↔ tank.body 6.3, signal_holder ↔ signal_stalk 5.6 (Befestigung?), hose_left.clamp1 ↔ water_pump 4.4 | nächste Runde |
| 37 | alle | Sichtbare Mängel aus dem Bildvergleich vom 22.12., 03:22 (Maske, Tagfahrlicht, Display, Kühlerverkleidung, Kotflügel, Scheibenträger/Nabenstern, Motor, Rahmen, Schwinge, Lack, Studio): Liste mit Bildstellen in `HANDOVER_NEW_CHAT.md`, Abschnitt 4 | offen |
