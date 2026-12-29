import {vehicles} from './vehicle-data.js'
import {viewsByBike} from './studio-views.js'
import {years,extra} from './model-years.js'
import {swatches,official,spin} from './paint.js'
const {MODELS,esc}=window.passform
export const modelName=m=>m.n.split(' (')[0]
export const bikes=MODELS.map(m=>({...m,years:years[m.id]}))
for(const item of extra){
  const {key:id,brand:b,model,years,views,spec,url}=item
  const suffix=years.length>1?years[0]+'–'+years.at(-1):String(years[0])
  bikes.push({id,b,n:model+' ('+suffix+')',s:model,years,profileOnly:true})
  vehicles[id]=spec||{model:b+' '+model+' '+url.slice(-4),url}
  viewsByBike[id]=views||[]
}
const find=id=>bikes.find(m=>m.id===id)
export function reference(id){
  const year=Number(vehicles[id]?.url.slice(-4))
  return find(id)?.years.includes(year)?year:find(id)?.years.at(-1)
}
export const photoSrc=view=>view.src.startsWith('https://')?view.src:'https://images5.1000ps.net/images_bikekat/'+view.src
export function finishes(id,year=reference(id)){
  const table=official[id]
  const ref=studioYear(id,year)
  const factory=table?.[year]||table?.[ref]
  if(factory?.length)return factory.map(p=>({...p,views:p.views.map(v=>({...v,year:table?.[year]?year:Number(ref),page:p.source,author:p.author||'Yamaha'}))}))
  const all=viewsByBike[id]||[]
  const available=(swatches[id]||[]).map(p=>({...p,views:Object.entries(p.frames).filter(([,n])=>all[n]).map(([angle,n])=>({...all[n],angle}))})).filter(p=>p.views.length)
  if(available.length){
    const shared=available[0].views.find(v=>available.every(p=>p.views.some(w=>w.angle===v.angle)))
    if(shared)for(const p of available)p.views.sort((a,b)=>Number(b.angle===shared.angle)-Number(a.angle===shared.angle))
    return available
  }
  const view=all.find(v=>!['shadow','detail'].includes(v.tone))
  return view?[{name:'Modellansicht',views:[view]}]:[]
}
import {catalogues} from './oem/index.js'
import {coverage,counts} from './tuning/index.js'
import {rotations} from './rotations.js'
for(const [id,table] of Object.entries(rotations)){
  for(const [y,items] of Object.entries(table)){
    const palette=(official[id]??={})[y]??=[]
    for(const {frames,...item} of items){
      if(!palette.some(p=>p.name===item.name))palette.push(item)
      const series=spin[id]??={}
      ;(series[y]??={})[item.name]=frames
    }
  }
}
function studioYear(id,year){
  return Object.keys(official[id]||{}).sort((a,b)=>Math.abs(a-year)-Math.abs(b-year))[0]
}
export function rotation(id,year,name){
  const ref=studioYear(id,year)
  const pattern=spin[id]?.[ref]?.[name]
  if(!pattern)return
  const author=official[id][ref].find(p=>p.name===name)?.author||'Yamaha'
  const heights=typeof pattern==='string'&&pattern.includes('{row}')?3:1
  const count=Array.isArray(pattern)?pattern.length:author==='Suzuki'||heights>1?20:36
  function url(i,row=0){
    if(Array.isArray(pattern))return pattern[i]
    return pattern.replace('{number}',i+1).replace('{four}',String(i+1).padStart(4,'0')).replace('{index}',String(i+1).padStart(3,'0')).replace('{nn}',String(i+1).padStart(2,'0')).replace('{offset}',i*1100).replace('{row}',row).replace('{zero}',i)
  }
  if(url(0)===url(1))return
  return {year:Number(ref),author,count,url,heights}
}
function hasSpin(id,y){
  return !!official[id]?.[studioYear(id,y)]?.some(p=>rotation(id,y,p.name))
}

export function picture(x){
  const options=finishes(x.id,x.year)
  const paint=options.find(v=>v.name===x.paint)||options[0]
  return paint?.views[0]
}
export function bikeArt(x){
  const v=picture(x), year=v?.year??v?.src.slice(0,4)
  return `<div class="bikeArt" data-tone="${v?.tone||''}">${v?`<img src="${esc(photoSrc(v))}" referrerpolicy="no-referrer" alt="${esc(find(x.id).b+' '+modelName(find(x.id)))}">`:'<span>Foto ausstehend</span>'}${v&&Number(year)!==Number(x.year)?`<small>${year?"Bild · "+year:"Referenz"}</small>`:''}</div>`
}
export function picker({draw,button,icon,normalize,pick,adding,start}){
  let brand=start?.b||'',model=start?modelName(start):''
  let spinOnly=false,minTuning=0
  const eligible=(m,y)=>(!spinOnly||hasSpin(m.id,y))&&(counts[m.id]?.[y]||0)>=minTuning
  const visible=m=>m.years.some(y=>eligible(m,y))
  const count=(xs)=>new Set(xs.map(m=>m.b+modelName(m))).size
  const pickTitle=adding?'Motorrad hinzufügen':'Motorrad wählen'
  const buttonStep=(num,label,active,disabled=false)=>`<button data-step-to="${num}" ${disabled?'disabled':''} class="${active?'here':''}"><small>0${num}</small>${esc(label)}</button>`
  const lookup=(b,name)=>bikes.filter(m=>m.b===b&&modelName(m)===name)
  function screen(){
    draw(pickTitle,`<div class="journey">
      ${buttonStep(1,brand||'Marke',!brand)}${buttonStep(2,model||'Modell',brand&&!model,!brand)}${buttonStep(3,'Baujahr',!!model,!model)}
      </div><div id="pickArea"></div>`,'','picker',brand?()=>{if(model)model='';else brand='';screen()}:null)
    const area=document.querySelector('#pickArea')
    document.querySelector('.journey').onclick=e=>{
      const i=e.target.closest('[data-step-to]')?.dataset.stepTo
      if(!i)return
      if(i==='1')brand=''
      if(i!=='3')model=''
      screen()
    }
    if(model){
      const byYear=new Map()
      for(const m of lookup(brand,model)){
        for(const year of m.years)if(eligible(m,year)&&(!byYear.has(year)||!m.profileOnly))byYear.set(year,m)
      }
      area.innerHTML=`<h3>${esc(brand+' '+model)}</h3><p>Wähle das Baujahr deines Motorrads.${spinOnly||minTuning?' Die Auswahl ist gefiltert.':''}</p>
        <div class="yearGrid">${[...byYear].sort((a,b)=>b[0]-a[0]).map(([y,m])=>`<button data-year="${y}" data-series="${m.id}"><b>${y}</b>${hasSpin(m.id,y)?`<span>360°${Number(studioYear(m.id,y))===y?'':' · Ref.'}</span>`:''}<small>${counts[m.id]?.[y]?counts[m.id][y]+(counts[m.id][y]===1?' Tuningteil':' Tuningteile'):catalogues[m.id+'-'+y]?'Originalteile':m.profileOnly?'Garage':'Mit Teilen'}</small></button>`).join('')}</div>
        ${[...byYear].some(([y,m])=>hasSpin(m.id,y)&&Number(studioYear(m.id,y))!==y)?'<p>Ref. zeigt eine andere oder undatierte Ausführung derselben Baureihe.</p>':''}
        ${[...byYear].some(([y,m])=>m.profileOnly&&!counts[m.id]?.[y]&&!catalogues[m.id+'-'+y])?'<p>«Garage» bedeutet, dass du eigene Umbauten erfassen kannst. Für diese Baujahre fehlen noch zugeordnete Katalogteile.</p>':''}`
      area.onclick=e=>{const year=e.target.closest('[data-year]');if(year)pick(year.dataset.series,+year.dataset.year,adding)}
      return
    }
    area.innerHTML=`<label class="field">${icon('search')}<input id="modelSearch" type="search" placeholder="${brand?'Modell suchen':'Marke oder Modell suchen'}" aria-label="Motorrad suchen"></label><div class="bikeFilters"><button id="withTurn" aria-pressed="${spinOnly}">360°-Ansicht</button><button id="withList" aria-pressed="${minTuning===1}">Tuning mit Foto</button><button id="with500" aria-pressed="${minTuning===500}">500+ Tuningteile</button></div><div id="brandChoices"></div><div id="models"></div>`
    const search=document.querySelector('#modelSearch')
    function refresh(){
      const q=normalize(search.value)
      const listing=bikes.filter(m=>visible(m)&&(!brand||m.b===brand)&&normalize(m.b+m.n).includes(q))
      const brands=[...new Set(listing.map(m=>m.b))].sort()
      document.querySelector('#brandChoices').innerHTML=!brand&&!q?brands.map(b=>{
        const list=listing.filter(m=>m.b===b)
        return `<button data-brand="${esc(b)}"><b>${esc(b)}</b><small>${count(list)} ${count(list)===1?'Modell':'Modelle'}</small>${icon('arrow')}</button>`
      }).join(''):''
      const groups=[...new Set(listing.map(m=>m.b+'|'+modelName(m)))].sort((a,b)=>a.localeCompare(b,'de',{numeric:true}))
      document.querySelector('#models').innerHTML=brand||q||!listing.length?groups.map(group=>{
        const [b,name]=group.split('|'),list=lookup(b,name).filter(visible),years=list.flatMap(m=>m.years.filter(y=>eligible(m,y)))
        const thumbnail=list.find(m=>picture({id:m.id}))?.id||list[0].id
        const src=viewsByBike[thumbnail]?.find(v=>!['shadow','detail'].includes(v.tone))||picture({id:thumbnail})
        return `<button class="entry" data-model="${esc(name)}" data-make="${esc(b)}">${src?`<img class="miniBike" fetchpriority="low" referrerpolicy="no-referrer" loading="lazy" src="${esc(photoSrc(src))}" alt="">`:icon('cycle')}<span><small>${esc(b)} · ${Math.min(...years)}${years.length>1?'–'+Math.max(...years):''}${list.some(m=>m.years.some(y=>eligible(m,y)&&hasSpin(m.id,y)))?' · 360°':''}</small><b>${esc(name)}</b></span>${icon('arrow')}</button>`
      }).join('')||'<p>Kein passendes Modell gefunden. Ändere die Suche oder die Filter.</p>':''
    }
    search.oninput=refresh
    area.onclick=e=>{
      const data=e.target.closest('button')?.dataset
      if(['withTurn','withList','with500'].includes(e.target.id)){
        if(e.target.id==='withTurn')spinOnly=!spinOnly
        else{
          const requested=e.target.id==='with500'?500:1
          minTuning=minTuning===requested?0:requested
        }
        for(const [id,on] of Object.entries({withTurn:spinOnly,withList:minTuning===1,with500:minTuning===500})){
          area.querySelector('#'+id).setAttribute('aria-pressed',String(on))
        }
        refresh()
      }else if(data?.brand){brand=data.brand;screen()}
      else if(data?.model){brand=data.make;model=data.model;screen()}
    }
    refresh()
  }
  screen()
}

// Only add references if the supplier explicitly lists the series and years.
// Keep the original 137 catalogue files and the publisher's legal data untouched.
import {links} from './fit-links.js'
const cross=new Map()
for(const [url,[source,title,targets]] of Object.entries(links)){
  for(const id of targets){
    if(!cross.has(id))cross.set(id,new Map())
    cross.get(id).set(url,{source,title})
  }
}
const loadCatalog=window.passform.load
for(const id of cross.keys()){
  const m=find(id)
  if(!m)continue
  m.profileOnly=false
  m.linked=true
  MODELS.push({...m,s:m.n})
}
const garageOnly=new Set(bikes.filter(m=>m.profileOnly).map(m=>m.id))
for(const id of Object.keys(coverage)){
  const bike=find(id)
  if(!bike||!garageOnly.has(id))continue
  bike.profileOnly=false
  MODELS.push({...bike,s:bike.n})
}
async function baseParts(id){
  const subset=cross.get(id)
  if(!subset)return garageOnly.has(id)?[]:loadCatalog(id)
  const sources=[...new Set([...subset.values()].map(x=>x.source))]
  const results=await Promise.all(sources.map(async source=>(await loadCatalog(source))
    .filter(p=>subset.get(p.url)?.source===source&&p.s!=='no')
    .map(p=>({...p,fit:[id],s:'chk',a:'',linked:true,t:subset.get(p.url).title,
      info:'Der Anbieter nennt diese Modellreihe. Ausführung und Schweizer Zulassung für dein Motorrad separat prüfen.'}))))
  return results.flat()
}

// Keep the year-specific supplier catalogue separate from the historical SEO data.
// Only load a brand when the rider selects one of its bikes or searches all parts.
window.passform.load=async (id,year)=>{
  const batch=coverage[id]
  if(!batch)return baseParts(id)
  const [base,{items}]=await Promise.all([baseParts(id),import('./tuning/'+batch+'.js')])
  const parts=items[id]||[]
  return base.concat(year?parts.filter(p=>p.years.includes(year)):parts)
}
