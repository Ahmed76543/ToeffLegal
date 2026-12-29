# Qualitätszyklus – Stand 20261223_0224 Flächenrichtung im Innern der Dreiecke gemessen

Validierung vom 2026-12-23 02:22. Bester Stand bisher: 20261222_0311. Ergebnis: **kein neuer bester Stand**.

| Messgrösse | jetzt | bester Stand | Ziel | Trend |
|---|---:|---:|---:|:-:|
| silhouette IoU (36 views) | 0.9614 | 0.9348 | 0.9800 | ▲ |
| edge distance mean mm | 6.78 | 9.82 | 3.00 | ▲ |
| edge distance p95 mm | 35.58 | 43.48 | – | ▲ |
| stereo cloud median mm | 3.55 | 4.23 | 2.00 | ▲ |
| wheelbase deviation mm | 0.0000 | 0.0000 | 1.00 | = |
| length deviation mm | 5.80 | 4.10 | – | ▼ |
| unintended penetrations > 4 mm | 0 | 5 | – | ▲ |
| visible unintended penetrations | 0 | 3 | 0 | ▲ |
| floating components | 0 | 17 | – | ▲ |
| visible floating components | 0 | 9 | 0 | ▲ |
| closed parts with inverted normals | 0 | 0 | 0 | = |
| parts with inconsistent winding | 8 | 39 | – | ▲ |
| parts with open edges | 263 | 261 | – | ▼ |
| degenerate triangles | 1016 | 1715 | – | ▲ |
| z-fighting pairs | 0 | 15 | 0 | ▲ |
| missing textures | 0 | 0 | 0 | = |
| brightness difference dL (reference photos) | 7.75 | – | 5.00 | = |
| inner edges correlation | 0.7340 | – | 0.8000 | = |
| GLB check failures | 0 | 0 | 0 | = |

## Grösste Silhouettenfehler je Baugruppe (Summe über 36 Ansichten, mm²)

- wheels: 480'492
- cockpit: 257'793
- tail: 139'126
- brakes: 134'858
- suspension: 88'494
- chassis: 77'926
- bodywork: 69'792
- exhaust: 64'191
- cooling: 47'209
- engine: 39'429
- lighting: 36'003

Schwächste Ansichten (IoU): 14 (0.934), 32 (0.944), 15 (0.947), 13 (0.948), 33 (0.952), 31 (0.953)
