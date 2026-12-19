# Passform Studio · Yamaha MT-09 2024

Die erste 3D-Ansicht gilt für die Standardversion der Yamaha MT-09 im Modelljahr 2024. Die übrigen Motorräder verwenden weiterhin ihre bisherigen Ansichten. Der Katalog, die Merkliste, der Vergleich und die bestehenden Shoplinks bleiben erhalten.

## Benutzung

- Die Website aus dem Verzeichnis `toeffcheck/` lokal über HTTP öffnen. Der WebGL-Viewer lädt die Geometrie bei Auswahl der MT-09. Ohne WebGL 2 erscheint das gerenderte Serienbild.
- Scrollen führt durch Gesamtansicht, Cockpit und Auspuff. Die Pfeiltasten im fokussierten Bild drehen das Motorrad. Über das Fadenkreuz erscheinen direkte Kategorielinks. Bei reduzierter Bewegung stehen Kapitelpfeile zur Verfügung.
- Die Zubehörwahl liegt pro Modell im lokalen Browser unter `passform.cart.v1`. Die Schaltfläche zum Ersetzen tauscht eine Variante derselben sichtbaren Einbaugruppe aus. Die Merkliste bleibt separat. Der Warenkorb enthält eine Preisschätzung und führt über die Produktdetails zu bestehenden Shops. Es gibt keine Zahlungsabwicklung.
- Sound bleibt bis zum Einschalten aus. Die sechs Klänge werden synthetisch über Web Audio erstellt. Der kurze Motorimpuls ist eine Klangskizze.
- Der [KI-Teilefinder](../ai/README.md) klassifiziert Wünsche lokal in 20 Kategorien und sucht im ausgewählten Katalog. Die Suche trifft keine Zulassungsentscheidungen.

## Herkunft und Grenzen

Die [technischen Daten von Yamaha](https://cdn2.yamaha-motor.eu/prod/product-assets/2024/MT09/Factsheets/2024-MT09_en.pdf) liefern unter anderem 1 430 mm Radstand, 825 mm Sitzhöhe und die Reifendimensionen. Die Modellierung nutzt abgelesene Umrisse und Proportionen anhand der Yamaha-Studioansichten, insbesondere [rechte Seite](https://cdn2.yamaha-motor.eu/prod/product-assets/2024/MT09/2024-Yamaha-MT09-EU-Icon_Blue-Studio-002-03.jpg), [Vorderseite](https://cdn2.yamaha-motor.eu/prod/product-assets/2024/MT09/2024-Yamaha-MT09-EU-Icon_Blue-Studio-006-03.jpg) und [links](https://cdn2.yamaha-motor.eu/prod/product-assets/2024/MT09/2024-Yamaha-MT09-EU-Icon_Blue-Studio-004-03.jpg). Die externen Studiofotos sind nur interne Referenzen und werden nicht mit der Website ausgeliefert.

Das Blender-Modell ist eine eigene Annäherung. Form, Details, Winkel, Abstände, Material und Farben können abweichen. Der Abstand der modellierten Radachsen beträgt gerundet 1 430 mm. Verifizierte CAD-Daten, ein vermessener Scan sowie Bauteilmasse und Befestigungspunkte fehlen. Die 3D-Ansicht liefert keinen Nachweis von Einbaubarkeit, Freigängigkeit, Lieferumfang oder Zulassung. Vor einer kommerziellen Veröffentlichung die Nutzungsrechte an Marken und Produktdarstellungen sowie die offenen Passformfragen prüfen.

## Quelldateien

- `studio/mt09.blend` enthält das frei bearbeitbare Motorrad, Materialien, Studiolichter und Kamera. Die Datei lässt sich direkt mit Blender 5.3 öffnen.
- `studio/mt09.py` erzeugt den Ausgangszustand in einer frischen Blender-Szene. Das Skript überschreibt beim erneuten Erzeugen die Blender-Datei. Eigene manuelle Anpassungen separat sichern.
- `studio/pack.py` reduziert die Datenmenge mit KHR_mesh_quantization. Positionen bleiben innerhalb von 0,022 mm je Achse gegenüber dem unkomprimierten Export. Diese Präzision bezieht sich ausschliesslich auf die Umwandlung.
- `toeffcheck/img/studio/` enthält das Webmodell, das Vorschaubild, die lokale Three.js-Version r180 mit MIT-Lizenz, die Bedienung und die Darstellungen für Zubehör. Der Lieferumfang enthält nur die benötigten Module. In den Zusatzmodulen sind lokale Importpfade gesetzt.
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

Für ein neues Vorschaubild den transparenten Render `studio/mt09-studio.png` als `toeffcheck/img/studio/poster.webp` exportieren. Der mitgelieferte Stand hat 2040 × 1360 Pixel und WebP-Qualität 91. Die Prüfung in `tests/studio.mjs` lädt die tatsächliche GLB-Datei und testet die Zuordnungen, erzeugte Geometrien und die Rückkehr zum Serienzustand. Sie kann die optische Genauigkeit nicht messen.
