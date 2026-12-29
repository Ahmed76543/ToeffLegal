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
    if(m.linked&&!p.years){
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

// Each complete spin must have distinct HTTPS frames. Do not count the same
// manufacturer series repeatedly when it illustrates adjacent model years.
const {rotation}=await import('../toeffcheck/img/atelier/collection.js')
const {catalogues}=await import('../toeffcheck/img/atelier/oem/index.js')
const frames=new Set(),modelsWithSpin=new Set()
let exactYears=0,referenceYears=0
for(const m of bikes)for(const y of m.years){
  const sets=finishes(m.id,y).map(p=>rotation(m.id,y,p.name)).filter(Boolean)
  if(!sets.length)continue
  modelsWithSpin.add(m.b+' '+modelName(m))
  if(sets.some(s=>s.year===y))exactYears++
  else referenceYears++
  for(const s of sets){
    assert(!s.year||m.years.includes(s.year),m.id)
    const urls=new Set(Array.from({length:s.count},(_,i)=>s.url(i)))
    assert.equal(urls.size,s.count,m.id)
    for(const url of urls){
      assert.equal(new URL(url).protocol,'https:')
      assert(!url.includes('{')&&!url.includes('undefined'),url)
    }
    if(s.heights>1){
      assert.equal(s.heights,3)
      for(let row=1;row<s.heights;row++)for(let col=0;col<s.count;col++){
        const url=s.url(col,row)
        assert(!urls.has(url)&&!url.includes('{'))
        assert.equal(new URL(url).hostname,'content2.kawasaki.com')
        urls.add(url)
      }
      assert.equal(urls.size,s.count*s.heights)
    }
    frames.add(s.url(0))
  }
}
const kawasaki=rotation('garage1507y2026',2026,'Candy Lime Green')
assert.equal(kawasaki.heights,3)
assert.match(kawasaki.url(19,2),/2_19\.jpg$/)
assert.equal(rotation('mt09',2024,paint[0].name).count,36)
assert.equal(rotation('gsx8s',2025,finishes('gsx8s',2025)[0].name).count,20)
assert.ok(rotation('garage7490y2014',2015,'Deep Armor').url(35).includes('036.jpg'))
console.log({models:modelsWithSpin.size,series:frames.size,exactYears,referenceYears})
let assignments=0
const numbers=new Set()
for(const [id,[,total]] of Object.entries(catalogues)){
  const [bike,year]=id.split('-')
  const m=bikes.find(m=>m.id===bike)
  assert(m.years.includes(Number(year)))
  const rows=JSON.parse(read('img/atelier/oem/'+id+'.json'))
  const unique=new Set()
  for(const [title,url,parts]of rows){
    assert(title&&parts.length)
    const u=new URL(url)
    assert.equal(u.protocol,'https:')
    assert.equal(u.host,m.b==='KTM'?'www.ktmshop.se':'www.bike-parts-yam.com')
    if(m.b==='Yamaha')assert(url.includes('/'+year+'/MT/'))
    for(const [num,desc,pos]of parts){
      assert(desc&&pos&&num&&!unique.has(num),num)
      unique.add(num)
      numbers.add(m.b+'/'+num)
    }
  }
  assert.equal(unique.size,total,id)
  assignments+=total
}
console.log({assignments,distinct:numbers.size})

// Supplier articles carry explicit fitment years. OEM records and workshop
// supplies never affect tuning counts or the 500+ selector.
const {coverage,counts}=await import('../toeffcheck/img/atelier/tuning/index.js')
const {isTuning,fitText}=await import('../toeffcheck/img/atelier/tuning/parts.js')
const skus=new Set(),tuningPhotos=new Set(),tuningModels=new Set(),large=[]
let fitments=0
assert.equal(fitText([2021,2022,2024]),'2021–2022, 2024')
for(const b of bikes){
  const {id,years}=b
  const list=await window.passform.load(id)
  const add=list.filter(p=>p.years)
  assert.equal(!!coverage[id],!!add.length,id)
  for(const p of add){
    assert(p.years.length&&p.years.every(y=>years.includes(y)))
    assert.equal(p.s,'chk')
    assert.equal(p.a,'unk')
    assert(isTuning(p)&&p.sku&&p.v>0)
    assert.equal(new URL(p.img).origin,'https://static1.wrs.it')
    assert.equal(new URL(p.url).origin,'https://www.wrs.it')
    assert(!['auspuff','licht','blinker','staender','gepaeck'].includes(p.c))
    assert(!/\b(?:ECU|SLS|DECAT|DE-CAT|EXCLUDER|ELIMINATOR)\b/i.test(p.sourceTitle))
    skus.add(p.br+'|'+p.sku)
    tuningPhotos.add(p.img)
    tuningModels.add(b.b+' '+modelName(b))
  }
  for(const y of years){
    const rows=await window.passform.load(id,y)
    const current=rows.filter(p=>p.years)
    assert.deepEqual(current,add.filter(p=>p.years.includes(y)))
    const keys=current.map(p=>p.br+'|'+p.sku)
    assert.equal(new Set(keys).size,keys.length,id+' '+y)
    fitments+=keys.length
    const n=rows.filter(isTuning).length
    assert.equal(counts[id]?.[y]||0,n,id+' '+y)
    if(n>=500)large.push({id,y,n})
  }
}
assert(!isTuning({c:'gepaeck',img:'https://example.org/photo.jpg'}))
assert(!isTuning({c:'hebel',img:'https://example.org/placeholder.jpg'}))
assert(!isTuning({c:'hebel',a:'OEM',img:'https://example.org/photo.jpg'}))
assert.equal(rotation('garage12308y2024',2025,'Kamet White').count,36)
assert(!rotation('cb1000hornet',2025,'Schwarz'))
assert(rotation('garage12713y2025',2025,'Schwarz'))
console.log({suppliersSKUs:skus.size,images:tuningPhotos.size,models:tuningModels.size,fitments,large,mt09:counts.mt09})
