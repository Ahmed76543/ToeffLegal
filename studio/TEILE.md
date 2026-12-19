# Yamaha MT-09 2024 · Zuordnung des Zubehörs

Die Nummerierung dieser Notizen beginnt bei Index 0 der geprüften Datei `toeffcheck/data/mt09.json`. Für die Darstellung verwendet `toeffcheck/img/studio/fit.js` den stabilen Merkliste-Schlüssel aus Modell, Produktlink und Titel. Nach einem Import die neuen Produktschlüssel in `tests/studio.mjs` prüfen. Bei einer Umsortierung bleiben die ursprünglichen Nummern dieses Berichts bestehen.

| Merkmal | Stand |
| --- | --- |
| SHA-256 der geprüften Katalogdatei | `6694C567EF7FCC2037BE7A173AEC40E188EFE865AE45C8F0E0F0530C9AB7F009` |
| Datensätze | 133 von 133 einzeln zugeordnet |
| Von aussen grundsätzlich darstellbar | 115 Einträge in 41 Gruppen, einschliesslich zweier Werkstattheber und zweier Änderungen der Fahrzeughöhe |
| Verdeckt oder optisch praktisch unverändert | 18 Einträge in 6 Gruppen |
| Referenz | Yamaha MT-09 Standard, Modelljahr 2024 |

`slot` bezeichnet die Einbauposition oder Teilegruppe, `variant` eine Darstellungsvariante innerhalb dieser Gruppe. `color` ist ein angenäherter sRGB-Farbwert. Bei Leuchten beschreibt er die Lichtwirkung, bei verdeckten Teilen hat er keine sichtbare Funktion. `visible` beschreibt die prinzipielle Sichtbarkeit am Motorrad. `label` und `note` sind für die Anzeige in der Vorschau vorgesehen. Links und rechts gelten in Fahrtrichtung.

Die Einordnung stützt sich auf den lokalen Artikeltext und die unten aufgeführten Herstellerbeispiele. Es liegen keine vermessenen 3D-Modelle der 133 Zubehörartikel vor. Die Einordnung bestätigt weder Passgenauigkeit, Schweizer Zulassung, Preis noch Lieferumfang. Auch ein technisch möglicher Anzeigeplatz sagt nichts über die reale Montierbarkeit aus. Herstellerangaben zu einzelnen Produkten sind nur für die genannte Referenz übertragbar. Keine Produktdaten, Preise oder Rechtsbewertungen im Original wurden geändert.

## Wichtige Prüffälle

| Index | Befund und Konsequenz |
| --- | --- |
| 3, 43, 53, 56 | Im Titel steht Tracer 9 bzw. GT. Die MT-09 steht in der lokalen Zuordnung. Vor einer Empfehlung die konkrete Herstellerreferenz vergleichen. |
| 45 | Der Titel nennt ausdrücklich MT-03 von 2006 bis 2015. Aus der Zuordnung zur MT-09 2024 lässt sich keine Passung ableiten. |
| 41, 114, 115 | Die Titel nennen erst 2025, nur 2021 bzw. 2021–2022. Das Referenzjahr 2024 ist darin nicht enthalten. |
| 42, 48, 49, 52 | Angaben wie „ab 2020“ können mehrere Modellgenerationen umfassen. Befestigungen und konkrete Artikelnummer gegen die Version 2024 prüfen. |
| 6, 7, 64, 102, 121 | Im Artikeltitel ist Vorder- oder Hinterrad bzw. der genaue Einbauort offen. Die Vorschau wählt für 64 hinten und für 102 vorne als Beispiel. |
| 50 und 85, 61 und 90, 67 und 91 | Jeweils ähnliche Artikelbeschreibungen. Eine gemeinsame Puig-Referenz ist für die jeweils erste Position nicht belegt. |
| 87 und 119 | Zwei ähnlich beschriebene Komfortsitze YM6 mit verschiedenen Händlernummern A802485 und A982288 und unterschiedlichen Katalogpreisen. Gleiche vereinfachte Sitzform, Identität ungeklärt. |
| 96 | Evotech verwendet unterschiedliche Nummern für Standard und SP. Die am Fahrzeug gewählte Ausführung prüfen. |
| 97 und 117 | Evotech verlangt das originale Gasrohr und den originalen Griffgummi. Die Kombination mit den LG25-Zubehörgriffen widerspricht dieser Vorgabe. |
| 98, 99, 109 | Der vorhandene Katalog nennt pro Angebot ein Stück. Ein beidseitiges Bild ist kein Liefernachweis für zwei Leuchten. |
| 110 | Für Dayron i 113.210 nennt der Katalog ein Paar, die Herstellerseite ein Stück. Lieferumfang und Kalkulation offenlassen. |
| 103, 104 | Externe Werkstattheber. Als Zubehör in der Standansicht darstellen und aus Fahrszenen ausblenden. |
| 6, 7, 39, 76, 105–108, 113–116, 122, 124–126, 128, 129 | Die 18 verdeckten oder praktisch unsichtbaren Komponenten lassen sich durch einen Hinweis am Einbauort erläutern. Keine zusätzlichen äusseren Bauteile erfinden. |

## Quellen und Folgen für die Darstellung

### Gepäck und Sitz

- **11 und 132** · Für die MT-09 2024–2026 führt [Givi den BF90](https://www.givi.it/my-motorcycle/product/yamaha/mt-09-24--26/optionals/bf90) zum TANKLOCK-System und ausdrücklich die XS319Y. Der Katalog kürzt auf XS319 ab. Die genaue Ausführung der Tasche bleibt zu prüfen. Beim Aufsetzen verdeckt die Tasche den Ring weitgehend.
- **14 und 21** · Die [SW-MOTECH-Liste für die MT-09 2024 RN90](https://sw-motech.com/de/c/gepaeck/gepaecktraeger?selectedBike=9C44A5BB-BCCB-4488-9165-2C8861B91DE4%3A2024&universalProducts=false%3Aexact) unterscheidet Grundträger und Aluminium-Erweiterung von 45 × 30 cm. Beide belegen dieselbe räumliche Gruppe, die Erweiterung setzt den Grundträger voraus.
- **16 und 19** · [SW-MOTECH listet für die RN90 2024](https://sw-motech.com/de/c/gepaeck/seitentraeger?selectedBike=9C44A5BB-BCCB-4488-9165-2C8861B91DE4%3A2024&universalProducts=false%3Aexact) rechts den SLC HTA.06.036.11000 und links V-LOC VMC.06.036.10000. Die ausdrücklich seitenspezifischen Angebote einzeln darstellen. Eine mögliche Kombination unterschiedlicher Haltesysteme bleibt offen.
- **17** · Der [Givi SR2169](https://www.givi.it/my-motorcycle/product/yamaha/mt-09-24--26/optionals/sr2169) dient hier als Beispiel für den Träger, der mit einer passenden Platte kombiniert wird. Ein Topcase gehört nicht automatisch dazu.
- **23 und 40** · Der [Hepco & Becker Sportrack 6704580 00 01](https://www.hepco-becker.de/Sportrack-schwarz-fuer-Yamaha-MT-09-Y-AMT-SP-2024/6704580-00-01) ersetzt den Soziussitz. Die Sitzabdeckung belegt denselben Platz.
- **27** · [SW-MOTECH PRO BLAZE für MT-09 ab 2023](https://sw-motech.com/en/p/4052572278154) nennt 46 × 18 × 32 cm je Tasche und eine Verbindung über dem Soziussitz. Der Hersteller weist auf mögliche Konflikte mit Zubehör-Auspuffanlagen hin.
- **28** · Das [SW-MOTECH-Beispiel URBAN ABS](https://sw-motech.com/en/p/4052572215081) nennt je Koffer 38 × 23 × 36 cm bei 16,5 Litern. Dieses Beispiel ist für die Abmessungen der Kofferreihe brauchbar. Der konkrete Trägersatz der 2024er Maschine ist offen.
- **29** · [V-LOC WP 16/16 für MT-09 ab 2023](https://sw-motech.com/de/p/4052572305140) enthält zwei Taschen und zwei Träger. Die Taschen messen je 15 × 34 × 40 cm. Bei diesem Set wäre ein zusätzlicher linker V-LOC-Träger doppelt.

### Antrieb und Verkleidung

- **39** · [K&N führt für 2024 den YA-9024](https://www.knfilters.com/air-filters/yamaha/mt-09). Der Filter sitzt innen. Das Vorjahresmodell wird mit einer anderen Referenz geführt.
- **91** · Die [Puig-Montageanleitung 22080](https://puig.tv/download/pdf/100059015-b714d14adecb262742c2039239b7d2e6.pdf#page=1) zeigt je einen linken und rechten Seitenspoiler mit Haltern bei den Blinkern. Bei Kombination mit anderen Blinkern die Freigängigkeit prüfen.
- **92 und 93** · Die Herstellerseiten unterscheiden den [CR-T Titan Y43B-C36TR mit Schutzgitter](https://shop.sc-project.com/en/brands/yamaha/mt-09-2024-2025-2026/3-1-stainless-steel-full-exhaust-system-with-cr-t-titanium-exhaust-2) und den [CR-T Carbon Y37B-PCDE38C](https://shop.sc-project.com/en/brands/yamaha/mt-09-2024-2025-2026/y37b-pcde38c-3-1-stainless-steel-full-exhaust-system-with-cr-t-carbon-exhaust). SC-Project kennzeichnet die konkrete Carbonnummer als reine Rennsportausführung.
- **94** · [Akrapovič S-Y9R15-HAPT/2 für die MT-09 2024](https://prod.akrapovic.com/en/moto/product/22107/Yamaha/MT-09-FZ-09/2024?brandId=41&modelId=339&yearId=7370) ist ein kurzer seitlicher Endtopf mit Titanhülle, Carbon-Endkappe und Edelstahlrohren. Diese Bestätigung gilt für die genannte Artikelnummer. Sie löst die Unklarheit bei Index 3 nicht auf.

### Cockpit, Beleuchtung und Fussrasten

- **96** · Evotech führt [Standard PRN017275-01](https://evotech-performance.com/products/evotech-yamaha-mt-09-tail-tidy-2024) sowie [SP PRN017275-02](https://evotech-performance.com/collections/yamaha-mt-09-sp-2024/products/evotech-yamaha-mt-09-sp-tail-tidy-2024) ab 2024 getrennt. Beide ersetzen den Kennzeichenhalter.
- **97** · [Evotech Sport](https://evotech-performance.com/products/evotech-bar-end-mirrors-sport-yamaha-mt-09-2024) montiert die Spiegel an den Lenkerenden und deckt die ursprünglichen Spiegelaufnahmen ab. Die Vorgabe zum Originalgriff betrifft insbesondere die Kombination mit 117.
- **98, 99, 109** · [Kellermann Bullet 1000 DF](https://www.kellermann-online.com/bullet-1000-df/180.200) und [Atto DF](https://www.kellermann-online.com/media/fb/89/75/1605796730/Atto-DF_Text_D.pdf#page=1) sind kombinierte Heckleuchten. [Atto RB hm](https://www.kellermann-online.com/atto-rb-hm/158.100) hat Rück- und Bremslicht und ist horizontal angeordnet.
- **110** · [Kellermann Dayron i, 113.210](https://www.kellermann-online.com/dayron-i-innovation-u-adapter/113.210) mit U-Adapter ist vorne links und rechts vorgesehen und misst 59,9 mm ohne Befestigung. Das Modell kombiniert Tagfahrlicht, Positionslicht und Blinker. Bei separaten Frontblinkern die Funktionsüberschneidung beachten.
- **111 und 112** · [Rizoma unterscheidet bei der MT-09 SP 2024–2026](https://www.rizoma.com/en/negozio/pegs/PE643/urban-protocol-pegs-pe643/motorbike/15618/yamaha/mt-09/) den Fahreradapter PE672B und Soziusadapter PE683B. Diese Quelle bestätigt die Rollen der Adapter. Für die im Katalog genannte Snake PE615 am Standardmodell fehlt der spezifische Nachweis.

Alle weiteren Form- und Farbzuordnungen beruhen auf den lokalen Artikelangaben oder neutralen Annahmen für eine schematische Vorschau. Ein gemeinsamer `slot` kann einen räumlichen Konflikt, zwei ergänzende Bauteile oder verschiedene Innenteile derselben Baugruppe bezeichnen. Daraus allein sollte der Warenkorb keine Produkte entfernen.
