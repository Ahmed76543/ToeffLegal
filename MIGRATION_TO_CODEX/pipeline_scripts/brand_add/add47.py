import io, json, os
SP = 'C:/Users/ahmed/AppData/Local/Temp/claude/s/072953885659/scratchpad/'
P = json.load(io.open(SP + 'gen_PK.json', encoding='utf-8'))
INFO = {  # slug, name, m, jahr, intro
 'ninja125':('kawasaki-ninja-125','Kawasaki Ninja 125','Ninja 125',2019,'Die Ninja 125 ist der Einstiegs-Sportler für den Führerausweis A1. Beliebt sind kürzere Kennzeichenhalter, andere Blinker und Spiegel: Genau dort schaut die MFK hin.'),
 'z125':('kawasaki-z125','Kawasaki Z125','Z125',2019,'Die Z125 ist das 125er-Naked-Bike von Kawasaki und mit dem Führerausweis A1 fahrbar. Auch an der 125er gilt: Blinker, Spiegel und Auspuff brauchen ein Prüfzeichen.'),
 'ninja500':('kawasaki-ninja-500','Kawasaki Ninja 500','Ninja 500',2024,'Die Ninja 500 hat 2024 die Ninja 400 abgelöst und ist ein beliebter A2-Sportler. Weil sie neu ist, wächst das Zubehör-Angebot erst.'),
 'z500':('kawasaki-z500','Kawasaki Z500','Z500',2024,'Die Z500 ist seit 2024 das A2-Naked-Bike von Kawasaki und Nachfolgerin der Z400.'),
 'elim500':('kawasaki-eliminator-500','Kawasaki Eliminator 500','Eliminator 500',2024,'Die Eliminator 500 ist der A2-Cruiser von Kawasaki. Beliebt sind Sissybar, Gepäck und andere Spiegel.'),
 'ninja650':('kawasaki-ninja-650','Kawasaki Ninja 650','Ninja 650',2020,'Die Ninja 650 ist der Sport-Allrounder mit Zweizylinder und auch als A2-Version zu haben.'),
 'z650':('kawasaki-z650','Kawasaki Z650','Z650',2020,'Die Z650 ist ein beliebtes A2-Naked-Bike. Kennzeichenhalter, Blinker und Auspuff sind die häufigsten Umbauten.'),
 'z650rs':('kawasaki-z650rs','Kawasaki Z650RS','Z650RS',2022,'Die Z650RS ist die Retro-Version der Z650. Umbauten im Klassik-Stil sind beliebt. Was davon ohne Eintrag geht, siehst du hier.'),
 'versys650':('kawasaki-versys-650','Kawasaki Versys 650','Versys 650',2022,'Die Versys 650 ist der Allround-Tourer mit Zweizylinder. Oft getauscht werden Scheibe, Gepäck und Sturzbügel.'),
 'z900rs':('kawasaki-z900rs','Kawasaki Z900RS','Z900RS',2018,'Die Z900RS ist das Retro-Bike mit dem Vierzylinder der Z900. Beim Auspuff gilt: nur Anlagen mit Genehmigung für deinen Typ.'),
 'zx4rr':('kawasaki-ninja-zx-4rr','Kawasaki Ninja ZX-4RR','Ninja ZX-4RR',2023,'Die Ninja ZX-4RR ist der Vierzylinder-Sportler mit 399 cm³. Viele Teile dafür sind Rennstrecken-Ware: Hier siehst du, was auf der Strasse erlaubt ist.'),
 'zx6r':('kawasaki-ninja-zx-6r','Kawasaki Ninja ZX-6R','Ninja ZX-6R',2019,'Die Ninja ZX-6R mit 636 cm³ ist der Mittelklasse-Supersportler von Kawasaki. Kennzeichenhalter und Blinker sind die häufigsten Umbauten.'),
 'zx10r':('kawasaki-ninja-zx-10r','Kawasaki Ninja ZX-10R','Ninja ZX-10R',2021,'Die Ninja ZX-10R ist das Superbike von Kawasaki. Viele Teile dafür sind reine Rennstrecken-Ware: Hier siehst du, was auf der Strasse erlaubt ist.'),
 'ninja1000sx':('kawasaki-ninja-1000sx','Kawasaki Ninja 1000SX','Ninja 1000SX',2020,'Die Ninja 1000SX (ab 2025 Ninja 1100SX) ist der Sport-Tourer mit Vierzylinder. Für lange Touren werden oft Scheibe, Gepäck und Sitzbank getauscht.'),
 'zh2':('kawasaki-z-h2','Kawasaki Z H2','Z H2',2020,'Die Z H2 ist das Naked Bike mit Kompressor-Motor. Beim Auspuff gilt: nur Anlagen mit Genehmigung für deinen Typ.'),
 'versys1000':('kawasaki-versys-1000','Kawasaki Versys 1000','Versys 1000',2019,'Die Versys 1000 (ab 2025 Versys 1100) ist der grosse Reise-Tourer von Kawasaki. Beliebt sind höhere Scheiben und Gepäcksysteme: Eine hohe Scheibe muss eingetragen werden.'),
 'w800':('kawasaki-w800','Kawasaki W800','W800',2019,'Die W800 ist der klassische Zweizylinder im Stil der 60er-Jahre. Umbauten im Café-Racer-Stil sind beliebt. Was davon ohne Eintrag geht, siehst du hier.'),
 'vulcans':('kawasaki-vulcan-s','Kawasaki Vulcan S','Vulcan S',2015,'Die Vulcan S ist der A2-taugliche Cruiser mit 649 cm³. Beliebt sind Sissybar, Gepäck und andere Spiegel.'),
}
ORDER = list(INFO)
lines, tu = [], {}
for m,c,br,n,t,a,s,v,cur,shop,url,img,info,short in P:
    if br == 'Pattern': br = 'Wemoto'
    lines.append(' '+json.dumps(dict(c=c,br=br,n=n,t=t,fit=[m],a=a,s=s,cur=cur,v=v,shop=shop,pd='09.12.2026',url=url,img=img,info=info),ensure_ascii=False)+',')
    tu.setdefault(m,[]).append(f"    ({('kennzeichenhalter' if c=='kennzeichen' else c)!r},{br!r},{(n+' ('+t+')')!r},'{cur} {v:.2f}',{s!r},{short!r},{shop!r},{url!r}),")
p='tools/parts.js'; s=io.open(p,encoding='utf-8').read()
i=s.rstrip().rfind('];')
s=s[:i]+'// Teil 47 (09.12.2026): Kawasaki-Modelle (Motea CH)\n'+'\n'.join(lines)+'\n'+s[i:]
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
