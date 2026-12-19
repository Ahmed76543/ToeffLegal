# FEATURES

## Vollständig umgesetzt [verifiziert im Code; zuletzt im Browser getestet am 17.12.2026]

| Funktion | Wo im Code | Hinweise |
|---|---|---|
| Marken-Reiter (8 Marken), Hero in Markenfarbe | `BRANDS`, `.brands`, `.hero` | Der Marken-Button öffnet das erste Modell der Marke mit Foto, sonst das erste Modell in der Reihenfolge von `MODELS`. |
| Modellauswahl mit Gruppen nach Bauart | `<select id="model">` mit `<optgroup>` aus `KIND` | 133 Modelle |
| Fahrzeug-Panel | `#tg`, `#euro`, `#kind` | Typengenehmigung: nur die 11 Ursprungsmodelle haben einen Wert, alle anderen zeigen „siehe Fahrzeugausweis“. |
| Teile nach 6 Gruppen und 20 Kategorien | `GROUPS`, `CATS`, `render()` | Reiter mit Zähler, leere Unterkategorien gestrichelt, ehrliche Meldung, wenn eine Kategorie leer ist |
| Status-Badges | `status()` | Eintragungsfrei (grün), Eintragungspflichtig (gelb), Keine Strassenzulassung (rot), Vorabklärung beim StVA (blau) |
| Regeltext pro Kategorie mit asa-Quelle | `RULES` | „Angaben ohne Gewähr“ |
| Detailansicht pro Teil | `openPart()` | Angebote mehrerer Shops, CHF-Total mit Ausland-Schätzung, Versand, Lieferzeit, „Preis zuletzt geprüft am“ (`pd`), Einbau-Link (`HT`), Vergleichs-Suchlinks (`CMP`) |
| Produktbilder | Feld `img`, Hotlink zum Shop-CDN | 3960 von 3980 Teilen haben ein Bild |
| Hotspots auf dem Modellfoto | `MODELS[].hs` | nur bei den 11 Modellen mit Foto |
| Merkliste | `toggleM`, `openMerk`, localStorage `toefflegal-merk` | Total, Hinweise auf Eintragungen, Teilen per Link `#merk=` und als Text |
| MFK-Checkliste zum Drucken | `printCheck()`, `CHK_DOC`, `CHK_SELF` | eine A4-Seite pro Töff, auch als leere Vorlage |
| Teile-Vergleich (höchstens 3) | `toggleVG`, `openVG`, `VGMAX=3` | Teilen per Link `#vg=`, Zusammenfassung „Am günstigsten / Ohne Eintrag“ |
| Globale Teilesuche | `openSearch`, `gsIndex`, Taste `/` | lädt alle 133 Modelldateien |
| Dark Mode | `@media(prefers-color-scheme:dark)` | automatisch nach Systemeinstellung |
| Handy-Layout | CSS | klebende Kategorie-Leiste, kompakte Kacheln, feste „Zum Shop“-Leiste |
| SEO-Seiten pro Modell und Kategorie | `tools/build_seo.py` | 1850 URLs, FAQ-JSON-LD, Canonical-Link, Breadcrumbs, Titel ≤70 und Description ≤165 Zeichen (Audit) |
| Ratgeber (11) | `ratgeber_artikel.py` + `build_seo.py` | MFK, Lärm/Auspuff, Umbau eintragen, Auslandsbestellung/Zoll, Drosseln A 35 kW, LED-Licht, Tieferlegen, illegaler Umbau, Kennzeichen-Vorschriften, Sitzposition, „Was muss eingetragen werden?“ |
| Einbau-Anleitungen (9) | `build_seo.py` (`HOWTOS`) + `einbau_artikel.py` | Heckblinker Atto DF, Spiegel, Sturzpads, Kennzeichenhalter, Hebel, Auspuff-Endtopf, Windschild, Luftfilter, Kettensatz |
| „Neu im Katalog“ und Ratgeber-Liste auf der Startseite | `tools/startseite.py` | wird beim Build automatisch gefüllt |
| Impressum, Datenschutz, 404, Favicon, og:image, robots.txt, Sitemap, `_headers` | `toeffcheck/` | Datenschutz erwähnt Cloudflare, Produktbilder von Shop-Servern, Partnerlinks und localStorage. Abschnitt zu Google Fonts entfernt. |
| Selbst gehostete Schrift | `fonts/archivo.woff2` | Subset; bei neuen Sonderzeichen neu erzeugen (Skript fehlt, siehe TODO) |

## Teilweise umgesetzt

| Funktion | Stand | Was fehlt |
|---|---|---|
| **Modellfotos** | 11 von 133 | 122 Fotos. Prompts in `BILDPROMPTS-*.md` (Bilder 12–134). Der Inhaber erzeugt sie mit einem KI-Tool und legt sie in `Downloads/toeffcheck-bilder/`, danach `cut4.py` und Hotspots (`hs`) setzen. |
| **Bilder der Einbau-Anleitungen** | 0 von 72 | Prompts in `EINBAU-BILDPROMPTS.md`. Die Bilder erscheinen automatisch, sobald `toeffcheck/img/einbau/<slug>-<n>.webp` existiert (dann Build neu laufen lassen). |
| **Mehrere Shops pro Teil** | nur 30 von 3980 Teilen haben Zusatzangebote (`o`) | Bei Motea fehlen meist Herstellernummern, deshalb wurde kaum abgeglichen |
| **Preisaktualität** | Preise einmalig beim Crawl (07.–17.12.2026) | Kein automatisches Update. Das Feld `pd` stimmt teilweise nicht (siehe TODO). |
| **Abdeckung schwacher Modelle** | z. B. Suzuki GSX-S125, GSX-R125, GSX-R1000 nur je 1 Teil, BMW R nineT nur 4 Teile | Motea listet dort meist nur Baujahre bis 2021; Lösung offen (ältere Baujahre zulassen?) |
| **Typengenehmigungen** | 11 Modelle mit Wert (z. B. `1YA 123`) | Die Werte wirken **erfunden bzw. Platzhalter** **[nicht verifiziert]**. Der Inhaber hat am 08.12.2026 entschieden: „Nein, lassen“. |
| **Livegang** | Dateien vorbereitet | Domain, Cloudflare Pages und Search Console sind **[nicht verifiziert]** |
| **Vorschau-Artifact** | aktuell (17.12.2026) | ohne die Kategorieseiten der 122 neuen Modelle |

## Geplant, noch nicht begonnen (aus Verlauf und Memory)

- **Affiliate-Links** einbauen (Awin: POLO CH, MOTEA; Webgains: FC-Moto, motoin; Belboon: Louis). Der Inhaber meldet sich selbst an, sobald die Seite live ist, und schickt dann die Partnerlinks.
- Rechte an den Produktbildern bei der Anmeldung zu den Partnerprogrammen klären (heute Hotlinks).
- „Perfekte“ Modellbilder per API-Pipeline sowie eine 3D- bzw. KI-Ansicht „Töff mit Teil“ (später, Wunsch vom 05.12.2026).
- Motor- und Kupplungsteile langsam in kleinen Portionen ergänzen (Entscheid 08.12.2026).
- 12 Louis-Preise der „Top 20“ einzeln nachprüfen, nur wenn der Inhaber „Louis nochmals“ sagt.
- Eventuell eine neue Domain passend zur Marke „Passform“ (z. B. passform.ch). Entscheid liegt beim Inhaber.
- Ratgeber-Titel enthalten noch „Töff“ (bewusst wegen SEO, offen).

## Nicht vorhanden (bewusst)

Benutzerkonten und Login, Backend, Datenbankserver, Zahlungen, Kommentare/Bewertungen, Newsletter, Analytics/Tracking, Cookie-Banner (keine Cookies, nur localStorage).
