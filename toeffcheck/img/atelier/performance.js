import {vehicles} from './vehicle-data.js'
import {measurements} from './dyno.js'

const {esc,status}=window.passform
const formats=[0,1,2].map(maximumFractionDigits=>new Intl.NumberFormat('de-CH',{maximumFractionDigits}))
const fmt=(n,digits=1)=>formats[digits].format(n).replace('.',',')
const signed=n=>(n>0?'+':'')+fmt(n,2)
const withRpm=(v,unit,rpm)=>v==null?'':fmt(v,2)+' '+unit+(rpm?' bei '+fmt(rpm)+' U/min':'')
const href=(src,text)=>`<a href="${esc(src)}" target="_blank" rel="noopener noreferrer">${esc(text)} ↗</a>`
const dynoByModel=new Map()
for(const [id,value] of Object.entries(measurements)){
  const [model,sku]=id.split(':')
  if(!dynoByModel.has(model))dynoByModel.set(model,[])
  dynoByModel.get(model).push({...value,sku})
}
function result(model,p){
  if(p.c!=='auspuff')return
  return dynoByModel.get(model)?.find(v=>v.brand===p.br&&v.variant===p.t&&(v.partUrl?v.partUrl===p.url:p.t.split('Art. ').at(-1)===v.sku))
}
const stockOnly={
  bremse:'Verändert die Bremsanlage. Eine Änderung der Motorleistung ist nicht zu erwarten.',
  kette:'Eine andere Übersetzung kann Beschleunigung und Drehzahl verändern. Die Motorleistung bleibt dabei gleich.',
  fahrwerk:'Betrifft Fahrverhalten oder Sitzhöhe. Kein direkter Einfluss auf die Motorleistung zu erwarten.',
  windschild:'Kann den Fahrtwind verändern. Die Motorleistung bleibt davon unberührt.',
  gepaeck:'Gewicht und Luftwiderstand können das Fahrverhalten beeinflussen. Die Motorleistung bleibt davon unberührt.',
  kupplung:'Die Kupplung überträgt das Drehmoment. Die Nennleistung des Motors ändert sich dadurch üblicherweise nicht.'
}
const uncertain={
  auspuff:'Die Abgasanlage kann Leistung und Drehmoment verändern. Für dieses Teil liegt uns kein passender Leistungsvergleich vor.',
  luftfilter:'Der Luftdurchsatz kann sich ändern. Ohne Messung mit diesem Filter am passenden Modell ist keine PS-Angabe möglich.',
  motor:'Für dieses Motorteil ist keine Änderung von Leistung oder Drehmoment belegt.'
}
function assess(model,p){
  const record=result(model,p)
  const risk=p.c==='motor'&&/kühlerschutz|kühler- und|schutzgitter|deckelschutz/i.test(p.n)?null:uncertain[p.c]
  const change=record?.kw!=null?'≈ '+signed(Math.round(record.kw/.73549875*10)/10)+' PS':record?.hp!=null?signed(record.hp)+' hp':''
  const summary=change?change+' bei '+fmt(record.rpm)+' U/min':risk?'Leistungsänderung offen':'Keine direkte Änderung erwartet'
  return {record,risk,summary,change}
}
export function powerLabel(id,p){return esc(assess(id,p).summary)}
const metric=(key,value,unit)=>`<div><small>${key}</small><b>${value} <span>${unit}</span></b></div>`
export function dashboard(id){
  const v=vehicles[id],max=Math.ceil(Math.max(v.rpm||0,v.torqueRpm||0)/2000)*2000
  const bar=(rpm,label)=>rpm?`<div class="meter"><div><span>${label}</span><b>${fmt(rpm)} U/min</b></div><div class="meterLine"><i style="width:${100*rpm/max}%"></i></div></div>`:''
  return `<div class="specNumbers">${metric('Leistung',fmt(v.ps,2),'PS')}${metric('Drehmoment',v.nm?fmt(v.nm,2):'–','Nm')}${metric('Hubraum',fmt(v.cc,1),'cm³')}</div>
    ${max?`<div class="meters">${bar(v.rpm,'Max. Leistung')}${bar(v.torqueRpm,'Max. Drehmoment')}</div>`:''}
    <div class="cockpitFoot">${[v.cylinders&&v.cylinders+' Zyl.',v.gears&&v.gears+' Gänge',v.weight&&fmt(v.weight)+' kg fahrbereit',v.weight&&fmt(v.ps/v.weight,2)+' PS/kg'].filter(Boolean).map(t=>`<span>${t}</span>`).join('')}</div>`
}
export function technical(m,kind,facts){
  const v=vehicles[m.id]
  const unit=(value,u)=>value==null?'':fmt(value,2)+' '+u
  const block=(h,data)=>`<h4>${h}</h4>${facts(data.filter(r=>r[1]))}`
  return `<div class="technical">
    ${block('Motor und Antrieb',[
      ['Nennleistung',withRpm(v.ps,'PS',v.rpm)],
      ['In Kilowatt',v.kw?unit(v.kw,'kW'):'≈ '+fmt(v.ps*.73549875)+' kW'],
      ['Drehmoment',withRpm(v.nm,'Nm',v.torqueRpm)],
      ['Hubraum',unit(v.cc,'cm³')],['Zylinder',v.cylinders],['Gänge',v.gears],['Endantrieb',v.drive]])}
    ${block('Masse und Gewicht',[
      ['Sitzhöhe',v.seatMax&&v.seatMax!==v.seat?fmt(v.seat)+'–'+fmt(v.seatMax)+' mm':unit(v.seat,'mm')],
      ['Radstand',unit(v.wheelbase,'mm')],['Fahrbereit',unit(v.weight,'kg')],['Trockengewicht',unit(v.dry,'kg')],['Ohne Kraftstoff',unit(v.noFuel,'kg')],
      ['Tankvolumen',unit(v.tank,'l')],['Verbrauch kombiniert',unit(v.fuel,'l/100 km')],
      ['Reifen vorne',v.front],['Reifen hinten',v.rear]])}
    ${block('Katalog und Fahrzeugausweis',[
      ['Auswahl',m.b+' '+m.n],['Bauart',kind],['Typengenehmigung',m.tg||'Siehe Fahrzeugausweis'],['Abgasnorm',m.e]])}
    <p>Die Daten gelten für ${esc(v.model)}. Für andere Baujahre, Ausführungen und Drosselungen zählt dein Fahrzeugausweis. ${esc(v.note||'')}</p>
    <div class="techLinks">${v.primary?href(v.primary,'Hersteller'):''}${v.technical?href(v.technical,'Technische Daten'):''}${href(v.url,'1000PS · '+v.model)}</div>
  </div>`
}
export function impact(id,p){
  const {record:v,change,risk,summary}=assess(id,p)
  const noRoad=status(p).k==='no'
  const message=v?.note||(change?'':risk||stockOnly[p.c]||'Für dieses Anbauteil ist kein direkter Einfluss auf die Motorleistung zu erwarten.')
  return `<div class="delta">
    <div class="deltaTop"><b>${esc(summary)}</b>${noRoad?'<small class="no">Keine Strassenzulassung</small>':''}</div>
    ${v?`<div class="measurements">
      ${v.kw?`<span>${signed(v.kw)} kW</span>`:''}
      ${v.nm!=null?`<span>+${withRpm(v.nm,'Nm',v.torqueRpm)}</span>`:''}
      ${v.kg!=null?`<span>${signed(v.kg)} kg</span>`:''}
    </div>`:''}
    ${message?`<p>${esc(message)}</p>`:''}
    ${change?'<p>Differenz zur Serie bei der angegebenen Drehzahl. Die neue Spitzenleistung lässt sich daraus nicht berechnen.</p>':''}
    ${v?href(v.source,p.br+' · '+v.sku):''}
  </div>`
}
export function buildImpact(id,parts){
  const active=parts.filter(p=>assess(id,p).risk||stockOnly[p.c])
  const hasConflict=active.filter(p=>p.c==='auspuff').length>1
  return `<section class="buildEffects">
    <div class="effectHead"><b>Mit deiner Auswahl</b><small>${parts.length} ${parts.length===1?'Teil':'Teile'}</small></div>
    ${hasConflict?'<p class="warning">Mehrere Auspuffteile ausgewählt. Werte gelten einzeln und lassen sich nicht addieren.</p>':''}
    ${active.map(p=>`<div class="buildItem"><small>${esc(p.br+' · '+p.n)}</small>${impact(id,p)}</div>`).join('')}
    ${active.length<parts.length?`<p>${active.length?'Für die übrigen Teile':'Für die gewählten Teile'} ist keine direkte Änderung der Motorleistung zu erwarten.</p>`:''}
  </section>`
}
