# Offene Punkte am Modell

Stand 23.12.2026. Erledigtes ist entfernt; der frühere Verlauf steht in `reports/history/`. Bildnummern meinen die 36 Vergleichsbilder (5 rechts, 14 hinten, 23 links, 32 vorne).

| Nr. | Bereich | Befund | Bild | sichtbar |
|---:|---|---|---|---|
| 1 | Kühlung | Die geflochtene Hülle der dicken Kühlschläuche ist als feine Rippen dargestellt, nicht als Gewebe. | 2, 5, 23, 26 | nah |
| 2 | Lenker | Kabelbaum und Hüllen am Lenker sind dünner als im Original; der Umriss ist dort insgesamt etwas zu klein. | 14, 32 | mittel |
| 3 | Scheinwerfer | Form stimmt, das helle Band auf der Schulter ist schwächer als im Foto (Studiolicht, nicht Geometrie). | 2, 3, 5 | gering |
| 4 | Tank | Emblem: Die Stimmgabeln berühren den Ring, im Original endet das Zeichen davor. | 5, 23 | nah |
| 5 | Tank | Dekorstreifen leicht zu satt in der Farbe. | 5 | gering |
| 6 | Auspuff | Unterkante des Sammlerkastens liegt etwa 4 mm zu tief. | 28, 29 | gering |
| 7 | Auspuff | Krümmerrohr hinter dem Rahmenschenkel etwas zu hell. | 23 | gering |
| 8 | Heck | Hinteres Ende des Radlaufschutzes ist gerade statt gerundet. | 7, 8 | gering |
| 9 | Heck | Innenseite unter dem Sitz (Wanne, Kabel) ist vereinfacht. | 8, 11 | mittel |
| 10 | Vorderrad | Kotflügelkante an den vorderen Ecken 3 bis 5 Pixel zu schmal. | 29, 35 | gering |
| 11 | Seitenteil | Kleine Welle am unteren vorderen Ende der Tankverkleidung. | 11 | nah |
| 12 | Gabel | Ringe an den Staubkappen fehlen, Rundreflektoren ohne Sektorstruktur. | 29, 35 | nah |
| 13 | Bremse hinten | Leitung hinter dem Fersenschutz fehlt teilweise. | 5, 8 | gering |
| 14 | Kupplungshebel | Wurzel leicht wellig. | 26 | nah |
| 15 | Viewer | Schwarze Teile von Tech Black und die Gabelrohre wirken im Viewer heller als auf den Fotos: Das Raumlicht des Viewers ist gleichmässiger als die Studiolampen. Mit Materialwerten allein nicht zu beheben. | – | mittel |
| 16 | Webmodell | Ringe an den Lenkerenden, Kreuzschlitze einzelner Schalterschrauben und die Naht am Soziussitz sind nur im MASTER und in ULTRA enthalten, sie bräuchten je einen zusätzlichen Draw Call. | – | nah |
| 17 | verdeckte Teile | Kabelbäume, Motorinneres, Unterseite: geschätzt, aus den Bildern nicht messbar. | – | nein |

## Grenzen der Messung

- Die Referenzmasken zählen einen Randpunkt schon ab etwa 9 % Abdeckung, das Modell erst ab 50 %. Ein perfektes Modell käme deshalb nur auf den Wert in `reports/mask_ceiling.json`.
- In den Masken fehlen Teile der Bremsscheiben und Reifen unter der Bodenlinie (Bilder 29, 35, 1, 7, 17), dazu ein Glanzlicht am Tank (Bild 7). Diese Flächen zählen als Fehler, obwohl das Modell stimmt.
- Die Stereo-Punktwolke liegt auf glattem schwarzem Kunststoff, Lack und Chrom bis 16 mm daneben. Dort zählen die Kanten in den Bildern, nicht der Wolkenabstand.
- Die Pressebilder selbst ergeben eine Fahrzeuglänge von rund 2084 mm (Datenblatt 2090 mm).
