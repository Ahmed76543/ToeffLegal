// Node.js, ohne externe Pakete. Build enthält Modell und Laufzeit in einem Modul.
import { readFileSync, writeFileSync } from 'node:fs'
import { tokens } from './runtime.mjs'

const local = name => new URL(name, import.meta.url)
const data = JSON.parse(readFileSync(local('training.json'), 'utf8'))
const classes = Object.keys(data)
const vectors = new Map()
const categories = new Map()
const rows = classes.flatMap((label,index) => data[label].map(query => {
  const features = tokens(query).map(token => {
    if (!vectors.has(token)) {
      vectors.set(token, new Float64Array(classes.length))
      categories.set(token, new Set())
    }
    categories.get(token).add(label)
    return vectors.get(token)
  })
  return {index, features}
})).filter(({features}) => features.length)

// Multinomiale logistische Regression mit L2-Regularisierung und SGD.
// Normierte Wortvektoren. Fester Startwert für reproduzierbare Durchläufe.
let seed = 72059
function random() {
  seed = (Math.imul(1664525, seed) + 1013904223) >>> 0
  return seed / 4294967296
}
for (let epoch=0; epoch<100; epoch++) {
  for (let i=rows.length-1; i>0; i--) {
    const j = Math.floor(random()*(i+1))
    ;[rows[i], rows[j]] = [rows[j], rows[i]]
  }
  const rate = 0.45 / (1 + 0.01 * epoch)
  for (const {index,features} of rows) {
    const x = 1 / Math.sqrt(features.length)
    const z = new Float64Array(classes.length)
    for (const vec of features) {
      for (let c=0; c<z.length; c++) z[c] += x * vec[c]
    }
    const max = Math.max(...z)
    const logits = z.map(v => Math.exp(v-max))
    const total = logits.reduce((acc,v) => acc+v, 0)
    for (let c=0; c<z.length; c++) {
      const gradient = logits[c] / total - Number(index === c)
      for (const vec of features) vec[c] -= rate * (gradient * x + 0.003 * vec[c])
    }
  }
}
const scale = 16
// Allgemeine Merkmale wie «lang» treten in mehreren Klassen auf.
// Sie liefern weniger Information als eindeutige Teilebezeichnungen.
const weights = Object.fromEntries([...vectors].map(([word, vec]) =>
  [word, Array.from(vec, value => Math.round(value * scale / Math.sqrt(categories.get(word).size)))]))
const runtime = readFileSync(local('runtime.mjs'), 'utf8')
  .replace('const model = null', 'const model = ' + JSON.stringify({classes,scale,weights}))
  .replace(/export function (tokens|classify)\(/g, 'function $1(')
const out = local('../toeffcheck/img/studio/finder.js')
writeFileSync(out, '// Generiert mit node ai/train.mjs\n' + runtime)
console.log(rows.length + ' Trainingsanfragen | ' + classes.length + ' Klassen | ' + vectors.size + ' Merkmale')
