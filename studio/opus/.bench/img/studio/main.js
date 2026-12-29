import {equipment} from './fit.js'
import {setSound,cue} from './audio.js'
const $=s=>document.querySelector(s),all=s=>document.querySelectorAll(s)
const cat=window.catalogue,{esc,chf}=cat
const studio=$('#studio'),compare=$('#compareStock'),reduced=matchMedia('(prefers-reduced-motion: reduce)')
const isMT=()=>cat.model.id==='mt09'
const product=i=>cat.parts[i]
const key=i=>cat.pkey(cat.model.id,product(i))
const fit=i=>equipment.get(key(i))
const chapters=[
 ['','Teste Zubehör direkt am Motorrad. Vergleiche Preise und prüfe die Zulassung in der Schweiz.','Teile entdecken',null],
 ['Cockpit','Wähle Spiegel, Hebel und Windschutz und sieh dir die Kombination aus jedem Winkel an.','Spiegel ansehen','spiegel'],
 ['Auspuff','Vergleiche Endtöpfe und Komplettanlagen an der MT-09. Die Vorschau zeigt Form und Position näherungsweise.','Auspuff ansehen','auspuff']
]
let viewer,loading=false,failed=false,focusIndex=null,serie=false,chapter=-1,progress=0,lastModel,raf,noticeTimer
let pins=false,signature='',current=[],cart=[]
const storage='passform.cart.v1'
try {
  const saved=JSON.parse(localStorage.getItem(storage))
  if(Array.isArray(saved))cart=saved.filter(x=>typeof x==='string'&&/^\w+~\w+$/.test(x))
}catch{}
function notice(text){
  clearTimeout(noticeTimer);$('#notice').textContent=text
  noticeTimer=setTimeout(()=>$('#notice').textContent='',3400)
}
function dialog(sel){cue('open');$(sel).showModal()}
function close(){document.querySelector('dialog[open]')?.close()}
function setPins(open){
  pins=open;viewer?.pins(open);$('#pins').setAttribute('aria-pressed',open)
}
function updateModel(force=false){
  if(!viewer||!isMT())return
  const items=serie?[]:current.filter(i=>fit(i)?.visible)
  const sig=items.map(key).join('|')
  if(force||signature!==sig){viewer.update(items.map(fit));signature=sig}
}
async function load3D(){
  if(loading||viewer||failed)return
  loading=true
  try{
    const {createViewer}=await import('./viewer.js')
    viewer=await createViewer($('#view'),choose,()=>cue('turn'))
    setPins(false);updateModel(true)
    viewer.show(progress,focusedPart(),true)
    $('#dragInfo').lastChild.textContent='360° · Zum Drehen ziehen'
  }catch(error){
    failed=true;studio.classList.add('fallback')
    $('#dragInfo').textContent='Studiobild · 3D nicht verfügbar'
    $('#view').removeAttribute('tabindex')
    $('#view').setAttribute('aria-label','Serienansicht der MT-09')
    console.warn('3D-Vorschau nicht verfügbar.',error)
    refreshStory(true)
  }
}
function focusedPart(){return focusIndex!==null&&product(focusIndex)?fit(focusIndex):null}
function refreshStory(force=false){
  const slide=Math.round(progress)
  const inFocus=focusedPart()
  if(!force&&chapter===slide)return
  if(chapter!==slide&&chapter>=0&&!force)cue('move')
  chapter=slide
  let [title,text,action]=chapters[chapter]
  if(inFocus){
    title=inFocus.label
    text=(failed?'Nur Serienbild verfügbar. ':inFocus.uncertain?'Passform offen. ':!inFocus.visible?'Von aussen nicht sichtbar. ':'Vorschau · ')+inFocus.note
    action='Weitere Teile'
  }else if(!isMT()){
    title=''
    text='Vergleiche Zubehör, Preise und Zulassungsstatus für dein Motorrad in der Schweiz.'
    action='Teile entdecken'
  }else if(failed&&!slide)text='3D ist auf diesem Gerät nicht verfügbar. Vergleiche Zubehör, Preise und Zulassung im Katalog.'
  $('#h1').hidden=!!title
  $('#chapter').hidden=!title;$('#chapter').textContent=title
  $('#caption').textContent=text
  $('#explore').firstChild.textContent=action+' '
  $('#change').hidden=!!inFocus
  $('#exitPreview').hidden=!inFocus
  $('.engine').hidden=!!title
  studio.classList.toggle('preview',!!inFocus)
  $('#current').textContent='0'+(slide+1)
  $('#story').getAnimations().forEach(a=>a.cancel())
  if(!reduced.matches)$('#story').animate([{opacity:.15,transform:'translateY(14px)'},{opacity:1,transform:'translateY(0)'}],{duration:395,easing:'cubic-bezier(.22,.61,.36,1)'})
}
function runway(){return Math.max(0,studio.offsetHeight-$('.stage').offsetHeight)}
function syncScroll(){
  raf=0
  if(!isMT())return
  if(!reduced.matches&&runway()){
    const value=Math.min(2,Math.max(0,-studio.getBoundingClientRect().top*2/runway()))
    if(focusIndex!==null&&value>.09){clearFocus()}
    progress=value
  }
  $('#chapterBar i').style.width=(progress+1)*100/3+'%'
  refreshStory();viewer?.show(progress,focusedPart())
}
function move(delta){
  clearFocus()
  const slide=(Math.round(progress)+delta+3)%3
  if(reduced.matches){progress=slide;syncScroll()}
  else scrollTo({top:slide*runway()/2,behavior:'smooth'})
}
function clearFocus(){
  focusIndex=null;serie=false;syncCompare();updateModel()
  refreshStory(true);viewer?.show(progress,null,true)
}
function toStudio(){
  scrollTo({top:0,behavior:'instant'})
  if(location.hash==='#teile')history.replaceState(null,'','#studio')
  progress=0
}
function preview(i){
  close();cat.closePart()
  if(!isMT()||!fit(i)){basket();return}
  toStudio();focusIndex=i;serie=false;syncCompare();setPins(false)
  updateModel();refreshStory(true);viewer?.show(0,fit(i),true)
  $('#explore').focus({preventScroll:true})
}
function syncCompare(){
  compare.hidden=!isMT()||failed||!current.some(i=>fit(i)?.visible)
  compare.textContent=serie?'Umbau ansehen':'Serie ansehen'
  compare.setAttribute('aria-pressed',serie)
}
function choose(category){
  close()
  if(category){
    $('#q').value=cat.st.q=''
    cat.st.e='all'
    all('.seg button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.e==='all'))
    cat.setCat(category)
  }
  cue('open')
  $('#teile').scrollIntoView()
  history.replaceState(null,'','#teile')
}
function replacement(item){
  if(!item?.visible)return
  return current.find(j=>fit(j)?.slot===item.slot)
}
function updateCart(){
  current=cat.parts.map((_,i)=>i).filter(i=>cart.includes(key(i)))
  for(const badge of all('.cart-count'))badge.textContent=current.length
  for(const b of all('[data-cart]'))b.setAttribute('aria-label','Warenkorb für '+cat.model.s+', '+current.length+' Teile')
  for(const b of all('.addTo')){
    const i=+b.dataset.add
    const has=current.includes(i)
    const replaces=replacement(fit(i))
    b.setAttribute('aria-pressed',has)
    b.textContent=has?'Entfernen':replaces!=null?'Im Warenkorb ersetzen':fit(i)?.visible&&!failed?'Anbauen & in den Warenkorb':'In den Warenkorb'
  }
  syncCompare();updateModel()
}
function makeBtn(i){
  const b=document.createElement('button')
  b.type='button';b.className='addTo';b.dataset.add=i
  return b
}
function saveCart(){
  try{localStorage.setItem(storage,JSON.stringify(cart))}catch{notice('Der Warenkorb bleibt nur in diesem Tab gespeichert.')}
  serie=false
  updateCart()
}
function toggleItem(i,fromCart){
  if(!product(i))return
  const k=key(i),item=fit(i)
  if(current.includes(i)){
    cart=cart.filter(kk=>kk!==k)
    cue('remove');saveCart()
    if(focusIndex===i)clearFocus()
    if(fromCart)basket()
    return
  }
  const previous=replacement(item)
  if(previous!=null)cart=cart.filter(kk=>kk!==key(previous))
  cart.push(k);saveCart();cue('add')
  preview(i)
  if(item?.originalGrip&&current.filter(j=>fit(j)?.originalGrip).length>1)notice('Diese Spiegel benötigen die Originalgriffe. Kombination prüfen.')
  else if(item&&previous!=null)notice('Im Warenkorb ersetzt · '+fit(previous).label)
}
function basket(){
  const list=$('#cartBody')
  const conflict=current.filter(j=>fit(j)?.originalGrip).length>1
  const bags=current.some(i=>fit(i)?.variant==='blaze')&&current.some(i=>fit(i)?.slot==='exhaust')
  list.innerHTML=`<b>${esc(cat.model.b+' '+cat.model.n)}</b>`+(current.length?
    current.map(i=>{
      const p=product(i),a=fit(i)
      return `<div class="row"><div><button data-detail="${i}">${esc(p.br+' '+p.n)}</button>
        <small>${esc(a?.uncertain?'Passform offen':cat.status(p).t)} · ${esc(cat.prices(p)[0].n)}</small>
        ${a?`<button data-focus="${i}">${a.visible&&!failed?'Am Bike ansehen':'Hinweis ansehen'} ↗</button>`:''}
        </div><b>${chf(cat.prices(p)[0].t)}</b><button aria-label="${esc(p.n)} entfernen" data-remove="${i}">×</button></div>`
    }).join('')+(conflict?'<p class="pwarn">Die Evotech-Spiegel benötigen die Originalgriffe. Bitte die Kombination prüfen.</p>':'')+
    (bags?'<p class="pwarn">Bei BLAZE-Taschen und Zubehör-Auspuff bitte Abstand und Hitzeschutz beim Hersteller prüfen.</p>':'')+
    `<div class="total"><b>Schätzung</b><b>≈ ${chf(current.reduce((sum,i)=>sum+cat.prices(product(i))[0].t,0))}</b></div>
    <small>Summe der günstigsten Katalogangebote ohne Versand. Je sichtbarer Teilegruppe lässt sich eine Variante montieren. Details und Shoplinks öffnest du über den Artikelnamen.</small>`+
    (isMT()?'<button class="strong" data-whole>Zum Motorrad</button> ':'')
    :'<p>Der Warenkorb für dieses Modell ist leer.</p>')+
    '<button class="returnMT" data-parts>Zum Teilekatalog →</button>'
  if(!$('#basket').open)dialog('#basket')
}
function render(){
  const m=cat.model
  $('#title').textContent=$('#title').textContent.replace(/([A-Z]{1,5})-(\d+)/g,'$1‑$2')
  if(lastModel!==m.id){
    lastModel=m.id;focusIndex=null;progress=0;serie=false
    $('#make').textContent=m.b
    const year=m.n.match(/\b(?:19|20)\d{2}\b/)
    $('#year').hidden=!year;$('#year').textContent=year?.[0]||''
    $('#catalogModel').textContent=m.b+' '+m.n
    $('#catalogNote').textContent=isMT()?'Die 3D-Vorschau zeigt angenäherte Formen. Prüfe die Passform und den Lieferumfang beim Anbieter.':'Die 3D-Vorschau ist aktuell für die Yamaha MT-09 (2024) verfügbar.'
    refreshStory(true)
    if(isMT()){load3D();viewer?.show(0,null,true)}
  }
  for(const tile of all('#list .item')){
    const i=+tile.dataset.i
    if(fit(i)?.uncertain){
      const warn=document.createElement('span');warn.className='pwarn';warn.textContent='Modell oder Baujahr prüfen'
      tile.parentNode.append(warn)
    }
    tile.parentNode.append(makeBtn(i))
  }
  updateCart()
}
window.addEventListener('parts:render',render)
window.addEventListener('parts:detail',event=>{
  const i=event.detail,a=fit(i)
  const row=document.createElement('div')
  row.className='pinfo'
  row.append(makeBtn(i))
  if(a){
    const info=document.createElement('p')
    info.textContent=(a.uncertain?'Passform offen. ':a.visible?'Vereinfachte Vorschau. ':'Von aussen nicht sichtbar. ')+a.note
    if(a.uncertain)info.className='pwarn'
    row.append(info)
  }
  $('#panel .badge').after(row)
  updateCart()
})

document.addEventListener('click',e=>{
  const b=e.target.closest('button,dialog')
  if(!b)return
  const d=b.dataset
  if(b.matches('dialog')){
    const r=b.getBoundingClientRect()
    if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)b.close()
  }
  if('close' in d)close()
  if('model' in d)dialog('#garage')
  if('cart' in d)basket()
  if('add' in d)toggleItem(+d.add,false)
  if('remove' in d)toggleItem(+d.remove,true)
  if('focus' in d)preview(+d.focus)
  if('detail' in d){close();cat.openPart(+d.detail)}
  if('whole' in d){close();toStudio();clearFocus()}
  if('parts' in d)choose()
})
$('#garage').addEventListener('close',()=>{toStudio();clearFocus()})
$('#garage .returnMT').onclick=()=>{cat.setModel('mt09');close()}
$('#sound').onclick=async e=>{
  const btn=e.currentTarget,requested=btn.getAttribute('aria-pressed')!=='true'
  btn.disabled=true
  const enabled=await setSound(requested)
  btn.disabled=false;btn.setAttribute('aria-pressed',enabled)
  btn.title=enabled?'Sound ausschalten':'Sound einschalten'
  btn.setAttribute('aria-label',btn.title)
  $('#sound span').textContent=enabled?'Sound an':'Sound aus'
  if(enabled)cue('on')
  else if(requested)notice('Sound konnte nicht aktiviert werden.')
}
$('#exitPreview').onclick=clearFocus
$('#explore').onclick=e=>{e.preventDefault();choose(isMT()&&focusIndex===null?chapters[chapter][3]:null)}
$('#pins').onclick=()=>{setPins(!pins);cue('open')}
$('#zoomIn').onclick=()=>viewer?.zoom(1.24)
$('#zoomOut').onclick=()=>viewer?.zoom(1/1.24)
$('#resetView').onclick=()=>{setPins(false);viewer?.reset();cue('turn')}
compare.onclick=()=>{serie=!serie;updateModel();syncCompare();cue('turn')}
$('#prev').onclick=()=>move(-1)
$('#next').onclick=()=>move(1)
$('#scrollCue').onclick=()=>isMT()&&chapter<2?move(1):choose()
$('#finder').onclick=()=>{
  $('#aiBike').textContent=cat.model.b+' '+cat.model.s
  $('#suggestions').textContent=''
  dialog('#assistant');$('#wish').focus()
}
$('#aiForm').onsubmit=async e=>{
  e.preventDefault()
  const box=$('#suggestions')
  try{
    const {suggest}=await import('./finder.js')
    const candidates=cat.parts.filter((p,i)=>p.fit.includes(cat.model.id)&&!fit(i)?.uncertain&&(!cat.st.legal||cat.status(p).k!=='no'))
    const result=suggest($('#wish').value,candidates)
    box.innerHTML=result.indices.length?`<b>${esc(result.label)}</b>`+result.indices.map(j=>{
      const p=candidates[j]
      return `<button class="offer-link" data-detail="${cat.parts.indexOf(p)}">${esc(p.br+' '+p.n)}<span>${chf(cat.prices(p)[0].t)} ↗</span></button>`
    }).join(''):'Kein eindeutiger Treffer. Probiere es mit einem Bauteil oder einer Marke.'
    cue('open')
  }catch{box.textContent='Der Teilefinder ist gerade nicht verfügbar.'}
}
for(const b of all('.examples button'))b.onclick=()=>{$('#wish').value=b.textContent;$('#aiForm').requestSubmit()}
function schedule(){if(!raf)raf=requestAnimationFrame(syncScroll)}
addEventListener('scroll',schedule,{passive:true});addEventListener('resize',schedule)
reduced.addEventListener('change',schedule)
render();syncScroll()
