import io, json, os
SP = 'C:/Users/ahmed/AppData/Local/Temp/claude/s/072953885659/scratchpad/'
P = json.load(io.open(SP + 'gen_P.json', encoding='utf-8'))
INFO = {  # slug, name, m, jahre, gilt, intro
 'mt125':('yamaha-mt-125','Yamaha MT-125','MT-125',2020,'Die MT-125 ist eines der beliebtesten 125er-Naked-Bikes und mit dem Führerausweis A1 fahrbar. Gerade bei Einsteigern ist Zubehör beliebt, aber auch an der 125er kontrolliert die MFK Blinker, Spiegel und Auspuff genau.'),
 'r125':('yamaha-yzf-r125','Yamaha YZF-R125','YZF-R125',2019,'Die YZF-R125 ist der Supersportler für den Führerausweis A1. Beliebt sind Racingscheiben, kürzere Hebel und kleinere Kennzeichenhalter: Genau dort lauern die meisten Eintrag-Fallen.'),
 'xsr125':('yamaha-xsr125','Yamaha XSR125','XSR125',2021,'Die XSR125 ist das Retro-Bike unter den 125ern. Viele bauen sie im Café-Racer-Stil um. Was davon ohne Eintrag geht, siehst du hier.'),
 'mt03':('yamaha-mt-03','Yamaha MT-03','MT-03',2020,'Die MT-03 mit 321-cm³-Zweizylinder ist ein beliebtes A2-Naked-Bike. Für sie gibt es viel günstiges Zubehör, aber nicht alles hat ein Prüfzeichen.'),
 'mt10':('yamaha-mt-10','Yamaha MT-10','MT-10',2022,'Die MT-10 ist das stärkste Naked Bike von Yamaha, mit dem Vierzylinder aus der R1. Beim Auspuff gilt: nur Anlagen mit Genehmigung für deinen Typ.'),
 'r3':('yamaha-yzf-r3','Yamaha YZF-R3','YZF-R3',2019,'Die YZF-R3 ist ein beliebter A2-Supersportler mit 321 cm³. Kennzeichenhalter, Blinker und Spiegel sind die häufigsten Umbauten.'),
 'r7':('yamaha-yzf-r7','Yamaha YZF-R7','YZF-R7',2022,'Die YZF-R7 ist der Supersportler mit dem Zweizylinder der MT-07 und auch als A2-Version zu haben.'),
 'r9':('yamaha-yzf-r9','Yamaha YZF-R9','YZF-R9',2025,'Die YZF-R9 ist seit 2025 der Supersportler mit dem Dreizylinder der MT-09. Weil sie neu ist, gibt es noch wenig Zubehör mit Schweizer Zulassung.'),
 'r1':('yamaha-yzf-r1','Yamaha YZF-R1','YZF-R1',2020,'Die YZF-R1 ist das Superbike von Yamaha. Viele Teile dafür sind reine Rennstrecken-Ware: Hier siehst du, was auf der Strasse erlaubt ist.'),
 'xsr700':('yamaha-xsr700','Yamaha XSR700','XSR700',2022,'Die XSR700 ist das Retro-Bike mit dem Motor der MT-07. Umbauten im Café-Racer-Stil sind beliebt. Was davon ohne Eintrag geht, siehst du hier.'),
 'xsr900':('yamaha-xsr900','Yamaha XSR900','XSR900',2022,'Die XSR900 ist das Retro-Bike mit dem Dreizylinder der MT-09.'),
 'xsr900gp':('yamaha-xsr900-gp','Yamaha XSR900 GP','XSR900 GP',2024,'Die XSR900 GP im Stil der 80er-Rennmaschinen gibt es seit 2024. Sie ist noch neu, entsprechend klein ist das Zubehör-Angebot.'),
 'tracer7':('yamaha-tracer-7','Yamaha Tracer 7','Tracer 7',2020,'Die Tracer 7 (auch GT) ist der Sport-Tourer auf Basis der MT-07. Beliebt sind höhere Scheiben und Gepäcksysteme: Eine hohe Scheibe muss eingetragen werden.'),
 'tracer9':('yamaha-tracer-9','Yamaha Tracer 9','Tracer 9',2021,'Die Tracer 9 (auch GT und GT+) ist der Sport-Tourer mit Dreizylinder. Für lange Touren werden oft Scheibe, Gepäck und Sitzbank getauscht.'),
}
ORDER = list(INFO)
lines, tu = [], {}
for m,c,br,n,t,a,s,v,cur,shop,url,img,info,short in P:
    if br == 'Pattern': br = 'Wemoto'
    lines.append(' '+json.dumps(dict(c=c,br=br,n=n,t=t,fit=[m],a=a,s=s,cur=cur,v=v,shop=shop,pd='09.12.2026',url=url,img=img,info=info),ensure_ascii=False)+',')
    tu.setdefault(m,[]).append(f"    ({('kennzeichenhalter' if c=='kennzeichen' else c)!r},{br!r},{(n+' ('+t+')')!r},'{cur} {v:.2f}',{s!r},{short!r},{shop!r},{url!r}),")
p='tools/parts.js'; s=io.open(p,encoding='utf-8').read()
i=s.rstrip().rfind('];')
s=s[:i]+'// Teil 46 (09.12.2026): neue Yamaha-Modelle (Motea CH + Wemoto UK)\n'+'\n'.join(lines)+'\n'+s[i:]
io.open(p,'w',encoding='utf-8').write(s)
p='tools/build_seo.py'; b=io.open(p,encoding='utf-8').read()
k='MODELS = [\n'; assert b.count(k)==1
blocks=''.join(f"P_{m.upper()} = [\n"+'\n'.join(tu.get(m,[]))+"\n]\n\n" for m in ORDER)
dicts=''.join(f" dict(slug='{sl}', name='{nm}', m='{mm}', jahre='ab Baujahr {y}', gilt='Gilt für die {mm} ab Baujahr {y}. Vergleiche beim Produkt die Baujahr-Angabe mit deinem Fahrzeugausweis.',\n      intro={(it+' Hier siehst du pro Teil, was ohne Eintrag geht und worauf die MFK achtet.')!r}, P=P_{m.upper()}),\n" for m,(sl,nm,mm,y,it) in INFO.items())
b=b.replace(k,blocks+k,1)
end=b.index('\n]\n',b.index(k))
b=b[:end+1]+dicts+b[end+1:]
io.open(p,'w',encoding='utf-8').write(b)
print(len(P),'Teile', {m:len(v) for m,v in tu.items()})
