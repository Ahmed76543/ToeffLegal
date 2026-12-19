"""Historische Modellerweiterung für die Prüfung im Speicher."""


def replay(s):
    NEW=[('gsx8s','GSX-8S (ab 2023)','GSX-8S','Euro 5','naked','suzuki-gsx-8s'),
    ('gsxs125','GSX-S125 (ab 2021)','GSX-S125','Euro 5','small','suzuki-gsx-s125'),
    ('gsxr125','GSX-R125 (ab 2021)','GSX-R125','Euro 5','small','suzuki-gsx-r125'),
    ('sv650','SV650 (ab 2021)','SV650','Euro 5','naked','suzuki-sv650'),
    ('gsxs950','GSX-S950 (ab 2021)','GSX-S950','Euro 5','naked','suzuki-gsx-s950'),
    ('gsxs1000','GSX-S1000 (ab 2021)','GSX-S1000','Euro 5','naked','suzuki-gsx-s1000'),
    ('gsx8r','GSX-8R (ab 2024)','GSX-8R','Euro 5','sport','suzuki-gsx-8r'),
    ('gsxr1000','GSX-R1000 (ab 2017)','GSX-R1000','Euro 4','sport','suzuki-gsx-r1000'),
    ('hayabusa','Hayabusa (ab 2021)','Hayabusa','Euro 5','sport','suzuki-hayabusa'),
    ('katana','Katana (ab 2019)','Katana','Euro 5','retro','suzuki-katana'),
    ('gsx8t','GSX-8T / 8TT (ab 2025)','GSX-8T','Euro 5+','retro','suzuki-gsx-8t'),
    ('gsxs1000gt','GSX-S1000GT (ab 2022)','GSX-S1000GT','Euro 5','tour','suzuki-gsx-s1000gt'),
    ('vstrom650','V-Strom 650 (ab 2017)','V-Strom 650','Euro 5','adv','suzuki-v-strom-650'),
    ('vstrom800','V-Strom 800 / 800DE (ab 2023)','V-Strom 800','Euro 5','adv','suzuki-v-strom-800'),
    ('vstrom1050','V-Strom 1050 / 1050DE (ab 2020)','V-Strom 1050','Euro 5','adv','suzuki-v-strom-1050'),
    ('drz4','DR-Z4S / DR-Z4SM (ab 2025)','DR-Z4','Euro 5+','adv','suzuki-dr-z4')]
    ent=''.join(f"\n {{id:'{i}',b:'Suzuki',n:'{n}',s:'{sh}',tg:'',e:'{e}',k:'{k}',img:'',hs:{{}}}}," for i,n,sh,e,k,_ in NEW)
    anchor="\n {id:'cb125r',"
    assert s.count(anchor)==1
    s=s.replace(anchor,ent+anchor,1)
    o="Honda:['#e4002b','#fff'],"
    assert s.count(o)==1
    s=s.replace(o,o+"Suzuki:['#1d4ea3','#fff'],")
    s=s.replace("const SEO={","const SEO={"+''.join(f"{i}:'{sl}'," for i,_,_,_,_,sl in NEW),1)
    return s
