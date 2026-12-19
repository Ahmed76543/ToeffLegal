import io, json, os
SP = 'C:/Users/ahmed/AppData/Local/Temp/claude/s/072953885659/scratchpad/'
P = json.load(io.open(SP + 'gen_PD.json', encoding='utf-8'))
INFO = {'scrambler': ('ducati-scrambler-800', 'Ducati Scrambler 800', 'Scrambler', 2015, 'Der Scrambler 800 (Icon, Full Throttle, Nightshift) ist das A2-taugliche Retro-Bike von Ducati. Umbauten im Scrambler-Stil sind beliebt. Was davon ohne Eintrag geht, siehst du hier.'), 'sfv2': ('ducati-streetfighter-v2', 'Ducati Streetfighter V2', 'Streetfighter V2', 2022, 'Die Streetfighter V2 ist das Zweizylinder-Naked-Bike auf Basis der Panigale V2. Kennzeichenhalter, Blinker und Spiegel sind die häufigsten Umbauten.'), 'sfv4': ('ducati-streetfighter-v4', 'Ducati Streetfighter V4', 'Streetfighter V4', 2020, 'Die Streetfighter V4 ist das Hyper-Naked-Bike von Ducati. Beim Auspuff gilt: nur Anlagen mit Genehmigung für deinen Typ.'), 'paniv2': ('ducati-panigale-v2', 'Ducati Panigale V2', 'Panigale V2', 2020, 'Die Panigale V2 ist der Zweizylinder-Supersportler von Ducati. Viele Teile dafür sind reine Rennstrecken-Ware: Hier siehst du, was auf der Strasse erlaubt ist.'), 'paniv4': ('ducati-panigale-v4', 'Ducati Panigale V4', 'Panigale V4', 2018, 'Die Panigale V4 ist das Superbike von Ducati. Viele Teile dafür sind reine Rennstrecken-Ware: Hier siehst du, was auf der Strasse erlaubt ist.'), 'supersport': ('ducati-supersport-950', 'Ducati SuperSport 950', 'SuperSport 950', 2021, 'Die SuperSport 950 ist der alltagstaugliche Sportler von Ducati. Beliebt sind Kennzeichenhalter, Scheibe und Gepäck.'), 'mtsv2': ('ducati-multistrada-v2', 'Ducati Multistrada V2 / 950', 'Multistrada V2', 2019, 'Die Multistrada V2 (bis 2021 Multistrada 950) ist der Mittelklasse-Reisetourer von Ducati. Oft getauscht werden Scheibe, Gepäck und Sturzbügel.'), 'mtsv4': ('ducati-multistrada-v4', 'Ducati Multistrada V4', 'Multistrada V4', 2021, 'Die Multistrada V4 ist der grosse Reisetourer mit V4-Motor. Beliebt sind Scheiben, Gepäck und Sturzbügel: Eine hohe Scheibe muss eingetragen werden.'), 'desertx': ('ducati-desertx', 'Ducati DesertX', 'DesertX', 2022, 'Die DesertX ist die geländestarke Reiseenduro von Ducati. Beliebt sind Gepäck, Sturzschutz und Scheiben.'), 'diavel': ('ducati-diavel', 'Ducati Diavel V4 / Diavel 1260', 'Diavel', 2019, 'Die Diavel ist der Power-Cruiser von Ducati, seit 2023 mit V4. Kennzeichenhalter, Blinker und Spiegel sind die häufigsten Umbauten.'), 'xdiavel': ('ducati-xdiavel', 'Ducati XDiavel', 'XDiavel', 2016, 'Die XDiavel ist der Cruiser von Ducati mit vorverlegten Fussrasten. Beliebt sind Sissybar, Gepäck und andere Spiegel.'), 'hyper950': ('ducati-hypermotard-950', 'Ducati Hypermotard 950', 'Hypermotard 950', 2019, 'Die Hypermotard 950 ist die Zweizylinder-Supermoto von Ducati. Kennzeichenhalter, Blinker und Auspuff sind die häufigsten Umbauten.'), 'hyper698': ('ducati-hypermotard-698', 'Ducati Hypermotard 698 Mono', 'Hypermotard 698', 2024, 'Die Hypermotard 698 Mono ist seit 2024 die Einzylinder-Supermoto von Ducati. Weil sie neu ist, wächst das Zubehör-Angebot erst.')}
ORDER = list(INFO)
lines, tu = [], {}
for m,c,br,n,t,a,s,v,cur,shop,url,img,info,short in P:
    if br == 'Pattern': br = 'Wemoto'
    lines.append(' '+json.dumps(dict(c=c,br=br,n=n,t=t,fit=[m],a=a,s=s,cur=cur,v=v,shop=shop,pd='09.12.2026',url=url,img=img,info=info),ensure_ascii=False)+',')
    tu.setdefault(m,[]).append(f"    ({('kennzeichenhalter' if c=='kennzeichen' else c)!r},{br!r},{(n+' ('+t+')')!r},'{cur} {v:.2f}',{s!r},{short!r},{shop!r},{url!r}),")
p='tools/parts.js'; s=io.open(p,encoding='utf-8').read()
i=s.rstrip().rfind('];')
s=s[:i]+'// Teil 52 (17.12.2026): Ducati-Modelle (Motea CH)\n'+'\n'.join(lines)+'\n'+s[i:]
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
