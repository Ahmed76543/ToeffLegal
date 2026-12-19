// Gemeinsame Textaufbereitung für Training und Suche. Keine Abhängigkeiten.
const labels = {
  auspuff: 'Auspuff', blinker: 'Blinker', spiegel: 'Spiegel', lenker: 'Lenker',
  kennzeichen: 'Kennzeichenhalter', licht: 'Beleuchtung', hebel: 'Hebel',
  fussrasten: 'Fussrasten', sturz: 'Sturzschutz', windschild: 'Windschutz',
  sitzbank: 'Sitzbank', fahrwerk: 'Fahrwerk', staender: 'Ständer',
  luftfilter: 'Luftfilter', kette: 'Kettensatz', gepaeck: 'Gepäck',
  bremse: 'Bremsen', verkleidung: 'Verkleidung', kupplung: 'Kupplung', motor: 'Motorteile'
}

function clean(s) {
  return s.toLowerCase().replace(/ä/g, 'ae').replace(/ö/g, 'oe').replace(/ü/g, 'ue')
    .replace(/ß/g, 'ss').normalize('NFD').replace(/[\u0300-\u036f]/g, '')
    .replace(/\bmt[ -]?0?9\b/g, ' ').replace(/[^a-z0-9]+/g, ' ').trim()
}
const stop = new Set(('die das der dem den des fuer ist ein eine einer einen meine mein meinem meinen meiner von auf aus was wie und bei vom mit ins zum zur mal nach kann bitte habe haette gerne gern mag suche suchen will moechte zeige zeig zeigt mich mir sich ich auch aber oder wir euch ihr gibt diese diesen dieses man beim ans mehr weniger machen soll sollt sollte brauche wird werden neue neuer neuen neues neu anderes anderen andere alter alte alten sei sein welche welches welcher welchen etwas viele viel habt hier einfach lieber yamaha motorbike bike motorrad maschine toeff kaufen richtig gesucht muss noch nicht kein keine besser verbessern ersatz tauschen wechseln vorne hinten schwarz schwarze schwarzen blau weisse silber rot titanium titan carbon').split(' '))
function stem(word) {
  return word.length >= 6 ? word.replace(/(?:ern|en|er|es|e|n)$/, '') : word
}
export function tokens(query) {
  return [...new Set(clean(query).split(' ')
    .filter(w => w.length >= 3 && !stop.has(w) && /[a-z]/.test(w)).map(stem))]
}

// Akzeptiere einen einzelnen Tippfehler in längeren Wörtern.
function nearby(word, vocab) {
  if (Object.hasOwn(vocab, word)) return word
  if (word.length < 6) return
  for (const cand of Object.keys(vocab)) {
    if (Math.abs(cand.length - word.length) > 1) continue
    let i = 0
    while (word[i] === cand[i]) i++
    const a = word.slice(i), b = cand.slice(i)
    if (a.slice(1) === b || b.slice(1) === a || a.slice(1) === b.slice(1)
      || (a[0] === b[1] && a[1] === b[0] && a.slice(2) === b.slice(2))) return cand
  }
}

// Lineares Modell mit quantisierten Gewichten. Eine schwache oder uneindeutige
// Zuordnung führt zu keiner Kategorie. Der Suchwert ist keine Wahrscheinlichkeit.
const model = null
export function classify(query) {
  const words = tokens(query)
  const scores = model.classes.map(() => 0)
  let hits = 0
  for (const word of words) {
    const keyword = nearby(word, model.weights)
    if (!keyword) continue
    hits++
    const weights = model.weights[keyword]
    for (let j = 0; j < scores.length; j++) scores[j] += weights[j] / model.scale
  }
  if (!hits || hits / words.length < 0.24) return null
  const top = Math.max(...scores), idx = scores.indexOf(top)
  scores[idx] = -Infinity
  const margin = (top - Math.max(...scores)) / Math.sqrt(hits)
  if (margin < 1.1) return null
  return {category: model.classes[idx], confidence: Math.min(.99, margin / (margin + 1))}
}

// Nur Katalogvorschläge. Fragen zu Zulassung, Preisen oder Fehlerdiagnose
// werden nicht als Auftrag zur Teilesuche interpretiert.
const excluded = [
  /\b(?:darf\w*|erlaub\w*|\w*legal\w*|mfk|tuev|abe|ece|e (?:nummer|zeichen|pruef\w*)|eg(?: be)?|\w*eintrag\w*|\w*genehmig\w*|bewillig\w*|\w*zulass\w*|zulaess\w*|zugelassen\w*)\b/,
  /\b(?:gesetz\w*|gutachten|polizei|vorschrift\w*|kontroll(?!schild)\w*|\w*pruef\w*|homolog\w*|konform\w*|\w*bescheinigung\w*|buss\w*|db|dezibel|laerm\w*|versicher\w*|garantie|vignette)\b/,
  /\b\w*(?:papier|dokument|nachweis|zertifikat|bestaetigung|beiblatt|beiblaett)\w*\b/,
  /\b(?:unfall|kaputt|defekt|problem\w*|funktionier\w*|fahrbereit|repar\w*|gef[a-z]*hrlich|chf|franken|euro|preis\w*|budget|kostet|kosten\w*|versand|rechnung|rueckgaengig|stornier\w*|bestellung|retoure|kein\w*|nicht|ohne)\b/
]

// Katalogabgleich für konkrete Teile innerhalb der vorgeschlagenen Kategorie.
// Fehlende Untertypen werden nicht durch ähnliche, aber andere Produkte ersetzt.
const details = {
  auspuff: [[/komplett/, /komplett/]],
  fussrasten: [[/beifahr|sozius/, /beifahr|sozius/]],
  licht: [[/bremslicht|bremsleuch/, /bremslicht/], [/ruecklicht|rueckleuch/, /rueck/],
    [/tagfahr|positionslicht/, /tagfahr|positionslicht/], [/scheinwerf/, /scheinwerf/]],
  sturz: [[/kuehl/, /kuehl/], [/hand|haende/, /hand/], [/motor\b|motorschutz/, /motorschutz/],
    [/gabel|achs/, /gabel|achs/], [/schwing/, /schwing/], [/buegel/, /buegel/],
    [/pads?\b/, /pad/], [/display|dashboard/, /display|dashboard/]],
  windschild: [[/tourenscheibe/, /touren/], [/sportscheibe/, /sport/]],
  sitzbank: [[/abdeckung/, /abdeckung/], [/\bgel|gelsitz/, /gel/]],
  lenker: [[/erhoeh|hoeher|aufrecht|riser|nach oben/, /erhoeh|riser/], [/heizgriff/, /heizgriff/],
    [/griffe?|griffgummi/, /griff/]],
  staender: [[/seitenstaender|abstell|einsink|standfuss|parken/, /seitenstaender/],
    [/hauptstaender/, /hauptstaender/], [/zentral|montage|aufbock|anheb/, /zentral|montage|heber/]],
  fahrwerk: [[/tief|absenk|sitzhoehe|boden|niedrig/, /tief/], [/hoeherlegung/, /hoeherlegung/],
    [/lenkkopf/, /lenkkopf/], [/federbein/, /federbein/], [/gabel/, /gabel/]],
  gepaeck: [[/tankring/, /tankring/], [/tankrucksack|tasche.*tank/, /tankrucksack|tanktasche/],
    [/traeger|kofferhalter/, /traeger|rack|halter/], [/topcase/, /topcase/],
    [/koffer|tasche|stauraum|verstaue|transport|mitnehm|platz/, /koffer|tasche|rucksack/]],
  bremse: [[/scheibe/, /scheibe/], [/belaeg|belag|kloetz|klotz|sinter/, /belaeg|belag|kloetz|klotz/],
    [/fluessigkeit/, /fluessigkeit/]],
  verkleidung: [[/bugspoiler/, /bugspoiler/], [/seitenspoiler/, /seitenspoiler|side spoiler/],
    [/frontspoiler/, /frontspoiler|front spoiler/], [/spoiler|winglet/, /spoiler|winglet/],
    [/kettenschutz/, /kettenschutz/], [/hinterrad|spritz|dreck/, /radabdeckung|kotfluegel/]],
  kette: [[/ritzel|set|satz|saetz|kit|zahnkranz/, /satz|kit|ritzel|set/], [/schloss/, /schloss/]],
  kupplung: [[/feder/, /feder/], [/scheibe|lamelle/, /scheibe|lamelle/],
    [/druckplatt/, /druckplatt/], [/dichtung|deckel/, /dichtung|deckel/]],
  motor: [[/kerz|zuendung/, /kerz/], [/oelfilter/, /oelfilter/], [/ablass/, /ablass/],
    [/wasserpump/, /wasserpump/], [/zylinderkopf/, /zylinderkopf/], [/dichtung/, /dichtung/]]
}

const colors = /^(?:schwarz\w*|blau\w*|gold\w*|carbon|titan|silber\w*|rot(?:e[nrms]?)?|weiss\w*|gruen\w*|gelb\w*)$/
function hasColor(title, word) {
  const color = word.replace(/^(schwarz|blau|gold|silber|rot|weiss|gruen|gelb).*$/, '$1')
  if (color === 'rot') return /\brot\b/.test(title)
  return title.includes(color) || (color === 'schwarz' && title.includes('black'))
}
export function suggest(query, parts) {
  const empty = {label: '', indices: [], confidence: 0}
  if (typeof query !== 'string' || query.length > 240 || !Array.isArray(parts) || !parts.length) return empty
  const q = clean(query)
    .replace(/\bbock(?:e|en|st|t)?\b(?=.{0,45}\bauf\b)/g,'aufbocken')
    .replace(/\bohne (?:so viel |zu viel |starken )?(winddruck|fahrtwind|gegenwind)\b/g,'weniger $1')
  if (!q || excluded.some(pattern => pattern.test(q))) return empty
  const prediction = classify(q)
  if (prediction?.category === 'other') return empty
  const words = q.split(' ').filter(w => w.length >= 3)
  const requestedColors = words.filter(w => colors.test(w))
  const rows = []
  let branded = false
  parts.forEach((p, i) => {
    if (!p || !Object.hasOwn(labels, p.c) || typeof p.n !== 'string') return
    const brand = clean(String(p.br || ''))
    const maker = brand.split(' ')[0]
    const byBrand = brand && !/^(?:yamaha|honda|suzuki|kawasaki|ktm|bmw|triumph|ducati|oem|zubehoer)$/.test(maker)
      && ((' ' + q + ' ').includes(' ' + brand + ' ') || (brand.includes(' ') && maker.length > 3 && words.includes(maker)))
    if (byBrand) branded = true
    rows.push({i, c:p.c, name:clean(p.n), title:clean(p.n + ' ' + (p.t || '')), byBrand})
  })
  if (!prediction && !branded) return empty
  const c = prediction?.category
  const subtype = details[c]?.find(([ask]) => ask.test(q))?.[1]
  const results = []
  for (const row of rows) {
    if ((branded && !row.byBrand) || (c && row.c !== c)) continue
    if (subtype && !subtype.test(row.title)) continue
    if (!requestedColors.every(word => hasColor(row.title,word))) continue
    if (c === 'hebel' && ['kupplung','bremse','klappbar'].some(word =>
      q.includes(word) && !row.name.includes(word === 'bremse' ? 'brems' : word))) continue
    if (c === 'sitzbank' && !/abdeckung/.test(q) && /abdeckung/.test(row.name)) continue
    if (c === 'fussrasten' && /\bfahrer/.test(q) && /beifahrer|sozius/.test(row.name)) continue
    if (['bremse','blinker','licht','fussrasten'].includes(c) && ((/hinten|hinter/.test(q) && /vorn/.test(row.title))
      || (/vorn|vorder/.test(q) && /hinten/.test(row.title)))) continue
    if (c === 'gepaeck' && !/traeger|halter|rack|tankring/.test(q)
      && /traeger|halter|rack|tankring/.test(row.name)) continue
    if (c === 'fahrwerk' && !subtype && /lager|kappe/.test(row.name)) continue
    if (c === 'sturz' && !subtype && !/sturz|motorschutz|rahmen/.test(row.name)) continue
    if (c === 'bremse' && !subtype && /abdeckung/.test(row.name)) continue
    let score = 0
    if (c === 'windschild' && /autobahn|tour|fahrtwind|winddruck/.test(q) && /touren/.test(row.name)) score += 3
    if (c === 'sitzbank' && /sitz|bequem|komfort/.test(q) && /komfort/.test(row.name)) score += 3
    for (const w of words) {
      if (!stop.has(w) && row.title.includes(w)) score += row.name.includes(w) ? 3 : 1
    }
    results.push({i:row.i, score})
  }
  const indices = results.sort((a,b) => b.score - a.score || a.i - b.i).slice(0,5).map(item => item.i)
  if (!indices.length) return empty
  return {label: labels[c] || 'Markentreffer', indices, confidence:prediction?.confidence ?? 1}
}
