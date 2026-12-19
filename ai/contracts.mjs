import { readdirSync, readFileSync } from 'node:fs'
import assert from 'node:assert/strict'
import { gzipSync } from 'node:zlib'
import { suggest } from '../toeffcheck/img/studio/finder.js'

const root = new URL('../toeffcheck/data/', import.meta.url)
function catalogue(file) {
  const rows = JSON.parse(readFileSync(new URL(file, root), 'utf8'))
  return Object.freeze(rows.map(row => Object.freeze(row)))
}
const source = readFileSync(new URL('../toeffcheck/img/studio/finder.js', import.meta.url))
console.log('Dateigrösse', source.length, 'Byte, gzip', gzipSync(source).length, 'Byte')
const mt09 = catalogue('mt09.json')
function expectNone(query, parts = mt09) {
  assert.deepEqual(suggest(query, parts), {label:'',indices:[],confidence:0}, String(query))
}
for (const query of ['', null, undefined, false, 2, {}, '    ', '🛵🎃', 'Auspuff'.repeat(50),
  'Welche Blinker sind zugelassen?', 'Strassenzulassung für den Auspuff',
  'Brauche ich einen Nachweis für die Hebel?', 'Scheibe mit ABE', 'Was kostet ein Auspuff?',
  'Ich suche eine Bestätigung für die Blinker', 'Preis des Sitzes', 'Keine Spiegel',
  'Was ist mit meiner Bestellung?', 'LED Blinker MFK', 'Auspuff + Gutachten',
  'Zertifikat für Bremsen', 'Dürfen Blinker ersetzt werden? MFK', 'Auspuff für 500 CHF',
  'Einen grünen Auspuff', 'Bremsscheibe vorne', 'Sturzbügel von Akrapovic']) expectNone(query)
for (const parts of [[], null, 42, [undefined,null], [{c:'constructor',n:'Test'}],
  mt09.filter(p=>p.c!=='auspuff')]) expectNone('Auspuff', parts)

const specifics = [
  ['Auspuff von Akrapovic', /akrapovi/i],
  ['Auspuff aus Titan', /titan/i],
  ['Blauer Sturzbügel', /blau/i],
  ['Schutz für den Kühler', /kühler/i],
  ['Bremshebel von Puig', /puig/i],
  ['Kupplungshebel klappbar', /klappbar/i],
  ['Seitenständerfuss', /seitenständer/i],
  ['Gelsitz', /gel/i],
  ['Tankrucksack', /tankrucksack/i],
  ['Akrapovič', /akrapovi/i],
  ['SC-Project Titan', /titan/i]
]
for (const [query, match] of specifics) {
  const result = suggest(query, mt09)
  assert(result.indices.length > 0, query)
  assert(result.indices.every(i => match.test([mt09[i].br,mt09[i].n,mt09[i].t].join(' '))), query)
}

const queries = {
  auspuff:'Auspuff', blinker:'Blinker', spiegel:'Spiegel', lenker:'Lenker',
  kennzeichen:'Kennzeichenhalter', licht:'Licht', hebel:'Hebel', fussrasten:'Fussrasten',
  sturz:'Sturzschutz', windschild:'Windschild', sitzbank:'Sitzbank', fahrwerk:'Fahrwerk',
  staender:'Ständer', luftfilter:'Luftfilter', kette:'Kettensatz', gepaeck:'Gepäck',
  bremse:'Bremsen', verkleidung:'Verkleidung', kupplung:'Kupplung', motor:'Motorteile'
}
const files = readdirSync(root).filter(file => file.endsWith('.json'))
let checks=0
const ms=[]
for (const file of files) {
  const parts = catalogue(file)
  for (const [c,query] of Object.entries(queries)) {
    const start = performance.now()
    const result = suggest(query, parts)
    ms.push(performance.now()-start)
    assert(result.indices.length <= 5 && result.indices.every(i =>
      Number.isInteger(i) && parts[i]?.c === c), file + ' | ' + query)
    if (file === 'mt09.json') assert(result.indices.length > 0, query)
    checks++
  }
}
ms.sort((a,b)=>a-b)
console.log(checks,'Indexprüfungen in',files.length,'Katalogen. P95 lokal in Node.js',
  ms[Math.floor(ms.length*.95)].toFixed(3),'ms')
