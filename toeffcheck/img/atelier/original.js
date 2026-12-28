import {catalogues} from './oem/index.js'
import {bikes,modelName} from './collection.js'
const {esc}=window.passform
const titles={
  'COVER - ENGINE':'Motordeckel','MAINTENANCE PARTS KIT':'Wartungssatz','FRONT MASTER CYLINDER':'Hauptbremszylinder vorne','GENERATOR':'Lichtmaschine','HANDLE SWITCH / LEVER':'Schalter und Hebel','KICK STARTER':'Startmechanismus','REAR SUSPENSION':'Hinterradfederung','STARTING MOTOR':'Anlasser',
  'CAMSHAFT / TIMING CHAIN':'Nockenwelle und Steuerkette','COVERS - ENGINE':'Motordeckel','CRANKCASE':'Kurbelgehäuse','CRANKSHAFT / PISTON':'Kurbelwelle und Kolben','CYLINDER HEAD':'Zylinderkopf','ELECTRICAL':'Elektrik','FENDER':'Kotflügel','FRONT BRAKE CALIPER':'Bremssattel vorne','FRONT BRAKE MASTER CYLINDER':'Hauptbremszylinder vorne','FRONT FORK':'Gabel','FRONT WHEEL':'Vorderrad','FUEL TANK':'Tank','GEAR SHIFT SELECTOR DRUM / FORKS':'Schaltwalze und Schaltgabeln','GEAR SHIFT SHAFT / LEVER':'Schaltwelle und Schalthebel','HANDLEBAR & CABLES':'Lenker und Züge','IGNITION':'Zündung','INTAKE':'Ansaugung','MAINTENANCE PARTS':'Wartung','OIL FILTER':'Ölfilter','OIL PUMP':'Ölpumpe','RADIATOR / HOSES':'Kühler und Schläuche','REAR BRAKE CALIPER':'Bremssattel hinten','REAR BRAKE MASTER CYLINDER':'Hauptbremszylinder hinten','REAR SHOCK ABSORBER':'Federbein','REAR WHEEL':'Hinterrad','SEAT':'Sitzbank','SIDE COVER':'Seitenverkleidung','SPEEDOMETER':'Tacho','STAND / FOOTREST':'Ständer und Fussrasten','STARTER CLUTCH':'Anlasserfreilauf','STARTER MOTOR':'Anlasser','STEERING':'Lenkung','SWINGARM':'Schwinge','SWITCH / LEVER':'Schalter und Hebel','TRANSMISSION':'Getriebe','VALVE':'Ventile','WATERPUMP / HOSES':'Wasserpumpe und Schläuche','FRAME':'Rahmen',
  'FRONT FORK, TRIPLE CLAMP':'Gabel und Gabelbrücke','FRONT FORK DISASSEMBLED':'Gabelteile','HANDLEBAR, CONTROLS':'Lenker und Armaturen','SUBFRAME':'Heckrahmen','SIDE / CENTER STAND':'Seiten- und Hauptständer','SHOCK ABSORBER':'Federbein','SHOCK ABSORBER DISASSEMBLED':'Federbeinteile','SWING ARM':'Schwinge','AIR FILTER':'Luftfilter','TANK, SEAT':'Tank und Sitzbank','FUEL PUMP':'Kraftstoffpumpe','MASK, FENDERS':'Maske und Kotflügel','COVER':'Abdeckungen','DECAL':'Dekor','WIRING HARNESS':'Kabelbaum','BATTERY':'Batterie','FRONT BRAKE CONTROL':'Bremsbetätigung vorne','REAR BRAKE CONTROL':'Bremsbetätigung hinten','INSTRUMENTS / LOCK SYSTEM':'Instrumente und Schlösser','ANTIBLOCK SYSTEM ABS':'ABS','ENGINE CASE':'Motorgehäuse','CLUTCH COVER':'Kupplungsdeckel','BALANCER SHAFT':'Ausgleichswelle','CYLINDER':'Zylinder','CRANKSHAFT, PISTON':'Kurbelwelle und Kolben','CLUTCH':'Kupplung','TRANSMISSION I - MAIN SHAFT':'Getriebe · Hauptwelle','TRANSMISSION II - COUNTERSHAFT':'Getriebe · Gegenwelle','SHIFTING MECHANISM':'Schaltung','WATER PUMP':'Wasserpumpe','COOLING SYSTEM':'Kühlung','VALVE DRIVE':'Ventiltrieb','TIMING DRIVE':'Steuertrieb','LUBRICATING SYSTEM':'Schmierung','IGNITION SYSTEM':'Zündung','ELECTRIC STARTER':'Anlasser','THROTTLE BODY':'Drosselklappe','PRO LEVER LINKING':'Umlenkung','TECHNIC INFORMATION STICKER':'Hinweisschilder','SEPERATE ENCLOSURE':'Beipack'
}
// Search aliases augment the original supplier wording. Do not infer fitment
// from text: compare full part numbers within a single manufacturer only.
const terms={
  BOLT:'Schraube Bolzen',SCREW:'Schraube',NUT:'Mutter',WASHER:'Unterlegscheibe',BRACKET:'Halterung',HOLDER:'Halter',
  GASKET:'Dichtung',SEAL:'Dichtung',COVER:'Abdeckung Deckel',CLAMP:'Schelle Klemme',SPRING:'Feder',FUSE:'Sicherung',
  PAD:'Belag Polster',BEARING:'Lager',PIN:'Stift Bolzen',PLATE:'Platte',HOSE:'Schlauch',DAMPER:'Dämpfer',CHAIN:'Kette',
  PISTON:'Kolben',GEAR:'Zahnrad',PIPE:'Rohr',RIVET:'Niet',CAP:'Kappe',LEVER:'Hebel',BRAKE:'Bremse',
  DISK:'Scheibe',DISC:'Scheibe',FILTER:'Filter',CAMSHAFT:'Nockenwelle',SHAFT:'Welle',CABLE:'Kabel Zug',
  MIRROR:'Spiegel',RIM:'Felge',SENSOR:'Sensor',BUSH:'Buchse',COLLAR:'Hülse',BATTERY:'Batterie',FRONT:'vorne',REAR:'hinten'
}
const aliases=name=>name.toUpperCase().split(/[^A-Z]+/).map(w=>terms[w]||'').join(' ')
const index=new Map()
const normalize=t=>t.toLowerCase().normalize('NFD').replace(/[^a-z0-9]/g,'')
const label=k=>{
  const [id,y]=k.split('-'),m=bikes.find(x=>x.id===id)
  return m.b+' '+modelName(m)+' · '+y
}
async function rows(k){
  if(!index.has(k))index.set(k,fetch(new URL('./oem/'+k+'.json',import.meta.url)).then(async response=>{
    if(!response.ok)throw Error()
    return (await response.json()).flatMap(([group,url,parts])=>{
      const title=group.replace(/ [1-9]$/,'')
      const section=(titles[title]||title)+group.slice(title.length)
      return parts.map(([num,name,pos])=>({num,name,pos,section,url,text:normalize([num,name,section,group,aliases(name)].join(' '))}))
    })
  }).catch(e=>{index.delete(k);throw e}))
  return index.get(k)
}
const maker=k=>bikes.find(m=>m.id===k.split('-')[0])?.b
async function compareNumber(k,number,box){
  box.textContent='Kataloge werden verglichen …'
  const keys=Object.keys(catalogues).filter(id=>maker(id)===maker(k)&&id!==k)
  const refs=await Promise.allSettled(keys.map(async id=>{
    const item=(await rows(id)).find(t=>t.num===number)
    return item?{id,item}:null
  }))
  if(!box.isConnected)return
  const matches=refs.filter(r=>r.value).map(r=>r.value).sort((a,b)=>label(a.id).localeCompare(label(b.id),'de'))
  const incomplete=refs.some(r=>r.status==='rejected')
  box.innerHTML=matches.map(({id,item})=>`<a href="${esc(item.url)}" rel="noopener noreferrer" target="_blank">
    <strong>${esc(label(id))} ↗</strong><small>${esc(catalogues[id][0])} · Pos. ${esc(item.pos)}</small></a>`).join('')
  if(!matches.length)box.textContent='Keine weitere Zuordnung in den geladenen Katalogen.'
  if(incomplete)box.insertAdjacentHTML('beforeend','<p>Einige Kataloge konnten nicht geladen werden. Zum erneuten Prüfen schliessen und öffnen.</p>')
  else box.dataset.complete='true'
}
export function originals({draw,icon,current,fleet,say}){
  const key=()=>current().id+'-'+current().year
  const count=()=>catalogues[key()]?.[1]||0
  const banner=document.createElement('div')
  banner.id='originals'
  document.querySelector('#selection').prepend(banner)
  function refresh(q){
    banner.hidden=!count()
    if(!count())return
    banner.innerHTML=`<button class="originalLink"><span><strong>Originalteile</strong><small>${count()} Nummern · ${esc(catalogues[key()][0])}</small></span>${icon('arrow')}</button>`
    banner.firstChild.onclick=()=>open(key(),q)
  }
  async function open(k=key(),initial=''){
    if(!catalogues[k])return
    const [spec,n]=catalogues[k]
    draw('Originalteile',`<div class="oemList">
      <h3>${esc(label(k))}</h3><p>${esc(spec)} · ${n} Teilenummern</p>
      <label class="field">${icon('search')}<input id="oemSearch" type="search" placeholder="Teilenummer, Bauteil oder Baugruppe" aria-label="Originalteil suchen" value="${esc(initial)}"></label>
      <select aria-label="Baugruppe"><option value="">Alle Baugruppen</option></select>
      <p>Die Zeichnung zeigt die Position im Motorrad. Prüfe Ausführung, Farbe und Fahrgestellnummer vor dem Kauf.</p>
      <div class="oemResults">Teile laden …</div></div>`,'','originalPanel')
    const list=document.querySelector('.oemList'),input=list.querySelector('input'),select=list.querySelector('select'),out=list.querySelector('.oemResults')
    let items
    try{items=await rows(k)}catch{out.textContent='Die Teileliste konnte nicht geladen werden.';return}
    if(!list.isConnected)return
    const groups=[...new Set(items.map(x=>x.section))].sort((a,b)=>a.localeCompare(b,'de'))
    for(const group of groups)select.add(new Option(group,group))
    out.addEventListener('toggle',e=>{
      const details=e.target
      if(!details.open||!details.dataset.number)return
      const box=details.querySelector('section')
      if(!box.dataset.complete)compareNumber(k,details.dataset.number,box)
    },true)
    function show(limit=30){
      const terms=input.value.trim().split(/\s+/).map(normalize)
      const found=items.filter(x=>(!select.value||select.value===x.section)&&terms.every(t=>x.text.includes(t)))
      const bike=key()===k&&fleet.get()
      const text=x=>x.num+' · '+x.name
      out.innerHTML=`<strong aria-live="polite">${found.length} Treffer</strong>`+found.slice(0,limit).map((x,i)=>`<article>
        <small>${esc(x.section)} · Pos. ${esc(x.pos)}</small><b>${esc(x.name)}</b>
        <code>${esc(x.num)}</code>
        <details data-number="${esc(x.num)}"><summary>Weitere Modelle mit dieser Nummer</summary>
          <section aria-live="polite"></section>
        </details><div><a href="${esc(x.url)}" target="_blank" rel="noopener noreferrer">Zeichnung ↗</a>
        ${bike?`<button data-oem="${i}" ${bike.custom.includes(text(x))?'disabled':''}>${bike.custom.includes(text(x))?'In der Garage':'+ Verbaut'}</button>`:''}</div></article>`).join('')
      if(limit<found.length)out.insertAdjacentHTML('beforeend','<button class="blk">Weitere anzeigen</button>')
      out.onclick=e=>{
        const b=e.target.closest('button')
        if(!b)return
        if(!b.hasAttribute('data-oem'))return show(limit+30)
        if(!bike||bike!==fleet.get())return
        if(fleet.record(text(found[+b.dataset.oem]))){b.disabled=true;b.textContent='In der Garage';say('Als verbaut gespeichert.')}
      }
    }
    input.oninput=select.onchange=()=>show()
    show()
  }
  async function lookup(q){
    const needle=normalize(q)
    if(needle.length<4)return ''
    const byNumber=/[0-9]/.test(needle)
    const words=q.trim().split(/\s+/).map(normalize)
    return (await Promise.all(Object.keys(catalogues).map(async k=>{
      const hits=(await rows(k).catch(()=>[])).filter(t=>byNumber?normalize(t.num).includes(needle):words.every(w=>t.text.includes(w)))
      if(!hits.length)return ''
      const x=hits[0],title=hits.length===1?x.num+' · '+x.name:hits.length+' Originalteile'
      return `<button class="entry" data-fiche="${k}"><span><small>${esc(label(k))}</small><b>${esc(title)}</b></span>${icon('arrow')}</button>`
    }))).join('')
  }
  return {count,open,refresh,lookup}
}
