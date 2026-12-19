"""Historische Modellerweiterung für die Prüfung im Speicher."""


def replay(s):
    NEW=[('mt125','MT-125 (ab 2020)','MT-125','Euro 5','small','yamaha-mt-125'),
    ('r125','YZF-R125 (ab 2019)','YZF-R125','Euro 5','small','yamaha-yzf-r125'),
    ('xsr125','XSR125 (ab 2021)','XSR125','Euro 5','small','yamaha-xsr125'),
    ('mt03','MT-03 (ab 2020)','MT-03','Euro 5','naked','yamaha-mt-03'),
    ('mt10','MT-10 (ab 2022)','MT-10','Euro 5','naked','yamaha-mt-10'),
    ('r3','YZF-R3 (ab 2019)','YZF-R3','Euro 5','sport','yamaha-yzf-r3'),
    ('r7','YZF-R7 (ab 2022)','YZF-R7','Euro 5','sport','yamaha-yzf-r7'),
    ('r9','YZF-R9 (ab 2025)','YZF-R9','Euro 5+','sport','yamaha-yzf-r9'),
    ('r1','YZF-R1 (ab 2020)','YZF-R1','Euro 5','sport','yamaha-yzf-r1'),
    ('xsr700','XSR700 (ab 2022)','XSR700','Euro 5','retro','yamaha-xsr700'),
    ('xsr900','XSR900 (ab 2022)','XSR900','Euro 5','retro','yamaha-xsr900'),
    ('xsr900gp','XSR900 GP (ab 2024)','XSR900 GP','Euro 5+','retro','yamaha-xsr900-gp'),
    ('tracer7','Tracer 7 / GT (ab 2020)','Tracer 7','Euro 5','tour','yamaha-tracer-7'),
    ('tracer9','Tracer 9 / GT (ab 2021)','Tracer 9','Euro 5','tour','yamaha-tracer-9')]
    ent=''.join(f"\n {{id:'{i}',b:'Yamaha',n:'{n}',s:'{sh}',tg:'',e:'{e}',k:'{k}',img:'',hs:{{}}}}," for i,n,sh,e,k,_ in NEW)
    anchor="\n {id:'z900',"
    assert s.count(anchor)==1
    s=s.replace(anchor,ent+anchor,1)
    s=s.replace("const KIND={naked:'Naked Bike',adv:'Adventure / Reiseenduro'};","const KIND={small:'125er (Kat. A1)',naked:'Naked Bike',sport:'Supersportler',retro:'Retro / Neo-Classic',tour:'Sport-Tourer',adv:'Adventure / Reiseenduro'};")
    old="const SEO={"
    s=s.replace(old,"const SEO={"+''.join(f"{i}:'{sl}'," for i,_,_,_,_,sl in NEW),1)
    # Auswahl gruppiert
    o="$('#model').innerHTML=MODELS.filter(x=>x.b===m.b).map(x=>`<option value=\"${x.id}\"${x.id===m.id?' selected':''}>${esc(x.n)}</option>`).join('');"
    assert s.count(o)==1
    n="{const L=MODELS.filter(x=>x.b===m.b),opt=x=>`<option value=\"${x.id}\"${x.id===m.id?' selected':''}>${esc(x.n)}</option>`;$('#model').innerHTML=L.length>6?Object.keys(KIND).filter(k=>L.some(x=>x.k===k)).map(k=>`<optgroup label=\"${esc(KIND[k])}\">${L.filter(x=>x.k===k).map(opt).join('')}</optgroup>`).join(''):L.map(opt).join('')}"
    s=s.replace(o,n)
    s=s.replace("$('#tg').textContent=m.tg;","$('#tg').textContent=m.tg||'siehe Fahrzeugausweis';")
    # Platzhalter ohne Foto
    o=" box.innerHTML=`<img src="
    assert s.count(o)==1
    s=s.replace(o," if(!m.img){box.innerHTML=`<div class=\"nophoto\"><span class=\"np-b\">${esc(m.b)}</span><strong>${esc(m.s)}</strong><span class=\"np-n\">Foto folgt. Teile wählst du unten über die Kategorien.</span></div>`;$('#credit').textContent='';}else\n box.innerHTML=`<img src=",1)
    o=" $('#credit').textContent='KI-Illustration, Details können vom Originalmodell abweichen.';"
    assert s.count(o)==1
    s=s.replace(o," if(m.img)$('#credit').textContent='KI-Illustration, Details können vom Originalmodell abweichen.';",1)
    css=".nophoto{position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;gap:6px;border:1.5px dashed color-mix(in srgb,var(--on) 35%,transparent);border-radius:18px;color:var(--on)}\n.nophoto strong{font-size:clamp(44px,8vw,110px);font-stretch:118%;font-weight:800;line-height:.95;letter-spacing:-.01em;color:transparent;-webkit-text-stroke:1.5px color-mix(in srgb,var(--on) 70%,transparent)}\n.nophoto .np-b{font-size:14px;letter-spacing:.14em;text-transform:uppercase;opacity:.8}\n.nophoto .np-n{font-size:14px;opacity:.75;max-width:30ch}\n"
    o=".photo::before{"
    s=s.replace(o,css+o,1)
    s=s.replace(".photo::before{",".photo:has(.nophoto)::before{display:none}\n.photo::before{",1)
    return s
