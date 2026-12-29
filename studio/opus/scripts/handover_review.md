**Welche Unterschiede zur echten MT-09 bleiben sichtbar?**
Aus normaler Betrachtung stimmen Umriss, Proportionen, Farben und Baugruppen. In der Nahansicht fallen auf: die Seilzüge und Kabelbäume hinter dem Steuerkopf sind vereinfacht, die Gussteile des Motors haben weniger kleine Rippen und Prägungen als das Original, die geflochtene Struktur der Kühlschläuche fehlt, und die Spiegelungen auf Tank und Auspuff folgen einer nachgebauten statt der echten Studiobeleuchtung.

**Welche Baugruppen brauchen noch Arbeit?**
Am schwächsten stimmen die Ansichten {{weak}} überein. Dort zählen viele kleine Kanten zugleich: Lenkerbereich, Leitungen, Innenseite unter dem Sitz. Einzelheiten stehen in `src/OPEN_ITEMS.md`.

**Welche Qualitätsziele sind erreicht?**
Siehe Tabelle in Abschnitt 7. Erreicht sind Radstand, Durchdringungen, schwebende Teile, Normalen, Texturen und die GLB-Prüfung, soweit dort «ja» steht. Neu wird auch geprüft, ob jedes sichtbare Teil nach aussen zeigt und ob das Webmodell alles Sichtbare enthält; beides deckte Fehler auf, die frühere Prüfungen nicht gemeldet hatten. **Nicht erreicht** sind die Umriss-Übereinstimmung von 98 % ({{iou}}), der Kantenabstand unter 3 mm ({{edge}} mm) und der Abstand zur Punktwolke unter 2 mm ({{cloud}} mm).
Ein Teil dieses Abstands liegt nicht am Modell: Die Referenzmasken zählen einen Randpunkt schon ab etwa 9 % Abdeckung. Selbst ein perfektes Modell käme damit nur auf {{ceiling}} Übereinstimmung und {{floor}} mm Kantenabstand (gemessen mit `scripts/mask_ceiling.py`). Dazu fehlen in den Masken Teile der Bremsscheiben und Reifen unter der Bodenlinie, ein Glanzlicht am Tank gilt als Loch, und die Punktwolke ist auf Lack und Chrom unzuverlässig. Masken, Kamera und Messverfahren wurden deshalb bewusst nicht angepasst.

**Welche Ergebnisse sind durch Messung bestätigt?**
Alle Werte in Abschnitt 7 stammen aus der automatischen Prüfung gegen 36 kalibrierte Pressebilder. Lage und Durchmesser vieler Teile sind zusätzlich aus mehreren Bildern trianguliert, zum Beispiel Krümmerbogen (871 Randpunkte in 15 Bildern, Abweichung im Median 0.46 mm), Tankdeckel, Hebel, Radlaufschutz und Haken. Der Zubehörtest der Website lief mit allen drei Web-Stufen.

**Welche Masse sind noch Schätzungen?**
Offiziell sind nur die Werte des Datenblatts (Radstand, Länge, Breite, Höhe, Sitzhöhe, Reifen, Bremsscheiben, Übersetzung). Alles andere ist aus Fotos abgeleitet, Gewindegrössen ohne sichtbare Beschriftung sind angenommen. `data/dimensions.json` führt für jedes Mass die Herkunft, `mount_points.json` nennt Schätzungen im Feld `size` oder `note`. Vor einer Aussage zur echten Passform ist am Fahrzeug zu messen.

**Funktionieren alle Zubehörgruppen?**
Ja, technisch: 133 Artikel, davon 115 sichtbar, in 41 Gruppen lassen sich ein- und ausbauen, die Serie wird wiederhergestellt. Der genaue Sitz verlangt die Anpassungen aus Abschnitt 6.

**Sind alle Exporte reproduzierbar?**
Ja. `scripts/cycle.sh` baut und prüft das Modell, `scripts/deliver.sh` erzeugt Exporte, Bilder, Tests, diese Datei und den Lieferordner. Die Geometrie entsteht vollständig aus Python-Quellen.

**Kann Codex das Modell direkt einbinden?**
Ja: Datei ersetzen, Tests ausführen, danach die Zahlen aus Abschnitt 6 übernehmen.
