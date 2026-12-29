# Übergabe an den neuen Chat (Opus 5.6)

Stand: 22.12.2026, 03:30. Projekt: TöffLegal / Passform, 3D-Modell der Yamaha MT-09 Standard 2024 in Midnight Cyan.

## 1. Was gewünscht ist

Der neue Wunsch vom 22.12.2026 im Wortlaut:

> Make me a handover file because I want to move to a new chat with a better and newer model. I want that model, Opus 5.6, to improve everything in our workflow and system to make a better quality output and also fix every problem that it can find. Make sure to add the destination of the project folders as well. And tell me which folder I should add to the chat.

Der ausführliche Auftrag gilt weiter und liegt wörtlich im Projekt:

- `briefs/brief_2_2026-12-22.md`: der aktuelle Auftrag mit 17 Abschnitten (Qualitätszyklus, Geometrie, Materialien, Studio White und Grey, drei Farben, ULTRA/HIGH/MOBILE, 360°-Serie, `delivery/`, Abschlusskriterien).
- `briefs/brief_1_2026-12-20.md`: der ursprüngliche Auftrag (Zubehör, Ankerpunkte, Lizenzen, Übergabe an Codex).

**Umfang, am 22.12.2026 vom Nutzer entschieden: nur das 3D-Modell.** Auf die Frage, ob der neue Chat auch Website-Dateien ändern darf, war die Antwort «Nur 3D-Modell». Verbesserungen an Ablauf und System betreffen damit `studio/opus`. Die Website-Dateien bleiben unverändert, nötige Anpassungen dort werden in `HANDOVER_TO_CODEX.md` für Codex beschrieben.

## 2. Ordner

| Pfad | Inhalt |
|---|---|
| `C:\Töfflegal` | Projektordner und Git-Repository, Zweig `codex/mt09-aufnahmen`, kein Remote. `AGENTS.md` mit den Projektregeln liegt hier. **Diesen Ordner im neuen Chat öffnen.** |
| `C:\Töfflegal\studio\opus` | Arbeitsordner für das 3D-Modell, alle folgenden relativen Pfade beziehen sich darauf |
| `C:\Töfflegal\toeffcheck` | Aktive Website |
| `C:\Töfflegal\toeffcheck\img\studio` | Three.js-Viewer: `viewer.js`, `accessories.js`, `fit.js`, `main.js`, `mt09.glb` |
| `C:\Töfflegal\tests` | `studio.mjs` (Modell und Zubehör), `garage.mjs` |
| `C:\Töfflegal\tools`, `C:\Töfflegal\scripts` | Generatoren, Build und Prüfungen der Website, beschrieben in `C:\Töfflegal\ENTWICKLUNG.md` |
| `C:\Töfflegal\studio` | Älteres Studio-Modell `mt09.blend` / `mt09.py` und dessen Dokumentation |
| `C:\Töfflegal\MIGRATION_TO_CODEX` | Archiv, laut `AGENTS.md` unverändert lassen |
| `C:\Users\ahmed\.claude\projects\C--T-fflegal\36dd6a80-7d74-4a30-81e3-320da5b2be33.jsonl` | Vollständiger Verlauf dieses Chats (35 MB, gezielt durchsuchen) |

`studio/opus/` ist **nicht in Git**: nichts davon ist committet. Ein neuer Worktree enthält den Ordner deshalb nicht, der neue Chat muss direkt in `C:\Töfflegal` laufen. `references/` und `models/cache/` sind zusätzlich per `.gitignore` ausgeschlossen.

Im Arbeitsordner:

| Pfad | Inhalt |
|---|---|
| `src/*.py` | 11 Baugruppen (`wheels, brakes, chassis, suspension, engine, exhaust, cooling, bodywork, lighting, cockpit, tail`), Baukasten `kit.py`, `sdf.py`, Materialien `materials.py`, Licht `studio.py` |
| `src/DEV_GUIDE.md` | Koordinaten, Messwerkzeuge, Modellierregeln |
| `src/OPEN_ITEMS.md` | 36 nummerierte Punkte, erledigte und offene |
| `src/refcal/` | Kamerakalibrierung und Vergleichswerkzeuge |
| `build.py`, `validate.py`, `quality.py`, `export.py`, `render.py` | Bau, Prüfung, Qualitätsvergleich, Webexport, Studiobilder |
| `models/` | `MT09_2024_MASTER.blend` (22.12. 03:24), `MT09_2024_WEB.glb` (21.12.), Modul-Caches |
| `checkpoints/20261222_0311/` | Bester gemessener Stand |
| `references/yamaha_press/` | 36 Drehbilder je Farbe, Studio- und Detailbilder. Nur intern verwenden, nicht ausliefern |
| `references/handover_2026-12-22/` | Sieben Vergleichsbilder zu Abschnitt 4 |
| `reports/`, `data/`, `accessories/` | Messwerte, Masse, Ankerpunkte, Zubehör-Kompatibilität |

## 3. Stand

Das MASTER-Modell ist vollständig gebaut: 961 Objekte, 3'760'034 Dreiecke, 127 MB. Eine Verfeinerungsrunde über alle 11 Baugruppen ist drin.

**Das Webmodell ist älter als diese Runde.** `models/MT09_2024_WEB.glb` stammt vom 21.12., 20:43 (6'871'056 Bytes, 233'822 Dreiecke, 168 Draw Calls). Codex hat es in Commit `a60d771` als `toeffcheck/img/studio/mt09.glb` in die Website übernommen. Seither wurde nichts mehr exportiert.

Offizielle Messung mit allen 36 Ansichten (22.12., 03:22, `reports/quality.md`):

| Messgrösse | Brief 2 (alt) | Jetzt | Ziel |
|---|---:|---:|---:|
| Silhouetten-IoU | 92.2 % | 93.5 % | ≥ 98 % |
| Mittlere Kantenabweichung | 11 mm | 9.8 mm | < 3 mm |
| Kantenabweichung p95 | 46 mm | 43.5 mm | – |
| Median zur Punktwolke | – | 4.2 mm | < 2 mm |
| Radstandsabweichung | – | 0.0 mm | < 1 mm |
| Durchdringungen > 4 mm, unbeabsichtigt / davon sichtbar | 45 | 5 / 3 | 0 sichtbar |
| Schwebende Teile / sichtbare Gruppen | 113 | 17 / 9 | 0 sichtbar |
| Z-Fighting-Paare | – | 15 | 0 |
| Geschlossene Teile mit verkehrten Normalen | – | 0 | 0 |
| Fehlende Texturen, GLB-Fehler | – | 0, 0 | 0, 0 |

Die Zahlen für Durchdringungen sind nicht direkt vergleichbar. Seit dem 22.12. prüft `validate.py` auch flache Teile mit wenigen Dreiecken und trennt beabsichtigte Verbindungen ab (`data/intended_overlaps.json`).

Nach dieser Messung hat sich im MASTER nur das Material des vorderen Scheibenträgers geändert, die Geometrie ist gleich.

## 4. Sichtbare Unterschiede zum Original

**Das Modell ist auf den ersten Blick als 3D-Modell erkennbar und liegt noch klar unter dem verlangten Konfigurator-Niveau.** Die Messwerte erfassen nur Umriss und Abstand zur Punktwolke. Lack, Licht, Innenkanten und Detailtiefe misst bisher nichts. Die folgende Liste stammt aus dem direkten Bildvergleich.

`f05 (1336, 636)` bedeutet Referenzbild 5, Pixel im Original mit 2000 × 1125. Bild 5 = rechts, 14 = hinten, 23 = links, 32 = vorne. Millimeterwerte sind die grösste Breite des Fehlbereichs.

Front:

1. **Scheinwerfermaske** (`lighting.mask`): kastenförmig, das Original ist stark modelliert. Von vorne sieht man ein weisses Rechteck mit zwei Kreisen statt eines Projektors in trapezförmiger Öffnung.
2. **Tagfahrlicht**: rendert weiss, im Original dunkel und fein gegliedert. Die Lippe darunter fehlt bis 32 mm, f23 (592, 472).
3. **Display** (`cockpit.tft_*`): schwebt ohne Kontakt, Neigung und Lage falsch, bis 30 mm, f04 (1362, 324). Die Halter stecken 9 mm in der oberen Gabelbrücke.
4. **Kühlerverkleidung** (`cooling.shroud_*`): flache Platte mit Lamellenkante, im Original breit und gewölbt. Rechte Seite schwebt.
5. **Spannungsregler** (`cooling.regulator`): silberner Rippenblock sichtbar vor dem Kühler, im Original dort nicht zu sehen.
6. **Frontkotflügel**: hinteres Ende zu kurz, f05 (1336, 636) und f24 (656, 636). Im Original deckt seitlich ein breites schwarzes Blatt mit zwei Schrauben das Rad ab, das Modell hat nur schmale Streben (`bodywork.fender.stay`).
7. **Bremssattel vorn**: flacher Kasten, im Original kantig mit zwei grossen silbernen Kappen. Der orange Rundreflektor rendert schwarz.
8. **Vorderrad innen**: Der Scheibenträger ist zu breit und hat Speichen, im Original ist er ein schmaler schwarzer Ring. Der farbige fünfarmige Nabenstern der Felge fehlt.
9. **Rahmen**: flache Platten mit hartkantigem Feld vorne, im Original weich geformt. Die Vertiefung vorne seitlich fehlt, f03 (1240, 446).

Mitte und Heck:

10. **Motor**: grosse glatte Flächen, wenig Details. Zwischen Rahmen, Tank und Motor klafft eine Lücke, wo das Original Ansaugtrakt und Schläuche zeigt, bis 64 mm, f24 (970, 590). Im Bereich Kühlschlauch/Ölkühler fehlen 43 mm, f23 (832, 746).
11. **Auspuff**: Krümmer zu orange, Bogen unten bis 21 mm zu weit vorne, f25 (788, 834).
12. **Schwinge**: gerader flacher Balken, im Original geschwungen.
13. **Halteblech hinter dem Federbein**: fehlt, bis 63 mm, f19 (1196, 586), f16 (1152, 568), f10 (814, 584).
14. **Sitz**: in der Mitte zu tief, f26 (1210, 412). Sitzhöhe nach Prüfregel 797.8 mm, offiziell 825 mm. Soziussitz vorne bis 18 mm zu hoch.
15. **Kennzeichenhalter**: Querstange und Lampenkasten weichen bis 33 mm ab, f11 (674, 526) und f17 (1322, 524).

Lack und Licht:

16. **Tanklack**: dunkel und flach mit hartem C-förmigem Glanzfleck. Das Original ist mittelgrau metallisch mit breiten, weichen Lichtverläufen.
17. **Studio `light`**: dunkler Horizontstreifen und helle Flecken im Hintergrund. Ursache nicht untersucht.
18. **Heckverkleidung**: harte weisse Streifen. **Schrauben**: wirken überall wie weisse Punkte.

In den Bildern 01, 02 und 06 ist der Scheibenträger noch türkis. Das war mein Fehler und ist im aktuellen MASTER zurückgenommen.

Grösste Umrissfehler je Baugruppe, Summe über 36 Ansichten in mm²: wheels 530'291, cockpit 523'499, tail 310'789, chassis 219'388, suspension 194'553, brakes 168'238, exhaust 132'277, engine 125'472, cooling 107'452, bodywork 97'618, lighting 64'939.

## 5. Weitere messbare Fehler

- **Sichtbare Durchdringungen**: `lighting.headlight_stay` ↔ `suspension.fork.top_clamp` 9.9 mm, `cockpit.tft_bracket.left/right` ↔ `suspension.fork.top_clamp` je 9.0 mm. Verdeckt: `chassis.liner_airbox_L/R` ↔ `bodywork.tank.body` je 6.3 mm.
- **Schwebend und sichtbar**: Display (3 Teile), `cooling.shroud_R` mit Schrauben, `exhaust.hanger_tab.bolt`, `tail.under_tray` (`e2l`, `e2r`, `e3l`, `e3r`, `tabl`, `tabr`).
- **Z-Fighting**: Bremsbeläge ↔ Sättel (9 Paare), Radlagerdichtungen ↔ Speichen (3), Soziusschloss, Federbeinauge, Kettenschutz.
- **Topologie**: 39 Teile mit uneinheitlicher Flächenrichtung (vor allem Tank), 262 Teile mit offenen Kanten, 1'586 entartete Dreiecke.
- **Tanksymmetrie**: 3.15 mm bei 95 % der sichtbaren Punkte.
- **Doppelt**: `suspension.swingarm.cover_R` liegt vermutlich auf `chassis.heel_guard_R` (gleiche Schrauben). Weitere kleine Kontakte in `src/OPEN_ITEMS.md`, Punkt 36.

## 6. Farben

Aus den Referenzbildern abgelesen. Seit dem 22.12. haben die Lackflächen eigene Materialien in `src/materials.py`:

| Teil | Material | Midnight Cyan | Icon Blue | Tech Black |
|---|---|---|---|---|
| Tank, seitliche Heckverkleidung | `graphite` | grau metallic | blau | schwarz metallic |
| Scheinwerfermaske | `cowl` | grau metallic | matt blaugrau | glanzschwarz |
| Frontkotflügel, Tankpaneel mit MT-09 und Lippe | `fairing` | glanzschwarz | matt blaugrau | glanzschwarz |
| Felgen, Nabenstern | `rim` | türkis | blau | schwarz |
| Winkelstreifen am Tank | `stripe` | türkis | hellblau | grau |
| Schriftzug MT-09 | `print` | grau | hellblau | grau |
| YAMAHA auf dem Kotflügel | `lettering` | weiss | blau | hell |
| Scheibenträger vorne | `anodised` | schwarz | schwarz | schwarz |

- «Cyan Storm» aus dem ursprünglichen Auftrag ist die Farbe von 2022. 2024 heisst sie in Europa Midnight Cyan, danach ist das Modell gebaut.
- Kalibriert ist nur Midnight Cyan, mit `src/refcal/colourcal.py` an den Bildern 1 und 5 auf dem Stand vor der Verfeinerung.
- `cowl`, `fairing` und `lettering` wurden noch nie exportiert. `viewer.js` kennt `fairing`, aber nicht `cowl` und `lettering`. Den Klarlack von `graphite` setzt es selbst (0.68 / 0.12), Tank und Maske können dort also verschieden aussehen.
- `data/color_variants.json` und die Umschaltung für die Website gibt es noch nicht. `src/refcal/fullview.py --colour` erwartet ein Modul `src/variants.py`, das noch fehlt.

## 7. Noch nicht begonnen

- Icon Blue und Tech Black, Studio White und Studio Grey
- ULTRA und MOBILE: `export.py` kennt die Stufen `low`, `web`, `high`, gelaufen ist bisher nur `web`
- Messung von Ladezeit, FPS und Darstellung im Viewer. Es gibt keine gemessenen FPS-Werte
- 4K-Bilder der aktuellen Fassung und die 360°-Serie
- `delivery/` mit Manifest

## 8. Befehle

In Git Bash, im Ordner `/c/Töfflegal/studio/opus`:

```bash
BL="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
PY="/c/Users/ahmed/AppData/Local/Python/pythoncore-3.14-64/python.exe"
B="--factory-startup --disable-autoexec --python-exit-code 1"

"$BL" -b $B -P build.py                    # baut geänderte Module neu und schreibt das MASTER (9 s ohne Änderung, 76 s mit bodywork)
"$BL" -b $B -P validate.py                 # offizielle Prüfung (rund 70 s)
"$PY" -I src/refcal/compare.py             # Umrissvergleich mit 36 Ansichten, danach:
"$PY" -I quality.py --label "Text"         # Vergleich mit dem besten Stand, Checkpoint bei Verbesserung

bash src/quick.sh TAG cockpit,lighting     # Schnelltest aus den Caches, 12 Ansichten, 45 s, MASTER bleibt unberührt
"$PY" -I src/refcal/locate.py --module tail --top 20       # grösste Abweichungen je Bauteil mit Pixel und Position
"$PY" -I src/refcal/regionsheet.py out.png "5:1336,636"    # Referenzausschnitt, rot fehlt, blau zu viel

cd src && "$BL" -b $B -P dev.py -- bodywork --shot 5:880:360:1440:760 --h 2 --out C:/pfad/x.png    # ein Modul gegen die Referenz

"$PY" -I scripts/site_test.py models/MT09_2024_WEB.glb     # Website-Test gegen ein beliebiges GLB
```

Der Website-Test lief am 22.12. mit dem GLB vom 21.12. durch: 133 Artikel, 115 sichtbare Varianten, 41 Gruppen, Serie wiederhergestellt.

## 9. Schwächen im Ablauf

- **Aussehen wird nicht gemessen.** Durch die Verfeinerungsrunde stieg die IoU um gut einen Prozentpunkt, die auffälligsten Mängel aus Abschnitt 4 blieben. Es fehlt ein Mass für Innenkanten, Farbe und Helligkeit je Bereich.
- **Die Referenzmaske hat Löcher.** `reference_mask()` in `compare.py` entfernt graue Pixel nahe am Boden als Schatten und damit einen Teil der Reifenlauffläche. Helle Glanzstellen am Tank fallen über den Schwellwert 236 weg, etwa in f17. Ein Teil der Fehler bei wheels und bodywork ist deshalb kein Modellfehler. Brief 2 verbietet, die Maske zur Verbesserung der Kennzahlen zu ändern.
- **Die Punktwolke ist auf glattem schwarzem Kunststoff 12–16 mm ungenau** (`OPEN_ITEMS.md`, Punkt 23).
- **`quality.py` ist zu streng**: Eine einzige offene Kante mehr verhindert einen neuen besten Stand. Checkpoints sichern nur `src/*.py`, nicht `src/refcal/`, `build.py` und `validate.py`.
- **Langsam**: `bodywork` braucht auch mit `--only` rund 90 s. Der Webexport dauerte 716 s.
- **Keine Versionierung** des Arbeitsordners, siehe Abschnitt 2.
- **Veraltete Dokumente**: `HANDOVER_TO_CODEX.md` Abschnitte 12 und 15 zeigen Werte vom 21.12., die neuen Materialien fehlen dort.

## 10. Umgebung

- Windows 11, Ryzen 5 7540U, Radeon 740M, 14.7 GB RAM, davon oft nur 2–3 GB frei. Eine Prüfung belegt rund 4 GB. `src/dev.py` lässt höchstens zwei Blender-Prozesse zu, `validate.py` nur einen.
- Blender 5.3.1, Python 3.14.2 (numpy, scipy, PIL), Node 24.16.0. In Blenders Python fehlen scipy und PIL. `python3` hängt sich auf.
- Freier Speicher auf C: 35.8 GB. Relevant für die 360°-Serie mit 3 × 360 Bildern.
- Nutzungslimit am 22.12., 03:25: 66 % des 5-Stunden-Fensters (neu ab 06:30) und 66 % der Woche (neu ab 25.12., 19:00). Es gilt für das Konto, also auch für den neuen Chat.
- Brief 2 wünscht parallele Spezialisten. Bisher brauchte ein Agent 250'000–370'000 Tokens, das 5-Stunden-Limit wurde dabei dreimal erreicht. Vorgesehen, aber nicht gestartet, war diese Aufteilung ohne Dateikonflikte: `cockpit` + `lighting`, `bodywork` + `tail`, `chassis` + `suspension`, `engine` + `cooling` + `exhaust`, `wheels` + `brakes`.

## 11. Vorgaben aus den Aufträgen

Die Regeln aus `AGENTS.md` lädt der neue Chat automatisch. Aus Brief 2 gelten zusätzlich:

- «Du hast meine Zustimmung, innerhalb deines Arbeitsverzeichnisses eigenständig weiterzuarbeiten.» Keine Rückfrage pro Schritt, kurze Fortschrittsmeldungen.
- Blender nur headless, keine Desktop-Screenshots oder Mausautomatisierung.
- Nichts veröffentlichen, keine Assets kaufen, keine bestehenden Projektdateien löschen, keine Arbeiten von Codex überschreiben.
- Knotennamen, Materialnamen, Koordinaten und Ankerpunkte für die 133 Zubehörartikel erhalten und bei jedem Export testen.
- Keine erfundenen Messwerte. Offizielle, fotografisch rekonstruierte und geschätzte Masse unterscheiden.
- Bei einem Nutzungslimit den Stand sichern und die Fortsetzung in `RESUME.md` beschreiben.
