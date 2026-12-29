# Wiedereinstieg MT-09 (23.12.2026, nachts)

Kurzfassung für die nächste Sitzung. Ausführlich: `README.md` (Ablauf), `src/DEV_GUIDE.md` (Werkzeuge und Erfahrungen), `src/OPEN_ITEMS.md` (offene Punkte), `HANDOVER_TO_CODEX.md` (Übergabe).

## Stand

- Modell: alle zwölf Module gebaut, letzter Prüfzyklus in `reports/cycle.log`, Zahlen in `reports/quality.md`, Verlauf in `reports/history/`.
- Neu vermessen am Abend des 22.12.: Krümmerbogen, Sammler, Ölwanne mit Ablassschraube, Radlaufschutz, Schlauchbogen und Ölkühlerrohre, Scheinwerferkante, Display, Bremsflüssigkeitsbehälter, Spiegel, Soziussitz, Heckstrebe, Gepäckhaken.
- Die Reihenfolge danach: `scripts/deliver.sh models`, `scripts/deliver.sh pictures`, Messung im Viewer (`scripts/viewer_bench.py`), `scripts/deliver.sh finish`.

## Offen bis zur Lieferung (23.12., 02:15)

Zwei Ketten laufen im Hintergrund:

- **Modell und Exporte:** alle Module neu bauen (`reports/prebuild.log`), Qualitätszyklus (`reports/cycle.log`), Geometriepuffer (`reports/gbuffer.log`), dann `scripts/deliver.sh models` (`reports/deliver_models.log`). Verlauf in `reports/round4.log`. Fertig bei `models: … s, ok`.
- **Bilder:** warten auf den neuen MASTER und rendern dann alle Studiobilder, die 360-Grad-Testserie und die WebP-Bilder neu (`reports/deliver_pictures.log`, etwa 2,5 Stunden, fertig bei `pictures: … s, ok`).

Bricht etwas ab: `python -I scripts/prebuild.py --all`, `bash scripts/cycle.sh "Text"`, `blender -b --factory-startup -P src/gbuffer.py --`, `bash scripts/deliver.sh models`, `bash scripts/deliver.sh pictures`. Fertige Bilder werden übersprungen.

Danach, in dieser Reihenfolge:

1. Prüfen: `visible parts that face inward` in `reports/validate.log` ist 0; `reports/web_coverage.log` nennt keine fehlenden Teile ausser den Kühlerlamellen; `site_test` und `glb_check` in Ordnung.
2. Farben im Viewer abstimmen (Ablauf im Kopf von `scripts/viewer_look.py`): Server `python -I scripts/viewer_bench.py`, `prepare`, Seite öffnen, `fit`, Seite öffnen, `report`. Dann in die fertigen Dateien schreiben: `python -I pack_glb.py --retune models/MT09_2024_WEB.glb models/MT09_2024_WEB_MOBILE.glb models/MT09_2024_WEB_ULTRA.glb`, und die Farbdaten ausgeben: `blender -b --factory-startup -P src/variants.py -- --json`.
3. Viewer messen, ohne dass Blender rechnet: `http://127.0.0.1:8123/bench.html?glb=MT09_2024_WEB.glb&save=1&run=1&queue=MT09_2024_WEB_MOBILE.glb:1,MT09_2024_WEB_ULTRA.glb:1,ALT.glb:1,MT09_2024_WEB.glb:2,MT09_2024_WEB_MOBILE.glb:2,MT09_2024_WEB_ULTRA.glb:2,ALT.glb:2`, danach `python -I scripts/viewer_bench.py --report`. Der Server kopiert die Modelle beim Start, also nach dem Umschreiben neu starten.
4. `scripts/site_test.py` für alle drei Dateien wiederholen, `python -I quality.py --label "Lieferstand" --keep`, `bash scripts/deliver.sh finish`.
5. Die neuen Bilder ansehen (Übersicht je Farbe und Stil), besonders flache Metallteile: Dort waren vorher fächerförmige Schatten.
6. Dem Inhaber sagen: `C:\renders` (zwei Rohbilder aus einem Pfadfehler) kann er löschen; die volle 360-Grad-Serie (1080 Bilder, etwa 31 Stunden) ist vorbereitet, aber nicht gerendert.

Neu seit 22 Uhr:

- Der Export verlor sichtbare Teile, weil er verdeckte Flächen nur an den Eckpunkten prüfte (`src/webmesh.py`, Prüfung: `scripts/web_coverage.py`).
- Kühlerfläche, linkes Reifenband und linker Felgenaufkleber zeigten nach innen und waren im Viewer unsichtbar (`src/kit.py`, `src/cooling.py`, Prüfung in `validate.py`).
- Lackflächen bekommen ihre Dreiecke nach den sichtbaren Stellen (`src/seen.py`), gleiche Punkte werden einmal gespeichert (`pack_glb.tidy`).
- Die Materialwerte der Web-Stufen sind im echten Viewer abgestimmt (`data/web_look.json`).
- Schattierung: Die Flächenrichtung wird jetzt im Innern jedes Dreiecks gemessen (`src/shade.py`), im MASTER und in den Web-Stufen. Flache Teile sind sauber, der Lack braucht weniger Dreiecke. Am Testausschnitt sank die Abweichung auf dem Lack von 3.7 auf 1.6 Grad (80 % der Fläche).
- Kopien zum Vergleichen: `.bench/MASTER_2101.blend`, `.bench/MASTER_0148.blend` (vor der neuen Schattierung), `.bench/HIGH_0006.glb`. Nach der Lieferung löschen.

## Befehle (Git Bash, im Ordner studio/opus)

```
bash scripts/cycle.sh "Text"          # Module bauen, zusammensetzen, prüfen, vergleichen (8 bis 14 min)
bash scripts/deliver.sh models        # Exporte MOBILE, HIGH, ULTRA, GLB-Prüfung, Zubehörtests (etwa 30 min)
bash scripts/deliver.sh pictures      # Farbdaten, Studiobilder, 360-Grad-Testserie, WebP (1 bis 2 h, fortsetzbar)
bash scripts/deliver.sh finish        # Übergabedokument, Lieferordner, Prüfung
```

`models` und `pictures` dürfen gleichzeitig laufen. Fertige Bilder, die neuer sind als der MASTER, werden übersprungen. Protokolle liegen in `reports/*.log`.

## Regeln, die weiter gelten

- Nur in `studio/opus/` arbeiten, keine Website-Dateien ändern, nichts veröffentlichen, nichts committen.
- Yamaha-Bilder sind nur interne Referenz und kommen nie in den Lieferordner.
- Masken, Kamera und Messverfahren bleiben unverändert. `scripts/mask_ceiling.py` misst, wie hoch die Umriss-Übereinstimmung mit diesem Verfahren überhaupt werden kann.
- Knoten-, Material- und Gruppennamen bleiben. Nach jedem Export `scripts/site_test.py` ausführen.
