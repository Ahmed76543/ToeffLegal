// Dumps every visible accessory of the website and the bike nodes it is mounted on (called by accessory_fit.py; reads the website, writes only to argv[3]).
import { readFileSync, writeFileSync } from 'node:fs'
import { pathToFileURL } from 'node:url'
const [,, glbFile, out, site] = process.argv, at = f => pathToFileURL(site+'/toeffcheck/'+f).href
globalThis.self ??= globalThis
globalThis.createImageBitmap ??= async () => ({ close(){} })
const { GLTFLoader } = await import(at('img/studio/lib/GLTFLoader.js')), { equipment } = await import(at('img/studio/fit.js')), { equip } = await import(at('img/studio/accessories.js'))
const b = readFileSync(glbFile), { scene } = await new GLTFLoader().parseAsync(b.buffer.slice(b.byteOffset, b.byteOffset+b.byteLength), '')
const chunks = []; let offset = 0
const put = a => { const u = Buffer.from(a.buffer, a.byteOffset, a.byteLength), r = [offset, a.length]; chunks.push(u); offset += u.length; return r }
function dump(mesh){
  mesh.updateWorldMatrix(true, false); const g = mesh.geometry, p = g.attributes.position, m = mesh.matrixWorld.elements, v = new Float32Array(p.count*3)
  for(let i = 0; i < p.count; i++){ const x = p.getX(i), y = p.getY(i), z = p.getZ(i); for(let k = 0; k < 3; k++) v[3*i+k] = 1000*(m[k]*x+m[4+k]*y+m[8+k]*z+m[12+k]) }
  const f = g.index ? Uint32Array.from(g.index.array) : Uint32Array.from({ length: p.count }, (_, i) => i); return { v: put(v), f: put(f) }
}
const visible = o => { for(let q = o; q; q = q.parent) if(!q.visible) return false; return true }
const nodes = {}; scene.traverse(o => { if(o.isMesh) nodes[o.name] = dump(o) })
const items = []
for(const [key, item] of equipment){
  const root = equip(scene, [item]); if(!root) continue
  const group = root.getObjectByName('accessory_'+item.slot), parts = []; group.traverse(o => { if(o.isMesh && !o.isInstancedMesh) parts.push(dump(o)) })
  const shown = Object.keys(nodes).filter(n => { const o = scene.getObjectByName(n); return o && visible(o) }); items.push({ key, slot: item.slot, label: item.label ?? item.variant ?? key, variant: item.variant, hidden: Object.keys(nodes).filter(n => !shown.includes(n)), parts })
}
equip(scene, []); writeFileSync(out+'.bin', Buffer.concat(chunks)); writeFileSync(out+'.json', JSON.stringify({ nodes, items }))
