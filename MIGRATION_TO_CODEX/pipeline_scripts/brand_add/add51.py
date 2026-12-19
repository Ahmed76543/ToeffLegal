import io, json, os
SP = 'C:/Users/ahmed/AppData/Local/Temp/claude/s/072953885659/scratchpad/'
P = json.load(io.open(SP + 'gen_PB.json', encoding='utf-8'))
INFO = {'g310r': ('bmw-g-310-r', 'BMW G 310 R', 'G 310 R', 2021, 'Die G 310 R ist das A2-Einsteiger-Naked-Bike von BMW. Beliebt sind kürzere Kennzeichenhalter, Blinker und Spiegel: Genau dort schaut die MFK hin.'), 'g310gs': ('bmw-g-310-gs', 'BMW G 310 GS', 'G 310 GS', 2021, 'Die G 310 GS ist die kleine A2-Reiseenduro von BMW. Oft getauscht werden Scheibe, Gepäck und Sturzbügel.'), 'f900r': ('bmw-f-900-r', 'BMW F 900 R', 'F 900 R', 2020, 'Die F 900 R ist das Mittelklasse-Naked-Bike von BMW und auch als A2-Version zu haben. Kennzeichenhalter, Blinker und Auspuff sind die häufigsten Umbauten.'), 'f900xr': ('bmw-f-900-xr', 'BMW F 900 XR', 'F 900 XR', 2020, 'Die F 900 XR ist der Adventure-Sport-Tourer von BMW. Für Touren werden oft Scheibe, Gepäck und Sitzbank getauscht.'), 'f800gs': ('bmw-f-800-gs', 'BMW F 800 GS', 'F 800 GS', 2024, 'Die neue F 800 GS gibt es seit 2024, auch als A2-Version. Oft getauscht werden Scheibe, Gepäck und Sturzbügel.'), 'f900gs': ('bmw-f-900-gs', 'BMW F 900 GS', 'F 900 GS', 2024, 'Die F 900 GS ist seit 2024 die geländestarke Mittelklasse-GS. Beliebt sind Scheibe, Gepäck und Sturzschutz.'), 'r1250gs': ('bmw-r-1250-gs', 'BMW R 1250 GS', 'R 1250 GS', 2019, 'Die R 1250 GS und GS Adventure (2019–2023) sind die meistverkauften Reiseenduros der Schweiz. Beliebt sind Scheiben, Gepäck und Sturzbügel: Eine hohe Scheibe muss eingetragen werden.'), 's1000rr': ('bmw-s-1000-rr', 'BMW S 1000 RR', 'S 1000 RR', 2019, 'Die S 1000 RR ist das Superbike von BMW. Viele Teile dafür sind reine Rennstrecken-Ware: Hier siehst du, was auf der Strasse erlaubt ist.'), 's1000r': ('bmw-s-1000-r', 'BMW S 1000 R', 'S 1000 R', 2021, 'Die S 1000 R ist das grosse Naked-Bike von BMW mit Vierzylinder. Beim Auspuff gilt: nur Anlagen mit Genehmigung für deinen Typ.'), 's1000xr': ('bmw-s-1000-xr', 'BMW S 1000 XR', 'S 1000 XR', 2020, 'Die S 1000 XR ist der sportliche Tourer mit Vierzylinder. Für lange Touren werden oft Scheibe, Gepäck und Sitzbank getauscht.'), 'r1250rt': ('bmw-r-1250-rt', 'BMW R 1250 RT / R 1300 RT', 'R 1250 RT', 2019, 'Die RT ist der Reise-Tourer von BMW, seit 2025 als R 1300 RT. Oft getauscht werden Scheibe, Sitzbank und Gepäck.'), 'rninet': ('bmw-r-ninet', 'BMW R nineT / R 12 nineT', 'R nineT', 2017, 'Die R nineT ist das Retro-Bike mit Boxermotor, seit 2024 als R 12 nineT. Umbauten im Café-Racer-Stil sind beliebt. Was davon ohne Eintrag geht, siehst du hier.'), 'r18': ('bmw-r-18', 'BMW R 18', 'R 18', 2020, 'Die R 18 ist der grosse Boxer-Cruiser von BMW. Beliebt sind Sissybar, Gepäck und andere Spiegel.'), 'k1600': ('bmw-k-1600', 'BMW K 1600 GT / GTL / B', 'K 1600', 2017, 'Die K 1600 ist der Sechszylinder-Luxus-Tourer von BMW. Oft getauscht werden Scheibe, Beleuchtung und Gepäck: Bei Licht gilt, nur mit E-Prüfzeichen.')}
ORDER = list(INFO)
lines, tu = [], {}
for m,c,br,n,t,a,s,v,cur,shop,url,img,info,short in P:
    if br == 'Pattern': br = 'Wemoto'
    lines.append(' '+json.dumps(dict(c=c,br=br,n=n,t=t,fit=[m],a=a,s=s,cur=cur,v=v,shop=shop,pd='09.12.2026',url=url,img=img,info=info),ensure_ascii=False)+',')
    tu.setdefault(m,[]).append(f"    ({('kennzeichenhalter' if c=='kennzeichen' else c)!r},{br!r},{(n+' ('+t+')')!r},'{cur} {v:.2f}',{s!r},{short!r},{shop!r},{url!r}),")
p='tools/parts.js'; s=io.open(p,encoding='utf-8').read()
i=s.rstrip().rfind('];')
s=s[:i]+'// Teil 51 (17.12.2026): BMW-Modelle (Motea CH)\n'+'\n'.join(lines)+'\n'+s[i:]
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
