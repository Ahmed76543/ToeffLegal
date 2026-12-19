import io, json, os
SP = 'C:/Users/ahmed/AppData/Local/Temp/claude/s/072953885659/scratchpad/'
P = json.load(io.open(SP + 'gen_PT.json', encoding='utf-8'))
INFO = {'duke125': ('ktm-125-duke', 'KTM 125 Duke', '125 Duke', 2021, 'Die 125 Duke ist das 125er-Naked-Bike von KTM für den Führerausweis A1. Beliebt sind kürzere Kennzeichenhalter, Blinker und Spiegel: Genau dort schaut die MFK hin.'), 'rc125': ('ktm-rc-125', 'KTM RC 125', 'RC 125', 2022, 'Die RC 125 ist der 125er-Sportler von KTM und mit dem Führerausweis A1 fahrbar. Auch an der 125er gilt: Blinker, Spiegel und Auspuff brauchen ein Prüfzeichen.'), 'rc390': ('ktm-rc-390', 'KTM RC 390', 'RC 390', 2022, 'Die RC 390 ist der A2-Sportler von KTM. Beliebt sind kürzere Kennzeichenhalter, Scheiben und Hebel.'), 'adv390': ('ktm-390-adventure', 'KTM 390 Adventure', '390 Adventure', 2020, 'Die 390 Adventure ist die A2-taugliche Reiseenduro von KTM. Oft getauscht werden Scheibe, Gepäck und Sturzbügel.'), 'duke790': ('ktm-790-duke', 'KTM 790 Duke', '790 Duke', 2023, 'Die 790 Duke ist das Mittelklasse-Naked-Bike mit Zweizylinder und auch als A2-Version zu haben. Kennzeichenhalter, Blinker und Auspuff sind die häufigsten Umbauten.'), 'duke890': ('ktm-890-duke', 'KTM 890 Duke', '890 Duke', 2021, 'Die 890 Duke und 890 Duke R sind die sportlichen Mittelklasse-Naked-Bikes von KTM. Kennzeichenhalter und Blinker sind die häufigsten Umbauten.'), 'duke990': ('ktm-990-duke', 'KTM 990 Duke', '990 Duke', 2024, 'Die 990 Duke ist seit 2024 das neue Mittelklasse-Naked-Bike von KTM. Weil sie neu ist, wächst das Zubehör-Angebot erst.'), 'superduke': ('ktm-super-duke-r', 'KTM 1290/1390 Super Duke R', 'Super Duke R', 2020, 'Die Super Duke R ist das grosse Naked-Bike von KTM, seit 2024 als 1390. Beim Auspuff gilt: nur Anlagen mit Genehmigung für deinen Typ.'), 'sdgt': ('ktm-1290-super-duke-gt', 'KTM 1290 Super Duke GT', 'Super Duke GT', 2019, 'Die 1290 Super Duke GT ist der Sport-Tourer von KTM. Für lange Touren werden oft Scheibe, Gepäck und Sitzbank getauscht.'), 'smt890': ('ktm-890-smt', 'KTM 890 SMT', '890 SMT', 2023, 'Die 890 SMT ist der Supermoto-Tourer von KTM. Beliebt sind Gepäck, Scheibe und Sturzschutz.'), 'adv790': ('ktm-790-adventure', 'KTM 790 Adventure', '790 Adventure', 2023, 'Die 790 Adventure ist die Mittelklasse-Reiseenduro von KTM und auch als A2-Version zu haben. Oft getauscht werden Scheibe, Gepäck und Sturzbügel.'), 'adv1290': ('ktm-super-adventure', 'KTM 1290/1390 Super Adventure', 'Super Adventure', 2021, 'Die Super Adventure ist die grosse Reiseenduro von KTM. Beliebt sind Scheiben, Gepäck und Sturzbügel: Eine hohe Scheibe muss eingetragen werden.'), 'smc690': ('ktm-690-smc-r', 'KTM 690 SMC R', '690 SMC R', 2019, 'Die 690 SMC R ist die Einzylinder-Supermoto von KTM. Beliebt sind Kennzeichenhalter, Blinker und Auspuff: Genau dort schaut die MFK hin.'), 'enduro690': ('ktm-690-enduro-r', 'KTM 690 Enduro R', '690 Enduro R', 2019, 'Die 690 Enduro R ist die strassenzugelassene Einzylinder-Enduro von KTM. Beliebt sind Gepäck, Sturzschutz und Kennzeichenhalter.')}
ORDER = list(INFO)
lines, tu = [], {}
for m,c,br,n,t,a,s,v,cur,shop,url,img,info,short in P:
    if br == 'Pattern': br = 'Wemoto'
    lines.append(' '+json.dumps(dict(c=c,br=br,n=n,t=t,fit=[m],a=a,s=s,cur=cur,v=v,shop=shop,pd='09.12.2026',url=url,img=img,info=info),ensure_ascii=False)+',')
    tu.setdefault(m,[]).append(f"    ({('kennzeichenhalter' if c=='kennzeichen' else c)!r},{br!r},{(n+' ('+t+')')!r},'{cur} {v:.2f}',{s!r},{short!r},{shop!r},{url!r}),")
p='tools/parts.js'; s=io.open(p,encoding='utf-8').read()
i=s.rstrip().rfind('];')
s=s[:i]+'// Teil 50 (13.12.2026): KTM-Modelle (Motea CH)\n'+'\n'.join(lines)+'\n'+s[i:]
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
