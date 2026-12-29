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
// Keep the type designation and the year separate. A year in the query must
// match an actual entry, even when a range contains gaps.
const fold=s=>s.normalize('NFD').toLowerCase().replace(/[^a-z0-9]/g,'')
export function bikeMatches({query='',brand='',year=0,spinOnly=false,minTuning=0}={}){
  const embedded=query.match(/\b(?:19|20)\d\d\b/)?.[0]
  const target=Number(embedded||year)
  const words=query.replace(embedded||'','').trim().split(/\s+/).map(fold).filter(Boolean)
  const result=new Map()
  for(const m of bikes){
    if(brand&&brand!==m.b)continue
    const name=modelName(m),title=m.b+' '+name
    const text=fold(title)
    if(!words.every(word=>text.includes(word)))continue
    const options=m.years.filter(y=>(!target||y===target)&&(!spinOnly||hasSpin(m.id,y))&&(counts[m.id]?.[y]||0)>=minTuning)
    if(!options.length)continue
    if(!result.has(title)){
      const q=words.join('')
      const score=fold(name)===q||text===q?0:text.startsWith(q)||fold(name).startsWith(q)?1:2
      result.set(title,{brand:m.b,name,title,score,choices:[]})
    }
    for(const y of options)result.get(title).choices.push({y,m})
  }
  for(const item of result.values())item.choices.sort((a,b)=>b.y-a.y)
  return [...result.values()].sort((a,b)=>a.score-b.score||a.title.localeCompare(b.title,'de',{numeric:true}))
}

export function picker({draw,icon,pick,adding,start,current}){
  let brand=start?.b||'',query='',year=0,spinOnly=false,minTuning=0
  let expanded=start?start.b+' '+modelName(start):''
  const title=adding?'Motorrad hinzufügen':'Motorrad wählen'
  const brands=[...new Set(bikes.map(m=>m.b))].sort()
  const options=values=>values.map(v=>`<option value="${esc(String(v))}">${esc(String(v))}</option>`).join('')
  const tools=[['withTurn','360°'],['withList','Tuning mit Foto'],['with500','500+ Tuningteile']]
  draw(title,`<div class="bikeFinder">
    <label class="field">${icon('search')}<input id="modelSearch" type="search" aria-label="Motorrad suchen" placeholder="z. B. MT-09 SP 2024" autocomplete="off"></label>
    <div class="bikeSelect">
      <label>Marke<select id="makeFilter"><option value="">Alle Marken</option>${options(brands)}</select></label>
      <label>Baujahr<select id="yearFilter" aria-label="Baujahr"></select></label>
    </div>
    <div class="bikeFilters">${tools.map(([id,label])=>`<button id="${id}" aria-pressed="false">${label}</button>`).join('')}</div>
    <div class="bikeResult"><span id="modelCount" role="status"></span><button id="clearBike" hidden>Zurücksetzen</button></div>
    </div><div id="pickArea"></div>`,'','picker')
  const get=id=>document.getElementById(id)
  const area=get('pickArea'),search=get('modelSearch'),make=get('makeFilter'),ys=get('yearFilter')
  const selected=(m,y)=>m.id===current?.id&&y===current?.year
  const caption=(m,y)=>{
    const n=counts[m.id]?.[y]
    return n?n+(n===1?' Tuningteil':' Tuningteile'):catalogues[m.id+'-'+y]?'Originalteile':m.profileOnly?'Nur Garage':'Mit Teilen'
  }
  function refresh(){
    make.value=brand
    const typed=query.match(/\b(?:19|20)\d\d\b/)?.[0]
    const years=[...new Set(bikes.filter(m=>!brand||brand===m.b).flatMap(m=>m.years))].sort((a,b)=>b-a)
    if(typed&&!years.includes(+typed))years.unshift(+typed)
    if(year&&!years.includes(year))year=0
    ys.innerHTML='<option value="">Alle Jahre</option>'+options(years)
    ys.value=typed||String(year||'')
    for(const [id,on] of Object.entries({withTurn:spinOnly,withList:minTuning===1,with500:minTuning===500}))get(id).setAttribute('aria-pressed',String(on))
    const items=bikeMatches({query,brand,year,spinOnly,minTuning})
    const home=!query&&!year&&!brand&&!minTuning&&!spinOnly
    get('clearBike').hidden=home
    get('modelCount').textContent=items.length+(items.length===1?' Modell':' Modelle')+(home?' · Marke wählen oder direkt suchen':'')
    if(!items.length){
      area.innerHTML='<p>Keine passende Kombination gefunden. Prüfe das Baujahr oder entferne einen Filter.</p>'
      return
    }
    if(home){
      area.innerHTML='<div id="brandChoices">'+brands.map(b=>{
        const n=items.filter(v=>v.brand===b).length
        return `<button data-brand="${esc(b)}"><b>${esc(b)}</b><small>${n} ${n===1?'Modell':'Modelle'}</small>${icon('arrow')}</button>`
      }).join('')+'</div>'
      return
    }
    const row=({title,choices,brand,name},index)=>{
      const direct=!!(typed||year),open=!direct&&expanded===title
      const {m,y}=choices.find(({m,y})=>selected(m,y))||choices[0]
      const thumb=picture({id:m.id,year:y})||choices.map(({m,y})=>picture({id:m.id,year:y})).find(Boolean)
      const action=direct?`data-year="${y}" data-series="${m.id}"`:`data-expand="${esc(title)}" aria-expanded="${open}"`
      const summary=direct?caption(m,y):choices.length===1?y:choices.at(-1).y+'–'+choices[0].y
      const spin=choices.some(({m,y})=>hasSpin(m.id,y))
      const note=direct&&Number(studioYear(m.id,y))!==y?' · Ref.':''
      return `<section class="bikeChoice${open?' open':''}">
        <button class="choiceLine" ${action}>
          <span class="bikeThumb">${thumb?`<img referrerpolicy="no-referrer" loading="${index<3?'eager':'lazy'}" src="${esc(photoSrc(thumb))}" alt="">`:icon('cycle')}</span>
          <span><small>${esc(brand)}${direct?' · '+y:''}</small><b>${esc(name)}</b><small>${summary}${spin?' · 360°'+note:''}${direct&&selected(m,y)?' · Aktuell':''}</small></span>
          ${icon(direct?'arrow':'down')}
        </button>${open?`<div class="yearGrid">${choices.map(({y,m})=>`<button data-year="${y}" data-series="${m.id}" ${selected(m,y)?'aria-current="true"':''}>
          <b>${y}</b><small>${caption(m,y)}</small>${hasSpin(m.id,y)?`<span>360°${Number(studioYear(m.id,y))===y?'':' · Ref.'}</span>`:''}</button>`).join('')}</div>
          ${choices.some(({y,m})=>hasSpin(m.id,y)&&Number(studioYear(m.id,y))!==y)?'<small class="yearNote">Ref. zeigt eine andere oder undatierte Ausführung derselben Baureihe.</small>':''}`:''}
      </section>`
    }
    area.innerHTML=items.map(row).join('')+((year||typed)&&items.some(({choices:[{m,y}]})=>hasSpin(m.id,y)&&Number(studioYear(m.id,y))!==y)?'<small class="yearNote">Ref. zeigt eine andere oder undatierte Ausführung derselben Baureihe.</small>':'')
    if(expanded)area.querySelector('.open')?.scrollIntoView({block:'start'})
  }
  function resetList(){expanded='';get('body').scrollTop=0;refresh()}
  search.oninput=()=>{query=search.value.trim();if(/\b(?:19|20)\d\d\b/.test(query))year=0;resetList()}
  search.onkeydown=e=>{if(e.key==='Enter'&&!e.isComposing)area.querySelector('.choiceLine')?.click()}
  make.onchange=()=>{brand=make.value;resetList()}
  ys.onchange=()=>{
    year=Number(ys.value)
    query=search.value=query.replace(/\b(?:19|20)\d\d\b/,'').trim()
    resetList()
  }
  document.querySelector('.bikeFinder').onclick=e=>{
    const id=e.target.closest('button')?.id
    if(id==='clearBike'){brand=query=search.value='';year=minTuning=0;spinOnly=false}
    else if(id==='withTurn')spinOnly=!spinOnly
    else if(id==='withList'||id==='with500'){
      const value=id==='withList'?1:500
      minTuning=minTuning===value?0:value
    }else return
    resetList()
  }
  area.onclick=e=>{
    const data=e.target.closest('button')?.dataset
    if(data?.year)pick(data.series,+data.year,adding)
    else if(data?.brand){brand=data.brand;resetList()}
    else if(data?.expand){
      expanded=expanded===data.expand?'':data.expand
      refresh()
      ;[...area.querySelectorAll('[data-expand]')].find(el=>el.dataset.expand===data.expand)?.focus({preventScroll:true})
    }
  }
  refresh()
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
  const [base,...sources]=await Promise.all([baseParts(id),...[batch].flat().map(name=>import('./tuning/'+name+'.js'))])
  const parts=sources.flatMap(source=>source.items[id]||[])
  return base.concat(year?parts.filter(p=>p.years.includes(year)).map(p=>p.links?{...p,activeYear:year}:p):parts)
}
