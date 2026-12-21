// Offline regression tests for the model selector, studio views and item links.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
const read=file=>readFileSync(new URL('../toeffcheck/'+file,import.meta.url),'utf8')
const entries=id=>JSON.parse(read('data/'+id+'.json'))
const MODELS=Array.from(read('index.html').matchAll(/id:'([^']+)',b:'([^']+)',n:'([^']+)'/g),([,id,b,n])=>({id,b,n}))
globalThis.window={passform:{MODELS,esc:String,load:async id=>entries(id),status:p=>({k:p.s})}}
const {bikes,finishes,reference,modelName}=await import('../toeffcheck/img/atelier/collection.js')
const {dashboard,impact}=await import('../toeffcheck/img/atelier/performance.js')
const {vehicles}=await import('../toeffcheck/img/atelier/vehicle-data.js')
const {swatches}=await import('../toeffcheck/img/atelier/paint.js')
const {viewsByBike}=await import('../toeffcheck/img/atelier/studio-views.js')
const {byPage,additional,seriesPhotos}=await import('../toeffcheck/img/atelier/article-images.js')
const {links}=await import('../toeffcheck/img/atelier/fit-links.js')
const ids=new Set(),options=new Set()
let linked=0
for(const m of bikes){
  const id=m.id
  assert(!ids.has(id),id)
  ids.add(id)
  assert(m.years.includes(reference(id)),id)
  for(const y of m.years){
    const key=[m.b,modelName(m),y].join('/')
    assert(!options.has(key),key)
    options.add(key)
    for(const color of finishes(id,y))for(const image of color.views){
      assert(image.src&&!['shadow','detail'].includes(image.tone),key)
    }
  }
  if(vehicles[id].ps)assert(!/NaN|undefined/.test(dashboard(id)),id)
  for(const paint of swatches[id]||[])for(const n of Object.values(paint.frames))assert(viewsByBike[id][n],id)
  const list=await window.passform.load(id)
  if(m.linked)assert(list.length,id)
  for(const p of list){
    assert(!/>true<|>false<|undefined|NaN/.test(impact(id,p)),id)
    if(m.linked){
      linked++
      assert(p.s==='chk'&&p.fit[0]===id&&links[p.url][2].includes(id),id)
    }
  }
}
assert.equal(linked,Object.values(links).reduce((n,v)=>n+v[2].length,0))
const paint=finishes('mt09',2024)
assert.equal(paint.length,3)
assert.equal(paint[0].views.length,6)
for(const p of paint)assert.deepEqual(p.views.map(v=>v.angle),paint[0].views.map(v=>v.angle))
const exhaust=entries('mt09').find(p=>p.t.includes('Y43B-C36TR'))
assert.match(impact('mt09',exhaust),/1,1 hp/)
assert.doesNotMatch(impact('mt09',{...exhaust,t:'Andere Variante'}),/1,1 hp/)
assert(additional[exhaust.img]?.length)
for(const urls of [...Object.values(byPage).map(v=>v[1]),...Object.values(additional),...Object.values(seriesPhotos)]){
  assert.equal(urls.length,new Set(urls).size)
  for(const url of urls)assert.equal(new URL(url).protocol,'https:')
}
console.log(`${ids.size} Modellreihen, ${options.size} Modelljahre, ${linked} zusätzliche Artikelzuordnungen geprüft.`)
