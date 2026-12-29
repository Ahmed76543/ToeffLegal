# Übergabe an Codex: Yamaha MT-09 Standard 2024

Stand: {{date}}. Diese Datei erzeugt `scripts/make_handover.py` aus `scripts/handover_template.md` und den Berichten in `reports/`: Alle Zahlen sind gemessen, keine ist von Hand eingetragen.

Alles liegt in `studio/opus/`. Website-Dateien, das bisherige `toeffcheck/img/studio/mt09.glb` und die Arbeiten von Codex sind unverändert. Nichts ist veröffentlicht, nichts ist committet (`studio/opus/` ist nicht in Git).

## 1. Das Wichtigste

- **Direkt einsetzbar:** `delivery/models/MT09_2024_HIGH.glb` ersetzt `toeffcheck/img/studio/mt09.glb`. Knoten, Gruppen und die Materialnamen, die `viewer.js` anspricht, sind gleich geblieben. Der Zubehörtest der Website läuft damit fehlerfrei: {{site_high}}.
- **Farben:** Eine Geometrie, drei Farben. `delivery/data/color_variants.json` enthält nur die Materialwerte, die sich ändern (Abschnitt 4).
- **Bilder:** Studio Weiss, Studio Grau und eine 360-Grad-Testserie liegen in `delivery/renders/` (Abschnitt 5).
- **Nötige Anpassungen an der Website:** Abschnitt 6. Ohne sie funktioniert das Modell auch, einzelne Zubehörteile sitzen dann einige Millimeter neben der neuen Geometrie.

## 2. Dateien

| Datei in `delivery/models/` | Zweck | Grösse | Dreiecke | Draw Calls | Materialien |
|---|---|---:|---:|---:|---:|
{{levels}}

`HIGH` ist die Stufe für die Website, `ULTRA` für grosse Bildschirme und Nahansichten, `MOBILE` für Telefone. Alle drei haben dieselben Knotennamen; das Zubehör funktioniert in jeder Stufe gleich.

Vollständigkeit: So viel von dem, was am MASTER aus 36 Richtungen sichtbar ist, zeigt auch das Webmodell an derselben Stelle: {{coverage}} (`scripts/web_coverage.py`). Der Rest ist vor allem die Tiefe der Kühlerlamellen, die im Webmodell eine Fläche hinter den echten Rohren sind.

Glanz: Auf vereinfachten Lackflächen sieht man Facetten, wenn die Flächenrichtung nicht stimmt. Abweichung zum MASTER auf den sichtbaren Lackflächen: {{gloss}}.

Die Oberflächen sind einseitig (`doubleSided` nur bei Glas und Rauchglas). Die Prüfung stellt sicher, dass jedes sichtbare Teil nach aussen zeigt.

Gemessene Ladezeit und Darstellung: {{viewer}}

## 3. Knoten, Gruppen, Materialien

- Web-Knoten heissen `<gruppe>__<material>`, zum Beispiel `stock_exhaust__stainless`. `accessories.js` trennt am doppelten Unterstrich.
- Gruppen: `chassis, swingarm, cp3, fork, tank, tail, head, controls, frontWheel, rearWheel, frontAxle, rearAxle` und die `stock_`-Gruppen. Neu gegenüber dem alten Modell ist `stock_frontDisc`.
- Von `viewer.js` angesprochen und unverändert: `graphite` (Lack), `fairing`, `rim`, `stripe`, `lcd`, `lens`.
- Neue Materialnamen: `cowl` (Scheinwerferverkleidung), `plastic` (tiefschwarzer genarbter Kunststoff), `zinc` (helle Flanschschrauben), `titan` (Hebel, Armaturen), `optic` und `reflector` (Lichteinheiten), `model_print` (Schriftzug am Tank), `lettering`, `sidewall`. `viewer.js` braucht dafür keine Änderung; wer die feine Oberflächenstruktur auch dort will, ergänzt die Tabelle `surfaces`.
- Vollständige Liste: `delivery/materials/materials.json`, Bauteile: `delivery/data/components.json`.

## 4. Farbvarianten

`delivery/data/color_variants.json`, je Farbe eine Liste von Materialien mit linearen Werten. Midnight Cyan entspricht dem GLB.

```js
const V=await (await fetch('./color_variants.json')).json()
function setColour(root,id){
  root.traverse(o=>{
    const v=o.isMesh&&V.variants[id].materials[o.material.name]
    if(!v)return
    const m=o.material
    m.color.setRGB(...v.baseColorFactor.slice(0,3),LinearSRGBColorSpace)
    m.metalness=v.metallicFactor;m.roughness=v.roughnessFactor
    if('clearcoat'in m){m.clearcoat=v.clearcoatFactor;m.clearcoatRoughness=v.clearcoatRoughnessFactor}
  })
}
```

`viewer.js` dunkelt `rim` und `stripe` beim Laden um den Faktor 0.83 ab und setzt den Klarlack von `graphite` selbst. Beim Umfärben denselben Faktor wieder anwenden, sonst wirken Felgen und Dekor heller als vorher. Kein zweites GLB laden: Speicher und Ladezeit bleiben gleich.

Die Materialwerte sind im unveränderten `viewer.js` abgestimmt: Dort leuchtet ein anderes Licht als im Bilderstudio. Gemessen in 8 Blickrichtungen weicht die mittlere Helligkeit je Material um so viele Stufen (CIE L*, nach Fläche gewichtet) von den Pressebildern ab: {{look}}. Wer Licht, Belichtung oder die Zeilen zu `graphite`, `rim`, `stripe`, `lcd` in `viewer.js` ändert, stimmt neu ab: `scripts/viewer_look.py`.

Die Farbtöne sind an den Yamaha-Pressebildern gemessen, es gibt keine Lackcodes. `Cyan Storm` ist die Farbe des Modelljahrs 2022; die MT-09 Standard 2024 heisst in Europa Midnight Cyan, Icon Blue und Tech Black.

## 5. Bilder und 360-Grad-Serie

- `renders/white/` (reinweisser Hintergrund, für Shop und Teilekatalog) und `renders/grey/` (neutrales Grau, für den Konfigurator; schwarze Teile behalten Zeichnung). Dateiname `MT09_2024_<farbe>_<ansicht>_<stil>_<grösse>.png`; Ansichten `front_right, front_left, side_right, side_left, rear_right, rear_left`.
- `renders/360/<farbe>_white/MT09_2024_<farbe>_<winkel>.png` und verkleinerte WebP-Bilder in `renders/360_web/`. Winkel 0 = von vorne, 90 = rechte Seite, 180 = von hinten, 270 = linke Seite. Kamera, Brennweite, Licht und Standort sind in allen Bildern gleich, jedes Bild ist einzeln gerendert (keine Zwischenbilder, keine Bewegungsunschärfe). Einstellungen: `series.json` im jeweiligen Ordner.
- Umfang jetzt: {{turntable}}
- Die volle Serie (360 Bilder je Farbe) ist vorbereitet und wird mit diesem Befehl fortgesetzt; er überspringt fertige Bilder und lässt sich jederzeit abbrechen:

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --disable-autoexec --python-exit-code 1 -P C:\Töfflegal\studio\opus\turntable.py -- --colours midnight_cyan,icon_blue,tech_black --step 1 --minutes 240
```

## 6. Was an der Website anzupassen ist

{{website}}

Grundlage: `delivery/data/mount_points.json` ({{mounts}} Ankerpunkte, je mit Position im Fahrzeugrahmen, im Webrahmen und im Rahmen von `accessories.js`, Achse, Gewinde und Toleranz) und `delivery/data/accessories/compatibility.json` (41 Gruppen).

Umrechnung: `accessories.js` rechnet in mm ab der Hinterachse, also x = Fahrzeug-x + 715. Webrahmen: Meter, +X vorne, +Y oben, +Z rechts, Ursprung am Boden zwischen den Achsen.

### Geänderte Ankerpunkte (gegenüber dem Stand vom 21.12.)

| Bereich | Ankerpunkte |
|---|---|
| Tank | `tank_filler_centre` (81.8, 998, 0), Achse (0.074, 0.997, 0), 5 × M5 auf Radius 46.4 mm bei 0, ±65 und ±130 Grad, Ring Ø 109 mm; `tank_top_centre` x −40; `wing_*_front_screw` |
| Lenker | `lever_pivot_right/left`, `mirror_thread_right/left`, `reservoir_cap_centre`, `handlebar_end_*` |
| Vorderrad | Kotflügelschrauben z ±109.6; Bremsscheibe Lochkreis 150 mm; Radialaugen (619.7, 373.3, ±95) und (597.5, 275.7, ±95) |
| Rahmen und Motor | `frame_*` samt linkem Schwingenbolzen (268, 526.4, −186), `engine_bracket_bolt_*`, `oil_drain_plug` (105, 175, −58.5), Achse nach vorne, `alternator_*`, `clutch_*`, `sprocket_*` |
| Heck | `plate_center`, `plate_slot_*`, `rear_signal_*`, `tail_light_mount_*` (−757, 872, ±40), `pillion_seat_lock` (−516.8, 898.7, 0), `rider_seat_front_hook` (−175.6, 717, 0), `subframe_strut_bolt_*`, `passenger_peg_pivot_*` |
| Fahrwerk | `shock_eye_*`, `link_*`, `rear_axle_end_*` (Toleranz 14 mm, hohle Achse) |
| Auspuff | `exhaust_link_joint` (144.2, 199.6, 13.9): Rohr dort **OD 79 mm** (bisher 64 mm angenommen), `exhaust_hanger`, `exhaust_outlet_*` |

Das Feld `tolerance_mm` nennt den erlaubten Abstand eines Ankerpunkts zur Oberfläche, zum Beispiel bei Punkten auf einer Rohrachse.

## 7. Prüfergebnisse

Automatische Prüfung vom {{validated}}, Messverfahren und Referenzmasken unverändert:

{{quality}}

Umriss je Ansicht, Restfehler und alle Einzelbefunde: `delivery/validation/`. Die offenen Punkte stehen in `geometry_errors.json`.

## 8. Selbstprüfung

{{review}}

## 9. Quellen und Lizenzen

- Yamaha-Pressebilder, Detailfotos und Zeichnungen sind **nur interne Vergleichsbilder**. Sie liegen in `references/`, sind nicht im Lieferordner und dürfen nicht veröffentlicht werden. Keine Textur stammt aus einem Foto.
- Texturen sind selbst erzeugt; zwei HDRI-Umgebungen stammen von Poly Haven (CC0). Einzelheiten: `reports/sources.md`.
- Das Modell zeigt Marken- und Modellschriftzüge von Yamaha. Ob sie auf der Website gezeigt werden, entscheidet der Inhaber.

## 10. Reproduktion

`README.md` beschreibt jeden Schritt. Der Lieferordner lässt sich vollständig aus `studio/opus/` neu erzeugen; `python -I scripts/make_delivery.py --check` vergleicht ihn mit `manifest.json` (Grösse und SHA-256 jeder Datei).
