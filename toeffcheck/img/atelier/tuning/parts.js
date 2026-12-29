import {photoUrl} from '../photo-url.js'

// The filter counts photographed customisation and performance parts only.
// Keep service items, OEM references, luggage and workshop equipment in All.
const custom=new Set(['auspuff','blinker','licht','hebel','lenker','sturz','windschild','verkleidung','spiegel','kennzeichen','fussrasten','sitzbank','fahrwerk'])
const maintenance=/Dichtung|Zündkerze|Staubkappe|Lenkkopflager|Radlager|Ölfilter|Simmerring|Reparatursatz|Ölablass|Originalteil|Ersatzteil|Ersatz für Original|Serie(?:nzustand|nersatz)|Wartung/i
const upgrade=/Sportluftfilter|Hochleistungs|Performance|Aramid|Stahlflex|verstärkt|Tieferlegung|Höherlegung|Wave|Racing|K&N|Sprint Filter|DNA Filters|Quickshifter|Quick Shifter|Anti-Hopping|Carbon|Hebelschutz/i
export function isTuning(p){
  if(p.a==='OEM'||!photoUrl(p))return false
  if(p.sku&&p.years)return true
  if(['gepaeck','staender','kette'].includes(p.c)||maintenance.test(p.n))return false
  return custom.has(p.c)||upgrade.test(p.br+' '+p.n)
}
export function fitText(years){
  const ranges=[]
  for(const y of years){
    const last=ranges.at(-1)
    if(last&&last[1]+1===y)last[1]=y
    else ranges.push([y,y])
  }
  return ranges.map(([a,b])=>a===b?a:a+'–'+b).join(', ')
}
export function fitLabel(m,p){
  return m.b+' '+(p.years?m.n.split(' (')[0]+' · '+fitText(p.years):m.n)
}
export function catalogue(rows){
  const result=Object.create(null)
  for(const [br,sku,c,n,sourceTitle,v,pd,path,image,fit,shop="WRS",cur="EUR",shots,variantGroup,links] of rows){
    for(const [id,years] of Object.entries(fit)){
      const p={br,sku,c,n,sourceTitle,v,pd,years,fit:[id],t:sku+' · '+fitText(years),
        shop,cur,variantGroup,links:links?.[id],unpriced:v==null,
        shots:id==='mt09'?shots:shots?.filter(src=>!src.includes('-yamaha-mt-09-24')),s:'chk',a:'unk',
        url:shop==='WRS'?'https://www.wrs.it/en/'+path:links?links[id][years[0]]+'#'+sku:path,img:shop==='WRS'?'https://static1.wrs.it/'+image:image,
        info:'Baujahre gemäss '+shop+'. Ausführung, benötigte Adapter und Schweizer Zulassung vor dem Kauf prüfen.'}
      ;(result[id]??=[]).push(p)
    }
  }
  return result
}
