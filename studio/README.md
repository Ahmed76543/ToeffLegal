# Passform Studio · Yamaha MT-09 2024

Die erste 3D-Ansicht gilt für die Standardversion der Yamaha MT-09 im Modelljahr 2024. Die übrigen Motorräder verwenden weiterhin ihre bisherigen Ansichten. Der Katalog, die Merkliste, der Vergleich und die bestehenden Shoplinks bleiben erhalten.

## Benutzung

- Beim Start zeigt die Garage die [Originalaufnahme von Chanokchon](https://commons.wikimedia.org/wiki/File:2024_Yamaha_MT-09.jpg) mit einer handgezeichneten Freistellmaske. Foto und Maske stehen unter [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Bildnachweis und weitere Hinweise liegen in [FOTO.md](FOTO.md).
- Die Umschaltung «3D-Ansicht» und die Auswahl von Zubehör laden das Modell in der Farbvariante Cyan Storm. Die erste Ansicht, die Detailausschnitte im Fotomodus und die Katalogsuche funktionieren auch ohne WebGL 2.
- Für den Browserbetrieb die Website aus dem Verzeichnis `toeffcheck/` über HTTP öffnen. Mit der Maus oder den Pfeiltasten im fokussierten 3D-Bild lässt sich das Motorrad drehen. Das Fadenkreuz öffnet Kategorielinks. In der Gesamtansicht führt Scrollen über das Cockpit zum Antrieb. Die drei Schaltflächen unter der Anleitung wählen die Position direkt. Bei weniger als 665 Pixeln Fensterhöhe oder reduzierter Bewegung entfällt die Kamerafahrt.
- Die neue Oberfläche liegt in `toeffcheck/img/atelier/`. Die 20 Kategoriezeichnungen ersetzen fehlende Produktfotos und sind entsprechend beschriftet. Die Katalogverknüpfung aus einem Ratgeber verwendet `index.html#teile=modell-slug/kategorie`. Für die generierten Seiten sind `tools/build_seo.py` und `img/atelier/editorial.css` massgebend.
- Die Zubehörwahl liegt pro Modell im lokalen Browser unter `passform.cart.v1`. Die Schaltfläche zum Ersetzen tauscht eine Variante derselben sichtbaren Einbaugruppe aus. Die Merkliste bleibt separat. Der Warenkorb enthält eine Preisschätzung und führt über die Produktdetails zu bestehenden Shops. Es gibt keine Zahlungsabwicklung.
- Sound bleibt bis zum Einschalten aus. Die MT-09-Vorbeifahrt wurde 2018 veröffentlicht und zeigt eine frühere Generation. Die Bediengeräusche stammen aus gesonderten Aufnahmen. [Herkunft und Bearbeitung](TON.md).
- Der [KI-Teilefinder](../ai/README.md) klassifiziert Wünsche lokal in 20 Kategorien und sucht im ausgewählten Katalog. Die Suche trifft keine Zulassungsentscheidungen.

## Darstellung im Browser

`index.html#mt09-3d` öffnet die MT-09 direkt in der interaktiven Ansicht. Die Startseite ohne diesen Zusatz beginnt mit der realen Aufnahme. Die Studioausleuchtung nutzt [Studio Small 09 von Sergej Majboroda](https://polyhaven.com/a/studio_small_09) unter CC0. Die originale 1K-HDR-Datei liegt neben der GLB-Datei und ist für den Blender-Stand zusätzlich in die .blend-Datei eingebettet. Der WebGL-Viewer lädt das Studio erst beim Umschalten. Die Lichtflächen aus dem bisherigen Viewer stehen als Ersatz bei Ladefehlern zur Verfügung.

Der WebGL-Viewer verwendet Kontaktschatten, berechnete Schatten der aktuellen Teile, eine materialabhängige Feinstruktur und eine reduzierte Auflösung während der Bewegung. Blender berechnet die Lichtwege für ein Standbild mit Cycles. Die Darstellung beider Verfahren kann sich unterscheiden.

## Herkunft und Grenzen

Die [technischen Daten von Yamaha](https://cdn2.yamaha-motor.eu/prod/product-assets/2024/MT09/Factsheets/2024-MT09_en.pdf) liefern unter anderem 1 430 mm Radstand, 825 mm Sitzhöhe und die Reifendimensionen. Die Modellierung nutzt abgelesene Umrisse und Proportionen anhand der Yamaha-Studioansichten, insbesondere [rechte Seite](https://cdn2.yamaha-motor.eu/prod/product-assets/2024/MT09/2024-Yamaha-MT09-EU-Icon_Blue-Studio-002-03.jpg), [Vorderseite](https://cdn2.yamaha-motor.eu/prod/product-assets/2024/MT09/2024-Yamaha-MT09-EU-Icon_Blue-Studio-006-03.jpg) und [links](https://cdn2.yamaha-motor.eu/prod/product-assets/2024/MT09/2024-Yamaha-MT09-EU-Icon_Blue-Studio-004-03.jpg). Die externen Studiofotos sind nur interne Referenzen und werden nicht mit der Website ausgeliefert.

Das Blender-Modell ist eine eigene Annäherung. Form, Details, Winkel, Abstände, Material und Farben können abweichen. Der Abstand der modellierten Radachsen beträgt gerundet 1 430 mm. Verifizierte CAD-Daten, ein vermessener Scan sowie Bauteilmasse und Befestigungspunkte fehlen. Die 3D-Ansicht liefert keinen Nachweis von Einbaubarkeit, Freigängigkeit, Lieferumfang oder Zulassung. Vor einer kommerziellen Veröffentlichung die Nutzungsrechte an Marken und Produktdarstellungen sowie die offenen Passformfragen prüfen.

## Quelldateien

- `studio/mt09.blend` enthält das frei bearbeitbare Motorrad, Materialien, Studiolichter und Kamera. Die Datei lässt sich direkt mit Blender 5.3 öffnen.
- `studio/mt09.py` erzeugt den Ausgangszustand in einer frischen Blender-Szene. Das Skript überschreibt beim erneuten Erzeugen die Blender-Datei. Eigene manuelle Anpassungen separat sichern.
- `studio/pack.py` reduziert die Datenmenge mit KHR_mesh_quantization. Positionen bleiben innerhalb von 0,022 mm je Achse gegenüber dem unkomprimierten Export. Diese Präzision bezieht sich ausschliesslich auf die Umwandlung.
- `toeffcheck/img/studio/` enthält das Webmodell, die lokale Three.js-Version r180 mit MIT-Lizenz, das 3D-Bedienmodul und die Darstellungen für Zubehör. Der Lieferumfang enthält nur die benötigten Module. In den Zusatzmodulen sind lokale Importpfade gesetzt.
- `fit.js` ordnet jedem Artikel über denselben Schlüssel wie die Merkliste die 3D-Eigenschaften zu. Bei neuen Artikeln, Titel- oder URL-Änderungen den Schlüssel und die Zuordnung prüfen. Die [Quellennotizen](TEILE.md) beschreiben den Katalogstand. Acht Fälle mit abweichenden Fahrzeugen oder Baujahren sind in der Vorschau gekennzeichnet und bei den KI-Treffern ausgefiltert.
- `accessories.js` erzeugt das Zubehör im Browser. Alle geometrischen Formen sind exemplarisch. In 41 Gruppen gibt es 115 sichtbare Varianten, 18 weitere Einträge erhalten einen Hinweis. Gruppen mit Namen `stock_<slot>__<Material>` lassen sich beim Teilewechsel ausblenden. In der Webansicht liegt der Ursprung auf dem Boden zwischen den Achsen. Die positive X-Achse zeigt nach vorne, Y nach oben und Z zur rechten Fahrzeugseite.

## Reproduktion

Für einen regulären Website-Build genügt die bestehende Anleitung in `ENTWICKLUNG.md`. Das 3D-Modell und die Suchgewichte sind bereits enthalten. Für einen neuen Blender-Export in einer Arbeitskopie können unter Windows diese Befehle aus dem Projektordner verwendet werden.

```powershell
$Blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
$Python = Join-Path $env:LOCALAPPDATA 'Python\pythoncore-3.14-64\python.exe'
& $Blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P studio/mt09.py -- --render
& $Python -I -B -X utf8 studio/pack.py
node tests/studio.mjs
node ai/evaluate.mjs
node ai/contracts.mjs
& $Python -I -B -X utf8 scripts/build.py --check
```

Das bisherige WebP-Rendering ist archiviert. Das Hauptfoto wird unabhängig vom Blender-Export geladen. Die Prüfung in `tests/studio.mjs` lädt die tatsächliche GLB-Datei und testet die Zuordnungen, erzeugte Geometrien und die Rückkehr zum Serienzustand. Sie kann die optische Genauigkeit nicht messen.
