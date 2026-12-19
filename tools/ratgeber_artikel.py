# Ratgeber-Artikel (allgemeine Themen). Wird von build_seo.py mit exec() geladen.
# Jeder Artikel: slug, title (H1), seo (Titel-Tag), desc, kurz, teile (Liste von (H2, HTML)), faq, src.
# HTML in "teile" ist eigener, vertrauenswürdiger Text (Links relativ zu /ratgeber/).

AUSPUFF_LINKS = ' · '.join(f'<a href="../{M["slug"]}/auspuff.html">{e(M["m"])}</a>' for M in MODELS)

# Rechenbeispiel Auslandbestellung (Post, Stand Tarif 2026)
_w, _v = 600.00, 20.00
_basis = _w + _v
_mwst = round(_basis * 0.081, 2)
_post = round((13.00 + 0.03 * _basis) * 1.081, 2)
_tot = round(_basis + _mwst + _post, 2)
chf = lambda x: f"{x:,.2f}".replace(',', "'")

ARTIKEL = [
dict(
 slug='ratgeber/mfk-toeff.html',
 title='Töff-MFK: Fristen, Ablauf, Kosten und Checkliste',
 seo='Töff MFK Schweiz: Fristen, Ablauf, Kosten & Checkliste | Passform',
 desc='Wann muss dein Töff zur MFK, was kostet sie und worauf achtet der Experte? Fristen nach VTS, Ablauf, Checkliste und Tipps für umgebaute Töffs.',
 kurz='Ein Töff muss 5 Jahre nach der ersten Inverkehrsetzung zur ersten MFK, dann nach 3 Jahren und danach alle 2 Jahre. Das Aufgebot kommt per Brief vom Strassenverkehrsamt. Für Umbauten brauchst du die passenden Papiere dabei.',
 teile=[
  ('Wann muss mein Töff zur MFK?', '''<p>Die Fristen für die periodische Prüfung stehen in der Verordnung über die technischen Anforderungen an Strassenfahrzeuge (VTS, Art. 33). Für Motorräder gilt:</p>
<div class="scroll"><table><thead><tr><th>Prüfung</th><th>Wann</th></tr></thead><tbody>
<tr><td>1. MFK</td><td>5 Jahre nach der ersten Inverkehrsetzung</td></tr>
<tr><td>2. MFK</td><td>3 Jahre danach</td></tr>
<tr><td>ab der 3. MFK</td><td>alle 2 Jahre</td></tr>
</tbody></table></div>
<p>Du musst dich nicht selbst melden: Das Strassenverkehrsamt schickt dir das Aufgebot. Je nach Auslastung kann es etwas früher oder später kommen. Wer einen Töff kauft, der älter als 6 Jahre ist, muss ihn je nach Kanton vor dem Einlösen prüfen lassen, wenn die letzte Prüfung zu lange her ist.</p>'''),
  ('Was kostet die MFK?', '''<p>Die Gebühr legt jeder Kanton selbst fest. Sie steht auf dem Aufgebot. Beispiel Kanton Zürich: Die technische Prüfung kostet CHF 30 pro Prüfeinheit. Wer nicht erscheint oder zu spät kommt, zahlt ebenfalls CHF 30 (Gebührenübersicht Strassenverkehrsamt Zürich, Stand 2026). Teurer wird es meist nur, wenn du wegen Mängeln nochmals vorfahren musst.</p>'''),
  ('So läuft die MFK ab', '''<ol>
<li><strong>Termin:</strong> Das Aufgebot nennt Datum, Zeit und Prüfstelle. Passt der Termin nicht, kannst du ihn meist online verschieben.</li>
<li><strong>Vorbereiten:</strong> Töff waschen, Mängel vorher beheben (Checkliste unten). Ein stark verschmutzter Töff kann abgewiesen werden.</li>
<li><strong>Mitnehmen:</strong> Fahrzeugausweis und alle Papiere zu Umbauten (EG-Betriebserlaubnis, ECE-Genehmigung, Eignungserklärungen, Gutachten).</li>
<li><strong>Vorführen:</strong> Komm einige Minuten früher und mit warmem Motor. Du kannst den Töff selbst vorführen oder eine Garage beauftragen.</li>
<li><strong>Prüfung:</strong> Der Experte kontrolliert Licht, Bremsen, Reifen, Lenkung, Fahrwerk, Auspuff und vergleicht den Töff mit dem Fahrzeugausweis.</li>
<li><strong>Ergebnis:</strong> Ohne Mängel bist du fertig. Mit kleinen Mängeln bekommst du eine Frist, um sie zu beheben. Ist der Töff nicht mehr betriebssicher, darfst du nicht mehr weiterfahren.</li>
</ol>'''),
  ('Checkliste vor der MFK', '''<ul>
<li><strong>Reifen:</strong> mindestens 1,6 mm Profil, keine Risse, richtiges Alter und die Grösse aus dem Fahrzeugausweis.</li>
<li><strong>Licht:</strong> Abblend- und Fernlicht, Rücklicht, Bremslicht (Hand- und Fussbremse), alle Blinker, Kennzeichenbeleuchtung.</li>
<li><strong>Bremsen:</strong> Beläge nicht am Limit, Bremsflüssigkeit nicht zu alt, keine undichten Leitungen.</li>
<li><strong>Kette:</strong> richtig gespannt, geschmiert, Ritzel und Kettenrad nicht spitz abgenutzt.</li>
<li><strong>Lenkung und Fahrwerk:</strong> Lenkkopflager ohne Spiel, Gabel und Federbein dicht.</li>
<li><strong>Dichtheit:</strong> kein Öl- oder Kühlmittelverlust.</li>
<li><strong>Hupe, Spiegel, Kennzeichen:</strong> Hupe funktioniert, zwei Spiegel fest montiert, Kontrollschild gut lesbar und richtig befestigt.</li>
<li><strong>Auspuff:</strong> dicht, Original oder genehmigtes Zubehör mit Prüfzeichen, dB-Killer eingebaut.</li>
<li><strong>Umbauten:</strong> alles, was eingetragen werden muss, ist im Fahrzeugausweis eingetragen.</li>
</ul>
<p>Unsicher? Beim TCS und in vielen Töff-Garagen kannst du einen MFK-Vortest machen.</p>'''),
  ('Umgebauter Töff: Was gilt bei der MFK?', '''<p>Der Experte vergleicht deinen Töff mit dem Fahrzeugausweis. Teile, die du ohne Eintrag montieren darfst (z. B. genehmigte Blinker, Spiegel oder ein typengenehmigter Auspuff), brauchen trotzdem das richtige Prüfzeichen. Nimm die Papiere mit, auch wenn sie nicht eingetragen werden müssen. Melde- und prüfpflichtige Umbauten, die noch nicht eingetragen sind, kannst du oft bei der MFK gleich prüfen lassen. Frag beim Strassenverkehrsamt vorher nach.</p>
<p>Welche Teile ohne Eintrag gehen, zeigt dir der <a href="../index.html">Teilekatalog</a> für dein Modell. Die Kategorien A bis H erklärt der Ratgeber <a href="eintragen-toeff-schweiz.html">Was muss eingetragen werden?</a></p>'''),
 ],
 faq=[
  ('Wann muss ein neuer Töff zum ersten Mal zur MFK?','5 Jahre nach der ersten Inverkehrsetzung, danach nach 3 Jahren und dann alle 2 Jahre (Art. 33 VTS). Das Aufgebot kommt per Brief.'),
  ('Was kostet die Töff-MFK?','Das legt der Kanton fest. Im Kanton Zürich kostet die technische Prüfung CHF 30 pro Prüfeinheit (Stand 2026).'),
  ('Was passiert, wenn mein Töff Mängel hat?','Kleine Mängel musst du innert der Frist auf dem Prüfbericht beheben. Ist der Töff nicht betriebssicher, darfst du nicht mehr damit fahren.'),
 ],
 src='Art. 33 VTS (SR 741.41); Strassenverkehrsamt Kanton Zürich, Fahrzeugprüfungen und Gebührenübersicht'),

dict(
 slug='ratgeber/toeff-laerm-auspuff.html',
 title='Töff-Lärm: Welcher Auspuff ist erlaubt und was droht, wenn er zu laut ist?',
 seo='Töff zu laut? Lärm-Regeln, Grenzwerte & Bussen | Passform',
 desc='Welcher Töff-Auspuff ist in der Schweiz legal? Lärm-Grenzwerte, dB-Killer, Klappenauspuff, Pop & Bang und Bussen bis CHF 10 000 einfach erklärt.',
 kurz='Erlaubt ist ein Auspuff, der für deinen Töff-Typ genehmigt ist (EG/ECE-Prüfzeichen) und mit eingebautem dB-Killer gefahren wird. Alles, was den Töff absichtlich lauter macht, ist verboten. Seit 2025 auch Knallgeräusche aus dem Auspuff, selbst wenn sie ab Werk programmiert sind.',
 teile=[
  ('Wie laut darf ein Töff sein?', '''<p>Für die Typengenehmigung gelten Grenzwerte bei der Vorbeifahrt-Messung (gemessen zwischen 20 und 80 km/h):</p>
<div class="scroll"><table><thead><tr><th>Hubraum</th><th>Grenzwert</th></tr></thead><tbody>
<tr><td>bis 80 cm³</td><td>75 dB(A)</td></tr>
<tr><td>bis 175 cm³</td><td>77 dB(A)</td></tr>
<tr><td>über 175 cm³</td><td>80 dB(A)</td></tr>
</tbody></table></div>
<p>Bei einer Polizeikontrolle wird meist das Standgeräusch gemessen, in 0,5 m Abstand vom Auspuff. Der Vergleichswert steht im Fahrzeugausweis bzw. in der Typengenehmigung. Weicht der Wert ab, wirst du zur Nachkontrolle beim Strassenverkehrsamt aufgeboten.</p>'''),
  ('Erlaubt', '''<ul>
<li>Original-Auspuff, unverändert.</li>
<li>Zubehör-Auspuff mit EG- oder ECE-Genehmigung <strong>für deinen Töff-Typ</strong>. Das Prüfzeichen ist auf dem Schalldämpfer eingeschlagen. Ersatz-Schalldämpfer müssen gleich wirksam sein wie das Original (Art. 53 VTS).</li>
<li>Klappenauspuff, wenn er genehmigt ist und in allen Fahrmodi die Grenzwerte einhält.</li>
</ul>
<p>Genehmigte Auspuffe für dein Modell findest du im Teilekatalog: '''+AUSPUFF_LINKS+'''.</p>'''),
  ('Verboten', '''<ul>
<li>dB-Killer ausbauen oder anbohren.</li>
<li>Racing- oder «Not for road use»-Anlagen, auch wenn sie gleich aussehen wie die zugelassene Version.</li>
<li>Klappen, die nur dazu da sind, den Töff lauter zu machen, oder Klappen-Steuerungen umprogrammieren.</li>
<li>Pop &amp; Bang: Knall- und Böllergeräusche beim Schalten oder Gaswegnehmen. Seit 1. Januar 2025 ausdrücklich verboten, auch wenn sie der Hersteller ab Werk eingebaut hat (z. B. im Sportmodus).</li>
<li>Unnötig laut fahren: hohe Drehzahlen in tiefen Gängen, zu schnelles Anfahren, Herumfahren in Ortschaften, Motor im Stand laufen lassen.</li>
</ul>'''),
  ('Was droht bei zu viel Lärm?', '''<ul>
<li><strong>Unnötiger Lärm</strong> (Art. 42 SVG, Art. 33 VRV): Anzeige, die Busse legt das Gericht fest, bis CHF 10 000.</li>
<li><strong>Motor im Stand laufen lassen:</strong> Ordnungsbusse CHF 80 (seit 2025, vorher CHF 60).</li>
<li><strong>Illegal veränderter Auspuff:</strong> Anzeige, Aufgebot zur Nachkontrolle beim Strassenverkehrsamt. Bis der Töff wieder dem Fahrzeugausweis entspricht, darfst du damit nicht fahren.</li>
<li><strong>Versicherung:</strong> Bei einem Unfall mit einem illegal umgebauten Töff kann die Versicherung Leistungen kürzen oder Rückgriff nehmen.</li>
</ul>
<p>Lärmblitzer, also automatische Lärm-Messanlagen, wurden in der Schweiz getestet. Bei einem Versuch in Genf waren rund 70 % der zu lauten Fahrzeuge Töffs. Flächendeckend eingesetzt werden sie noch nicht. Die Kantone machen aber gezielte Kontrollen, vor allem auf beliebten Töff-Strecken.</p>'''),
  ('Worauf achten beim Auspuff-Kauf?', '''<ol>
<li>Steht im Produktnamen «EG-BE», «E-geprüft» oder eine E-Nummer? «Racing», «Competition» oder «Not homologated» heisst: nur Rennstrecke.</li>
<li>Gilt die Genehmigung für <strong>deinen</strong> Typ und Jahrgang? Euro 5 und Euro 5+ haben oft eigene Versionen.</li>
<li>Komplettanlage oder Krümmer dazu? Ein genehmigter Endtopf mit einem Racing-Krümmer ist nicht mehr genehmigt.</li>
<li>Papiere aufbewahren und bei der MFK mitnehmen.</li>
</ol>'''),
 ],
 faq=[
  ('Ist ein Zubehör-Auspuff in der Schweiz legal?','Ja, wenn er für deinen Töff-Typ genehmigt ist (EG- oder ECE-Prüfzeichen) und der dB-Killer eingebaut bleibt. Eintragen musst du ihn dann nicht.'),
  ('Darf ich den dB-Killer ausbauen?','Nein. Ohne dB-Killer gilt die Genehmigung nicht mehr, der Töff ist dann illegal verändert.'),
  ('Sind Pop & Bang-Geräusche erlaubt?','Nein. Seit 1. Januar 2025 ist unnötiger Lärm durch Knallgeräusche aus dem Auspuff verboten, auch wenn sie ab Werk programmiert sind.'),
  ('Wie hoch ist die Busse für einen zu lauten Töff?','Unnötiger Lärm wird angezeigt, die Busse legt das Gericht fest, bis CHF 10 000. Den Motor unnötig im Stand laufen lassen kostet CHF 80 Ordnungsbusse.'),
 ],
 src='ASTRA, Lärmvorschriften für Personenwagen und Motorräder; Art. 42 SVG, Art. 33 VRV, Art. 53 VTS; Teilrevision VRV per 01.01.2025'),

dict(
 slug='ratgeber/umbau-eintragen-ablauf.html',
 title='Töff-Umbau eintragen lassen: So läuft es beim Strassenverkehrsamt',
 seo='Töff-Umbau eintragen lassen: Ablauf, Papiere & Kosten | Passform',
 desc='Lenker, Hebel oder Fahrwerk umgebaut? So lässt du den Umbau beim Strassenverkehrsamt prüfen und im Fahrzeugausweis eintragen: Papiere, Termin, Kosten.',
 kurz='Melde- und prüfpflichtige Umbauten (Kategorie C bis H) musst du beim Strassenverkehrsamt deines Kantons prüfen lassen. Dafür brauchst du je nach Teil eine Eignungserklärung des Herstellers oder einen Prüfstellen-Nachweis. Nach der Prüfung steht der Umbau im Fahrzeugausweis.',
 teile=[
  ('Muss ich meinen Umbau eintragen?', '''<p>Das hängt von der Kategorie in der asa-Richtlinie 2b ab. Bei Kategorie A und B musst du nichts melden. Ab Kategorie C muss der Umbau gemeldet und meist geprüft werden. Typische Beispiele:</p>
<ul>
<li><strong>Kein Eintrag:</strong> genehmigter Auspuff, Blinker mit Prüfzeichen, Spiegel, Sturzpads, Sitzbank.</li>
<li><strong>Eintrag nötig:</strong> Zubehör-Hebel, Lenker mit anderer Form oder Lenkererhöhung, Fussrasten an anderer Position, Tieferlegung über 30 mm, andere Räder.</li>
</ul>
<p>Die ganze Übersicht findest du im Ratgeber <a href="eintragen-toeff-schweiz.html">Was muss eingetragen werden?</a> und pro Teil im <a href="../index.html">Teilekatalog</a>.</p>'''),
  ('Schritt für Schritt', '''<ol>
<li><strong>Papiere besorgen:</strong> Je nach Kategorie brauchst du eine Eignungserklärung des Teileherstellers (Kat. E), einen Nachweis einer anerkannten Prüfstelle (Kat. F) oder eine Bestätigung des Fahrzeugherstellers (Kat. G). Frag den Shop oder Hersteller vor dem Kauf danach. Eine deutsche ABE allein reicht in der Schweiz nicht automatisch.</li>
<li><strong>Fachgerecht montieren:</strong> Kabel und Leitungen dürfen nicht zu kurz oder geknickt sein, Schrauben mit dem richtigen Drehmoment anziehen.</li>
<li><strong>Termin buchen:</strong> Beim Strassenverkehrsamt deines Kantons, meist online. Du brauchst die Stammnummer (Fahrzeugausweis, Ziffer 18), ein Foto oder Scan des Fahrzeugausweises und eine kurze Beschreibung des Umbaus. In Zürich kommt die Bestätigung innert etwa 2 Arbeitstagen.</li>
<li><strong>Vorführen:</strong> Fahrzeugausweis und alle Papiere zum Umbau mitnehmen. Der Experte prüft das Teil und die Montage.</li>
<li><strong>Eintrag:</strong> Ist alles in Ordnung, wird der Umbau im Fahrzeugausweis eingetragen bzw. du bekommst einen neuen Ausweis.</li>
</ol>'''),
  ('Was kostet das Eintragen?', '''<p>Die Gebühren legt der Kanton fest. Beispiel Kanton Zürich: Das Prüfen von technischen Änderungen kostet CHF 30 pro Prüfeinheit (Stand 2026). Dazu kommen je nach Kanton Kosten für einen neuen Fahrzeugausweis und, falls nötig, für ein Prüfstellen-Gutachten. Mehrere Umbauten lässt du am besten zusammen prüfen.</p>'''),
  ('Tipps', '''<ul>
<li>Kauf am besten Teile, bei denen die Papiere dabei sind. Im Teilekatalog steht pro Teil, was nötig ist.</li>
<li>Viele Töff-Garagen erledigen Umbau und Abnahme für dich.</li>
<li>Steht bald die <a href="mfk-toeff.html">MFK</a> an, frag, ob du den Umbau gleich mit prüfen lassen kannst.</li>
<li>Fällt der Töff bei der Prüfung durch, darfst du je nach Mangel nicht weiterfahren. In Zürich gilt dann: kein Versicherungsschutz, Abtransport auf eigene Kosten.</li>
</ul>'''),
 ],
 faq=[
  ('Welche Papiere brauche ich für den Eintrag?','Je nach Teil eine Eignungserklärung des Teileherstellers, einen Nachweis einer anerkannten Prüfstelle oder eine Bestätigung des Fahrzeugherstellers. Dazu immer den Fahrzeugausweis.'),
  ('Reicht eine deutsche ABE in der Schweiz?','Nicht automatisch. Die Schweiz anerkennt EG- und ECE-Genehmigungen. Eine reine deutsche ABE musst du beim Strassenverkehrsamt prüfen lassen.'),
  ('Was kostet es, einen Umbau einzutragen?','Das legt der Kanton fest. In Zürich kostet die Prüfung einer technischen Änderung CHF 30 pro Prüfeinheit (Stand 2026), dazu je nach Fall ein neuer Fahrzeugausweis.'),
 ],
 src='asa-Richtlinie 2b «Abändern und Umbauen von Motorrädern», Ausgabe 2026; Strassenverkehrsamt Kanton Zürich, Technische Änderungen prüfen lassen und Gebührenübersicht'),

dict(
 slug='ratgeber/toeffteile-ausland-bestellen.html',
 title='Töffteile im Ausland bestellen: Zoll, MWST und Gebühren',
 seo='Töffteile im Ausland bestellen: Zoll, MWST & Gebühren | Passform',
 desc='Was kostet ein Töffteil aus Deutschland oder Italien wirklich? Zoll, 8,1 % MWST, Verzollungsgebühr der Post, Rechenbeispiel und Tipps zur Genehmigung.',
 kurz='Zoll zahlst du für Töffteile seit 2024 keinen mehr. Dazu kommen aber 8,1 % Schweizer MWST und die Verzollungsgebühr des Paketdienstes. Bei der Post sind das CHF 13 plus 3 % des Warenwerts. Shops mit Preisen «inkl. MWST und Zoll» für die Schweiz sind dagegen Endpreise.',
 teile=[
  ('Welche Kosten kommen dazu?', '''<ul>
<li><strong>Zoll:</strong> keiner. Die Schweiz hat am 1. Januar 2024 die Zölle auf Industrieprodukte abgeschafft, dazu gehören auch Töffteile.</li>
<li><strong>MWST:</strong> 8,1 % auf Warenwert inklusive Versandkosten. Beträgt die MWST höchstens CHF 5, wird sie nicht erhoben. Das gilt etwa bis zu einem Warenwert von CHF 62.</li>
<li><strong>Verzollungsgebühr Post:</strong> CHF 13 bei Sendungen aus der EU (CHF 16 aus anderen Ländern) plus 3 % des Warenwerts, höchstens CHF 70, zuzüglich MWST. Online bezahlt CHF 1.50 günstiger. DHL, UPS und andere Kuriere haben eigene Tarife, oft teurer.</li>
<li><strong>Ausländische MWST:</strong> Liefert ein Shop aus der EU in die Schweiz, sollte er die deutsche, italienische usw. MWST abziehen. Prüf an der Kasse, ob der Preis mit Lieferland Schweiz sinkt.</li>
</ul>'''),
  ('Rechenbeispiel', f'''<p>Auspuff-Endtopf aus Deutschland, per Post geliefert:</p>
<div class="scroll"><table><tbody>
<tr><td>Warenwert (ohne deutsche MWST)</td><td class="n">CHF {chf(_w)}</td></tr>
<tr><td>Versand</td><td class="n">CHF {chf(_v)}</td></tr>
<tr><td>Schweizer MWST 8,1 %</td><td class="n">CHF {chf(_mwst)}</td></tr>
<tr><td>Verzollung Post (13 + 3 %, inkl. MWST)</td><td class="n">CHF {chf(_post)}</td></tr>
<tr><td><strong>Total</strong></td><td class="n"><strong>CHF {chf(_tot)}</strong></td></tr>
</tbody></table></div>
<p>Rund CHF {round(_tot-_basis)} mehr als im Shop angezeigt. Bei Teilen unter etwa CHF 60 fallen MWST und Verzollung meist ganz weg. Im <a href="../index.html">Teilekatalog</a> rechnen wir bei Shops im Ausland mit einer Schätzung (+8,1 % MWST + CHF 20), damit du die Preise fair vergleichen kannst.</p>'''),
  ('Schweizer Shops und «verzollte» Preise', '''<p>Einige grosse Händler haben Shops für die Schweiz mit Preisen inklusive Schweizer MWST und Zoll, zum Beispiel Louis.ch oder Motea CH. Dort zahlst du an der Haustür nichts mehr. Im Teilekatalog steht bei jedem Angebot, ob der Preis schon verzollt ist.</p>'''),
  ('Achtung bei der Genehmigung', '''<p>Ein Teil aus dem Ausland ist nicht automatisch in der Schweiz zugelassen:</p>
<ul>
<li>EG- und ECE-Genehmigungen (E-Nummer) gelten auch in der Schweiz.</li>
<li>Eine reine deutsche ABE reicht nicht automatisch. Dann musst du das Teil meist eintragen lassen, siehe <a href="umbau-eintragen-ablauf.html">Umbau eintragen lassen</a>.</li>
<li>Viele Shops verkaufen Racing-Versionen neben der zugelassenen Version. Achte auf «EG-BE» oder «E-geprüft» im Namen, siehe <a href="toeff-laerm-auspuff.html">Töff-Lärm und Auspuff</a>.</li>
</ul>'''),
  ('Rücksendung und Garantie', '''<p>Eine Rücksendung ins Ausland kostet oft mehr als innerhalb der Schweiz. Die bezahlte Schweizer MWST kannst du bei einer Rücksendung zurückfordern, frag dafür beim Paketdienst nach. Bei teuren Teilen lohnt sich ein Blick, ob ein Schweizer Shop ähnlich günstig ist.</p>'''),
 ],
 faq=[
  ('Muss ich für Töffteile aus Deutschland Zoll zahlen?','Nein. Seit dem 1. Januar 2024 erhebt die Schweiz keine Zölle mehr auf Industrieprodukte. Es fallen aber 8,1 % MWST und die Verzollungsgebühr an.'),
  ('Ab welchem Betrag zahle ich MWST bei Auslandbestellungen?','Die MWST wird erhoben, wenn sie mehr als CHF 5 beträgt. Das ist etwa ab einem Warenwert von CHF 62 (inkl. Versand) der Fall.'),
  ('Was kostet die Verzollung bei der Post?',f'CHF 13 für Sendungen aus der EU, CHF 16 aus anderen Ländern, plus 3 % des Warenwerts, maximal CHF 70, zuzüglich MWST. Bei Online-Zahlung CHF 1.50 weniger.'),
 ],
 src='Bundesamt für Zoll und Grenzsicherheit (BAZG), Interneteinkauf und Postsendungen; Die Post, Importverzollung (Tarif 2026)'),
]

def artikel_seiten():
    out = []
    links = ''.join(f'<li><a href="{os.path.basename(A["slug"])}">{e(A["title"])}</a></li>' for A in ARTIKEL)
    for A in ARTIKEL:
        weitere = ''.join(f'<li><a href="{os.path.basename(B["slug"])}">{e(B["title"])}</a></li>' for B in ARTIKEL if B is not A)
        body = f'''<h1>{e(A["title"])}</h1>
<div class="answer"><strong>Kurz gesagt:</strong> {e(A["kurz"])}</div>
{''.join(f'<h2>{e(h)}</h2>{x}' for h, x in A["teile"])}
<h2>Häufige Fragen</h2>
{''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in A["faq"])}
<h2>Weitere Ratgeber</h2><ul><li><a href="eintragen-toeff-schweiz.html">Töff umbauen: Was muss in der Schweiz eingetragen werden?</a></li>{weitere}</ul>'''
        ld = {'@context':'https://schema.org','@type':'FAQPage','mainEntity':[{'@type':'Question','name':q,'acceptedAnswer':{'@type':'Answer','text':a}} for q, a in A['faq']]}
        out.append(page(A['slug'], A['seo'], A['desc'], body,
            [('Passform','index.html'),('Ratgeber','ratgeber/eintragen-toeff-schweiz.html'),(A['title'].split(':')[0],None)], [ld], src=A['src']))
    return out, links

ARTIKEL += [
dict(
 slug='ratgeber/toeff-drosseln-a35kw.html',
 title='Töff drosseln für Kategorie A 35 kW: Regeln und Ablauf',
 seo='Töff drosseln Schweiz: Kategorie A 35 kW, Regeln & Eintrag | Passform',
 desc='Welche Töffs darfst du mit dem Ausweis A beschränkt (35 kW) fahren? Grenzwerte, Drosselung um höchstens 50 %, Eintrag im Ausweis und Kosten.',
 kurz='Mit dem Ausweis A beschränkt darfst du Töffs mit höchstens 35 kW und höchstens 0,20 kW pro kg Leergewicht fahren. Ein stärkerer Töff darf dafür um höchstens 50 % gedrosselt werden. Die Drosselung muss im Fahrzeugausweis eingetragen sein.',
 teile=[
  ('Die Grenzwerte', '''<ul>
<li><strong>Leistung:</strong> höchstens 35 kW (rund 48 PS).</li>
<li><strong>Leistungsgewicht:</strong> höchstens 0,20 kW pro kg Leergewicht.</li>
<li><strong>Drosselung:</strong> Bei Töffs, die ab dem 1. Januar 2018 in die Schweiz eingeführt oder hier hergestellt wurden, darf die Leistung um höchstens 50 % reduziert werden. Ein Töff mit 95 kW lässt sich also nicht auf 35 kW drosseln.</li>
</ul>
<p>Viele Hersteller bieten ihre Mittelklasse-Modelle direkt als 35-kW-Version an oder liefern einen offiziellen Drossel-Kit. Das ist der einfachste Weg.</p>'''),
  ('So kommt die Drosselung in den Fahrzeugausweis', '''<ol>
<li><strong>Drosseln lassen:</strong> In der Regel macht das die Markenvertretung, per Software oder mechanischem Anschlag.</li>
<li><strong>Nachweis:</strong> Es braucht einen Leistungsnachweis, zum Beispiel eine schriftliche Bestätigung des Inhabers der Typengenehmigung, ein Certificate of Conformity (CoC) mit alter und neuer Leistung oder eine Freigabe einer anerkannten Prüfstelle.</li>
<li><strong>Gesuch:</strong> Die Markenvertretung reicht das Gesuch beim Strassenverkehrsamt ein, mit Fotos von Fahrzeugausweis und Herstellerschild und einer Umbaubestätigung.</li>
<li><strong>Neuer Ausweis:</strong> Nach der Bestätigung wird der Fahrzeugausweis geändert. Im Kanton Zürich kostet die Gesuchsbearbeitung CHF 60 (Stand 2026).</li>
</ol>
<p>Hast du einen Zubehör-Auspuff montiert, braucht es zusätzlich eine Lieferantenbestätigung mit Leistungsangaben.</p>'''),
  ('Zubehör an einem gedrosselten Töff', '''<p>Alles, was die Leistung verändern kann, ist heikel: Auspuff, Luftfilter, Übersetzung, Software. Achte darauf, dass die Genehmigung des Teils auch für die gedrosselte Version gilt. Im <a href="../index.html">Teilekatalog</a> siehst du pro Teil, ob es für dein Modell zugelassen ist. Mehr zum Auspuff steht im Ratgeber <a href="toeff-laerm-auspuff.html">Töff-Lärm und Auspuff</a>.</p>'''),
  ('Nach zwei Jahren: A unbeschränkt', '''<p>Nach mindestens zwei Jahren klagloser Fahrpraxis mit dem Ausweis A beschränkt kannst du die Kategorie A unbeschränkt beantragen. Danach kannst du deinen Töff wieder entdrosseln lassen. Auch das muss im Fahrzeugausweis eingetragen werden.</p>'''),
 ],
 faq=[
  ('Welche Töffs darf ich mit dem Ausweis A 35 kW fahren?','Töffs mit höchstens 35 kW Leistung und höchstens 0,20 kW pro kg Leergewicht, auch gedrosselte Töffs, wenn die Drosselung im Fahrzeugausweis eingetragen ist.'),
  ('Wie stark darf ein Töff gedrosselt werden?','Bei Töffs, die ab dem 1. Januar 2018 eingeführt wurden, um höchstens 50 % der Leistung.'),
  ('Was kostet das Eintragen der Drosselung?','Im Kanton Zürich verrechnet das Strassenverkehrsamt CHF 60 für das Gesuch (Stand 2026). Dazu kommen die Kosten der Markenvertretung für die Drosselung.'),
 ],
 src='Strassenverkehrsamt Kanton Zürich, Leistungsänderung bei einem Motorrad; Kanton Aargau, Kategorie A 35 kW; Verkehrszulassungsverordnung (VZV)'),

dict(
 slug='ratgeber/led-licht-toeff.html',
 title='LED-Licht am Töff: Was ist in der Schweiz erlaubt?',
 seo='LED am Töff: Scheinwerfer, Blinker, Nachrüstlampen | Passform',
 desc='LED-Scheinwerfer, LED-Blinker, LED-Rücklicht und LED-Nachrüstlampen (H4/H7): Was ist am Töff in der Schweiz erlaubt, was muss eingetragen werden?',
 kurz='Jede Leuchte am Töff braucht in der Schweiz eine Typengenehmigung, auch LED-Leuchtmittel. Eine komplette LED-Leuchte mit E-Prüfzeichen darfst du ohne Eintrag montieren. Bei LED-Nachrüstlampen für Halogen-Scheinwerfer gilt eine deutsche Zulassung nicht automatisch.',
 teile=[
  ('Die Grundregel', '''<p>Beleuchtungseinrichtungen inklusive Leuchtmittel müssen in der Schweiz typengenehmigt sein (asa-Richtlinie 2b, Kategorie B). Erkennbar ist das am Prüfzeichen auf der Leuchte: ein grosses E oder kleines e mit einer Zahl im Kreis bzw. Rechteck, dazu ein Kürzel für die Funktion.</p>'''),
  ('Was geht ohne Eintrag?', '''<ul>
<li><strong>LED-Blinker</strong> mit E-Prüfzeichen (vorne und hinten jeweils passend zugelassen). Oft braucht es ein LED-Relais oder einen Lastwiderstand, damit sie normal schnell blinken.</li>
<li><strong>LED-Rücklicht oder Kombi-Leuchten</strong> (Blinker + Rück- + Bremslicht) mit Prüfzeichen.</li>
<li><strong>Kompletter LED-Scheinwerfer</strong> mit E-Prüfzeichen für Abblend- und Fernlicht, korrekt eingestellt.</li>
<li><strong>LED-Kennzeichenbeleuchtung</strong> mit Prüfzeichen.</li>
</ul>
<p>Passende Teile für dein Modell findest du im <a href="../index.html">Teilekatalog</a> unter Blinker und Licht.</p>'''),
  ('Was ist heikel oder verboten?', '''<ul>
<li><strong>LED-Nachrüstlampen (H4/H7) im Halogen-Scheinwerfer:</strong> In Deutschland gibt es dafür Zulassungen (ABG) für bestimmte Modelle. Diese gelten in der Schweiz nicht automatisch. Frag vor dem Kauf beim Strassenverkehrsamt deines Kantons nach. Billige LED-Lampen ohne Zulassung sind verboten und blenden oft.</li>
<li><strong>Getönte Gläser, Folien und Blenden</strong> über der Leuchtfläche: nur mit Gesamtgenehmigung oder Prüfbericht.</li>
<li><strong>Xenon statt Halogen:</strong> nur mit Gesamtgenehmigung oder Prüfbericht.</li>
<li><strong>Zusatzscheinwerfer:</strong> insgesamt höchstens zwei pro Funktion, paarweise symmetrisch.</li>
<li><strong>Farbige Lichter</strong> oder Unterboden-LEDs: nicht zulässig.</li>
</ul>'''),
  ('Tipps für den Einbau', '''<ul>
<li>Nach dem Einbau eines Scheinwerfers die Leuchtweite einstellen lassen, sonst blendest du den Gegenverkehr.</li>
<li>Bei LED-Blinkern das Relais oder den Lastwiderstand nicht vergessen.</li>
<li>Papiere und Verpackung mit Prüfzeichen aufbewahren und bei der <a href="mfk-toeff.html">MFK</a> mitnehmen.</li>
</ul>
<p>Eine Schritt-für-Schritt-Anleitung gibt es für <a href="einbau-heckblinker-atto-df.html">Heck-Blinker mit Rück- und Bremslicht</a>.</p>'''),
 ],
 faq=[
  ('Darf ich LED-Blinker am Töff montieren?','Ja, wenn sie ein E-Prüfzeichen haben. Eintragen musst du sie nicht.'),
  ('Sind LED-Nachrüstlampen H4 oder H7 in der Schweiz erlaubt?','Nur mit einer in der Schweiz gültigen Genehmigung für deinen Scheinwerfer. Eine deutsche ABG gilt nicht automatisch. Frag vor dem Kauf beim Strassenverkehrsamt nach.'),
  ('Brauche ich für einen LED-Scheinwerfer einen Eintrag?','Nein, wenn der komplette Scheinwerfer ein E-Prüfzeichen für Abblend- und Fernlicht hat und korrekt eingestellt ist.'),
 ],
 src='asa-Richtlinie 2b «Abändern und Umbauen von Motorrädern», Ausgabe 2026, Ziff. 4.4; motorradonline.de, LED am Motorrad nachrüsten (2024)'),

dict(
 slug='ratgeber/toeff-tieferlegen.html',
 title='Töff tieferlegen: Was ist in der Schweiz erlaubt?',
 seo='Töff tieferlegen in der Schweiz: bis 30 mm ohne Eintrag | Passform',
 desc='Töff tieferlegen: bis 30 mm ohne Eintrag, darüber melde- und prüfpflichtig. Möglichkeiten (Kit, Gabel, Sitzbank), worauf du achten musst und was die MFK prüft.',
 kurz='Eine Tieferlegung bis 30 mm ist ohne Eintrag erlaubt. Mehr ist melde- und prüfpflichtig, mit Eignungserklärung des Herstellers oder Prüfstellen-Bericht. Oft reicht schon eine tiefere Sitzbank, die du ohne Eintrag montieren darfst.',
 teile=[
  ('Die Regel', '''<ul>
<li><strong>Bis 30 mm</strong> tiefer oder höher: Kategorie A, kein Eintrag.</li>
<li><strong>Mehr als 30 mm</strong> mit Tieferlegungskit: Kategorie E, melde- und prüfpflichtig, mit Eignungserklärung des Herstellers für deinen Töff-Typ.</li>
<li><strong>Eigene Umbauten</strong> ohne Herstellerfreigabe: Kategorie F, Bericht einer anerkannten Prüfstelle nötig.</li>
</ul>
<p>Die Regel und passende Teile pro Modell findest du im <a href="../index.html">Teilekatalog</a> unter Fahrwerk.</p>'''),
  ('Die Möglichkeiten', '''<div class="scroll"><table><thead><tr><th>Lösung</th><th>Wirkung</th><th>Eintrag</th></tr></thead><tbody>
<tr><td>Tiefere Sitzbank</td><td>meist 20–40 mm tiefer sitzen</td><td>nein</td></tr>
<tr><td>Tieferlegungskit (Umlenkhebel, Koppelstangen)</td><td>hinten tiefer, oft 20–50 mm</td><td>über 30 mm ja</td></tr>
<tr><td>Gabel in den Brücken durchschieben</td><td>vorne tiefer, passend zum Heck</td><td>Teil der Tieferlegung</td></tr>
<tr><td>Kürzeres Federbein</td><td>hinten tiefer</td><td>über 30 mm ja</td></tr>
</tbody></table></div>
<p>Wichtig: Vorne und hinten müssen zusammenpassen, sonst ändert sich das Fahrverhalten stark.</p>'''),
  ('Worauf du achten musst', '''<ul>
<li><strong>Seitenständer:</strong> Nach der Tieferlegung steht der Töff oft fast senkrecht und kippt leicht um. Viele Kits haben einen kürzeren Ständer oder eine Anleitung zum Anpassen.</li>
<li><strong>Bodenfreiheit und Schräglage:</strong> Auspuff, Fussrasten und Ständer setzen früher auf.</li>
<li><strong>Federweg:</strong> Das Hinterrad darf beim vollen Einfedern nirgends anschlagen, auch mit Beifahrer.</li>
<li><strong>Scheinwerfer:</strong> Nach der Tieferlegung die Leuchtweite neu einstellen.</li>
<li><strong>Papiere:</strong> Eignungserklärung oder Gutachten aufbewahren und bei der <a href="mfk-toeff.html">MFK</a> mitnehmen.</li>
</ul>
<p>Muss der Umbau eingetragen werden, steht der Ablauf im Ratgeber <a href="umbau-eintragen-ablauf.html">Umbau eintragen lassen</a>.</p>'''),
 ],
 faq=[
  ('Wie viel darf ich meinen Töff ohne Eintrag tieferlegen?','Bis 30 mm. Darüber ist der Umbau melde- und prüfpflichtig.'),
  ('Muss ich eine tiefere Sitzbank eintragen?','Nein. Sitzbänke darfst du ohne Eintrag ändern oder ersetzen, sie müssen aber fest am Rahmen sitzen.'),
  ('Was brauche ich für den Eintrag einer Tieferlegung?','Eine Eignungserklärung des Kit-Herstellers für deinen Töff-Typ oder einen Bericht einer anerkannten Prüfstelle.'),
 ],
 src='asa-Richtlinie 2b «Abändern und Umbauen von Motorrädern», Ausgabe 2026, Ziff. 4.5.4 und 4.7.3.1'),
]

ARTIKEL += [
dict(
 slug='ratgeber/illegaler-umbau-toeff-folgen.html',
 title='Illegaler Umbau am Töff: Busse, Versicherung und Folgen',
 seo='Illegaler Umbau am Töff: Busse, Versicherung & Folgen | Passform',
 desc='Was passiert, wenn die Polizei an deinem Töff ein nicht zugelassenes Teil findet? Bussen, Nachprüfung, Rückgriff der Versicherung und wie du es vermeidest.',
 kurz='Wer einen Töff fährt, der nicht den Vorschriften entspricht, wird gebüsst (Art. 93 SVG). Kleine Mängel kosten eine Ordnungsbusse, zum Beispiel CHF 60 für ein falsch angebrachtes Kontrollschild. Bei grösseren Umbauten folgt meist eine Anzeige und eine Nachprüfung beim Strassenverkehrsamt. Nach einem Unfall kann die Versicherung zudem Geld von dir zurückfordern.',
 teile=[
  ('Was das Gesetz sagt', '''<ul>
<li><strong>Vorschriftsgemäss fahren:</strong> Fahrzeuge dürfen nur in betriebssicherem und vorschriftsgemässem Zustand verkehren (Art. 29 SVG).</li>
<li><strong>Änderungen melden:</strong> Der Halter muss Änderungen am Fahrzeug unverzüglich dem Strassenverkehrsamt melden. Genannt sind unter anderem Eingriffe, die Abgas oder Geräusch verändern, nicht für den Typ genehmigte Auspuffanlagen und Räder, Änderungen an Übersetzung, Lenkung und Bremsen (Art. 34 Abs. 2 VTS).</li>
<li><strong>Strafe:</strong> Mit Busse wird bestraft, wer ein Fahrzeug führt, von dem er weiss oder wissen kann, dass es den Vorschriften nicht entspricht. Das gilt auch für den Halter, der das duldet (Art. 93 Abs. 2 SVG).</li>
</ul>
<p>Welche Teile ohne Eintrag erlaubt sind, steht im Ratgeber <a href="eintragen-toeff-schweiz.html">Was muss eingetragen werden?</a> und pro Modell im <a href="../index.html">Teilekatalog</a>.</p>'''),
  ('Bussen bei der Kontrolle', '''<p>Für einige einfache Mängel gibt es feste Ordnungsbussen (Ordnungsbussenverordnung, Stand 2026):</p>
<div class="scroll"><table><thead><tr><th>Mangel</th><th>Busse</th></tr></thead><tbody>
<tr><td>Kontrollschild nicht vorschriftsgemäss angebracht (z. B. zu flach)</td><td class="n">CHF 60</td></tr>
<tr><td>Kontrollschild nicht gut lesbar</td><td class="n">CHF 60</td></tr>
<tr><td>Töff ohne fest angebrachten Rückstrahler</td><td class="n">CHF 60</td></tr>
<tr><td>Mangelhafter Reifen</td><td class="n">CHF 100</td></tr>
<tr><td>Fahren ohne Kontrollschild</td><td class="n">CHF 140</td></tr>
</tbody></table></div>
<p>Für nicht genehmigte Teile wie einen Racing-Auspuff, nicht zugelassene Blinker oder einen geänderten Rahmen gibt es keine feste Ordnungsbusse. Die Polizei zeigt dich dann an. Die Busse legt die Staatsanwaltschaft fest, dazu kommen Verfahrenskosten. Das wird schnell deutlich teurer als eine Ordnungsbusse.</p>'''),
  ('Nachprüfung beim Strassenverkehrsamt', '''<p>Weist ein Töff bei einer Kontrolle erhebliche Mängel auf, meldet ihn die Polizei dem Strassenverkehrsamt. Er muss dann nachgeprüft werden (Art. 34 Abs. 1 VTS). Bis dahin musst du den Originalzustand wiederherstellen oder den Umbau mit den nötigen Papieren eintragen lassen. Wie das geht, steht in <a href="umbau-eintragen-ablauf.html">Umbau eintragen lassen</a>. Auch an der periodischen <a href="mfk-toeff.html">MFK</a> fallen nicht zugelassene Teile auf.</p>'''),
  ('Versicherung: Rückgriff nach einem Unfall', '''<ul>
<li><strong>Haftpflicht:</strong> Sie zahlt den Geschädigten immer, auch bei einem illegalen Umbau. Sie darf aber auf dich Rückgriff nehmen, soweit sie nach Vertrag oder Versicherungsvertragsgesetz ihre Leistung kürzen dürfte (Art. 65 Abs. 3 SVG). Das ist etwa der Fall, wenn du den Unfall grobfahrlässig verursacht hast (Art. 14 Abs. 2 VVG).</li>
<li><strong>Kasko:</strong> Ein Umbau kann eine Gefahrserhöhung sein. Wann du sie der Versicherung melden musst, regelt dein Vertrag (Art. 28 VVG). Lies die Bedingungen und melde teures Zubehör, sonst ist es im Schadenfall oft nicht oder nur teilweise versichert.</li>
</ul>
<p>Wie viel die Versicherung kürzt, hängt vom Einzelfall ab, etwa davon, ob der Umbau zum Unfall beigetragen hat. Im Zweifel frag deine Versicherung, bevor du umbaust.</p>'''),
  ('So bist du auf der sicheren Seite', '''<ul>
<li>Nur Teile mit E-Prüfzeichen oder EG-/ECE-Genehmigung für dein Modell kaufen.</li>
<li>Genehmigungsblatt, Lieferantenbestätigung oder Eignungserklärung immer mitführen oder aufbewahren.</li>
<li>Bei Auspuff, Rädern, Übersetzung, Bremsen und Rahmen vor dem Kauf klären, ob ein Eintrag nötig ist.</li>
<li>Originalteile aufbewahren, damit du den Serienzustand jederzeit zurückbauen kannst.</li>
</ul>'''),
 ],
 faq=[
  ('Was kostet ein nicht zugelassener Auspuff bei einer Polizeikontrolle?','Dafür gibt es keine feste Ordnungsbusse. Die Polizei zeigt dich an, die Staatsanwaltschaft legt die Busse fest, dazu kommen Verfahrenskosten. Meist muss der Töff zusätzlich zur Nachprüfung.'),
  ('Zahlt die Versicherung bei einem illegalen Umbau?','Die Haftpflicht zahlt den Geschädigten immer. Sie kann aber Rückgriff auf dich nehmen, wenn sie nach Vertrag oder Gesetz ihre Leistung kürzen dürfte, zum Beispiel bei grober Fahrlässigkeit.'),
  ('Muss ich Änderungen am Töff melden?','Ja. Der Halter muss Änderungen unverzüglich dem Strassenverkehrsamt melden, wenn sie meldepflichtig sind, etwa bei Auspuff, Rädern, Übersetzung, Lenkung oder Bremsen (Art. 34 VTS).'),
 ],
 src='Strassenverkehrsgesetz (SVG) Art. 29, 65 und 93, Stand 1. Juli 2026; VTS Art. 34, Stand 1. Oktober 2026; Ordnungsbussenverordnung (OBV) Anhang 1 Ziff. 330, 401, 402, 404 und 407, Stand 1. August 2026; Versicherungsvertragsgesetz (VVG) Art. 14 und 28'),

dict(
 slug='ratgeber/toeff-kennzeichen-vorschriften.html',
 title='Töff-Kennzeichen: Halter, Winkel und Beleuchtung',
 seo='Töff-Kennzeichen Schweiz: Winkel, Höhe, Beleuchtung | Passform',
 desc='Wie steil darf das Töff-Kennzeichen montiert sein? Neigung max. 30° nach oben, Höhe, Lesbarkeit, Beleuchtung auf 20 m, Rückstrahler und Bussen.',
 kurz='Das Kontrollschild muss gut lesbar und möglichst senkrecht montiert sein: höchstens 30° nach oben und 15° nach unten geneigt. Nachts muss es aus 20 m lesbar beleuchtet sein, und ein Rückstrahler ist Pflicht. Ein zu flach montiertes Kennzeichen kostet CHF 60 Busse.',
 teile=[
  ('Die Regeln für das Kontrollschild', '''<ul>
<li><strong>Neigung:</strong> möglichst senkrecht, höchstens 30° nach oben und 15° nach unten (Art. 45 Abs. 2 VTS).</li>
<li><strong>Höhe:</strong> unterer Rand mindestens 0,20 m, oberer Rand höchstens 1,50 m über der Strasse.</li>
<li><strong>Lesbarkeit:</strong> Das hintere Schild muss gerade von hinten und bis 30° seitlich davon lesbar sein.</li>
<li><strong>Nicht verändern:</strong> Kontrollschilder dürfen nicht verbogen, zerschnitten oder unleserlich gemacht werden (Art. 45 Abs. 3 VTS). Ein «gekürztes» oder geknicktes Schild ist also nicht erlaubt.</li>
</ul>'''),
  ('Beleuchtung und Rückstrahler', '''<ul>
<li><strong>Kontrollschildbeleuchtung:</strong> Pflicht am Töff (Art. 140 VTS). Sie muss das Schild möglichst gleichmässig beleuchten, sodass es nachts aus mindestens 20 m lesbar ist. Von hinten darf kein direktes Licht sichtbar sein (Art. 75 Abs. 5 VTS).</li>
<li><strong>Rückstrahler:</strong> hinten ein nicht dreieckiger Rückstrahler, fest angebracht (Art. 140 VTS).</li>
<li><strong>Prüfzeichen:</strong> Kennzeichenleuchte und Rückstrahler müssen typengenehmigt sein. Mehr dazu im Ratgeber <a href="led-licht-toeff.html">LED-Licht am Töff</a>.</li>
</ul>'''),
  ('Kurzer Kennzeichenhalter (Tail Tidy)', '''<p>Ein kurzer Halter ist beliebt, weil er das Heck aufräumt. Achte darauf:</p>
<ul>
<li>Der Halter muss das Schild im erlaubten Winkel halten. Viele Halter für die Rennstrecke stellen es zu flach.</li>
<li>Kennzeichenleuchte und Rückstrahler müssen mit dabei sein und ein Prüfzeichen haben.</li>
<li>Muss dafür der Heckrahmen gekürzt werden, ist das ein Eingriff am Rahmen und braucht einen Prüfbericht. Kläre das vor dem Kauf mit deinem Strassenverkehrsamt.</li>
</ul>
<p>Halter für dein Modell findest du im <a href="../index.html">Teilekatalog</a> unter Kennzeichenhalter. Die Montage zeigt die Anleitung <a href="einbau-kennzeichenhalter.html">Kennzeichenhalter montieren</a>.</p>'''),
  ('Seitliche Kennzeichenhalter', '''<p>Seitliche Halter an der Schwinge gibt es im Handel. Auch sie müssen alle Regeln oben erfüllen: Winkel, Höhe, Lesbarkeit von hinten und Beleuchtung. Das prüft am Ende das Strassenverkehrsamt. Frag vor dem Kauf nach, ob der Halter an deinem Töff akzeptiert wird.</p>'''),
  ('Bussen', '''<div class="scroll"><table><thead><tr><th>Mangel</th><th>Ordnungsbusse</th></tr></thead><tbody>
<tr><td>Kontrollschild nicht vorschriftsgemäss angebracht</td><td class="n">CHF 60</td></tr>
<tr><td>Kontrollschild nicht gut lesbar</td><td class="n">CHF 60</td></tr>
<tr><td>Ohne fest angebrachten Rückstrahler</td><td class="n">CHF 60</td></tr>
<tr><td>Ohne Kontrollschild</td><td class="n">CHF 140</td></tr>
</tbody></table></div>
<p>Mehr zu Bussen und Versicherung im Ratgeber <a href="illegaler-umbau-toeff-folgen.html">Illegaler Umbau am Töff</a>.</p>'''),
 ],
 faq=[
  ('Wie schräg darf das Kennzeichen am Töff sein?','Höchstens 30° nach oben und 15° nach unten geneigt, möglichst senkrecht (Art. 45 Abs. 2 VTS).'),
  ('Ist eine Kennzeichenbeleuchtung am Töff Pflicht?','Ja. Sie muss das Schild so beleuchten, dass es nachts aus mindestens 20 m lesbar ist.'),
  ('Darf ich das Töff-Kennzeichen kürzen oder biegen?','Nein. Kontrollschilder dürfen nicht verändert, verbogen, zerschnitten oder unleserlich gemacht werden.'),
  ('Was kostet ein falsch montiertes Kennzeichen?','Die Ordnungsbusse beträgt CHF 60 (Stand 2026).'),
 ],
 src='VTS Art. 45, 75 und 140, Stand 1. Oktober 2026; Ordnungsbussenverordnung (OBV) Anhang 1 Ziff. 330, 401, 404 und 407, Stand 1. August 2026'),
]

ARTIKEL += [
dict(
 slug='ratgeber/sitzposition-lenker-fussrasten.html',
 title='Sitzposition anpassen: Lenker, Riser, Hebel und Fussrasten',
 seo='Lenker, Riser & Fussrasten am Töff: Was ist erlaubt? | Passform',
 desc='Lenkererhöhung, neuer Lenker, Lenkerenden, Zubehör-Hebel und Fussrasten: Was darfst du in der Schweiz ohne Eintrag tauschen, was ist melde- und prüfpflichtig?',
 kurz='Fussrasten am Originalplatz, Lenkerenden und einen Lenker mit gleicher Klemmung und originalen Kabellängen darfst du ohne Eintrag tauschen. Lenkererhöhungen (Riser), Zubehör-Hebel und Rastenanlagen mit anderem Befestigungspunkt sind melde- und prüfpflichtig.',
 teile=[
  ('Übersicht: Was braucht einen Eintrag?', '''<div class="scroll"><table><thead><tr><th>Umbau</th><th>Kategorie</th><th>Eintrag?</th></tr></thead><tbody>
<tr><td>Anderer Lenker, gleiche Klemmung, Kabel und Leitungen in Originallänge</td><td>A</td><td>Nein</td></tr>
<tr><td>Lenker um höchstens 10 % der Breite kürzen</td><td>A</td><td>Nein</td></tr>
<tr><td>Lenkerenden oder Lenkergewichte, Lenkerbreite bleibt gleich</td><td>A</td><td>Nein</td></tr>
<tr><td>Lenkererhöhung (Riser), neue Klemmung oder Adapter</td><td>E</td><td>Ja, mit Eignungserklärung des Herstellers</td></tr>
<tr><td>Lenker mehr als 10 % kürzen, verlängern, biegen, bohren oder schweissen</td><td>F</td><td>Ja, mit Bericht einer anerkannten Prüfstelle</td></tr>
<tr><td>Zubehör-Hebel für Bremse oder Kupplung</td><td>E</td><td>Ja, mit Eignungserklärung des Herstellers</td></tr>
<tr><td>Hebel oder Pedale an eine andere Stelle versetzt</td><td>D</td><td>Ja</td></tr>
<tr><td>Fussrasten am originalen Befestigungspunkt</td><td>A</td><td>Nein</td></tr>
<tr><td>Rastenanlage oder Fussrasten höher bzw. weiter hinten</td><td>D</td><td>Ja</td></tr>
</tbody></table></div>
<p>Die Regeln stehen in der asa-Richtlinie 2b: Lenker in Ziff. 4.2.3, Bedienungseinrichtungen (Hebel, Pedale) in Ziff. 4.1.5 und Fussrasten in Ziff. 4.6.4.</p>'''),
  ('Was heissen die Kategorien?', '''<ul>
<li><strong>A:</strong> nicht melde- und prüfpflichtig. Einbauen und fahren.</li>
<li><strong>D:</strong> melde- und prüfpflichtig. Du meldest den Umbau beim Strassenverkehrsamt und führst den Töff vor.</li>
<li><strong>E:</strong> melde- und prüfpflichtig, dazu brauchst du eine Eignungserklärung des Teileherstellers für deinen Töff-Typ.</li>
<li><strong>F:</strong> melde- und prüfpflichtig mit Bericht einer anerkannten Prüfstelle.</li>
</ul>
<p>Wie die Anmeldung abläuft, steht im Ratgeber <a href="umbau-eintragen-ablauf.html">Umbau eintragen: Ablauf</a>.</p>'''),
  ('Die häufigsten Fehler', '''<ul>
<li><strong>Riser ohne Papiere:</strong> Eine Lenkererhöhung sieht harmlos aus, ist aber immer melde- und prüfpflichtig. Verlange die Eignungserklärung schon beim Kauf.</li>
<li><strong>Kabel zu kurz:</strong> Nach einem Lenkerwechsel oder Riser müssen Gas- und Kupplungszug, Bremsleitung und Kabel bei vollem Lenkeinschlag locker bleiben. Nichts darf anschlagen oder klemmen.</li>
<li><strong>Deutsche ABE:</strong> Eine ABE oder ein Teilegutachten aus Deutschland ersetzt die Eignungserklärung in der Schweiz nicht automatisch.</li>
<li><strong>Verstellbare Hebel aus dem Internet:</strong> Zubehör-Hebel ohne Eignungserklärung für deinen Töff lassen sich nicht eintragen. Ein Original-Ersatzhebel vom Töff-Hersteller ist kein Problem.</li>
<li><strong>Rastenanlage statt Rasten:</strong> Einzelne Fussrasten am Originalplatz sind frei. Eine Rastenanlage mit eigenen Halteplatten verändert meist den Befestigungspunkt und muss gemeldet werden.</li>
</ul>'''),
  ('Passende Teile für dein Modell', '''<p>Im <a href="../index.html">Teilekatalog</a> siehst du pro Teil, ob es ohne Eintrag geht. Beispiele: <a href="../yamaha-mt-09/fussrasten.html">Fussrasten MT-09</a>, <a href="../kawasaki-z900/fussrasten.html">Fussrasten Z900</a>, <a href="../ktm-390-duke/lenker.html">Lenker 390 Duke</a>, <a href="../bmw-r-1300-gs/lenker.html">Lenker R 1300 GS</a>. Eine Anleitung für den Hebeltausch gibt es im Ratgeber <a href="einbau-hebel.html">Hebel einbauen</a>.</p>'''),
 ],
 faq=[
  ('Muss ich eine Lenkererhöhung eintragen?','Ja. Ein Riser ist melde- und prüfpflichtig (Kategorie E) und braucht eine Eignungserklärung des Herstellers für deinen Töff-Typ.'),
  ('Darf ich einen anderen Lenker ohne Eintrag montieren?','Ja, wenn er in die originale Klemmung passt und alle Kabel und Leitungen ihre originale Länge behalten. Kürzen bis 10 % der Breite ist ebenfalls frei.'),
  ('Brauchen andere Fussrasten einen Eintrag?','Nicht, wenn sie an den originalen Befestigungspunkten montiert werden. Eine Rastenanlage mit verändertem Befestigungspunkt ist melde- und prüfpflichtig.'),
  ('Sind verstellbare Brems- und Kupplungshebel erlaubt?','Zubehör-Hebel sind melde- und prüfpflichtig (Kategorie E). Du brauchst eine Eignungserklärung des Herstellers. Original-Ersatzhebel sind frei.'),
 ],
 src='asa-Richtlinie 2b «Abändern und Umbauen von Motorrädern», Ausgabe 2026, Ziff. 4.1.5, 4.2.3 und 4.6.4'),
]
