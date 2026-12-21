// Profiles hold independent parts lists. The existing cart remains the unsaved workspace.
const {esc}=window.passform
const storage='passform.fleet.v1'
export function createFleet({M,finishes,draw,button,icon,close,say,models,choice,image,select,current,parts,browse,shop}){
  let saved=[],active=null
  const get=()=>saved.find(x=>x.uid===active)
  const lookup=id=>models.find(m=>m.id===id)
  try{
    const raw=JSON.parse(localStorage.getItem(storage)||'{}')
    saved=raw.items?.filter(x=>lookup(x.id)&&Array.isArray(x.items)&&Array.isArray(x.custom)&&Array.isArray(x.installed))||[]
    active=saved.find(x=>x.uid===raw.active)?.uid||null
  }catch{}
  function write(){
    try{localStorage.setItem(storage,JSON.stringify({items:saved,active}));return true}
    catch{say('Speicher nicht verfügbar. Änderungen bleiben in diesem Tab.');return false}
  }
  function update(){
    const x=get(),el=document.querySelector('#parkBike')
    el.innerHTML=icon(x?'check':'plus')+esc(x?x.name:'In meine Garage')
    el.title=x?'Motorrad und Umbauten bearbeiten':'Motorrad mit aktueller Auswahl speichern'
    document.querySelector('#myBikes').title='Meine Garage · '+saved.length
    document.querySelector('#garageTotal').textContent=saved.length||''
    document.querySelector('#garageTotal').hidden=!saved.length
  }
  function sync(){
    const x=get()
    if(!x||x.id!==M().id||!window.passform.parts.length&&x.items.length)return
    x.items=parts()
    x.installed=x.installed.filter(k=>x.items.some(i=>i.key===k))
    x.paint=current().paint
    write()
  }
  function activate(x){
    active=x?.uid||null
    write()
    return x
  }
  function open(x,go=false){
    if(!x)return
    close()
    history.replaceState(null,'','#garage')
    select(x.id,true,x).then(()=>{if(go&&get()===x)shop()})
  }
  function saveNew(empty=false){
    const config=current()
    const list=empty?[]:parts()
    const colors=finishes(config.id,config.year)
    const name=M().b+' '+choice(M())
    draw('Motorrad speichern',`<div class="bikeForm">${image(config)}
      <h3>${esc(name)} · ${config.year}</h3>
      ${colors.length>1?`<label>Lackierung<select id="pickColour">${colors.map(c=>`<option ${config.paint===c.name?'selected':''}>${esc(c.name)}</option>`).join('')}</select></label>`:''}
      <label>Name in deiner Garage<input id="bikeName" maxlength="42" value="${esc(name)}" placeholder="z. B. Mein Alltagsbike"></label>
      <p>${list.length?list.length+' ausgewählte Teile werden als geplant übernommen. Markiere montierte Teile in deiner Garage.':'Du kannst später Katalogteile und eigene Umbauten ergänzen.'}</p>
      <small>Auf diesem Gerät im aktuellen Browser gespeichert.</small></div>`,
      button('fleet','Zur Übersicht')+'<button class="blk" id="saveNewBike">Speichern '+icon('check')+'</button>','bikeEditor')
    const paint=document.querySelector('#pickColour')
    if(paint)paint.onchange=()=>{
      config.paint=paint.value
      document.querySelector('.bikeForm .bikeArt').outerHTML=image(config)
    }
    document.querySelector('#saveNewBike').onclick=()=>{
      const x={uid:crypto.randomUUID(),name:document.querySelector('#bikeName').value.trim()||name,...config,items:list,custom:[],installed:[]}
      saved.unshift(x)
      select(x.id,false,x)
      edit(x)
    }
  }
  function summary(x){
    const fitted=x.custom.length+x.installed.length,planned=x.items.length-x.installed.length
    return `<div class="fleetStats"><span><b>${fitted}</b> Montiert</span><span><b>${planned}</b> Geplant</span></div>`
  }
  function overview(){
    draw('Meine Garage',`<div class="fleetHero"><span>PASSFORM &nbsp; / &nbsp; GARAGE</span>
      <h3>${saved.length?saved.length===1?'Dein Motorrad':saved.length+' Motorräder':'Deine Garage'}</h3>
      <p>${saved.length?'Deine Motorräder und Umbauten auf diesem Gerät.':'Speichere dein erstes Motorrad mit Farbe, Baujahr und Umbauten.'}</p></div>
      <div class="fleetGrid">${saved.map((x,i)=>{
        const m=lookup(x.id)
        return `<article class="parking"><button class="vehicleCard" data-edit="${i}">
          ${image(x)}<span class="parkInfo"><small>${esc(m.b+' '+choice(m))} · ${x.year}</small>
          <strong>${esc(x.name)}</strong>${summary(x)}</span></button>
          <div class="parkLinks"><button data-edit="${i}">Umbauten</button><button data-drive="${i}">${x===get()?'Aktiv':'Öffnen'} ${icon(x===get()?'check':'arrow')}</button></div></article>`
      }).join('')}<button class="newRide" id="addRide">${icon('plus')} Motorrad hinzufügen</button></div>
      <p class="deviceNote">Nur in diesem Browser gespeichert. Beim Löschen der Websitedaten geht die Garage verloren.</p>`,
      button('garage','Modell wählen')+button('saveBike',get()?'Als Kopie speichern':'Aktuelles Bike speichern','blk'),'fleet')
    document.querySelector('#addRide').onclick=()=>browse(true)
    document.querySelectorAll('[data-edit]').forEach(b=>b.onclick=()=>edit(saved[b.dataset.edit]))
    document.querySelectorAll('[data-drive]').forEach(b=>b.onclick=()=>open(saved[b.dataset.drive]))
  }
  function edit(x){
    const m=lookup(x.id)
    draw(x.name,`<div class="bikeForm">
      ${image(x)}<small>${esc(m.b+' '+choice(m))} · ${x.year}</small>${summary(x)}
      <label>Garagenname<input id="renameRide" value="${esc(x.name)}" maxlength="42"></label>
      <div class="inline"><h4>Umbauten</h4>${m.profileOnly?'':'<button class="text-btn" id="addCatalog">Katalog '+icon('arrow')+'</button>'}</div>
      ${x.items.length?'<p>Häkchen setzen, sobald das Teil montiert ist.</p>':''}
      ${x.items.map((item,i)=>`<label class="fitted"><input type="checkbox" data-fitted="${i}" ${x.installed.includes(item.key)?'checked':''}><span>${esc(item.name)}<small>${x.installed.includes(item.key)?'Montiert':'Geplant'} · ${esc(item.price)}</small></span></label>`).join('')}
      ${x.custom.map((text,i)=>`<div class="fitted">${icon('check')}<span>${esc(text)}<small>Eigener Umbau · montiert</small></span><button data-custom="${i}" aria-label="Umbau entfernen">${icon('bin')}</button></div>`).join('')}
      <form id="manualPart"><label>Eigenen Umbau eintragen<input required maxlength="100" placeholder="z. B. Komfortsitzbank" name="part"></label><button class="blk" aria-label="Umbau hinzufügen">${icon('plus')}</button></form>
      <small>Eigene Einträge sind persönliche Notizen ohne Passformprüfung oder 3D-Vorschau.</small>
      <button id="removeRide">Motorrad aus der Garage entfernen</button></div>`,
      button('fleet','Übersicht')+'<button id="openRide" class="blk">Bike öffnen '+icon('arrow')+'</button>','bikeEditor',overview)
    const $=s=>document.querySelector(s)
    const refresh=()=>{const box=$('#body'),pos=box.scrollTop;write();edit(x);box.scrollTop=pos}
    $('#renameRide').onchange=e=>{
      x.name=e.target.value.trim()||x.name;e.target.value=x.name
      write();update();$('#panelTitle').textContent=x.name
    }
    $('#openRide').onclick=()=>open(x)
    if($('#addCatalog'))$('#addCatalog').onclick=()=>open(x,true)
    document.querySelectorAll('[data-fitted]').forEach(b=>b.onchange=()=>{
      const key=x.items[b.dataset.fitted].key
      x.installed=b.checked?[...x.installed,key]:x.installed.filter(k=>k!==key)
      refresh()
    })
    $('#manualPart').onsubmit=e=>{
      e.preventDefault()
      const t=e.target.elements.part.value.trim()
      if(t){x.custom.push(t);refresh();$('#manualPart input').focus({preventScroll:true})}
    }
    document.querySelectorAll('[data-custom]').forEach(b=>b.onclick=()=>{
      if(confirm('Diesen Umbau entfernen?')){x.custom.splice(+b.dataset.custom,1);refresh()}
    })
    $('#removeRide').onclick=()=>{
      if(!confirm('«'+x.name+'» mit allen eigenen Umbauten aus der Garage entfernen?'))return
      saved=saved.filter(v=>v!==x)
      if(get()===undefined&&active===x.uid){activate(null);select(x.id,false,{year:x.year})}
      write();update();overview()
    }
  }
  function record(part){
    const x=get()
    if(!x||x.id!==M().id||x.year!==current().year||x.custom.includes(part))return false
    x.custom.push(part)
    if(write())return true
    x.custom.pop()
    return false
  }
  return {get,update,sync,activate,overview,saveNew,record,park:()=>get()?edit(get()):saveNew()}
}
