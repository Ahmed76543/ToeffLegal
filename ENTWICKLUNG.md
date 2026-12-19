# Passform lokal entwickeln

Der Git-Tag `vor-phase-1` hält die übernommenen Quellen, die fertige Website, die Prompts und die Übergabe fest. Das private Archiv `ToeffLegal-Sicherung-vor-Phase-1.zip` enthält zusätzlich die alten Vorschauen, die früheren Upload-Dateien und den gesicherten Claude-Arbeitsstand. Es ist kein Paket für die Veröffentlichung.

## Arbeitsumgebung

Die folgenden Befehle laufen in PowerShell im Projektordner. Getestet wurde mit Python 3.14.2 und Node.js 24.16.0 unter Windows. Für die Website reichen die Standardbibliotheken. Nur das Freistellen mit `scripts/cut4.py` benötigt die optionalen Pakete aus `requirements-bilder.txt`. Die vorhandenen WebP-Grössen sind 1000, 720 und 480 Pixel breit. Das Skript selbst erzeugt nur die 1000-Pixel-Variante.

```powershell
$Python = Join-Path $env:LOCALAPPDATA 'Python\pythoncore-3.14-64\python.exe'
if (-not (Test-Path -LiteralPath $Python)) { $Python = 'python' }
& $Python -V
node --version
git status --short --branch
```

## Website prüfen

```powershell
& $Python -I -B -X utf8 scripts/build.py --check
```

Jeder Lauf erzeugt einen **neuen** Ordner unter `.local/builds/`. Er kopiert die Quellen, statischen Dateien, Bilder und Schriften, führt `split_parts.js` und `build_seo.py` in der Kopie aus und prüft JavaScript, HTML, Sitemap und Modelldaten. Die Arbeitskopie wird nicht automatisch bereinigt. Der Schalter `--check` vergleicht alle Ergebnisse bytegenau mit `toeffcheck/`. Bei anderen Betriebssystemen können allein die Zeilenenden abweichen.

Bei beabsichtigten Änderungen zuerst `scripts/build.py` ohne `--check` verwenden. Den ausgegebenen Ordner prüfen. Die korrigierten generierten Dateien erst nach Prüfung gezielt in `toeffcheck/` übernehmen und den Vergleich erneut ausführen. Bei einer Änderung an den Quellen sind Abweichungen bis zur Übernahme zu erwarten. Der bisherige direkte SEO-Generator kann veraltete Kategorieseiten löschen.

Für eine schnelle Prüfung des vorhandenen Standes und die lokale Vorschau dienen diese Befehle. Den Server mit Strg+C beenden. Für einen neuen Build kann der zuletzt ausgegebene Website-Pfad als `--directory` dienen.

```powershell
& $Python -I -B -X utf8 scripts/audit.py toeffcheck
& $Python -I -B -m http.server 8765 --bind 127.0.0.1 --directory toeffcheck
```

Die Adresse ist `http://127.0.0.1:8765/`. Das Öffnen der HTML-Datei per Doppelklick verhindert das zuverlässige Nachladen der JSON-Daten. Eine Browser-Vorschau kann externe Produktbilder laden. Der lokale Build und die Offline-Prüfungen greifen auf keine Shops zu.

## Historische Importe nachvollziehen

```powershell
& $Python -I -B -X utf8 scripts/verify_imports.py
& $Python -I -B -X utf8 scripts/prepare.py triumph --check
```

Die erste Prüfung vergleicht die sechs vollständig erhaltenen Rohdatenbestände von Honda, Suzuki, KTM, BMW, Ducati und Triumph mit ihren Zwischenergebnissen. Sie rekonstruiert zusätzlich die Serien 47 bis 53 und sechs Modelllisten im Arbeitsspeicher. Kawasaki ist ab dem Zwischenergebnis erhalten. Für Yamaha fehlen bereits die Eingaben der Serie 46. Sechs HTTP-429-Fehler stehen im historischen Triumph-Datensatz und werden separat gemeldet.

`scripts/brand_add/` und `scripts/patch_*.py` dienen ausschliesslich der Reproduktion. Die damaligen Datumsfehler werden für diesen Vergleich bewusst mit abgebildet. Die früheren Shell-Abläufe, der alte Browser-Empfänger und die Claude-Vorschau sind archiviert. Ein erneutes Einspielen der historischen Marken in den aktuellen Katalog würde Daten doppelt eintragen.

## Lokale Daten und Wiederherstellung

`.local/imports/uebernahme/` enthält die 43 für die Prüfung benötigten Referenzdateien einschliesslich Rohdaten, Zwischenständen und früheren Quellen. Diese Daten bleiben lokal und sind für den Website-Build entbehrlich. Nach einem frischen Git-Checkout können sie bei Bedarf mit dem privaten ZIP wiederhergestellt werden. Das Skript prüft die Prüfsumme, liest nur die vorgesehenen Dateien und verweigert ein bereits vorhandenes Ziel.

```powershell
& $Python -I -B -X utf8 scripts/restore_imports.py 'PFAD-ZUR-SICHERUNG.zip'
```

Das ZIP enthält ein eigenes Dateiverzeichnis mit SHA-256-Prüfsummen. Es enthält auch temporäre Shopdaten und historische lokale Pfade. Nur privat aufbewahren.

## Neue Daten verarbeiten

`scripts/prepare.py triumph --run LAUFNAME` liest abgeschlossene lokale Daten aus `.local/imports/LAUFNAME/louis/`. Das Ergebnis landet in einem neuen Unterordner von `.local/prepared/LAUFNAME/`. Ohne Angabe des Laufs wird `uebernahme` gelesen. Leere oder fehlende Eingaben führen zum Abbruch. Vor einer Übernahme Artikelnummer, Baujahr, Status, Prüfdatum, Währung, Preis, Shop und Links gegenprüfen.

Nur ein ausdrücklich beauftragter Abruf verwendet `scripts/fetch_brand.py` mit einer Konfiguration aus `scripts/`, einem neuen `--run`-Namen und dem Schalter `--online`. Ein unvollständiger Lauf lässt sich mit denselben Angaben fortsetzen. Ein abgeschlossener Lauf und die Übergabedaten sind gegen versehentliches Überschreiben geschützt. Nur einen Sammler gleichzeitig starten. Die Honda-Konfiguration wurde aus den 40 gespeicherten Suchbegriffen und dem früheren Honda-Filter rekonstruiert. Die Live-Anbindung wurde in Phase 1 nicht getestet.

## Weiterarbeit nach Phase 1

Der Vergleich prüft die Reproduzierbarkeit des Bestands. Für Phase 2 bleiben insbesondere die 134 Baujahrwidersprüche, die Differenz von 69 Modellzuordnungen, die Einstufung ungeklärter Teile, Fehlkategorien und 1’641 fragliche Prüfdatumsangaben offen. Änderungen daran erfordern eine separate fachliche Prüfung. Für einen späteren Livegang ist der geprüfte Inhalt von `toeffcheck/` vorgesehen. Die alte `ANLEITUNG-LIVEGANG.md` verweist noch auf überholte Dateien.
