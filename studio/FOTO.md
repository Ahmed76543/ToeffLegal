# Foto der MT-09 und Freistellung

[2024 Yamaha MT-09](https://commons.wikimedia.org/wiki/File:2024_Yamaha_MT-09.jpg) von [Chanokchon](https://commons.wikimedia.org/wiki/User:Chanokchon), 19. Juli 2024. [Unverändertes Original](https://upload.wikimedia.org/wikipedia/commons/9/9d/2024_Yamaha_MT-09.jpg), 4 032 × 3 024 Pixel. Foto, Freistellung und Ausschnitte stehen unter [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

Für das archivierte Foto gibt es eine handgezeichnete SVG-Maske. Einzelne Zwischenräume an Speichen, Leitungen und Kette sind angenähert. Die Garage verwendet inzwischen die Studioaufnahmen von Yamaha. Die Fotodatei `toeffcheck/img/atelier/mt09.jpg` enthält unveränderte Originalpixel. Die Maske ist separat in `mt09-mask.svg` gespeichert.

Das Foto belegt eine Ansicht eines realen Motorrads. Es bestätigt keine bestimmten Schweizer Ausstattungsmerkmale und enthält keine Bilddaten der Rückseite. Beim Umschalten auf 3D zeigt die Garage das separate, vereinfachte Blender-Modell. Die Namensnennung impliziert keine Empfehlung durch den Fotografen.

Die Beschriftung am Foto und der Hinweis im Footer rufen die Quelle und die Lizenz auf. Bei einem Ladefehler überspringt die Garage das Bild. Wenn keine Aufnahme verfügbar ist, erscheint ein Hinweis.

## Modellgalerien in der lokalen Vorschau

Die Studioaufnahmen werden als externe Bilder ohne Referrer geladen. Die Modellansichten verwenden `images5.1000ps.net`, `www.honda.co.uk`, `www.totalmotorcycle.com`, `i0.wp.com` und `cdn2.yamaha-motor.eu`. Die Bilder von [Yamaha](https://www.yamaha-motor.eu/ch/de/motorcycles/hyper-naked/pdp/mt-09-2024/) sind nach Lackierung, Modelljahr und Blickwinkel gruppiert. Die interaktive Drehansicht ist eine Fotoserie. Das separate 3D-Modell behält seine eigene Lackierung.

`paint.js` enthält die offiziellen Yamaha-Ansichten und die manuell zugeordneten Farben der anderen Bildquellen. Farbpunkte sind Annäherungen. Die indizierten Fotos in `studio-views.js` und `model-years.js` stets zusammen mit den Farbzuordnungen prüfen. Zu einigen Generationen stehen nur einzelne Ansichten, Detailbilder oder helle Studioverläufe zur Verfügung. Das Bildjahr ist am Bild angegeben und kann vom gewählten Modelljahr abweichen. Das Datenblatt nennt sein Referenzmodell.

`article-images.js` ergänzt Fotos aus den Produktgalerien von SC-Project, Kellermann und Motea Schweiz. Für weitere Fahrzeuge derselben Serie mit identischem Hauptfoto wird nur die Schnittmenge von mindestens zwei Galerien als Beispielbilder verwendet. Die Zuordnung von Teilen zu Modellen ist davon unabhängig. `fit-links.js` ergänzt Modellverweise anhand der angegebenen Lieferantentitel. Die Einstufung der ursprünglichen Artikel wird dabei nicht übertragen.

Die zusätzlichen Einträge in `model-years.js` sind Profile für die lokale Garage. Die statischen Teile- und SEO-Daten bleiben unverändert. Unter `passform.fleet.v1` und `passform.choice` speichert der Browser die eigenen Motorräder und die letzte Auswahl. Zum Offline-Test im Projektordner `node tests/garage.mjs` ausführen.

Vor einer Veröffentlichung die Nutzungsrechte, die externen Bildabrufe und die Freigaben für Bildquellen im Webserver prüfen. Die lokale Einbindung enthält keine Lizenzbestätigung.

## Weitere Motorradfotos

Im Projekt liegen auch die folgenden unveränderten Originaldateien aus Wikimedia Commons. Die Namensnennung und Lizenzlinks stehen im Dialog «Bild und Ton».

- [Aprilia RS 660](https://commons.wikimedia.org/wiki/File:Aprilia_RS_660_(1).jpg) von Cjp24, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
- [Aprilia Tuono 660 Factory](https://commons.wikimedia.org/wiki/File:Aprilia_Tuono_660_Factory.jpg) von BRNO1991, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- [BMW M 1000 R](https://commons.wikimedia.org/wiki/File:BMW_M1000_R.jpg) von Wikisympathisant, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
- [Yamaha MT-07 2021](https://commons.wikimedia.org/wiki/File:2021_Black_Yamaha_MT-07.jpg) von PackMecEng, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
- [Yamaha MT-07 2025](https://commons.wikimedia.org/wiki/File:Yamaha_MT-07_2025_EICMA_2024.jpg) von AVMOTO, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)

## Drehansichten und Webmodell

Die Herstelleransichten bleiben externe Ressourcen. Bei Kawasaki stammen die Ansichten aus der australischen Modellübersicht von 2026. Die Bildnummern beginnen bei 0 und laufen je Kamerahöhe bis 19. Bildquellen mit dem Hinweis AU sind Referenzen für die dort angebotene Variante. Eine Drehung wird nur auf ausdrückliche Auswahl abgespielt und beim Verlassen der Ansicht gestoppt. Die Modellseiten stehen bei jeder Farbe in `paint.js` und `rotations.js`. Die Bildnummer läuft bei Yamaha, Honda und Suzuki ab 1. Triumph liefert 36 Ansichten als Ausschnitte einer Herstellerdatei. Honda Japan bezeichnet die undatierten Ansichten als Computergrafik. Das Jahr 0 ist hier nur eine interne Kennung. Innerhalb einer Modellreihe sind abweichende Bildjahre als Referenz zu kennzeichnen. Eine Bildreferenz begründet keine Passform.

Die MT-09 nutzt den Webexport aus `studio/opus/models/MT09_2024_WEB.glb` sowie die separaten Exporte für Mobile und Ultra aus dem Arbeitsstand vom 23. Dezember 2026. Die Arbeitsdateien, internen Referenzbilder und Blender-Caches bleiben getrennt vom Webexport. Geometrie und Anbauteile sind Annäherungen. Nach einem neuen Export die Geometrie mit `node tests/studio.mjs` und die Materialien im WebGL-Viewer prüfen.

## Originalteilenummern

Das separate Nachschlagewerk in `img/atelier/oem` verknüpft eine Modell-ID und genau ein Baujahr mit einem Herstellerkatalog. Jede Baugruppe enthält die URL der Zeichnung oder der PDF-Seite, die Teilenummer, die Bezeichnung aus dem Katalog und die Positionsnummer. Die Verweise stammen aus den MTN-Modellkatalogen bei Bike Parts Yam und den KTM-Ersatzteilkatalogen bei KTMShop.se. Eine Nummer erscheint pro Modelljahr einmal, auch wenn sie in mehreren Zeichnungen vorkommt. Bestimmte Bestellnummern unterscheiden sich nur in Farbe oder Ausführung.

Die Listen dienen dem Nachschlagen. Sie enthalten keine Preis-, Liefer-, Leistungs- oder Zulassungszusagen und keine zusätzlichen 3D-Modelle. Zubehör und SEO-Daten werden weiterhin aus ihren bisherigen Quellen erzeugt. Vor neuen Einträgen die Katalogvariante und den Umfang prüfen und `node tests/garage.mjs` ausführen. Vor einer Veröffentlichung die Nutzungsrechte an Bildern, Daten und Einbettungen klären.

## Farben und Detailstufen der MT-09

Die drei Webmodelle laden auf Abruf. Bei aktiviertem Datensparen oder bis 760 Pixel Bildschirmbreite startet die mobile Version. Die grosse Version Ultra wird nur auf Wunsch geladen. Die Werte in `img/studio/finish.js` stammen aus `studio/opus/data/color_variants.json` und sind anhand der Herstellerbilder geschätzt. Sie gelten für sieben benannte Materialien. Die Farben sind keine verbindlichen Lackcodes. Die Exporte stammen aus verschiedenen Arbeitsschritten. Die Qualitätsmessungen des Blender-Mastermodells gelten nicht automatisch für die reduzierten Webdateien.

Die Originalteilsuche nutzt deutsche Suchbegriffe zusätzlich zu den Katalogbezeichnungen. Der Vergleich zeigt nur identische Nummern innerhalb desselben Herstellers. Fehlende Treffer bedeuten, dass es im jeweiligen Index keinen passenden Eintrag gibt. Die Kataloge sind unvollständig.

## Tuning mit Produktfoto

Die Garage lädt den Zusatzkatalog in `img/atelier/tuning` nach Modellgruppe. Die Daten stammen aus den öffentlichen WRS-Modellkatalogen für Yamaha, Ducati, BMW, Aprilia, Kawasaki, Honda und KTM. Für jeden Eintrag sind Originaltitel, Herstellerreferenz, Preis in EUR mit Datum, Artikeladresse und das vom Anbieter verknüpfte Produktbild hinterlegt. Deutsche Kurztitel dienen der Anzeige. Den Originaltitel zeigt «Artikel beim Anbieter». Angaben zu Verfügbarkeit, Schweizer Zulassung und Leistungsgewinn sind dadurch nicht belegt. Preise in CHF bleiben Schätzungen. Die vorhandenen SEO-Seiten führen den bisherigen Grundkatalog.

Das Feld `fit` in jeder Datenzeile enthält ausschliesslich die zugeordneten Baujahre pro Modell-ID. Mehrfach vorkommende Herstellerreferenzen innerhalb desselben Baujahrs werden beim Erstellen ausgeschlossen. Nur explizit genannte Modellvarianten sind berücksichtigt. Die Suche vergleicht Hersteller und Artikelnummer. Motorradzuordnungen aus der ursprünglichen Datenbank behalten ihren bisherigen Detaillierungsgrad. Der Fotofilter für den Altbestand wertet Kategorie, Namen und Bildadresse aus. Werkstattbedarf, Gepäck und die separaten Originalteilzeichnungen fliessen nicht ein.

Bei einer Ergänzung die Artikel mit den Anbieterangaben abgleichen und die Bildadresse auf Bilddaten und Hinweise auf Platzhalter prüfen. Die Vorschau verwendet externe Fotos von `static1.wrs.it`. Die Dateien in `tuning` werden pro Modellgruppe geladen. Neue Gruppen in `coverage` registrieren. Danach `node scripts/tuning_counts.mjs` und `node tests/garage.mjs` ausführen. Die Tests vergleichen die Modellwahl mit den nach Baujahr gefilterten Angeboten. Eine technische Bildprüfung bestätigt weder die Aufnahmeart jedes Fotos noch die Nutzungsrechte.

Weitere Drehansichten stammen von Royal Enfield UK, Kawasaki AU, Honda Japan, Suzuki und Triumph. In der lokalen Vorschau zusätzlich `https://www.royalenfield.com` für Bilder freigeben. Abweichende Varianten und undatierte Serien sind Referenzen. Bei Honda Japan sind Hersteller-Computergrafiken als CG gekennzeichnet. Die schwarze CB1000 Hornet mit goldenen Felgen ist der SP zugeordnet.

## Modellwahl und zusätzliche Anbieter

Die Modellwahl verbindet Motorradname, Marke und Baujahr aus der Garage. «Nur Garage» kennzeichnet Profile ohne bestätigte Katalogteile. 1000PS liefert den Jahrgang mit den technischen Referenzdaten und die Studiofotos für die ergänzten Profile. Die statischen SEO-Seiten bleiben beim Grundbestand. Bei Kawasaki Japan und Australien enthalten die neuen 360°-Serien je drei Höhen mit 20 Bildern. Die CFMOTO-Rundumansichten aus der Schweiz und Italien verwenden acht Blickwinkel. Die weiteren Serien von Royal Enfield UK umfassen je 36 Bilder. Die Vorschau lädt Bilder zusätzlich von www.cfmotoschweiz.ch und cfmotoitaly.it.

Der Katalog enthält auch Herstellerreferenzen von Puig und Angebote von MTP-Racing. Die Bilder kommen von media.puighitechparts.com und mtp-racing.de. Einträge bei Puig ohne Preis verwenden den Wert null. Die Zwischensumme im Warenkorb berücksichtigt nur bekannte Preise. Über die Auswahl «Ausführung» lassen sich Varianten mit eigener Referenz wechseln. Die Zählung umfasst auch Farbvarianten mit eigener Artikelnummer. Bei Puig führt der Link zur Herstellerseite des gewählten Modelljahrs. Für einen Modellwechsel werden Einbaufotos der MT-09 von 2024 ausgeblendet.

In der Gruppenliste kann eine Modell-ID auf eine einzelne Datei oder mehrere Kataloge verweisen. Die optionalen Felder hinter der Baujahrzuordnung sind Anbieter, Währung, weitere Bilder, Variantengruppe und Herstellerseiten pro Modell und Jahr. Ein Produkt ohne Preis erfordert eine Herstellerseite. Für die Anbieter mit Preis bleiben Währung und Datum erforderlich. Vor öffentlicher Verwendung der Bilder sind die Nutzungsrechte zu klären.
