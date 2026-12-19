// Katalogschlüssel, 3D-Zuordnung und Wiederherstellung des Serienzustands.
import { readFileSync } from 'node:fs'
import assert from 'node:assert/strict'
import { GLTFLoader } from '../toeffcheck/img/studio/lib/GLTFLoader.js'
import { equipment } from '../toeffcheck/img/studio/fit.js'
import { equip } from '../toeffcheck/img/studio/accessories.js'
const source=file=>readFileSync(new URL('../toeffcheck/'+file,import.meta.url))
const glb=source('img/studio/mt09.glb')
const {scene}=await new GLTFLoader().parseAsync(glb.buffer.slice(glb.byteOffset,glb.byteOffset+glb.byteLength),'')
const parts=JSON.parse(source('data/mt09.json'))
const key=p=>{
  let h=2166136261
  for(const c of (p.url||'')+'|'+p.n)h=Math.imul(h^c.codePointAt(0),16777619)
  return 'mt09~'+(h>>>0).toString(36)
}
assert.equal(parts.length,equipment.size)
assert.equal(new Set(parts.map(key)).size,parts.length)
const initial=scene.children.map(o=>[o.name,o.visible,...o.position.toArray(),...o.quaternion.toArray()])
let shown=0
const combined=new Map()
for(const p of parts){
  const item=equipment.get(key(p))
  assert.ok(item,p.n)
  const added=equip(scene,[item])
  assert.equal(!!added,item.visible,item.label)
  if(!added)continue
  const group=added.getObjectByName('accessory_'+item.slot)
  assert.ok(group?.children.length,item.label)
  group.traverse(node=>{
    if(node.isMesh)assert.ok(node.geometry.attributes.position.array.every(Number.isFinite),item.label)
  })
  combined.set(item.slot,item)
  shown++
}
const root=equip(scene,[...combined.values()])
assert.equal(root.children.length,combined.size)
equip(scene,[])
assert.deepEqual(scene.children.map(o=>[o.name,o.visible,...o.position.toArray(),...o.quaternion.toArray()]),initial)
console.log(parts.length+' Artikel, '+shown+' sichtbare Varianten, '+combined.size+' Gruppen, Serie wiederhergestellt.')
