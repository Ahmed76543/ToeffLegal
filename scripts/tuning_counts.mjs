import {readFileSync,writeFileSync} from 'node:fs'
import {isTuning} from '../toeffcheck/img/atelier/tuning/parts.js'
const asset=file=>new URL('../toeffcheck/'+file,import.meta.url)
const read=file=>readFileSync(asset(file),'utf8')
const MODELS=Array.from(read('index.html').matchAll(/id:'([^']+)',b:'([^']+)',n:'([^']+)'/g),([,id,b,n])=>({id,b,n}))
globalThis.window={passform:{MODELS,esc:String,load:async id=>JSON.parse(read('data/'+id+'.json'))}}
const {bikes}=await import('../toeffcheck/img/atelier/collection.js')
const {coverage}=await import('../toeffcheck/img/atelier/tuning/index.js')
const counts={},scores=[]
for(const {id,years} of bikes){
 const list=await window.passform.load(id)
 const tuned=list.filter(isTuning)
 for(const year of years){
  const items=tuned.filter(p=>!p.years||p.years.includes(year))
  const n=items.length
  if(n)(counts[id]??={})[year]=n
  scores.push({id,year,n})
 }
}
console.log('500+ Tuningteile',scores.filter(row=>row.n>=500))
writeFileSync(asset('img/atelier/tuning/index.js'),'export const coverage='+JSON.stringify(coverage)+'\nexport const counts='+JSON.stringify(counts)+'\n')
