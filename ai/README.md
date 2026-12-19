# Lokale Teilesuche für TöffLegal

Die Website benötigt nur `toeffcheck/img/studio/finder.js`. Das ES-Modul enthält den trainierten Klassifikator, die Wortaufbereitung und den Katalogabgleich. Es lädt keine Daten nach und speichert weder Anfragen noch Nutzungsprofile.

```js
import {suggest} from './img/studio/finder.js'
const result = suggest('Weniger Wind auf der Autobahn', PARTS)
const hits = result.indices.map(i => PARTS[i])
```

Die Treffer beziehen sich immer auf das übergebene Array. Übergib den aktuellen Katalog des gewählten Motorrads. Die Ausgabe enthält die lesbare Kategorie in `label`, maximal fünf Positionen in `indices` und einen relativen Suchwert zwischen 0 und 1 in `confidence`. Unsichere Zuordnungen ergeben eine leere Liste. Ein reiner Markentreffer erhält den Wert 1. Der Wert macht keine Aussage über Passform, Sicherheit oder Zulassung.

## Modell und Grenzen

Die Datei `training.json` enthält selbst formulierte deutschsprachige Beispiele. Von 542 Eingaben liefern 541 verwendbare Wortvektoren. Eine Anfrage besteht nur aus häufigen Füllwörtern und entfällt. Eine multinomiale logistische Regression lernt 20 Teilekategorien und eine zusätzliche Klasse für andere Anfragen. Das Training nutzt normierte Wortmerkmale, L2-Regularisierung, einen festen Startwert und 100 Durchläufe. Die Auslieferung verwendet 537 Wortmerkmale mit gerundeten Gewichten. Begriffe aus mehreren Kategorien werden schwächer gewichtet.

Die Suche berücksichtigt einige Tippfehler. Regeln gleichen Kategorie, Marke, verschiedene Bauformen und Farben mit den tatsächlichen Katalogtiteln ab. Trifft keine Kategorie zu, kann eine ausdrücklich genannte Katalogmarke Treffer liefern. Es gibt keine generierten Produkttexte. Rechts-, Reparatur- und Preisfragen werden soweit erkennbar abgewiesen. Die Suche erteilt keine Auskünfte dazu. Unbekannte Formulierungen, mehrere Wünsche in einer Anfrage, Negationen und Dialekt können zu fehlenden oder unpassenden Treffern führen. Katalogfehler und lückenhafte Produktnamen bleiben möglich.

## Training und Prüfung

Aus dem Verzeichnis oberhalb von `ai/` mit Node.js 24, ohne Zusatzpakete oder Internetzugang ausführen.

```sh
node ai/train.mjs
node ai/evaluate.mjs
node ai/contracts.mjs
```

Das Training erzeugt aus `runtime.mjs` und den Trainingsdaten eine neue `finder.js`. Anpassungen an der Suchlogik gehören deshalb in `runtime.mjs`. Die Tests verwenden ausschliesslich den erzeugten Browsercode für die Suche. Ein Kategorietest zählt als bestanden, wenn mindestens ein Treffer vorliegt und alle Treffer zur erwarteten Kategorie gehören. Es handelt sich um selbst erstellte Stichproben mit der MT-09, ohne reale Kundendaten.

| Stichprobe | Kategorietreffer | Korrekte Ablehnungen |
| --- | --- | --- |
| Während der Entwicklung ausgewertet, `test.json` | 80 von 80 | 25 von 25 |
| Zweite Stichprobe bei der ersten Auswertung, `holdout.json` | 38 von 40 | 14 von 15 |
| Zweite Stichprobe nach Ergänzung des Dokumentenfilters | 38 von 40 | 15 von 15 |

Die Frage nach Auspuffpapieren löste zunächst Katalogtreffer aus. Daraufhin wurde ein Filter für Dokumente ergänzt. Der zweite Test ist damit künftig ebenfalls ein Regressionstest. Bei diesem Durchlauf blieben zwei Suchwünsche unbeantwortet. «Wie bocke ich die MT auf?» enthält ein getrenntes Verb. «Lange Autobahnfahrten ohne so viel Winddruck» wird wegen der Verneinung zurückgestellt. Die Textaufbereitung erkennt jetzt die getrennte Verbform und den Wunsch nach weniger Fahrtwind. In der anschliessenden Wiederholung bestanden alle 40 Anfragen und alle 15 Ablehnungen. Dieser Durchlauf ist ein Regressionstest. Die erste Auswertung bleibt als Vergleich erhalten.

Der zusätzliche Integrationstest prüft bei 133 Katalogen je 20 Kategorieanfragen auf gültige, zum Katalog passende Positionen. Fehlt eine Teilegruppe, darf die Liste leer bleiben. Für die MT-09 prüft er zudem konkrete Produkteigenschaften, Ablehnungen und den unveränderten Eingabekatalog.
