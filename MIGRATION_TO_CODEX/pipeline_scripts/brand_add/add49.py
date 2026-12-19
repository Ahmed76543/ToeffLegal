import io, json, os
SP = 'C:/Users/ahmed/AppData/Local/Temp/claude/s/072953885659/scratchpad/'
P = json.load(io.open(SP + 'gen_PS.json', encoding='utf-8'))
INFO = {  # slug, name, m, jahr, intro
 'gsxs125':('suzuki-gsx-s125','Suzuki GSX-S125','GSX-S125',2021,'Die GSX-S125 ist das 125er-Naked-Bike von Suzuki für den Führerausweis A1. Beliebt sind kürzere Kennzeichenhalter, Blinker und Spiegel: Genau dort schaut die MFK hin.'),
 'gsxr125':('suzuki-gsx-r125','Suzuki GSX-R125','GSX-R125',2021,'Die GSX-R125 ist der 125er-Sportler von Suzuki und mit dem Führerausweis A1 fahrbar. Auch an der 125er gilt: Blinker, Spiegel und Auspuff brauchen ein Prüfzeichen.'),
 'sv650':('suzuki-sv650','Suzuki SV650','SV650',2021,'Die SV650 ist der Klassiker mit V2-Motor und auch als A2-Version zu haben. Kennzeichenhalter, Blinker und Auspuff sind die häufigsten Umbauten.'),
 'gsx8s':('suzuki-gsx-8s','Suzuki GSX-8S','GSX-8S',2023,'Die GSX-8S ist das Mittelklasse-Naked-Bike mit dem neuen 800er-Zweizylinder. Kennzeichenhalter, Blinker und Scheibe sind die häufigsten Umbauten.'),
 'gsxs950':('suzuki-gsx-s950','Suzuki GSX-S950','GSX-S950',2021,'Die GSX-S950 ist die A2-taugliche Version der GSX-S1000 mit Vierzylinder. Kennzeichenhalter und Blinker sind die häufigsten Umbauten.'),
 'gsxs1000':('suzuki-gsx-s1000','Suzuki GSX-S1000','GSX-S1000',2021,'Die GSX-S1000 ist das grosse Naked-Bike mit Vierzylinder. Beim Auspuff gilt: nur Anlagen mit Genehmigung für deinen Typ.'),
 'katana':('suzuki-katana','Suzuki Katana','Katana',2019,'Die Katana ist die Neuauflage des Kult-Motorrads aus den 80ern. Beliebt sind Kennzeichenhalter, Blinker und Spiegel.'),
 'gsx8t':('suzuki-gsx-8t','Suzuki GSX-8T / GSX-8TT','GSX-8T',2025,'Die GSX-8T und GSX-8TT sind seit 2025 die Retro-Modelle auf Basis der GSX-8S. Weil sie neu sind, wächst das Zubehör-Angebot erst.'),
 'gsx8r':('suzuki-gsx-8r','Suzuki GSX-8R','GSX-8R',2024,'Die GSX-8R ist der Sport-Allrounder mit Vollverkleidung auf Basis der GSX-8S. Beliebt sind kürzere Kennzeichenhalter, Scheiben und Hebel.'),
 'gsxr1000':('suzuki-gsx-r1000','Suzuki GSX-R1000','GSX-R1000',2017,'Die GSX-R1000 ist das Superbike von Suzuki. Viele Teile dafür sind reine Rennstrecken-Ware: Hier siehst du, was auf der Strasse erlaubt ist.'),
 'hayabusa':('suzuki-hayabusa','Suzuki Hayabusa','Hayabusa',2021,'Die Hayabusa ist der legendäre Hypersportler von Suzuki. Kennzeichenhalter, Blinker und Scheibe sind die häufigsten Umbauten.'),
 'gsxs1000gt':('suzuki-gsx-s1000gt','Suzuki GSX-S1000GT','GSX-S1000GT',2022,'Die GSX-S1000GT ist der Sport-Tourer mit Vierzylinder. Für lange Touren werden oft Scheibe, Gepäck und Sitzbank getauscht.'),
 'vstrom650':('suzuki-v-strom-650','Suzuki V-Strom 650','V-Strom 650',2017,'Die V-Strom 650 ist die bewährte Reiseenduro mit V2-Motor. Oft getauscht werden Scheibe, Gepäck und Sturzbügel.'),
 'vstrom800':('suzuki-v-strom-800','Suzuki V-Strom 800 / 800DE','V-Strom 800',2023,'Die V-Strom 800 und 800DE sind die Mittelklasse-Reiseenduros von Suzuki. Beliebt sind höhere Scheiben, Gepäck und Sturzbügel: Eine hohe Scheibe muss eingetragen werden.'),
 'vstrom1050':('suzuki-v-strom-1050','Suzuki V-Strom 1050 / 1050DE','V-Strom 1050',2020,'Die V-Strom 1050 ist die grosse Reiseenduro von Suzuki. Beliebt sind Scheiben, Gepäck und Sturzbügel: Eine hohe Scheibe muss eingetragen werden.'),
 'drz4':('suzuki-dr-z4','Suzuki DR-Z4S / DR-Z4SM','DR-Z4S / DR-Z4SM',2025,'Die DR-Z4S und die Supermoto DR-Z4SM sind seit 2025 die neuen Einzylinder von Suzuki. Weil sie neu sind, wächst das Zubehör-Angebot erst.'),
}
ORDER = list(INFO)
lines, tu = [], {}
for m,c,br,n,t,a,s,v,cur,shop,url,img,info,short in P:
    if br == 'Pattern': br = 'Wemoto'
    lines.append(' '+json.dumps(dict(c=c,br=br,n=n,t=t,fit=[m],a=a,s=s,cur=cur,v=v,shop=shop,pd='09.12.2026',url=url,img=img,info=info),ensure_ascii=False)+',')
    tu.setdefault(m,[]).append(f"    ({('kennzeichenhalter' if c=='kennzeichen' else c)!r},{br!r},{(n+' ('+t+')')!r},'{cur} {v:.2f}',{s!r},{short!r},{shop!r},{url!r}),")
p='tools/parts.js'; s=io.open(p,encoding='utf-8').read()
i=s.rstrip().rfind('];')
s=s[:i]+'// Teil 49 (13.12.2026): Suzuki-Modelle (Motea CH)\n'+'\n'.join(lines)+'\n'+s[i:]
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
