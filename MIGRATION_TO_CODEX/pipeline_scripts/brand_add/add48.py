import io, json, os
SP = 'C:/Users/ahmed/AppData/Local/Temp/claude/s/072953885659/scratchpad/'
P = json.load(io.open(SP + 'gen_PH.json', encoding='utf-8'))
INFO = {  # slug, name, m, jahr, intro
 'cb125r':('honda-cb125r','Honda CB125R','CB125R',2021,'Die CB125R ist das 125er-Naked-Bike von Honda für den Führerausweis A1. Beliebt sind kürzere Kennzeichenhalter, Blinker und Spiegel: Genau dort schaut die MFK hin.'),
 'grom':('honda-msx125-grom','Honda MSX125 Grom','MSX125 Grom',2021,'Die Grom ist das kleine Fun-Bike von Honda und mit dem Führerausweis A1 fahrbar. Sie wird gern umgebaut: Blinker, Spiegel und Auspuff brauchen aber ein Prüfzeichen.'),
 'monkey':('honda-monkey-125','Honda Monkey 125','Monkey 125',2018,'Die Monkey 125 ist der Retro-Kult-125er von Honda. Beliebt sind Gepäckträger, Spiegel und Blinker im Klassik-Stil.'),
 'cb500f':('honda-cb500-hornet','Honda CB500 Hornet / CB500F','CB500 Hornet',2022,'Die CB500F heisst seit 2024 CB500 Hornet und ist ein beliebtes A2-Naked-Bike. Kennzeichenhalter, Blinker und Auspuff sind die häufigsten Umbauten.'),
 'cbr500r':('honda-cbr500r','Honda CBR500R','CBR500R',2022,'Die CBR500R ist der A2-Sportler von Honda. Beliebt sind kürzere Kennzeichenhalter, Scheiben und Hebel.'),
 'nx500':('honda-nx500','Honda NX500 / CB500X','NX500',2022,'Die NX500 hat 2024 die CB500X abgelöst und ist eine A2-taugliche Reiseenduro. Oft getauscht werden Scheibe, Gepäck und Sturzbügel.'),
 'cl500':('honda-cl500','Honda CL500','CL500',2023,'Die CL500 ist der A2-Scrambler von Honda. Umbauten im Scrambler-Stil sind beliebt. Was davon ohne Eintrag geht, siehst du hier.'),
 'rebel500':('honda-rebel-500','Honda Rebel 500','Rebel 500',2020,'Die Rebel 500 ist der A2-Cruiser von Honda. Beliebt sind Sissybar, Gepäck und andere Spiegel.'),
 'cbr650r':('honda-cbr650r','Honda CBR650R','CBR650R',2021,'Die CBR650R ist der Vierzylinder-Sportler mit 649 cm³ und auch als A2-Version zu haben. Kennzeichenhalter und Blinker sind die häufigsten Umbauten.'),
 'hornet750':('honda-cb750-hornet','Honda CB750 Hornet','CB750 Hornet',2023,'Die CB750 Hornet ist das Mittelklasse-Naked-Bike mit Zweizylinder. Kennzeichenhalter, Blinker und Auspuff sind die häufigsten Umbauten.'),
 'transalp':('honda-xl750-transalp','Honda XL750 Transalp','XL750 Transalp',2023,'Die XL750 Transalp ist die Mittelklasse-Reiseenduro von Honda. Beliebt sind höhere Scheiben, Gepäck und Sturzbügel: Eine hohe Scheibe muss eingetragen werden.'),
 'cb1000hornet':('honda-cb1000-hornet','Honda CB1000 Hornet','CB1000 Hornet',2025,'Die CB1000 Hornet ist seit 2025 das grosse Naked-Bike von Honda. Weil sie neu ist, wächst das Zubehör-Angebot erst.'),
 'cb1000r':('honda-cb1000r','Honda CB1000R','CB1000R',2021,'Die CB1000R ist das Neo-Sports-Café-Naked-Bike mit Vierzylinder. Beim Auspuff gilt: nur Anlagen mit Genehmigung für deinen Typ.'),
 'fireblade':('honda-cbr1000rr-r-fireblade','Honda CBR1000RR-R Fireblade','CBR1000RR-R Fireblade',2020,'Die Fireblade ist das Superbike von Honda. Viele Teile dafür sind reine Rennstrecken-Ware: Hier siehst du, was auf der Strasse erlaubt ist.'),
 'cbr600rr':('honda-cbr600rr','Honda CBR600RR','CBR600RR',2024,'Die CBR600RR ist seit 2024 wieder in Europa erhältlich. Viele Teile dafür sind Rennstrecken-Ware: Hier siehst du, was auf der Strasse erlaubt ist.'),
 'africatwin':('honda-africa-twin','Honda CRF1100L Africa Twin','Africa Twin',2020,'Die Africa Twin ist die grosse Reiseenduro von Honda, auch als Adventure Sports. Beliebt sind Scheiben, Gepäck und Sturzbügel: Eine hohe Scheibe muss eingetragen werden.'),
 'nt1100':('honda-nt1100','Honda NT1100','NT1100',2022,'Die NT1100 ist der Reise-Tourer mit dem Motor der Africa Twin. Für lange Touren werden oft Scheibe, Gepäck und Sitzbank getauscht.'),
 'rebel1100':('honda-rebel-1100','Honda Rebel 1100','Rebel 1100',2021,'Die Rebel 1100 ist der grosse Cruiser von Honda. Beliebt sind Sissybar, Gepäck und andere Spiegel.'),
 'goldwing':('honda-gold-wing','Honda Gold Wing','Gold Wing',2018,'Die Gold Wing ist der Luxus-Tourer von Honda. Oft getauscht werden Scheibe, Beleuchtung und Gepäck: Bei Licht gilt, nur mit E-Prüfzeichen.'),
}
ORDER = list(INFO)
lines, tu = [], {}
for m,c,br,n,t,a,s,v,cur,shop,url,img,info,short in P:
    if br == 'Pattern': br = 'Wemoto'
    lines.append(' '+json.dumps(dict(c=c,br=br,n=n,t=t,fit=[m],a=a,s=s,cur=cur,v=v,shop=shop,pd='09.12.2026',url=url,img=img,info=info),ensure_ascii=False)+',')
    tu.setdefault(m,[]).append(f"    ({('kennzeichenhalter' if c=='kennzeichen' else c)!r},{br!r},{(n+' ('+t+')')!r},'{cur} {v:.2f}',{s!r},{short!r},{shop!r},{url!r}),")
p='tools/parts.js'; s=io.open(p,encoding='utf-8').read()
i=s.rstrip().rfind('];')
s=s[:i]+'// Teil 48 (09.12.2026): Honda-Modelle (Motea CH)\n'+'\n'.join(lines)+'\n'+s[i:]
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
