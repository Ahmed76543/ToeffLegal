# DECISIONS – bisherige Entscheidungen (05.–19.12.2026)

Quellen: Claude-Memory (`toefflegal-projekt.md`, 146 Zeilen), Nachrichten des Inhabers im Gesprächsverlauf und Kommentare im Code. Daten sind Kalenderdaten 2026.

## Produkt und Name

| Datum | Entscheidung | Grund |
|---|---|---|
| 05.12. | Website, die pro Modell alle Teile zeigt, mit Filter „legal“ / „muss eingetragen werden“ | Idee des Inhabers; Software statt physisches Produkt, wenig direkte Konkurrenz |
| 05.12. | Domain **toefflegal.ch** | „TöffCheck“ **verworfen**: toeffcheck.ch gehört schon einer Schweizer Töff-Seite |
| 08.12. | Marke **„Passform“**, neues Logo (rotes Sechseck mit Haken), professionelle Labels | Inhaber: Design zu langweilig, Logo und Name gefallen nicht, „soll nicht Töff enthalten“, Beschriftungen nicht professionell |
| 08.12. | Domain bleibt vorerst toefflegal.ch; eine neue Domain (z. B. passform.ch) entscheidet der Inhaber | offen |
| 06.12. | Geld über **Affiliate** (Awin, Webgains, Belboon). Der Inhaber meldet sich selbst an, wenn die Seite live ist. | keine eigenen Waren |
| 06.12. | Hosting gratis auf **Cloudflare Pages**, Domain bei einem Schweizer Registrar | Kosten etwa CHF 10–20 pro Jahr |

## Inhalt und Recht

- Regeln nach **asa-Richtlinie 2b (2026)**, immer mit Ziffer und „ohne Gewähr“. Kennzeichenhalter: in der Richtlinie nicht eigens geregelt → Status „Vorabklärung beim StVA“.
- **Impressum:** nur Vor- und Nachname, „Schweiz“ und E-Mail, **keine Strassenadresse** (Wunsch des Inhabers, 06.12.).
- **Typengenehmigungs-Nummern bleiben** („Nein, lassen“, 08.12.), obwohl sie wahrscheinlich nicht echt sind. Vor einer Änderung nachfragen.
- **Nie aufnehmen:** Auspuffe ohne Katalysator (decat), ECU-Tuning, SLS-Excluder, Artikel, die nur für die EU verkauft werden (z. B. Skyrich-Batterie). Auspuff nur mit EG/E-Genehmigung, Licht nur mit E-Prüfzeichen.
- **Keine KI-Produktbilder von Shops** (Wemoto-Bilder mit „remix“, „Image Generation“ oder „ChatGPT“ im Namen).
- Teile ohne Baujahr nur bei eindeutigem Modellnamen; bei Motea muss das Endjahr ≥ max(Modellgeneration, 2022) sein.
- Ein Kardan-Modell (R 1300 GS) hat keine Kategorie „Kette“ (`NOCAT`).

## Datenbeschaffung (verbindliche Grenzen)

- **Keine Bot-Sperren umgehen.** Louis (Akamai, gesperrt seit 07.12.) wird **nicht** mehr abgefragt, ausser der Inhaber sagt ausdrücklich „Louis nochmals“. Dann nur die 12 offenen Top-20-Preise einzeln.
- Wemoto zeigte eine Cloudflare-Prüfung → nicht umgangen. Der Inhaber müsste sie selbst bestätigen.
- eBay blockt Suchen nach wenigen Abfragen → höchstens etwa 5 Suchen pro Durchgang, lange Pausen, nie umgehen.
- Rate-Limits respektieren: motea-shop.ch mit 1,5 s Pause, 3 Threads, 60 s Pause bei 429.
- motea.com (DE) liefert nicht in die Schweiz → nur motea-shop.ch.
- Der Browser-Sammler wurde **verworfen** (pausiert, wenn der Agent inaktiv ist) → direkter Python-Abruf (`fetch_brand.py`).

## Umfang und Reihenfolge

| Datum | Entscheidung |
|---|---|
| 06.12. | Zuerst keine neuen Modelle, sondern „viel mehr Teile, mehr Shops pro Teil (günstigster Preis / schnellste Lieferung), Produktbilder statt nur Text“ |
| 07.12. | Lücken nach Modell füllen |
| 08.12. | Motor- und Kupplungsteile später langsam in kleinen Portionen |
| 08.12. | „Alle 1000er, alle 125er, alles“: Ausbau aller Marken, Start mit Yamaha. Reihenfolge danach: Kawasaki, Honda, Suzuki (neu), KTM, BMW, Ducati, Triumph (17.12., abgeschlossen) |
| 13.12. | „Alles auf einmal“: Marken ohne Zwischenfragen komplett durcharbeiten |
| 17.12. | BMW R 12 wieder entfernt (0 Teile gefunden) |

## Design

| Datum | Entscheidung | Status |
|---|---|---|
| 05.12. | Modellbilder: KI-generiert, der Inhaber erstellt sie mit ChatGPT nach Claudes Prompts; Claude stellt sie frei | gilt |
| 07.12. | Redesign „elegant, dunkel, profi, nicht nach KI“ | **ersetzt** |
| 07.12. | Google Fonts entfernt, Archivo selbst gehostet | gilt |
| 08.12. | Systemschrift statt Archivo („normale Webseite, nicht KI“) | **ersetzt** durch das Passform-Redesign am selben Tag, das Archivo wieder nutzt |
| 08.12. | Passform-Design: Hero in Markenfarbe, weisser Katalog, Schweizer Rot nur im Logo, Status-Farben, Dark Mode. Hauptkategorien als Reiter, keine lange Kachelreihe | **aktuell** |
| 08.12. | Weissen Hintergrund besser entfernen, „vor allem bei den Felgen“ → `cut4.py` | gilt |

## Technik

- Statische Website ohne Backend. Teile ausgelagert in `tools/parts.js` → `data/<id>.json`, damit `index.html` klein bleibt (06.12.).
- Die SEO-Seiten entstehen **nur** aus den `P_`-Listen in `build_seo.py` (doppelte Datenhaltung, bewusst schnell gebaut).
- Das Claude-Artifact (max. 512 Dateien) zeigt nur eine Vorschau ohne die Kategorieseiten neuer Modelle. Die vollständige Seite ist `toeffcheck/`.

## Arbeitsweise und Präferenzen des Inhabers

- Antworten auf **Deutsch**, kurz, mit kurzen Statusmeldungen. Viel Eigenständigkeit („weiter gehts“, „alles auf einmal“).
- Der Inhaber hat Informatik-Kenntnisse, etwa 10 h pro Woche Zeit und will anfangs einige hundert CHF pro Monat verdienen.
- Andere Themen (Schule, Prüfungen, andere Chats) in diesem Projekt **nicht** erwähnen.
- Bilder macht der Inhaber selbst mit einem KI-Tool; Claude bzw. Codex liefert die Prompts und baut die Bilder ein.
- Der Inhaber gibt bei Partnerprogrammen seine volle Adresse selbst an; öffentlich bleibt sie nicht.

## Verworfen

| Was | Warum |
|---|---|
| Name „TöffCheck“ | Domain belegt |
| „Töff“ im Markennamen | Wunsch des Inhabers |
| Weitere Modelle mit eigenen Fotos (06.12.) | zuerst mehr Teile; später durch den Marken-Ausbau ab 08.12. abgelöst |
| Google Fonts | Tempo und Datenschutz |
| Massenabfragen bei Louis und eBay | Sperren; nicht umgehen |
| Browser-basierter Datensammler | unzuverlässig, durch Python ersetzt |
| `cutout.ps1` | durch `cut4.py` ersetzt (Felgen) |
| BMW R 12 | keine passenden Teile gefunden |
