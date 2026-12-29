import {additional,byPage,seriesPhotos} from './article-images.js'
import {bikes,modelName,reference,photoSrc,finishes,picture,rotation,bikeArt,picker,bikeMatches} from './collection.js'
import {createFleet} from './fleet.js'
import {vehicles} from './vehicle-data.js'
import {viewsByBike} from './studio-views.js'
import {dashboard,technical,impact,buildImpact,powerLabel} from './performance.js'
import {photoUrl} from './supplier.js'
import {isTuning,fitLabel} from './tuning/parts.js'
import {equipment} from '../studio/fit.js'
import {cue,setSound,flyby,stopEngine} from '../studio/audio.js'

const P=window.passform
const M=()=>bikes.find(m=>m.id===P.st.model)
P.M=M
const {MODELS,BRANDS,KIND,GROUPS,CATS,SEO,RULES,st,esc,chf,pkey,prices,status}=P
const $=s=>document.querySelector(s), $$=s=>document.querySelectorAll(s)
const paths={
 home:'M2 20V8L12 3 22 8V20M5 20V10H19V20M6 14H18M6 17H18',
 search:'M20.5 20.5 16 16 M18 10.5a7.5 7.5 0 1 1-15 0 7.5 7.5 0 0 1 15 0',
 heart:'M20.4 5.5c-2.5-2.6-6.8-1.6-8.4 1.1-1.6-2.7-5.9-3.7-8.4-1.1-3.8 4 0 9 8.4 15 8.4-6 12.2-11 8.4-15Z',
 bag:'M4 7h16l1 14H3L4 7Zm4 2V6a4 4 0 1 1 8 0v3',
 cycle:'M8 16a3 3 0 1 1-6 0 3 3 0 1 1 6 0m14 0a3 3 0 1 1-6 0 3 3 0 1 1 6 0M5 16l4-6h6l-4 6H5zm14 0L15 6h-3M3 9l6 1',
 east:'M3 12h17m-6-6 6 6-6 6',south:'M12 3v17m-6-6 6 6 6-6',west:'M21 12H4m6 6-6-6 6-6',down:'m6 9 6 6 6-6',
 info:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M12 11v5m0-9v.2',
 camera:'M3 7h4l1.7-3h6.6L17 7h4v13H3zM16 13a4 4 0 1 1-8 0 4 4 0 1 1 8 0',
 cube:'m12 2 9 5v10l-9 5-9-5V7zM3 7l9 5 9-5m-9 5v10',
 full:'M4 9V4h5m6 0h5v5m0 6v5h-5m-6 0H4v-5',reset:'M4 5v6h6M4 11a8 8 0 1 1 1.8 6.5',
 grid:'M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h6v6h-6z',
 focus:'M20 12a8 8 0 1 1-16 0 8 8 0 1 1 16 0M12 1v6m0 10v6M1 12h6m10 0h6',
 list:'M3 5h2m4 0h12M3 12h2m4 0h12M3 19h2m4 0h12',menu:'M3 6h18M3 12h18M3 18h18',plus:'M4 12h16M12 4v16',minus:'M4 12h16',
 close:'m5 5 14 14M19 5 5 19',sort:'M7 20V4L3 8m14-4v16l4-4',tune:'M3 7h5m5 0h8M3 17h9m5 0h4M13 7a2.5 2.5 0 1 1-5 0 2.5 2.5 0 1 1 5 0m4 10a2.5 2.5 0 1 1-5 0 2.5 2.5 0 1 1 5 0',
 spark:'M10 3Q11 11 19 12 11 13 10 21 9 13 1 12 9 11 10 3ZM19 1v6m-3-3h6M20 17v4m-2-2h4',
 check:'M4 12l5 5L20 6',external:'M5 19 19 5M6 5h13v13',compare:'M3 6h18m-5-4 5 4-5 4m5 8H3m5-4-5 4 5 4',
 bin:'M3 6h18M9 6V3h6v3m-10 0 1 15h12l1-15M10 10v7m4-7v7',
 arrow:'M9 6l6 6-6 6',forward:'M4 12h16m-7-7 7 7-7 7'
}
const icon=n=>`<svg aria-hidden="true" viewBox="0 0 24 24"><path d="${paths[n]}"/></svg>`
for(const i of $$('[data-icon]'))i.outerHTML=icon(i.dataset.icon)
const button=(action,label,cl='line-btn')=>`<button data-act="${action}" class="${cl}">${label}</button>`
const mini=(act,name,title,state)=>`<button data-act="${act}" class="mini" title="${esc(title)}" aria-label="${esc(title)}" ${state==null?'':'aria-pressed="'+state+'"'}>${icon(name)}</button>`
const choice=(attr,id,text,selected)=>`<button data-${attr}="${id}" aria-pressed="${selected}">${text}</button>`
const money=p=>chf(prices(p)[0].t), part=i=>P.parts[i], key=i=>pkey(M().id,part(i)), mapping=i=>equipment.get(key(i))
const reduce=matchMedia('(prefers-reduced-motion: reduce)')
const studio=$('#garage'),panel=$('#drawer'),body=$('#body')
const mt=()=>M().id==='mt09'
const recording=$('#recording'),signal=$('.signal')
const levels=[11,13,15,16,17,18,19,21,24,30,25,23,21,20,20,20,19,19,19,19,19,18,18,17,17,16,15,16,15,14,13,13,12,10,4,2]
signal.innerHTML=levels.map(h=>'<i style="height:'+Math.round(h*3)+'%"></i>').join('')
let lastBar=-1
function playing(active,progress){
  const position=Math.floor(progress*levels.length)
  if(recording.getAttribute('aria-pressed')!==String(active)){
    recording.setAttribute('aria-pressed',active)
    recording.setAttribute('aria-label',active?'Vorbeifahrt stoppen':'MT-09-Vorbeifahrt von 2018 abspielen')
  }
  if(position===lastBar)return
  lastBar=position
  Array.from(signal.children).forEach((el,i)=>el.classList.toggle('played',i<position))
}
const studioUrl=view=>view.src.startsWith('https://')?view.src:'https://images5.1000ps.net/images_bikekat/'+view.src
const shots=id=>viewsByBike[id]||[]
const vehicleImage=id=>{const v=picture({id});return v?photoSrc(v):''}
const portraits={
  rs660:['Cjp24','Aprilia_RS_660_(1).jpg'],
  mt0725:['AVMOTO','Yamaha_MT-07_2025_EICMA_2024.jpg'],
  m1000r:['Wikisympathisant','BMW_M1000_R.jpg'],
  tuono:['BRNO1991','Aprilia_Tuono_660_Factory.jpg','by'],
  mt07:['PackMecEng','2021_Black_Yamaha_MT-07.jpg']
}
const bikeTitle=m=>m.n.split(' (')[0]
const bikeYear=m=>m.n.match(/\(([^)]+)\)/)?.[1]||''
const shotCredits=Object.entries(portraits).map(([id,[author,file,license='by-sa']])=>{
  const m=MODELS.find(m=>m.id===id)
  return `<p><a href="https://commons.wikimedia.org/wiki/File:${file}" target="_blank" rel="noopener">${esc(m.b+' '+m.n)}</a> von ${author} · <a href="https://creativecommons.org/licenses/${license}/4.0/" target="_blank" rel="noopener">CC ${license.toUpperCase()} 4.0</a></p>`
}).join('')
$('#lineup').innerHTML=Object.keys(portraits).filter(id=>id!=='mt07').map(id=>{
  const m=MODELS.find(x=>x.id===id)
  return `<button data-bike="${id}"><img loading="lazy" decoding="async" referrerpolicy="no-referrer" src="${esc(vehicleImage(id))}" alt=""><span class="rangeArrow">${icon('forward')}</span><span class="caption"><small>${m.b} <span>·</span> ${bikeYear(m)}</small><strong>${bikeTitle(m)}</strong></span></button>`
}).join('')
$('#allBikes').firstChild.textContent=`Alle ${new Set(bikes.map(m=>m.b+' '+modelName(m))).size} Modelle `
function reveal(items){
  if(reduce.matches)return
  Array.from(items).slice(0,8).forEach((el,i)=>el.animate(
    [{opacity:0,transform:'translateY(14px)'},{opacity:1,transform:'translateY(0)'}],
    {duration:420,delay:i*44,fill:'backwards',easing:'cubic-bezier(.19,1,.22,1)'}))
}
const arrival=new IntersectionObserver(([entry])=>{
  if(!entry.isIntersecting)return
  arrival.disconnect()
  reveal($$('#lineup button'))
})
arrival.observe($('#lineup'))
const getGroup=k=>GROUPS.find(g=>g.c.includes(k))
const sourceKey='passform.cart.v1'
const names=Object.fromEntries(CATS.map(c=>[c.id,c.n]))
const heroNames={auspuff:'Auspuff',spiegel:'Spiegel',gepaeck:'Gepäck',licht:'Licht',bremse:'Bremsen',sitzbank:'Sitzbank',lenker:'Lenker',blinker:'Blinker',kennzeichen:'Kennzeichenhalter'}
let cart=[],indices=[],vg=[],group='',category='',limit=12,sort='default',q='',filters={},layout='grid'
let frame=0,is3D=false,vm,request3D,selected=null,stock=false,pins=false,announcement,req=0,previous,openState='',searchCache
try{cart=JSON.parse(localStorage.getItem(sourceKey)||'[]').filter(k=>typeof k==='string')}catch{}
function say(text){
  clearTimeout(announcement);$('#notice').textContent=text
  announcement=setTimeout(()=>$('#notice').textContent='',3100)
}
function close(){panel.close();previous=null;openState=''}
function draw(title,html='',dock='',type='normal',back=null){
  previous=back
  openState=type
  $('#panelTitle').textContent=title
  $('.panelTop [data-act=back]').hidden=!back
  panel.className=type
  body.innerHTML=html
  $('#dock').innerHTML=dock
  $('#dock').hidden=!dock
  if(!panel.open){panel.showModal();cue('open')}
  body.scrollTop=0
  $('.panelTop [data-act=close]').focus({preventScroll:true})
}
panel.addEventListener('click',e=>{if(e.target===panel&&e.clientX<panel.getBoundingClientRect().left)close()})
panel.addEventListener('close',()=>{if(!panel.open)openState=''})
let year,paintName='',activeFinish,spinFrame=0
const current=()=>({id:M().id,year,paint:paintName})
const fleet=createFleet({M,finishes,draw,button,icon,close,say,models:bikes,choice:modelName,image:bikeArt,select,current,
  parts:()=>indices.map(i=>({key:key(i),name:P.pname(part(i)),price:money(part(i))})),
  browse:()=>garage(true),shop:toCatalog})
import {originals} from './original.js'
const original=originals({draw,icon,current,fleet,say})
function garage(add=false,start){
  picker({draw,icon,current:M()?current():null,adding:add===true,start,pick:async(id,y,save)=>{
    close();expand(false);history.replaceState(null,'','#garage')
    await select(id,true,{year:y})
    if(save&&M().id===id&&year===y)fleet.saveNew(true)
  }})
}
function specs(){
  const m=M(),v=vehicles[m.id],x=fleet.get()
  const changes=indices.length?buildImpact(m.id,indices.map(part)):m.profileOnly?'':`<p>Wähle ein Teil, um seinen Einfluss auf Leistung und Gewicht zu sehen.</p>`
  draw('Fahrzeugdaten',`<div class="instrument"><div class="dataHeading"><small>${esc(m.b)} &nbsp; / &nbsp; ${year}</small><h3>${esc(modelName(m))}</h3></div>
    ${v?.ps?dashboard(m.id):''}</div>
    ${Number(v.url.slice(-4))!==year?`<p class="refNote">Referenz für die technischen Daten · ${esc(v.model)}</p>`:''}
    ${x?`<button class="garageLink" data-act="park">${icon('home')} ${esc(x.name)} · ${x.installed.length+x.custom.length} montiert ${icon('arrow')}</button>`:''}
    ${changes}
    ${v?.ps?technical(m,KIND[m.k],facts):`<p>Für diesen Jahrgang sind noch keine vollständigen technischen Daten hinterlegt.</p><a class="text-btn" href="${esc(v.url)}" target="_blank" rel="noopener noreferrer">Modell bei 1000PS ansehen ↗</a>`}`,
    button('park',x?'Meine Umbauten':'In meine Garage')+(m.profileOnly?button('garage','Modell wechseln','blk'):button('parts','Teile ansehen '+icon('arrow'),'blk')),'vehicle')
}

const facts=rows=>'<dl>'+rows.map(([k,v])=>`<div><dt>${esc(k)}</dt><dd>${esc(v||'–')}</dd></div>`).join('')+'</dl>'
function resetFilters(){
  filters={};q='';$('#filterText').value='';limit=12;sort='default';$('#order').value='default'
}
async function select(id,jump=false,config={}){
  const bike=bikes.find(m=>m.id===id)
  if(!bike)return
  if(config.uid||fleet.get()){
    const profile=fleet.activate(config.uid?config:null)
    if(profile)cart=profile.items.map(x=>x.key)
    else{
      try{cart=JSON.parse(localStorage.getItem(sourceKey)||'[]').filter(k=>typeof k==='string')}catch{cart=[]}
    }
  }
  year=bike.years.includes(config.year)?config.year:reference(id)
  paintName=config.paint||''
  indices=[]
  leaveTrial()
  stopEngine()
  const current=++req
  st.model=id;P.save();P.parts=[];vg=[];group=category='';selected=null;stock=false;resetFilters()
  is3D=false;studio.classList.remove('live','expanded','other')
  document.body.classList.remove('expanded')
  const m=M()
  const data=vehicles[id]
  $('#parkBike').disabled=true
  $('#specs').innerHTML=icon('info')+' Fahrzeugdaten'+(data.ps?' <strong>'+String(data.ps).replace('.',',')+' PS</strong>':'')
  studio.classList.remove('paper','tour')
  for(const b of $$('#lineup button'))b.setAttribute('aria-pressed',b.dataset.bike===id)
  fleet.update()
  document.title=m.b+' '+m.s+' – Teile und Zubehör | Passform'
  $('.backtype').textContent=m.s
  $('.make').textContent=m.b
  $('h1').textContent=modelName(m)
  $('h1').classList.toggle('wide',$('h1').textContent.length>7)
  $('#modelLine').textContent=[year,KIND[m.k]].filter(Boolean).join('  ·  ')
  recording.hidden=!mt()||$('.sound').getAttribute('aria-pressed')!=='true'
  if($('.sound').getAttribute('aria-pressed')!=='true'){
    $('.sound span').textContent=mt()?'Motor hören':'Sound aus'
    $('.sound').setAttribute('aria-label',mt()?'Motor hören und Sound einschalten':'Sound einschalten')
  }
  $('#mode').hidden=!mt()
  studio.style.setProperty('--tint',mt()?'#9ecccc':BRANDS[m.b]?.[0]||'#777')
  $('#view').hidden=true;$('#fitNote').hidden=true;$('#orbitTools').hidden=true
  setupPhotos();bayPhoto();remember()
  $('#showing').textContent='Teile werden geladen …'
  $('#products').replaceChildren()
  $('#category').innerHTML=$('#rule').innerHTML=''
  $('#groups').innerHTML='<p>Teile werden geladen …</p>'
  $('#compare').hidden=true;$('#facets').replaceChildren()
  if(jump){
    window.scrollTo({top:0,behavior:'instant'})
    reveal([$('#identity'),$('#modelLine'),$('#specs')])
    cue('bike')
  }
  try{
    const items=m.profileOnly?[]:await P.load(id,year)
    if(req!==current)return
    P.parts=items;badges();render();syncModel();$('#parkBike').disabled=false
  }catch(e){if(req===current)$('#groups').innerHTML='<p>Teile konnten nicht geladen werden.</p>'+button('retry','Erneut laden')}
}
function spots(positions){
  return Object.entries(positions).map(([id,[x,y]])=>`<button class="spot" style="left:${x}%;top:${y}%" data-hotspot="${id}" aria-label="${names[id]} entdecken">${icon('plus')}<span>${heroNames[id]||names[id]}</span></button>`).join('')
}
$('#spots').innerHTML=spots({bremse:[22,77],lenker:[60,29],sitzbank:[79,41],auspuff:[49,78]})
let pictures=[]
const rail=$('#rail'),alt=$('#alternative')
function setupPhotos(angle='',position=0,keep3D=false,height=0){
  const id=M().id,choices=finishes(id,year)
  activeFinish=choices.find(v=>v.name===paintName)||choices[0]
  paintName=activeFinish?.name||''
  const controls=$('#finishes')
  controls.hidden=!choices.length||choices.length===1&&!activeFinish?.hex
  controls.innerHTML=choices.map((v,i)=>`<button data-paint="${i}" style="--paint:${v.hex||'#777'}" title="${esc(v.name)}" aria-label="${esc(v.name)}" aria-pressed="${v===activeFinish}"></button>`).join('')+`<span>${esc(paintName)}</span>`
  pictures=(activeFinish?.views||[]).map(v=>({...v,url:studioUrl(v),year:v.year??v.src.match(/^\d{4}/)?.[0]??vehicles[id].url.slice(-4)}))
  const best=pictures.findIndex(p=>p.angle===angle)
  if(angle&&best<0)say('Diese Farbe gibt es im Katalog nur aus einem anderen Blickwinkel.')
  const selected=best<0?0:best
  rail.innerHTML=pictures.map((v,i)=>`<button data-tone="${v.tone||''}" data-frame="${i}" aria-label="${esc(v.angle||'Ansicht '+(i+1))} · ${v.year||"Referenz"}" aria-pressed="false"><img referrerpolicy="no-referrer" fetchpriority="${i===selected?'high':'low'}" alt="" src="${esc(v.url)}"></button>`).join('')
  const spin=rotation(id,year,paintName)
  $('#spin').hidden=!spin
  $('#spin').title=spin?`${spin.author} · ${spin.count} Ansichten`:''
  for(const [i,el] of controls.querySelectorAll('button').entries()){
    if(rotation(id,year,choices[i].name)){
      el.title+=' · 360°'
      el.setAttribute('aria-label',el.title)
    }
  }
  if(keep3D){
    frame=selected
    vm?.setPaint(paintName)
    return
  }
  if(position&&spin&&turn){
    // Leave the previous colour on screen until the same angle is ready.
    const next=1+Math.round((position-1)*spin.count/turn.series.count)
    const resume=spinPlaying
    stopSpin()
    frame=selected
    for(const b of rail.children)b.setAttribute('aria-pressed',Number(b.dataset.frame)===selected)
    spinTo(next,height)
    if(resume)autoplay(true,false)
    return
  }
  photo(selected,false)
  if(spin&&!navigator.connection?.saveData){
    const initial=pictures[selected]
    // Warm up only the first frame after the main photo has had priority.
    setTimeout(()=>{
      if(!is3D&&!turn&&initial===pictures[selected]&&spin.url(0)!==initial?.url){
        const img=new Image()
        img.referrerPolicy='no-referrer'
        img.fetchPriority='low'
        img.src=spin.url(0)
      }
    },850)
  }
}
function changePaint(index){
  const choice=finishes(M().id,year)[index]
  if(!choice||choice.name===paintName)return
  const pos=spinFrame,angle=pictures[frame]?.angle
  paintName=choice.name
  setupPhotos(angle,pos,is3D,turn?.height)
  bayPhoto();fleet.sync();remember();cue('move')
  $('#finishes [aria-pressed=true]')?.focus({preventScroll:true})
}
// Load the requested view first, then its neighbours. Only keep a small decoded
// working set: a full 36-frame sequence at 2000 px can use over 300 MB.
let turn,drag,paintTick=0,sharpenTimer
function stopBlur(){
  clearTimeout(sharpenTimer)
  alt.style.removeProperty('filter')
}
const spinTools=$('#spinTools')
const spinPlay=document.createElement('button'),spinHeight=document.createElement('button')
spinPlay.id='spinPlay'
spinHeight.id='spinHeight'
spinHeight.setAttribute('aria-label','Kamerahöhe wechseln')
spinHeight.title='Kamerahöhe wechseln'
spinTools.querySelector('span').replaceWith(spinPlay)
spinTools.append(spinHeight)
let playTimer,spinPlaying=false
function autoplay(on,advance=true){
  clearTimeout(playTimer)
  spinPlaying=on
  spinPlay.setAttribute('aria-pressed',String(on))
  spinPlay.title=on?'Drehung anhalten':'Automatisch drehen'
  spinPlay.setAttribute('aria-label',spinPlay.title)
  spinPlay.innerHTML=on?'<svg viewBox="0 0 20 20"><path d="M5 3h4v14H5zm7 0h4v14h-4z"/></svg>':'<svg viewBox="0 0 20 20"><path d="M5 3v14l12-7z"/></svg>'
  if(on&&advance)spinTo(spinFrame+1)
}
autoplay(false)
spinPlay.onclick=()=>autoplay(!spinPlaying)
spinHeight.onclick=()=>{
  if(!turn)return
  const next=(turn.height+1)%turn.series.heights
  const position=spinFrame
  stopSpin()
  spinTo(position,next)
}
document.addEventListener('visibilitychange',()=>{if(document.hidden)autoplay(false)})
new IntersectionObserver(([entry])=>{
  if(!entry.isIntersecting&&spinPlaying)autoplay(false)
}).observe(alt)
function spinTo(position,height=0){
  if(is3D)return
  const series=turn?.series||rotation(M().id,year,paintName)
  if(!series)return
  const {count,url,author,year:ref}=series
  const wrap=n=>((n%count)+count)%count
  const previous=spinFrame-1
  const index=wrap(position-1)
  spinFrame=index+1
  if(!turn){
    turn={series,images:new Map(),height:height%series.heights}
    spinHeight.hidden=series.heights===1
    spinHeight.textContent='↕ '+(turn.height+1)+'/'+series.heights
    $('#spin').setAttribute('aria-pressed','true')
    $('#spinTools').hidden=false
    rail.hidden=true
    alt.hidden=false
    $('#photo').hidden=true
    $('#source').hidden=false
    $('#source').textContent='360° wird geladen …'
  }
  const session=turn,cache=session.images
  function show(img,i){
    if(turn!==session||i!==spinFrame-1)return
    img.style.setProperty('--ratio',img.naturalWidth/img.naturalHeight)
    if(alt.firstChild!==img)alt.replaceChildren(img)
    if(spinPlaying){
      clearTimeout(playTimer)
      playTimer=setTimeout(()=>{
        if(spinPlaying&&turn===session)spinTo(spinFrame+1)
      },Math.round(5200/count))
    }
    $('#source').textContent=(!ref?'Referenz':ref===year?ref:'Referenz '+ref)+'  ·  '+author+'  ·  '+Math.round(i*360/count)+'°'
  }
  function request(i,current){
    const held=cache.get(i)
    if(held){
      if(current&&held.complete&&held.naturalWidth)show(held,i)
      else if(current)held.fetchPriority='high'
      return
    }
    const img=new Image()
    cache.set(i,img)
    img.referrerPolicy='no-referrer'
    img.fetchPriority=current?'high':'low'
    img.decoding='async'
    img.dataset.make=author
    img.alt=`${M().b} ${modelName(M())} · ${paintName} · 360°`
    img.draggable=false
    img.onload=()=>show(img,i)
    img.onerror=()=>{
      if(turn!==session||cache.get(i)!==img)return
      cache.delete(i)
      if(i===spinFrame-1){photo(frame,false);say('Drehansicht momentan nicht verfügbar.')}
    }
    img.src=url(i,session.height)
  }
  const distance=i=>Math.min(wrap(i-index),wrap(index-i))
  for(const [i,img] of cache)if(distance(i)>4){
    cache.delete(i)
    img.onload=img.onerror=null
    if(!img.complete)img.removeAttribute('src')
  }
  request(index,true)
  if(!navigator.connection?.saveData&&(!drag||distance(previous)<3)){
    const dir=wrap(index-previous)>count/2?-1:1
    for(const d of spinPlaying?[dir,2*dir,3*dir,4*dir,-dir]:[dir,-dir,2*dir])request(wrap(index+d),false)
  }
}
function stopSpin(){
  autoplay(false)
  cancelAnimationFrame(paintTick)
  paintTick=0;drag=null;stopBlur()
  if(turn)for(const img of turn.images.values()){
    img.onload=img.onerror=null
    if(!img.complete)img.removeAttribute('src')
  }
  turn=null;spinFrame=0
  $('#spin').setAttribute('aria-pressed','false')
  $('#spinTools').hidden=true
}
alt.addEventListener('pointerdown',e=>{
  if(!spinFrame||!e.isPrimary||e.button!==0)return
  autoplay(false)
  drag={x:e.clientX,n:spinFrame,last:e.clientX,time:e.timeStamp,step:Math.max(7,alt.offsetWidth/turn.series.count)}
  alt.setPointerCapture(e.pointerId)
})
alt.addEventListener('pointermove',e=>{
  if(!drag||!spinFrame||!e.isPrimary)return
  const speed=Math.abs(e.clientX-drag.last)/Math.max(1,e.timeStamp-drag.time)
  drag.time=e.timeStamp;drag.last=e.clientX
  drag.next=drag.n+Math.round((e.clientX-drag.x)/drag.step)
  if(!reduce.matches&&speed>.25){
    clearTimeout(sharpenTimer)
    alt.style.filter='blur('+Math.min(1.7,speed*.72).toFixed(2)+'px)'
    sharpenTimer=setTimeout(stopBlur,80)
  }
  if(!paintTick)paintTick=requestAnimationFrame(()=>{
    paintTick=0
    if(drag&&(drag.next-spinFrame)%turn.series.count)spinTo(drag.next)
  })
})
alt.addEventListener('lostpointercapture',()=>{
  const final=drag?.next
  drag=null;stopBlur()
  if(final!=null&&spinFrame)spinTo(final)
})
$('#spin').addEventListener('keydown',e=>{
  if(!spinFrame||!['ArrowLeft','ArrowRight'].includes(e.key))return
  e.preventDefault();e.stopPropagation()
  autoplay(false)
  spinTo(spinFrame+(e.key==='ArrowLeft'?-1:1))
})
function remember(){
  try{localStorage.setItem('passform.choice',JSON.stringify(current()))}catch{}
}

function validFrames(){
  return pictures.map((v,i)=>v.failed?-1:i).filter(i=>i>=0)
}
function stepPhoto(dir){
  const list=validFrames()
  if(!list.length)return
  const next=list[(list.indexOf(frame)+dir+list.length)%list.length]
  photo(next)
  if(rail.contains(document.activeElement))rail.children[next].focus({preventScroll:true})
}
function unavailable(i){
  if(!pictures[i]||pictures[i].failed)return
  pictures[i].failed=true
  rail.children[i].hidden=true
  rail.hidden=!!spinFrame||is3D||validFrames().length<2
  if(frame===i&&!is3D&&!spinFrame)photo(validFrames()[0]??-1,false)
}
rail.addEventListener('error',e=>{
  const b=e.target.closest('[data-frame]')
  if(b&&rail.contains(b))unavailable(+b.dataset.frame)
},true)
function photo(n=frame,feedback=true){
  if(is3D&&studio.classList.contains('tour'))window.scrollTo({top:0,behavior:'instant'})
  leaveTrial()
  const m=M()
  if(!pictures[n]||pictures[n].failed)n=validFrames()[0]??-1
  stopSpin()
  const pic=pictures[n]
  studio.dataset.tone=pic?.tone||''
  studio.classList.toggle('catalogReference',m.id.startsWith('garage'))
  is3D=false;frame=n;selected=null;stock=false
  studio.classList.remove('live','tour')
  studio.classList.add('paper')
  $('#photo').hidden=!pic?.original
  $('#view').hidden=true;$('#orbitTools').hidden=true
  alt.hidden=!!pic?.original
  alt.replaceChildren()
  const source=$('#source')
  source.hidden=false
  if(pic?.original)source.textContent='Foto · Chanokchon'
  else if(pic){
    const img=new Image()
    img.dataset.make=pic.author||''
    img.alt=`${m.b} ${bikeTitle(m)} · ${pic.year||'Referenz'} · Ansicht ${n+1}`
    img.referrerPolicy='no-referrer'
    img.decoding='async'
    img.fetchPriority='high'
    img.draggable=false
    if(pic.fill)img.style.setProperty('--fill',pic.fill)
    img.onerror=()=>{if(alt.contains(img))unavailable(n)}
    img.onload=()=>{
      if(!alt.contains(img))return
      img.style.setProperty('--ratio',img.naturalWidth/img.naturalHeight)
      if(!reduce.matches)img.animate([{opacity:.25,transform:'translateX(8px)'},{opacity:1,transform:'none'}],{duration:280,easing:'ease-out'})
    }
    img.src=pic.url
    alt.append(img)
    source.textContent=`${n+1} / ${pictures.length}   ·   ${!pic.year?'Referenz':Number(pic.year)!==year?'Referenzfoto ':''}${pic.year||""}   ·   ${pic.author||'1000PS'}`
  }else{
    alt.innerHTML='<div class="missing">'+icon('cycle')+'Für diesen Jahrgang fehlt noch ein Studiofoto</div>'
    source.hidden=true
  }
  for(const b of rail.children)b.setAttribute('aria-pressed',Number(b.dataset.frame)===n)
  const target=rail.children[n]
  if(target&&rail.scrollWidth>rail.clientWidth)rail.scrollLeft=target.offsetLeft-(rail.clientWidth-target.offsetWidth)/2
  modes()
  if(feedback)cue('move')
}
let touch
const stage=$('.stage')
stage.addEventListener('touchstart',e=>{touch=e.touches.length===1?e.touches[0]:null},{passive:true})
stage.addEventListener('touchend',e=>{
  if(!touch||is3D||spinFrame||e.touches.length||validFrames().length<2)return
  const end=e.changedTouches[0],dx=end.clientX-touch.clientX,dy=end.clientY-touch.clientY
  if(Math.abs(dx)>45&&Math.abs(dx)>Math.abs(dy)*1.8)stepPhoto(dx<0?1:-1)
  touch=null
},{passive:true})
rail.addEventListener('keydown',e=>{
  if(['ArrowRight','ArrowDown','ArrowLeft','ArrowUp'].includes(e.key)){
    e.preventDefault();stepPhoto(['ArrowRight','ArrowDown'].includes(e.key)?1:-1)
  }
})
function modes(){
  $('#fitNote').hidden=!is3D
  rail.hidden=!!spinFrame||is3D||validFrames().length<2
  for(const b of $$('[data-mode]'))b.setAttribute('aria-pressed',is3D===(b.dataset.mode==='model'))
}
document.addEventListener('error',e=>{
  if(e.target.matches?.('.miniBike,#lineup img,#fitPhoto img'))e.target.hidden=true
},true)
let mountedKeys=null
function syncModel(){
  if(!vm||!mt()||trial!=null)return
  const signature=stock?'':indices.map(key).join('/')
  if(signature===mountedKeys)return
  mountedKeys=signature
  vm.update(stock?[]:indices.map(mapping).filter(Boolean))
}
const views=['360°-Ansicht','Cockpit','Antrieb']
const tourMedia=matchMedia('(prefers-reduced-motion: no-preference) and (min-height: 665px)')
const showroom=$('.showroom')
function note3d(){
  const item=selected!=null&&part(selected)?mapping(selected):null
  const tour=!item&&tourMedia.matches
  studio.classList.toggle('tour',tour)
  const steps=tour?'<div class="steps">'+views.map((label,i)=>'<button data-step="'+i+'" aria-label="'+label+'" aria-pressed="false"></button>').join('')+'</div>':''
  $('#fitNote').innerHTML=`<b>${item?esc(item.label):stock?'Serienzustand':'360°-Ansicht'}</b>
    <p>${item?esc((item.visible?'':'Von aussen verdeckt. ')+item.note):tour?'Für die Kamerafahrt scrollen oder zum Drehen ziehen.':'Zum Drehen ziehen. Formen und Montagepositionen sind angenähert.'}</p>${steps}
    ${item?button('reset','Gesamtansicht','text-btn'):''} ${indices.some(i=>mapping(i)?.visible)?button('stock',stock?'Umbau zeigen':'Serie zeigen','text-btn'):''}`
  if(tour)pose()
}
tourMedia.addEventListener('change',()=>{if(is3D){note3d();pose()}})
async function model(i=null){
  leaveTrial()
  if(!mt())return
  if(!window.WebGL2RenderingContext){say('Dieses Gerät unterstützt kein WebGL 2.');return}
  const token=req
  stopSpin();$('#source').hidden=false
  is3D=true;selected=i;stock=false
  $('#view').hidden=false;$('#photo').hidden=true;$('#orbitTools').hidden=false
  alt.hidden=true;studio.classList.remove('paper')
  studio.classList.add('live')
  $('#source').textContent='3D-Modell · Annäherung'
  modes();note3d();cue('turn')
  try{
    vm=await viewer()
    if(!is3D||token!==req||trial!=null)return
    vm.setPaint(paintName)
    showQuality()
    vm.pins(pins);syncModel()
    pose(true)
  }catch{request3D=null;if(mt()){photo();say('3D konnte nicht geladen werden. Das Originalfoto ist verfügbar.')}}
}
function trackLength(){
  return Math.max(0,studio.offsetHeight-showroom.offsetHeight)
}
function pose(reset=false){
  if(!is3D||panel.open||trial!=null)return
  const distance=trackLength()
  const progress=distance?Math.max(0,Math.min(2,2*window.scrollY/distance)):0
  if(distance){
    const chapter=Math.round(progress)
    const title=$('#fitNote b')
    const name=stock&&chapter===0?'Serienzustand':views[chapter]
    if(title&&title.textContent!==name)title.textContent=name
    for(const el of $$('.steps button')){
      const active=Number(el.dataset.step)===chapter
      if(el.ariaPressed!==String(active))el.setAttribute('aria-pressed',active)
    }
  }
  vm?.show(progress,selected!==null?mapping(selected):null,reset)
}
let frameRequest
function scroll(){
  if(frameRequest)return
  frameRequest=requestAnimationFrame(()=>{
    frameRequest=null
    pose()
    const rect=studio.getBoundingClientRect()
    if(!reduce.matches&&rect.bottom>=0){
      const t=Math.max(0,-rect.top/rect.height)
      studio.style.setProperty('--lift',t*10+'%')
      studio.style.setProperty('--zoom',1+.215*t*t*(3-2*t))
      studio.style.setProperty('--drift',-t*7+'%')
    }
    const section=$('#ratgeber').getBoundingClientRect().top<innerHeight*.45?2:$('#teile').getBoundingClientRect().top<innerHeight*.45?1:0
    $$('.head nav a').forEach((b,i)=>b.classList.toggle('active',i===section))
  })
}
window.addEventListener('scroll',scroll,{passive:true})
window.addEventListener('resize',scroll)

const normalize=t=>String(t||'').toLowerCase().normalize('NFD').replace(/[^a-z0-9]/g,'')
function toCatalog(instant=false){
  close();expand(false);$('#teile').scrollIntoView({behavior:instant===true||reduce.matches?'instant':'smooth'})
}
function byCategory(id,instant=false){
  leaveTrial()
  group=getGroup(id)?.id||'';category=id;resetFilters();render();toCatalog(instant)
}
function tag(i){
  const s=status(part(i)),uncertain=mapping(i)?.uncertain
  return `<span class="tag ${uncertain?'chk':s.k}">${esc(uncertain?'Passform offen':s.t)}</span>`
}
const row=i=>({p:part(i),i,price:prices(part(i))[0].t})
const held=i=>indices.includes(i)
const removedBy=i=>mapping(i)?.visible?indices.find(j=>mapping(j)?.slot===mapping(i).slot):
  part(i)?.variantGroup?indices.find(j=>part(j).variantGroup===part(i).variantGroup):null
const paint=p=>{
  const src=photoUrl(p)
  return `<div class="asset${src?'':' unavailable'}"><span>Foto nicht verfügbar</span>
    ${src?`<img alt="${esc(P.pname(p))}" data-src="${esc(src)}" decoding="async" referrerpolicy="no-referrer">`:''}</div>`
}

function add(i,compact=false){
  const active=held(i),replacing=!active&&removedBy(i)!=null
  const title=active?'Aus Warenkorb entfernen':replacing?'Variante ersetzen':'In den Warenkorb'
  return `<button class="add ${compact?'square':'blk'}" data-add="${i}" aria-pressed="${active}" title="${title}" aria-label="${esc(title+' · '+part(i).n)}">${compact?'':title}${icon(active?'check':replacing?'compare':'plus')}</button>`
}
const compareToggle=i=>`<button data-versus="${i}" aria-pressed="${vg.includes(i)}" class="versus" title="${vg.includes(i)?'Aus Vergleich entfernen':'Vergleichen'}">${icon(vg.includes(i)?'check':'compare')}${vg.includes(i)?'Im Vergleich':'Vergleichen'}</button>`
const fav=i=>`<button class="like" data-save="${i}" aria-pressed="${P.isM(part(i))}" aria-label="${P.isM(part(i))?'Von Merkliste entfernen':'Merken'}">${icon('heart')}</button>`
// Preview one part without mutating the cart. Both views share a single renderer.
const bay=$('#bench'),mount=$('#bayCanvas'),view=$('#view')
const home=view.parentElement,slot=view.nextElementSibling
let trial=null,prior=false,near=false,trialId=0
const fitLayer=$('#fitLayer')
fitLayer.addEventListener('click',e=>{
  if(e.target!==fitLayer)return
  const b=fitLayer.getBoundingClientRect()
  if(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom)leaveTrial()
})
fitLayer.addEventListener('cancel',e=>{
  e.preventDefault()
  if(bay.classList.contains('zoomed'))enlargeBay(false)
  else leaveTrial()
})
function bayPhoto(){
  const m=M(),label=esc(m.b+' '+modelName(m)+' · '+year)
  $('#benchBike').innerHTML=label+' '+icon('down')
  $('#catalogBike').innerHTML=label+' '+icon('down')
  const view=picture(current()),src=view?photoSrc(view):''
  $('#fitPhoto').classList.add('studioShot')
  $('#fitPhoto').innerHTML=src?`<img referrerpolicy="no-referrer" src="${esc(src)}" alt="">`:''
}
let results=[],variants=[]
function stepVariant(offset){
  if(trial==null||variants.length<2)return
  const i=variants[(variants.indexOf(trial)+offset+variants.length)%variants.length]
  const pos=results.indexOf(i)
  if(pos>=limit){limit=Math.ceil((pos+1)/12)*12;render()}
  tryOn(i,true)
}
function benchInfo(){
  variants=trial==null?[]:results.filter(i=>mapping(i)?.visible&&mapping(i).slot===mapping(trial).slot)
  const pos=variants.indexOf(trial)
  $('#optionsBay').hidden=pos<0||variants.length<2
  $('#positionBay').textContent=(pos+1)+' / '+variants.length
  $('#zoomName').textContent=trial==null?'':part(trial).br+' · '+part(trial).n
  const summary=$('#summaryBag')
  summary.hidden=!indices.length
  summary.innerHTML=icon('bag')+`<span>Warenkorb · ${indices.length}</span><b>${subtotal()}</b>`+icon('arrow')
  const info=$('#tryInfo')
  if(trial==null){
    info.innerHTML=mt()?`<p>${icon('cube')} Wähle «Am Bike», um ein Teil vor dem Kauf anzusehen.</p>`:''
    return
  }
  const m=mapping(trial)
  const replacement=removedBy(trial)
  const warning=replacement!=null&&!held(trial)?`<small>Ersetzt ${esc(part(replacement).n)} beim Hinzufügen.</small>`:''
  info.innerHTML=`<div class="trialLabel"><small>${held(trial)?'Im Warenkorb':'Vorschau'} · ${esc(part(trial).br)}</small>
    <button data-act="cancelTrial" aria-label="Vorschau schliessen">${icon('close')}</button></div>
    <div class="trialName"><button data-product="${trial}">${esc(part(trial).n)}</button><b>${money(part(trial))}</b></div>
    <small>${m.uncertain?'Passform offen. ':''}${esc(m.note)}${part(trial).c==='auspuff'?' · '+powerLabel(M().id,part(trial)):''}</small>${warning}
    ${add(trial)}`
}
function enlargeBay(on){
  bay.classList.toggle('zoomed',on)
  document.body.classList.toggle('inBay',on)
  $('#enlarge').setAttribute('aria-pressed',on)
  $('#enlarge').title=on?'Grossansicht schliessen':'Vorschau vergrössern'
  $('#enlarge').setAttribute('aria-label',$('#enlarge').title)
  $('#enlarge').innerHTML=icon(on?'close':'full')
}
function leaveTrial(){
  if(bay.classList.contains('zoomed'))enlargeBay(false)
  if(trial==null)return
  fitLayer.close()
  ++trialId
  trial=null;prior=false;near=false
  bay.classList.remove('trying','pending')
  mount.hidden=$('#bayNav').hidden=true
  home.insertBefore(view,slot)
  view.hidden=!is3D
  if(vm){
    studio.classList.add('ready')
    vm.pins(pins)
    mountedKeys=null
    syncModel()
    pose(true)
  }
  bayPhoto()
  benchInfo()
  $$('.try').forEach(b=>b.setAttribute('aria-pressed',false))
  $$('.piece.chosen').forEach(b=>b.classList.remove('chosen'))
}
function showTrial(){
  if(trial==null||!vm)return
  const m=mapping(trial)
  const base=indices.filter(j=>m.slot!==mapping(j)?.slot)
  const before=held(trial)?base:indices
  vm.setPaint(paintName)
  vm.pins(false)
  vm.update((prior?before:[...base,trial]).map(mapping).filter(Boolean))
  vm.show(0,near?m:null,true)
  $('#bayNav [data-act=before]').setAttribute('aria-pressed',prior)
  $('#bayNav [data-act=after]').setAttribute('aria-pressed',!prior)
  const detail=$('#bayNav [data-act=distance]')
  detail.title=near?'Ganzes Bike':'Detailansicht'
  detail.setAttribute('aria-label',detail.title)
  detail.innerHTML=icon(near?'cycle':'focus')
  $('#baySource').textContent='3D-Annäherung'
}
async function tryOn(i,stepping=false){
  if(!mt()||!mapping(i)?.visible)return
  close();expand(false)
  if(trial===i){leaveTrial();return}
  if(!fitLayer.open)fitLayer.showModal()
  const token=++trialId
  trial=i;prior=false;if(!stepping)near=false
  bay.classList.add('trying','pending')
  $('#baySource').textContent='3D wird geladen …'
  mount.hidden=false
  mount.append(view);view.hidden=false
  benchInfo()
  for(const b of $$('.try')){
    const active=Number(b.dataset.try)===trial
    b.setAttribute('aria-pressed',active)
    b.closest('.piece')?.classList.toggle('chosen',active)
  }
  if(!stepping)$('#enlarge').focus({preventScroll:true})
  try{
    vm=await viewer()
    if(token!==trialId)return
    showTrial()
    $('#bayNav').hidden=false
    bay.classList.remove('pending')
    cue('turn')
  }catch{
    request3D=null
    if(token===trialId){leaveTrial();say('3D ist auf diesem Gerät nicht verfügbar.')}
  }
}
const qualityLevels={mobile:['Mobil','3,4 MB','Schneller laden'],high:['Hoch','8,3 MB','Standard am Desktop'],ultra:['Ultra','21 MB','Für Nahaufnahmen']}
const quality=document.createElement('button')
quality.id='quality'
quality.setAttribute('aria-label','3D-Qualität auswählen')
quality.title='3D-Qualität auswählen'
quality.disabled=true
$('#orbitTools').append(quality)
function showQuality(){
  quality.disabled=false
  quality.textContent={mobile:'SD',high:'HD',ultra:'UHD'}[vm.level]
  quality.title='3D-Qualität · '+qualityLevels[vm.level][0]
}
quality.onclick=()=>{
  draw('3D-Qualität',`<div class="levelList"><p>Deine Lackierung, Anbauteile und der Blickwinkel bleiben erhalten.</p>
    ${Object.entries(qualityLevels).map(([key,[name,size,info]])=>`<button class="entry" data-level="${key}" aria-pressed="${key===vm.level}"><span><b>${name}</b><small>${info} · ${size}</small></span>${icon(key===vm.level?'check':'arrow')}</button>`).join('')}</div>`)
  $('.levelList').onclick=async e=>{
    const key=e.target.closest('[data-level]')?.dataset.level
    if(!key)return
    close()
    if(key===vm.level)return
    quality.disabled=true
    quality.textContent='…'
    try{await vm.quality(key)}
    catch{say('Die neue Detailstufe konnte nicht geladen werden. Die aktuelle Ansicht bleibt erhalten.')}
    finally{showQuality()}
  }
}
function viewer(){
  if(!request3D)request3D=import('../studio/viewer.js').then(v=>v.createViewer(view,byCategory,()=>cue('turn')))
  return request3D
}
const previewButton=i=>mapping(i)?.visible?`<button class="try" data-try="${i}" aria-label="${esc(part(i).n)} am Bike ansehen" aria-pressed="${i===trial}">${icon('cube')} Am Bike</button>`:''
function tile(i){
  const p=part(i),offers=prices(p),inBag=held(i)
  return `<article class="piece${inBag?' mounted':''}">
    <div class="piecePhoto">
      <button class="openPhoto" data-product="${i}" aria-label="${esc(P.pname(p))}">${paint(p)}${moreShots(p).length?`<span class="numPics">${icon('camera')} ${moreShots(p).length+1}</span>`:''}</button>
      ${fav(i)}${compareToggle(i)}
    </div>
    <div class="pieceText">
      <div class="byline">${esc(p.br)}${inBag?' · Im Warenkorb':''}</div>
      <h4><button data-product="${i}">${esc(p.n)}</button></h4>
      <div class="specLine">${esc(p.t||names[p.c])}${p.variantGroup&&P.parts.some(other=>other!==p&&other.variantGroup===p.variantGroup)?' · Varianten':''}</div>
      ${tag(i)}
    </div>
    <div class="purchase">
      <strong>${offers.length>1?'ab ':''}${money(p)}</strong>
      <small>${offers.length>1?offers.length+' Angebote':esc(offers[0].n)}${offers[0].l&&offers[0].l!=='CH'&&!offers[0].z?' · geschätzt':''}</small>
      <div class="pieceButtons">${previewButton(i)}${add(i,true)}</div>
    </div>
  </article>`
}

function filterStrip(){
  const labels={ok:'Eintragungsfrei',warn:'Eintragungspflichtig',chk:'Vorabklärung',no:'Nicht zugelassen',allowed:'Mit oder ohne Eintrag'}
  const values={brand:filters.brand,max:filters.max?'Bis CHF '+filters.max:'',status:labels[filters.status],visible:filters.visible?'3D-Vorschau':''}
  $('#facets').innerHTML=Object.entries(values).filter(([,v])=>v).map(([k,v])=>`<button data-drop="${k}">${esc(v)} ${icon('close')}</button>`).join('')
}
function resultsTop(){
  const el=$('#teile')
  if(el.getBoundingClientRect().top<0||el.getBoundingClientRect().top>innerHeight*.3)el.scrollIntoView({block:'start',behavior:'instant'})
}


const unavailablePhotos=new Set()
const withPicture=p=>isTuning(p)&&!unavailablePhotos.has(photoUrl(p))
let refreshPhotos
document.addEventListener('error',e=>{
  const img=e.target
  if(!img.matches?.('#products .asset img')||!img.dataset.src||unavailablePhotos.has(img.dataset.src))return
  unavailablePhotos.add(img.dataset.src)
  if(group==='tuning'){
    clearTimeout(refreshPhotos)
    refreshPhotos=setTimeout(()=>{if(group==='tuning')render()},160)
  }
},true)
const includesGroup=p=>!group||(group==='tuning'?withPicture(p):getGroup(p.c)?.id===group)
function render(){
  const all=P.parts.map((_,i)=>row(i)).filter(({p})=>!P.NOCAT[st.model]?.includes(p.c))
  original.refresh(q)
  if(group==='tuning')$('#originals').hidden=true
  const tuned=all.filter(({p})=>withPicture(p))
  $('#discover').dataset.act=tuned.length?'tuning':all.length?'parts':original.count()?'original':'park'
  $('#discover span').textContent=tuned.length?tuned.length+(tuned.length===1?' Tuningteil':' Tuningteile')+' ansehen':all.length?'Zubehör ansehen':original.count()?'Originalteile ansehen':fleet.get()?'Umbauten verwalten':'Motorrad speichern'
  const available=GROUPS.filter(g=>all.some(x=>g.c.includes(x.p.c)))
  const count=Object.entries(filters).filter(([,v])=>v&&v!=='all').length

  $('#filters b').textContent=count||''
  $('#compare').hidden=!vg.length
  $('#compare').innerHTML=button('compare',icon('compare')+' Vergleich ('+vg.length+'/3)','blk')+mini('clearVG','close','Vergleich leeren')
  filterStrip()
  const counts=id=>all.filter(x=>x.p.c===id).length
  const tab=(id,label,n)=>choice('group',id,esc(label)+' <span>'+n+'</span>',group===id)
  const selectedGroup=available.find(g=>g.id===group)
  const nav=$('#groups'),left=nav.scrollLeft
  nav.innerHTML=tab('','Alle Teile',all.length)+(tuned.length||group==='tuning'?tab('tuning','Tuning mit Foto',tuned.length):'')+available.map(g=>tab(g.id,g.n,all.filter(x=>g.c.includes(x.p.c)).length)).join('')
  nav.scrollLeft=left
  const tuningCounts=id=>tuned.filter(x=>x.p.c===id).length
  const cats=group==='tuning'?CATS.map(c=>c.id).filter(tuningCounts):selectedGroup?.c.filter(counts)||[]
  $('#category').innerHTML=cats.length>1?choice('cat','','Alle',!category)+cats.map(k=>choice('cat',k,names[k]+' <small>'+(group==='tuning'?tuningCounts(k):counts(k))+'</small>',k===category)).join(''):''
  const terms=q.trim().split(/\s+/).map(normalize)
  const rows=all.filter(({p,i,price})=>{
    if(!includesGroup(p)||category&&p.c!==category)return false
    const flag=mapping(i)?.uncertain?'chk':status(p).k
    if(filters.status&&filters.status!=='all'&&(filters.status==='allowed'?['no','chk'].includes(flag):flag!==filters.status))return false
    if(filters.brand&&p.br!==filters.brand||filters.max&&(price==null||price>Number(filters.max)))return false
    if(filters.visible&&!mapping(i)?.visible)return false
    return terms.every(t=>normalize([p.br,p.n,p.t,p.sourceTitle,names[p.c]].join(' ')).includes(t))
  })
  const deliver=p=>P.fastest(prices(p))?.d||9999
  if(sort==='default'){
    // Interleave categories instead of showing the first supplier's whole range.
    const seen=new Map()
    const featured=mt()&&group==='tuning'?['22077H','RAX-RA229-RA196','22079C','21370N','MTP101886','RA050-RX7','21190N','LEVD151K','22354N','MTP36179','YA045F','RA4001']:[]
    if(group==='tuning'){
      // Show one example of each finish group before repeating colours.
      const groups=new Set()
      for(const entry of rows){
        const id=entry.p.variantGroup
        entry.repeat=!!id&&groups.has(id)
        if(id)groups.add(id)
      }
      rows.sort((a,b)=>Number(a.repeat)-Number(b.repeat)||Number(!!b.p.sku)-Number(!!a.p.sku))
    }
    for(const item of rows){
      const c=item.p.c
      item.rank=(seen.get(c)||0)+(mapping(item.i)?.uncertain?10000:0)
      seen.set(c,item.rank%10000+1)
    }
    // Curated opening selection. Follow the item names across catalogue rebuilds.
    const picks=mt()&&group!=='tuning'?['Racing Line Titan (Komplettanlage)','Bullet 1000 DF','Lenkerendenspiegel Sport','Bremsscheibe hinten (AH3805)','Tankrucksack Tanklock XS319','Tail Tidy','DSX-10 Komplett-Auspuffanlage','Zentralständer Power-Evo','Sinter-Bremsbeläge vorne FA252HH (AC8637)','Atto RB hm (Rück- und Bremslicht)','Kupplungsscheiben-Kit Aramid komplett','Bremshebel und Kupplungshebel kurz / lang mit ABE']:[]
    const rank=r=>{
      if(group==='tuning'){
        const spot=featured.indexOf(r.p.sku)
        return spot<0?featured.length+r.rank*2+Number(!r.p.sku)+Number(r.repeat)*rows.length*2:spot
      }
      const pick=picks.indexOf(r.p.n)
      return pick<0?r.rank+picks.length:pick
    }
    rows.sort((a,b)=>rank(a)-rank(b))
  }else rows.sort((a,b)=>((sort==='up'||sort==='down')&&(a.price==null||b.price==null))?Number(a.price==null)-Number(b.price==null):sort==='up'?a.price-b.price:sort==='down'?b.price-a.price:sort==='az'?a.p.n.localeCompare(b.p.n,'de'):sort==='fast'?deliver(a.p)-deliver(b.p):Number(!!mapping(a.i)?.uncertain)-Number(!!mapping(b.i)?.uncertain))
  results=rows.map(r=>r.i)
  benchInfo()
  const caption=category?names[category]:group==='tuning'?'Tuning mit Foto':selectedGroup?.n||'Alle Teile'
  $('#showing').innerHTML=esc(q.trim()?'Suchergebnisse':caption)+' <span>'+rows.length+'</span>'
  $('#rule').innerHTML=category?`<details><summary>${icon('info')} Schweizer Regel für ${esc(names[category])} ${icon('down')}</summary>${rule(category)}</details>`:''
  $('#products').dataset.layout=layout
  $('#products').innerHTML=rows.slice(0,limit).map(({i})=>tile(i)).join('')||`<div class="empty"><h3>Keine Treffer</h3><p>Wähle eine andere Kategorie oder setze die Filter zurück.</p>${button('clear','Alle Teile anzeigen','blk')}</div>`
  if(!all.length)$('#products').innerHTML=`<div class="empty"><h3>Teile für ${esc(modelName(M()))} · ${year}</h3><p>Für dieses Baujahr haben wir noch kein bestätigtes Zubehör. Eigene Umbauten kannst du in deiner Garage eintragen.</p>${button('park','Mein Motorrad')+button('search','Alle Teile durchsuchen')}</div>`
  $('#more').hidden=rows.length<=limit
  $('#more').firstChild.textContent='Weitere '+Math.min(12,rows.length-limit)+' Teile laden '
}
function rule(c){
  const [text,ref]=RULES[c]
  return `<p>${esc(text)}</p><small>${esc(ref)} · Angaben ohne Gewähr</small>${SEO[st.model]&&P.parts.some(p=>p.c===c&&!p.years)?`<a href="${SEO[st.model]}/${c==='kennzeichen'?'kennzeichenhalter':c}.html">Mehr zu ${esc(M().s)} ↗</a>`:''}`
}
function filter(){
  const opts=(o,v)=>Object.entries(o).map(([k,n])=>`<option value="${esc(k)}" ${k===v?'selected':''}>${esc(n)}</option>`).join('')
  const vendors=[...new Set(P.parts.map(p=>p.br))].filter(Boolean).sort()
  draw('Filter',`<div class="filter-form">
    <label>Zulassungsstatus<select id="approval">${opts({all:'Alle Status',allowed:'Zugelassen mit oder ohne Eintrag',ok:'Eintragungsfrei',warn:'Eintragungspflichtig',chk:'Vorabklärung',no:'Nicht zugelassen'},filters.status)}</select></label>
    <label>Marke<select id="manufacturer">${opts({'':'Alle Marken',...Object.fromEntries(vendors.map(b=>[b,b]))},filters.brand)}</select></label>
    <label>Preis bis CHF<input id="priceLimit" type="number" min="0" value="${esc(filters.max||'')}" placeholder="Kein Limit"></label>
    ${mt()?`<label class="checkbox"><input id="visible" type="checkbox" ${filters.visible?'checked':''}> Mit sichtbarer 3D-Vorschau</label>`:''}
  </div>`,button('filterOff','Zurücksetzen')+button('apply','Ergebnisse zeigen '+icon('east'),'blk'))
}
const itemShots=p=>p.shots?.length?p.shots:byPage[p.url]?.[0]===p.img?byPage[p.url][1]:additional[p.img]
const moreShots=p=>itemShots(p)||seriesPhotos[p.img]||[]
function detailGallery(p){
  const urls=[p.img,...moreShots(p)].filter(src=>photoUrl({img:src}))
  if(urls.length<2)return ''
  return `<div class="articleFrames" role="group" aria-label="Produktbilder">${urls.map((src,i)=>`<button data-pic="${i}" aria-label="Bild ${i+1} von ${urls.length}" aria-pressed="${!i}">${paint({...p,img:src})}</button>`).join('')}</div>${!itemShots(p)?'<small>Beispielbilder der Produktserie. Halter und Lieferumfang können je nach Modell abweichen.</small>':''}`
}
function bindGallery(){
  const gallery=$('.articleFrames')
  if(!gallery)return
  const visual=$('#drawer .visual')
  const buttons=[...gallery.querySelectorAll('button')]
  function change(b){
    if(!b||b.hidden)return
    for(const x of buttons)x.setAttribute('aria-pressed',x===b)
    const img=b.querySelector('img')
    const copy=document.createElement('div')
    copy.className='asset'
    copy.innerHTML=`<span>Foto nicht verfügbar</span><img data-src="${esc(img.dataset.src)}" alt="${esc(img.alt)}" decoding="async" referrerpolicy="no-referrer">`
    visual.querySelector('.asset').replaceWith(copy)
    if(gallery.scrollWidth>gallery.clientWidth)gallery.scrollLeft=b.offsetLeft-(gallery.clientWidth-b.offsetWidth)/2
    cue('move')
  }
  const step=d=>{
    const list=buttons.filter(x=>!x.hidden)
    const at=list.indexOf(gallery.querySelector('[aria-pressed=true]'))
    if(list.length)change(list[(at+d+list.length)%list.length])
  }
  gallery.onclick=e=>change(e.target.closest('[data-pic]'))
  gallery.onkeydown=e=>{
    if(!['ArrowLeft','ArrowRight'].includes(e.key))return
    e.preventDefault()
    step(e.key==='ArrowRight'?1:-1)
    gallery.querySelector('[aria-pressed=true]')?.focus({preventScroll:true})
  }
  gallery.addEventListener('error',e=>{
    const b=e.target.closest('[data-pic]')
    if(!b)return
    b.hidden=true
    if(b.getAttribute('aria-pressed')==='true')step(1)
    gallery.hidden=buttons.filter(x=>!x.hidden).length<2
  },true)
  let x
  visual.ontouchstart=e=>{x=e.touches[0]?.clientX}
  visual.ontouchend=e=>{const diff=e.changedTouches[0]?.clientX-x;if(Math.abs(diff)>55)step(diff>0?-1:1)}
}

function details(i,back=null){
  const p=part(i)
  if(!p)return
  const variants=p.variantGroup?P.parts.map((item,index)=>({item,index})).filter(({item})=>item.variantGroup===p.variantGroup):[]
  const pr=prices(p),fast=P.fastest(pr),m=mapping(i),how=p.years?'':P.howto(p)
  const offers=pr.map((a,j)=>`<div class="offer"><div><b>${esc(a.n)}</b><small>${esc([a.l,a.lz,a.vs].filter(Boolean).join(' · '))}</small>${a.note?`<small>${esc(a.note)}</small>`:''}
    ${pr.length>1&&j===0?'<em>Günstigstes Angebot</em>':fast===a&&pr.length>1?'<em>Schnellste Lieferung</em>':''}</div>
    <strong>${a.l&&a.l!=='CH'&&!a.z?'≈ ':''}${chf(a.t)}<small>${a.cur&&a.cur!=='CHF'?esc(a.o):''}</small></strong>
    ${a.url?`<a class="shop" href="${esc(a.url)}" target="_blank" rel="noopener nofollow" aria-label="Zu ${esc(a.n)}">${icon('external')}</a>`:''}</div>`).join('')
  draw(names[p.c],`<div class="detail">
    <div class="visual">${paint(p)}${fav(i)}</div>${detailGallery(p)}
    <div class="meta"><span>${esc(p.br)}</span>${tag(i)}</div>
    <h3>${esc(p.n)}</h3><p>${esc(p.t||'')}</p>
    ${variants.length>1?`<label class="variants">Ausführung<select id="variant">${variants.map(({item,index})=>`<option value="${index}" ${index===i?'selected':''}>${esc(item.n.split(' · ').at(-1)+' · '+item.sku)}</option>`).join('')}</select></label>`:''}
    <div class="inline"><strong>${pr.length>1?'ab ':''}${money(p)}</strong>${compareToggle(i)}</div>
    ${m?`<div class="fit-info">${icon(m.visible?'cube':'info')}<span><b>${m.uncertain?'Passform offen':m.visible?'Vereinfachte 3D-Vorschau':'Von aussen nicht sichtbar'}</b> ${esc(m.note)}</span></div>`:''}
    <section id="compatible"><h4>Kompatible Motorräder</h4><p>Modellzuordnungen werden geladen …</p></section>
    <section class="effectDetail"><div class="effectHead"><b>Motorleistung</b><small>${vehicles[M().id].ps?'Serie · '+String(vehicles[M().id].ps).replace('.',',')+' PS':'Serienwert offen'}</small></div>
      ${impact(M().id,p)}
    </section>
    ${p.sourceTitle?`<details><summary>Artikel beim Anbieter ${icon('down')}</summary><p>${esc(p.sourceTitle)}</p></details>`:''}
    ${p.info?`<p>${esc(p.info)}</p>`:''}
    <h4>${p.unpriced?'Beim Hersteller':pr.length>1?'Preisvergleich':'Angebot'}</h4>${offers}
    ${p.unpriced?'<small>Der Hersteller nennt keinen Preis. Variante über die Artikelnummer prüfen.</small>':`<small>Preisstand ${esc(p.pd||'06.12.2026')}. Ohne Versand. Geschätzte Auslandspreise enthalten laut Katalog 8,1 % MWST und rund CHF 20 für Verzollung. Lieferumfang vor dem Kauf prüfen.</small>`}
    <details><summary>Passform und Montage ${icon('down')}</summary>
    ${facts([['Modell',fitLabel(M(),p)],['Nachweis',P.AZ[p.a]],['Katalogstatus',status(p).t]])}
    <ol>${P.checks(i).map(s=>`<li>${esc(s)}</li>`).join('')}</ol>${how?`<a href="${esc(how)}">Einbauanleitung ↗</a>`:''}
    ${rule(p.c)}</details>
    <details><summary>Weitere Shops ${icon('down')}</summary>${P.CMP.map(([n,u])=>`<a target="_blank" rel="noopener nofollow" href="${esc(u+encodeURIComponent(P.qstr(p,M())))}">${esc(n)} ↗</a>`).join(' ')}</details>
  </div>`,previewButton(i)+add(i),'details',back)
  if($('#variant'))$('#variant').onchange=e=>details(Number(e.target.value),back)
  bindGallery();compatibility(p)
}
function badges(){
  indices=P.parts.map((_,i)=>i).filter(i=>cart.includes(key(i)))
  for(const [sel,n] of [['#bag',indices.length],['#saved',P.saved.length]]){
    $(sel+' b').textContent=n;$(sel+' b').hidden=!n
  }
}
function updateCart(i,origin){
  const k=key(i),has=held(i),replace=removedBy(i)
  const inCatalog=fitLayer.open||$('#teile').getBoundingClientRect().top<innerHeight*.5&&$('#teile').getBoundingClientRect().bottom>90
  if(trial!=null&&(has||trial!==i))leaveTrial()
  if(has)cart=cart.filter(v=>v!==k)
  else{
    if(replace!=null)cart=cart.filter(v=>v!==key(replace))
    cart.push(k)
  }
  if(fleet.get()){badges();fleet.sync()}
  else try{localStorage.setItem(sourceKey,JSON.stringify(cart))}catch{say('Diese Auswahl bleibt nur im aktuellen Tab.')}
  cue(has?'remove':'add');badges();render()
  if(!reduce.matches)$('#bag svg').animate([{transform:'translateY(0)'},{transform:'translateY(-5px)'},{transform:'translateY(0)'}],290)
  if(has&&selected===i)selected=null
  stock=false
  if(has&&is3D){syncModel();pose(true);note3d()}
  if(origin==='basket'){basket();return}
  if(inCatalog){
    close()
    if(!has&&mapping(i)?.visible){
      if(trial!==i)tryOn(i)
      else{prior=false;showTrial();benchInfo()}
    }
    say(has?'Aus dem Warenkorb entfernt':replace!=null?'Variante ersetzt':'Im Warenkorb · '+money(part(i)))
    return
  }
  if(!has&&mapping(i)){
    close();window.scrollTo({top:0,behavior:'instant'});model(i)
    say((replace!=null?'Variante ersetzt':'Im Warenkorb')+' · '+mapping(i).label)
  }else if(!has){basket()}else{close();say('Aus dem Warenkorb entfernt')}
}
function subtotal(){
  const known=indices.map(i=>row(i).price).filter(Number.isFinite)
  if(!known.length)return 'Preis offen'
  const price=chf(known.reduce((sum,v)=>sum+v,0))
  return known.length===indices.length?'≈ '+price:price+' + offen'
}
function basket(){
  const unknown=indices.filter(i=>part(i).unpriced).length
  const problems=[]
  if(indices.filter(i=>mapping(i)?.originalGrip).length>1)problems.push('Die Evotech-Spiegel setzen Originalgriffe voraus.')
  if(indices.some(i=>mapping(i)?.variant==='blaze')&&indices.some(i=>mapping(i)?.slot==='exhaust'))problems.push('Abstand zwischen BLAZE-Taschen und Auspuff prüfen.')
  draw('Warenkorb',`<h3>${esc(fleet.get()?.name||M().b+' '+modelName(M()))} · ${year}</h3>`+button('park',fleet.get()?'Meine Umbauten':'In meine Garage','text-btn')+(indices.length?indices.map(i=>`<div class="basket-item">
    <button data-product="${i}">${paint(part(i))}</button>
    <div><button data-product="${i}">${esc(P.pname(part(i)))}</button>${tag(i)}
    <strong>${money(part(i))}</strong>
    ${mapping(i)?button('focus-'+i,mapping(i).visible?'Am Bike ansehen':'Einbauort ansehen','text-btn'):''}</div>
    ${mini('remove-'+i,'bin','Entfernen')}</div>`).join('')+
    buildImpact(M().id,indices.map(part))+button('specs','Fahrzeugdaten · '+(vehicles[M().id].ps?vehicles[M().id].ps.toLocaleString('de-DE')+' PS ':'')+icon('arrow'),'text-btn')+
    problems.map(v=>`<p class="warning">${v}</p>`).join('')+
    `<div class="inline total"><b>${unknown?'Zwischensumme':'Geschätzte Summe'}</b><strong>${subtotal()}</strong></div><small>${unknown?unknown+(unknown===1?' Teil ohne Preisangabe. ':' Teile ohne Preisangabe. '):''}Günstigste Angebote ohne Versand. Zum Kauf öffnest du den Artikel und wählst einen Shop.</small>`:'<p>Für dieses Modell ist noch kein Teil im Warenkorb.</p>'),button('parts','Zum Katalog')+(mt()&&indices.length?button('whole','Umbau ansehen '+icon('cube'),'blk'):''),'basket')
}

async function openKey(k,back){
  const id=k.split('~')[0]
  if(id!==M().id||!P.parts.some(p=>pkey(id,p)===k)){
    const item=(await P.load(id).catch(()=>[])).find(p=>pkey(id,p)===k)
    if(!item){say('Dieser Artikel ist nicht verfügbar.');return}
    await select(id,true,{year:item.years?.at(-1)})
  }
  const i=P.parts.findIndex(p=>pkey(id,p)===k)
  if(i>=0)details(i,back)
  else say('Der Artikel ist im aktuellen Katalog nicht mehr verfügbar.')
}
function saved(){
  const list=P.saved
  draw('Merkliste',list.length?list.map(x=>`<div class="row"><button class="entry" data-key="${esc(x.k)}">${x.img?paint(x):""}<span><small>${esc(x.ms)}</small><b>${esc(P.pname(x))}</b><small>${esc(x.stt)} · ${chf(x.t)}</small></span></button>${mini('forget-'+x.k,'bin','Entfernen')}</div>`).join('')+`<div class="inline total"><b>Gesamt</b><strong>≈ ${chf(list.reduce((sum,x)=>sum+x.t,0))}</strong></div>${button('copy','Als Text kopieren')} ${button('empty','Liste leeren')}`:'<p>Mit dem Herz am Artikel merkst du dir Teile für später.</p>',button('print','MFK-Checkliste')+(list.length?button('share','Liste teilen '+icon('external'),'blk'):''),'saved')
}
function compare(){
  if(!vg.length){close();return}
  const column=(k,fn)=>`<tr><th scope="row">${k}</th>${vg.map(i=>`<td>${fn(i)}</td>`).join('')}</tr>`
  draw('Teile vergleichen',`<div class="matrix"><table><tbody>
    ${column('Artikel',i=>`<button data-product="${i}">${paint(part(i))}<b>${esc(P.pname(part(i)))}</b></button>`)}
    ${column('Preis',i=>'<b>'+money(part(i))+'</b>')}
    ${column('Angebote',i=>part(i).unpriced?'Hersteller':prices(part(i)).length)}
    ${column('Motorleistung',i=>powerLabel(M().id,part(i)))}
    ${column('Status',i=>tag(i))}
    ${column('Nachweis',i=>esc(P.AZ[part(i).a]||'–'))}
    ${column('Lieferung',i=>esc(P.fastest(prices(part(i)))?.lz||'Im Shop prüfen'))}
    ${column('Ausführung',i=>esc(part(i).t||'–'))}
    ${column('',i=>compareToggle(i))}
    </tbody></table></div>`,button('clearVG','Leeren')+button('copy','Kopieren')+button('share','Vergleich teilen','blk'),'comparison')
}
function groupLink(){
  return openState==='saved'?'#merk='+P.saved.map(x=>x.k).join(','):'#vg='+vg.map(key).join(',')
}
async function share(asText){
  const url=location.href.split('#')[0]+groupLink()
  const lines=openState==='saved'?P.saved.map(x=>x.ms+' · '+P.pname(x)+' · '+chf(x.t)):vg.map(i=>P.pname(part(i))+' · '+money(part(i))+' · '+status(part(i)).t)
  let text=asText?lines.join('\n')+'\n'+url:url
  if(location.protocol==='file:')text=lines.join('\n')+'\n'+groupLink()
  try{
    if(!asText&&navigator.share&&location.protocol!=='file:'){await navigator.share({url});return}
    await navigator.clipboard.writeText(text)
    $('#dock').insertAdjacentHTML('afterbegin','<small>Kopiert</small>')
  }catch(e){if(e.name!=='AbortError')prompt('Zum Kopieren',text)}
}
async function readLink(){
  const h=location.hash.slice(1)
  if(h==='teile'){toCatalog(true);return}
  if(['top','garage','ratgeber'].includes(h))leaveTrial()
  if(h==='mt09-3d'){
    if(!mt())await select('mt09')
    window.scrollTo({top:0,behavior:'instant'})
    await model()
    return
  }
  if(h.startsWith('teile=')){
    const [slug,cat]=h.slice(6).split('/')
    const id=Object.keys(SEO).find(k=>SEO[k]===slug)
    if(id&&id!==M().id)await select(id)
    const c=cat==='kennzeichenhalter'?'kennzeichen':cat
    if(names[c])byCategory(c,true);else{render();toCatalog(true)}
    return
  }
  const match=h.match(/^(merk|vg)=([a-zA-Z\d_~,]+)$/)
  if(!match)return
  const keys=match[2].split(',').slice(0,match[1]==='vg'?3:60)
  history.replaceState(null,'',location.href.split('#')[0])
  const ids=[...new Set(keys.map(k=>k.split('~')[0]))].filter(id=>MODELS.some(m=>m.id===id))
  if(!ids.length)return
  if(match[1]==='vg'){
    const shared=(await P.load(ids[0])).filter(p=>keys.includes(pkey(ids[0],p))&&p.years)
    const common=shared[0]?.years.filter(y=>shared.every(p=>p.years.includes(y)))
    await select(ids[0],false,{year:common?.at(-1)})
    vg=P.parts.map((_,i)=>i).filter(i=>keys.includes(key(i)));render();compare()
  }else{
    const rows=P.saved.slice()
    for(const id of ids){
      const entries=await P.load(id).catch(()=>[])
      for(const p of entries)if(keys.includes(pkey(id,p))&&!rows.some(x=>x.k===pkey(id,p)))rows.push(P.snap(id,p))
    }
    P.saved=rows;badges();render();saved()
  }
}
// Match supplier items, keeping the shop's actual variant in the URL.
function articleId(p){
  if(p.sku)return [p.shop,p.br,p.sku].join('|')
  if(!p.url)return ''
  try{
    const url=new URL(p.url)
    if(url.hostname.endsWith('.louis-moto.ch')&&url.searchParams.has('filter_article_number'))url.searchParams.delete('filter_bike_id')
    if(url.hostname.endsWith('sc-project.com')||url.hostname.includes('ebay.'))return p.br+'|'+p.c+'|'+p.img+'|'+p.t
    url.hash=''
    return p.br+'|'+p.c+'|'+url.href
  }catch{return ''}
}
async function catalog(){
  if(!searchCache)searchCache=(async()=>{
    const rows=[],byItem=new Map(),queue=MODELS.slice()
    let incomplete=false
    async function batch(){
      while(queue.length){
        const m=queue.shift()
        let entries
        try{entries=await P.load(m.id)}catch{incomplete=true;continue}
        for(const p of entries){
          const item=articleId(p),k=pkey(m.id,p)
          const row={m,p,k,item,title:normalize([fitLabel(m,p),p.years?.join(' '),p.br,p.n,p.t,p.sourceTitle,names[p.c]].join(' '))}
          rows.push(row)
          if(!item||!p.fit?.includes(m.id))continue
          if(!byItem.has(item))byItem.set(item,new Map())
          byItem.get(item).set(p.years?k:m.id,row)
        }
      }
    }
    await Promise.all(Array.from({length:6},batch))
    rows.sort((a,b)=>a.p.n.localeCompare(b.p.n,'de'))
    if(incomplete)searchCache=null
    return {rows,byItem,incomplete}
  })()
  return searchCache
}
async function compatibility(p){
  const region=$('#compatible')
  const currentId=M().id
  const {byItem,incomplete}=await catalog()
  if(!region?.isConnected)return
  const list=[...byItem.get(articleId(p))?.values()||[]].sort((a,b)=>Number(b.m.id===currentId)-Number(a.m.id===currentId)||a.m.n.localeCompare(b.m.n))
  const links=list.map(({m,k,p:item})=>{
    const active=m.id===currentId&&(!item.years||item.years.includes(year))
    const unsure=equipment.get(k)?.uncertain
    return `<button class="fitBike" data-match="${esc(k)}" ${active?'disabled':''}>
      ${icon(unsure?'info':'cycle')}<span>${esc(fitLabel(m,item))}
      <small>${unsure?'Passform offen':active?'Aktuelle Modellreihe':'Im Katalog zugeordnet'}</small></span>${active?'':icon('arrow')}</button>`
  }).join('')
  region.innerHTML=`<h4>Kompatible Motorräder ${list.length?'· '+list.length:''}</h4>
    ${links||'<p>Keine eindeutige Artikelzuordnung vorhanden.</p>'}
    <small>${incomplete?'Katalog teilweise geladen. ':''}Die Liste zeigt Zuordnungen derselben Artikelnummer oder Produktseite. Baujahr, Ausführung und Freigabe beim Anbieter prüfen.</small>`
}

async function search(ai=false,initial=''){
  draw(ai?'KI-Teilefinder':'Suche',`<label class="field">${icon(ai?'spark':'search')}<input id="query" type="search" maxlength="240" value="${esc(initial)}" placeholder="${ai?'Was möchtest du verändern?':'Motorrad, Artikel oder Hersteller'}"></label>
    ${ai?`<p>${esc(M().b+' '+M().s)} · Die KI erkennt deinen Teilewunsch direkt auf dem Gerät. Passform und Zulassung bitte separat prüfen.</p>
      <div class="ideas">${['Weniger Wind auf der Autobahn','Mehr Platz für Gepäck','Auspuff aus Titan'].map(t=>button('idea',t)).join('')}</div>`:'<p>Marke, Modell, Produkt oder Artikelnummer suchen.</p>'}
    <div id="hits" aria-live="polite"></div>`,'',ai?'ai-panel':'global')
  const input=$('#query'),hits=$('#hits')
  hits.onclick=e=>{
    const k=e.target.closest('[data-fiche]')?.dataset.fiche
    if(k)original.open(k,input.value)
  }
  input.focus()
  let seq=0,timeout
  async function results(){
    const id=++seq
    const raw=input.value.trim(),needle=normalize(raw)
    if(!needle){hits.innerHTML='';return}
    let found=[],html=''
    try{
      if(ai){
        const {suggest}=await import('../studio/finder.js')
        const candidates=P.parts.filter((p,i)=>!mapping(i)?.uncertain&&status(p).k!=='no')
        const r=suggest(raw,candidates)
        found=r.indices.map(i=>({m:M(),p:candidates[i]}))
        if(found.length)html='<h4>'+esc(r.label)+'</h4>'
      }else{
        html=bikeMatches({query:raw}).slice(0,5).map(({title,choices})=>{
          const {m,y}=choices[0],dated=/\b(?:19|20)\d\d\b/.test(raw)
          return `<button data-search-model="${m.id}" ${dated?'data-pick-year="'+y+'"':''} class="entry"><b>${esc(title)}${dated?' · '+y:''}</b>${icon('cycle')}</button>`
        }).join('')
        hits.innerHTML=html+'<p>Artikel werden gesucht …</p>'
        const terms=raw.split(/\s+/).map(normalize)
        const [{rows,byItem},extra]=await Promise.all([catalog(),original.lookup(raw)])
        html=html+extra
        const rank=r=>r.m.id===M().id?(!r.p.years||r.p.years.includes(year)?2:1):0
        const matches=rows.filter(r=>terms.every(t=>r.title.includes(t))).sort((a,b)=>rank(b)-rank(a))
        const seen=new Set()
        for(const row of matches){
          const key=row.item||row.k
          if(seen.has(key))continue
          seen.add(key)
          found.push({...row,count:byItem.get(key)?.size||1})
          if(found.length===60)break
        }
      }
      if(id!==seq||!hits.isConnected)return
      hits.innerHTML=html+found.map(({p,m,count})=>`<button class="entry" data-key="${esc(pkey(m.id,p))}">${paint(p)}<span><small>${count>1?count+' Modellreihen · ':''}${esc(fitLabel(m,p))}</small><b>${esc(P.pname(p))}</b></span><strong>${money(p)}</strong></button>`).join('')||'<p>Kein eindeutiger Treffer. Probiere einen anderen Suchbegriff.</p>'
    }catch{hits.textContent='Die Suche ist momentan nicht verfügbar.'}
  }
  input.oninput=()=>{clearTimeout(timeout);timeout=setTimeout(results,140)}
  input.onkeydown=e=>{if(e.key==='Enter'){clearTimeout(timeout);results()}}
  if(initial)results()
}
function expand(on){
  document.body.classList.toggle('expanded',on)
  studio.classList.toggle('expanded',on)
  $('#full').setAttribute('aria-pressed',on)
  if(on)window.scrollTo(0,0)
  pose()
}
function showGroups(expanded){
  const control=$('#openGroups')
  control.setAttribute('aria-expanded',expanded)
  control.setAttribute('aria-label',expanded?'Kategorien einklappen':'Alle Kategorien einblenden')
}
const actions={
  tuning:()=>{leaveTrial();group='tuning';category='';resetFilters();render();toCatalog()},
  original:()=>original.open(),
  fleet:fleet.overview,park:fleet.park,saveBike:()=>fleet.saveNew(),
  spin:()=>spinFrame?photo(frame):spinTo(1),spinLeft:()=>{autoplay(false);spinTo(spinFrame-1)},spinRight:()=>{autoplay(false);spinTo(spinFrame+1)},
  toggleGroups:b=>showGroups(b.getAttribute('aria-expanded')!=='true'),
  previousPart:()=>stepVariant(-1),nextPart:()=>stepVariant(1),
  before:()=>{prior=true;showTrial()},after:()=>{prior=false;showTrial()},
  distance:()=>{near=!near;showTrial()},
  cancelTrial:leaveTrial,
  enlarge:()=>enlargeBay(!bay.classList.contains('zoomed')),
  garage,specs,saved,compare,filter,close,bag:basket,parts:toCatalog,search:()=>search(),ai:()=>search(true),print:()=>{close();P.printCheck()},
  back:()=>previous?.(),retry:()=>select(st.model,false,fleet.get()||current()),
  menu:()=>draw('Menü','<div class="menu-list">'+button('fleet','Meine Garage')+button('garage','Modell wechseln')+button('search','Produkt suchen')+button('parts','Teilekatalog')+button('guide','Ratgeber')+button('ai','KI-Teilefinder')+button('saved','Merkliste')+button('bag','Warenkorb')+'</div>'),
  guide:()=>{close();$('#ratgeber').scrollIntoView()},
  idea:b=>{$('#query').value=b.textContent;$('#query').dispatchEvent(new Event('input'))},
  clear:()=>{group=category='';resetFilters();render()},
  stock:()=>{stock=!stock;syncModel();note3d();cue('turn')},
  whole:()=>{close();window.scrollTo(0,0);model()},
  more:()=>{limit+=12;render()},apply:()=>{
    if(!$('#priceLimit').reportValidity())return
    filters={status:$('#approval').value,brand:$('#manufacturer').value,max:$('#priceLimit').value,visible:!!$('#visible')?.checked}
    limit=12;close();render();resultsTop()
  },
  filterOff:()=>{filters={};filter();render()},clearVG:()=>{vg=[];close();render()},
  copy:()=>share(true),share:()=>share(false),
  empty:()=>{if(confirm('Alle gemerkten Teile entfernen?')){P.saved=[];badges();render();saved()}},
  credit:()=>draw('Bild und Ton',`<h3>Studioansichten</h3>
    <p>${esc(vehicles[M().id].model)} · ${[...new Set([vehicles[M().id].url,activeFinish?.source,...shots(M().id).map(v=>v.page).filter(Boolean)])].filter(Boolean).map(u=>`<a href="${esc(u)}" target="_blank" rel="noopener noreferrer">${u.includes('royalenfield.com')?'Royal Enfield UK':u.includes('kawasaki-global')?'Kawasaki AU':u.includes('triumphmotorcycles')?'Triumph':u.includes('globalsuzuki')?'Suzuki':u.includes('honda.co.jp')?'Honda Japan':u.includes('totalmotorcycle.com')?'Total Motorcycle':u.includes('motorcyclistonline.com')?'Motorcyclist':u.includes('honda.co.uk')?'Honda':u.includes('yamaha-motor.eu')?'Yamaha':'1000PS '+u.slice(-4)} ↗</a>`).join(' · ')}</p>
    <p>Die Modellgalerien zeigen unterschiedliche Blickwinkel und Farbvarianten. Die angezeigte Jahreszahl am Bild bezeichnet die Aufnahme für dieses Modelljahr. Farbpunkte und Farbnamen können vom Lack und der Werksbezeichnung abweichen. Die Aufnahmen stammen aus den verlinkten Modellkatalogen. Rechte bei den jeweiligen Rechteinhabern.</p>
    <h3>Weitere Fotos im Projekt</h3>${shotCredits}
    <p>Fotos über Wikimedia Commons. Die Originaldateien bleiben unverändert. Je nach Bildschirm siehst du Ausschnitte. Farbe und Ausstattung können abweichen.</p>
    <h3>Yamaha MT-09 · 2024</h3>
    <p>Foto von <a href="https://commons.wikimedia.org/wiki/File:2024_Yamaha_MT-09.jpg" target="_blank" rel="noopener">Chanokchon, Wikimedia Commons</a>. Passform hat das Foto mit einer SVG-Maske freigestellt und bewahrt es im Projekt auf. Foto und Freistellung sind unter <a href="https://creativecommons.org/licenses/by-sa/4.0/" target="_blank" rel="noopener">CC BY-SA 4.0</a> verfügbar.</p>
    <p>Das 3D-Modell und die Zubehörformen sind vereinfachte Eigenkonstruktionen. Die Darstellung belegt weder Passgenauigkeit noch Zulassung.</p>
    <h3>Tonaufnahmen</h3>
    <p><a href="https://freesound.org/people/richwise/sounds/429491/" target="_blank" rel="noopener">MT-09 auf der Rennstrecke</a> von richwise, veröffentlicht 2018. Das Motorrad gehört zu einer früheren Generation. Auspuff und genaues Modelljahr sind unbekannt. Die Aufnahme bleibt bei jedem Umbau gleich.</p>
    <p><a href="https://freesound.org/people/16HPanskaFantys_Tomas/sounds/499267/" target="_blank" rel="noopener">Yamaha-YBR-125-Zündschlüssel</a> von 16HPanskaFantys_Tomas, <a href="https://freesound.org/people/mmmtoop/sounds/674042/" target="_blank" rel="noopener">Schaltgeräusch</a> von mmmtoop und <a href="https://freesound.org/people/SpliceSound/sounds/188194/" target="_blank" rel="noopener">Metallschalter</a> von SpliceSound sowie <a href="https://freesound.org/s/495238/" target="_blank" rel="noopener">Ratsche</a> von CallFlan. Alle Aufnahmen sind gekürzt und unter CC0 verfügbar.</p>
    <h3>Weitere Bilder</h3>
    <p>Studiolicht aus <a href="https://polyhaven.com/a/studio_small_09" target="_blank" rel="noopener">Studio Small 09</a> von Sergej Majboroda, CC0.</p>
    <p>Verbindliche Produktbilder und Lieferumfang findest du beim jeweiligen Shop.</p>`),
  recording:()=>flyby(playing),
  sound:async b=>{
    const enable=b.getAttribute('aria-pressed')!=='true'
    const playMotor=mt()&&b.matches('.sound')
    for(const el of $$('[data-act="sound"]'))el.disabled=true
    const on=await setSound(enable)
    const shop=$('#shopSound')
    shop.disabled=false
    shop.setAttribute('aria-pressed',on)
    shop.title=on?'Ton ausschalten':'Bedientöne einschalten'
    shop.setAttribute('aria-label',shop.title)
    b=$('.sound')
    b.disabled=false
    b.setAttribute('aria-pressed',on)
    b.title=on?'Sound ausschalten':'Sound einschalten'
    b.setAttribute('aria-label',!on&&mt()?'Motor hören und Sound einschalten':b.title)
    b.querySelector('span').textContent=on?'Sound an':mt()?'Motor hören':'Sound aus'
    recording.hidden=!on||!mt()
    if(on){cue('on');if(playMotor&&mt())flyby(playing,.32)}
    else if(enable)say('Die Tonaufnahmen konnten nicht geladen werden.')
  },
  plus:()=>vm?.zoom(1.25),minus:()=>vm?.zoom(.8),reset:()=>{selected=null;stock=false;window.scrollTo({top:0,behavior:'instant'});note3d();pose(true);syncModel()},
  hot:b=>{pins=!pins;vm?.pins(pins);b.setAttribute('aria-pressed',pins)},
  full:()=>expand(!studio.classList.contains('expanded'))
}
document.addEventListener('click',e=>{
  const b=e.target.closest('button')
  if(!b)return
  const d=b.dataset
  if(d.searchModel&&d.pickYear){close();expand(false);history.replaceState(null,'','#garage');select(d.searchModel,true,{year:+d.pickYear});return}
  if(d.searchModel){garage(false,bikes.find(m=>m.id===d.searchModel));return}
  if(d.paint!=null){changePaint(Number(d.paint));return}
  if(d.match){openKey(d.match,previous);return}
  if(d.try!=null){tryOn(+d.try);return}
  if(d.drop){delete filters[d.drop];limit=12;render();resultsTop();return}
  if(['garage','fleet'].includes(d.act)&&fitLayer.open)leaveTrial()
  if(d.act){
    if(actions[d.act])actions[d.act](b)
    else if(d.act.startsWith('remove-'))updateCart(+d.act.slice(7),'basket')
    else if(d.act.startsWith('forget-')){P.saved=P.saved.filter(x=>x.k!==d.act.slice(7));badges();render();saved()}
    else if(d.act.startsWith('focus-')){close();window.scrollTo(0,0);model(+d.act.slice(6))}
  }else if(d.bike){
    garage(false,bikes.find(m=>m.id===d.bike))
  }
  else if(d.step!=null){
    vm?.reset()
    window.scrollTo({top:trackLength()*Number(d.step)/2,behavior:reduce.matches?'instant':'smooth'})
  }
  else if(d.frame!=null)photo(+d.frame)
  else if(d.mode)d.mode==='model'?model():photo()
  else if(d.hotspot)byCategory(d.hotspot)
  else if(d.group!=null||d.cat!=null){
    leaveTrial()
    if(d.group!=null){showGroups(false);group=d.group;category=''}else category=d.cat
    limit=12;render();cue('filter');reveal($$('#products .piece'))
    resultsTop()
    const ribbon=$(d.group!=null?'#groups':'#category')
    const active=ribbon.querySelector('[aria-pressed=true]')
    if(active&&ribbon.scrollWidth>ribbon.clientWidth)ribbon.scrollLeft+=active.getBoundingClientRect().left-ribbon.getBoundingClientRect().left-8
  }else if(d.layout){layout=d.layout;$$('[data-layout]').forEach(x=>{if(x.tagName==='BUTTON')x.setAttribute('aria-pressed',x===b)});$('#products').dataset.layout=layout;cue('filter');reveal($$('#products .piece'))}
  else if(d.product!=null)details(+d.product,openState==='basket'?basket:openState==='comparison'?compare:null)
  else if(d.key){const ai=openState==='ai-panel',v=$('#query')?.value;openKey(d.key,openState==='saved'?saved:()=>search(ai,v))}
  else if(d.save!=null){
    const i=+d.save
    P.saved=P.isM(part(i))?P.saved.filter(x=>x.k!==key(i)):[...P.saved,P.snap(M().id,part(i))]
    b.setAttribute('aria-pressed',P.isM(part(i)));badges();render();cue(P.isM(part(i))?'save':'move')
    if(!reduce.matches)$('#saved svg').animate([{transform:'scale(1)'},{transform:'scale(1.38)'},{transform:'scale(1)'}],300)
  }else if(d.versus!=null){
    const i=+d.versus
    if(vg.includes(i))vg=vg.filter(j=>j!==i)
    else if(vg.length<3)vg.push(i)
    else{say('Du kannst bis zu drei Artikel vergleichen.');return}
    b.outerHTML=compareToggle(i);render();cue(vg.includes(i)?'open':'filter')
    if(openState==='comparison')compare()
  }else if(d.add!=null)updateCart(+d.add,openState)
})
$('#order').onchange=e=>{sort=e.target.value;render();cue('filter');reveal($$('#products .piece'))}
$('#filterText').oninput=e=>{q=e.target.value;limit=12;render()}
document.addEventListener('keydown',e=>{
  if(panel.open||e.target.closest('input,select,textarea'))return
  if(trial!=null&&bay.contains(e.target)&&['ArrowLeft','ArrowRight'].includes(e.key)){
    e.preventDefault();stepVariant(e.key==='ArrowLeft'?-1:1);return
  }
  if(e.key==='/'){e.preventDefault();search()}
  if(e.key==='Escape'&&fitLayer.open)return
  if(e.key==='Escape'){if(bay.classList.contains('zoomed'))enlargeBay(false);else if(trial!=null)leaveTrial();else expand(false)}
})
window.addEventListener('hashchange',readLink)
let initial=fleet.get()
if(!initial)try{initial=JSON.parse(localStorage.getItem('passform.choice'))}catch{}
if(!bikes.some(m=>m.id===initial?.id))initial={id:st.model}
select(initial.id,false,initial).then(readLink)
scroll()
