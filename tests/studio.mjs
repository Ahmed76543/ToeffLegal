// Katalogschlüssel, 3D-Zuordnung und Wiederherstellung des Serienzustands.
import { readFileSync } from 'node:fs'
import assert from 'node:assert/strict'
import { GLTFLoader } from '../toeffcheck/img/studio/lib/GLTFLoader.js'
import { equipment } from '../toeffcheck/img/studio/fit.js'
import { equip } from '../toeffcheck/img/studio/accessories.js'
const source=file=>readFileSync(new URL('../toeffcheck/'+file,import.meta.url))
globalThis.self ??= globalThis
// The Node geometry test has no image decoder. Verify embedded WebP containers
// here. Browser integration tests exercise the actual texture decoder and WebGL.
const validated=new Set()
globalThis.createImageBitmap??=async blob=>{
  const data=Buffer.from(await blob.arrayBuffer())
  if(data.toString('ascii',0,4)!=='RIFF'||data.toString('ascii',8,12)!=='WEBP'||data.readUInt32LE(4)+8!==data.length)throw Error('WebP')
  validated.add(blob)
  return {close(){}}
}
const {paints,paintBike}=await import('../toeffcheck/img/studio/finish.js')
for(const variant of ['mt09','mt09-mobile','mt09-ultra']){
  validated.clear()
  const glb=source('img/studio/'+variant+'.glb')
  const {scene}=await new GLTFLoader().parseAsync(glb.buffer.slice(glb.byteOffset,glb.byteOffset+glb.byteLength),'')
  const metadata=JSON.parse(glb.subarray(20,20+glb.readUInt32LE(12)).toString())
  assert.equal(validated.size,metadata.images.length)
  for(const [finish,palette] of Object.entries(paints)){
    paintBike(scene,finish)
    for(const [name,channels] of Object.entries(palette)){
      const nodes=scene.children.filter(n=>n.material?.name===name)
      assert(nodes.length,variant+' '+name)
      for(const {material:m} of nodes)assert.deepEqual([...m.color.toArray(),m.metalness,m.roughness,m.clearcoat,m.clearcoatRoughness],channels)
    }
  }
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
  console.log(variant,parts.length+' Artikel, '+shown+' sichtbare Varianten, '+combined.size+' Gruppen, Serie wiederhergestellt.')
}
