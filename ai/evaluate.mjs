import { readFileSync } from 'node:fs'
import assert from 'node:assert/strict'
import { suggest } from '../toeffcheck/img/studio/finder.js'
import { tokens } from './runtime.mjs'

const json = path => JSON.parse(readFileSync(new URL(path, import.meta.url), 'utf8'))
const parts = json('../toeffcheck/data/mt09.json')
const training = new Set(Object.values(json('training.json')).flat().map(q => q.toLowerCase()))
const trainFeatures = new Set([...training].map(q => tokens(q).sort().join(' ')))
function evaluate(file) {
  const tests = json(file)
  let positive = 0, positiveOK = 0, negative = 0, negativeOK = 0
  let novel = 0, novelOK = 0
  for (const [category, samples] of Object.entries(tests)) {
    for (const query of samples) {
      assert(!training.has(query.toLowerCase()), 'Doppelter Testsatz ' + query)
      const {indices,confidence} = suggest(query,parts)
      assert(indices.length <= 5)
      assert(new Set(indices).size === indices.length)
      assert(confidence >= 0 && confidence <= 1)
      const ok = category === 'other'
        ? !indices.length && !confidence
        : indices.length && indices.every(index => parts[index].c === category)
      if (category === 'other') {negative++; negativeOK += Number(ok)}
      else {positive++; positiveOK += Number(ok)}
      if (!trainFeatures.has(tokens(query).sort().join(' '))) {novel++; novelOK += Number(ok)}
      if (!ok) console.log('Abweichung',query,category,indices.map(i => parts[i].c),confidence)
    }
  }
  console.log(file + ' MT-09 | alle Treffer in Zielkategorie', positiveOK + '/' + positive,
    '| korrekt abgelehnt', negativeOK + '/' + negative, '| davon mit neuem Wortvektor', novelOK + '/' + novel)
  const minimum = file === 'test.json' ? 80 : 38
  if (positiveOK < minimum || negativeOK !== negative) process.exitCode = 1
}
evaluate('test.json')
evaluate('holdout.json')
