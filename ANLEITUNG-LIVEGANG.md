# TöffLegal online stellen

## Schon erledigt (Stand 06.12.2026)

- Ordner `upload` ist komplett: 232 Dateien, 4,1 MB (Startseite, 200 Teile-Seiten, Ratgeber, Impressum, Datenschutz).
- Töff-Bilder als WebP, rund 100 KB statt 800 KB pro Bild.
- Seiten-Icon (`favicon.svg`), Vorschaubild für WhatsApp, Facebook und Co. (`img/og.jpg`).
- Eigene Fehlerseite (`404.html`), `robots.txt` und `sitemap.xml` mit toefflegal.ch.
- `_headers`: Cloudflare speichert Bilder 30 Tage und Teile-Daten 1 Stunde zwischen. Dazu kommen Sicherheits-Header.
- Alle internen Links geprüft: keiner ist kaputt.
- Datenschutz erwähnt Cloudflare, Google Fonts, die Produktbilder von Shop-Servern und die Partnerlinks.
- `toefflegal-upload.zip` enthält denselben Inhalt wie `upload` und lässt sich direkt bei Cloudflare hochladen.

Dauer: etwa 1 Stunde. Kosten: etwa CHF 10–20 pro Jahr für die Domain. Das Hosting ist gratis.

## 1. Domain kaufen (ca. 10 Min.)

Gewählt: **toefflegal.ch** (am 06.12.2026 laut .ch-Registry noch frei).
Nicht nehmen: **toeffcheck.ch**. Dort läuft schon eine Schweizer Töff-Seite mit diesem Namen.

1. Geh zu einem Schweizer Anbieter, zum Beispiel Infomaniak, Hostpoint oder Cyon.
2. Kauf **nur die Domain**, kein Hosting-Paket. Das Hosting kommt gratis von Cloudflare.
3. Du brauchst eine E-Mail-Adresse auf der Domain, kontakt@toefflegal.ch (steht schon im Impressum), oder eine Weiterleitung an deine normale Adresse. Viele Anbieter haben eine Gratis-Weiterleitung dabei.

## 2. Platzhalter: erledigt

Im Impressum und Datenschutz steht schon „Ahmed El Haj“, „Schweiz“, kontakt@toefflegal.ch und als Stand der 6. Dezember 2026. Name und E-Mail sind damit öffentlich. Bei den Partnernetzwerken musst du deine volle Adresse trotzdem angeben, dort ist sie aber nicht öffentlich.

## 3. Gratis bei Cloudflare Pages hosten (ca. 15 Min.)

1. Konto auf cloudflare.com erstellen (gratis).
2. Links **Workers & Pages** → **Create** → **Pages** → **Upload assets**.
3. Projektname eingeben, zum Beispiel `toefflegal`.
4. Den ganzen Ordner `upload` hineinziehen (oder `toefflegal-upload.zip` hochladen) → **Deploy**.
   Name und Datum sind in Impressum und Datenschutz schon eingetragen.
5. Du bekommst sofort eine Adresse wie `toefflegal.pages.dev`. Teste dort:
   - Startseite: Marke und Modell wechseln. Teile müssen erscheinen.
   - Eine falsche Adresse aufrufen, z. B. `/gibtsnicht`. Die TöffLegal-Fehlerseite muss kommen.
   - Impressum und Datenschutz: Kein Text in eckigen Klammern mehr.

## 4. Domain verbinden (ca. 15 Min., dann bis zu 24 h warten)

1. Im Pages-Projekt: **Custom domains** → **Set up a custom domain** → deine Domain eingeben.
2. Cloudflare zeigt dir zwei **Nameserver** an.
3. Beim Domain-Anbieter aus Schritt 1 trägst du diese zwei Nameserver ein, statt der bisherigen.
4. Warten, bis es grün wird. Meist geht das in unter einer Stunde, maximal 24 h. HTTPS kommt automatisch.

## 5. Bei Google anmelden (ca. 5 Min.)

1. search.google.com/search-console → Domain hinzufügen → bestätigen (Cloudflare hilft dabei automatisch).
2. Sitemap eintragen: `https://deine-domain.ch/sitemap.xml`.

## 6. Danach: Partnerprogramme (Schritt 2)

Sobald die Seite unter deiner Domain läuft:

1. **Awin** als Publisher anmelden → bei **POLO CH** und **MOTEA** bewerben
2. **Webgains** → **FC-Moto** und **motoin**
3. **Belboon** → **Louis**, dabei fragen, ob das Programm auch für die Schweiz gilt

Wenn du angenommen bist, schick mir die Partnerlinks. Ich baue sie dann in die Seite ein.

## Änderungen später

Wenn ich die Seite anpasse, ziehst du den neuen `upload`-Ordner in Cloudflare unter **Create deployment** einfach wieder hinein.
