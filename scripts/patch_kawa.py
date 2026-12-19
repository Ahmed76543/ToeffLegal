"""Historische Modellerweiterung für die Prüfung im Speicher."""


def replay(s):
    NEW=[('ninja125','Ninja 125 (ab 2019)','Ninja 125','Euro 5','small','kawasaki-ninja-125'),
    ('z125','Z125 (ab 2019)','Z125','Euro 5','small','kawasaki-z125'),
    ('z500','Z500 (ab 2024)','Z500','Euro 5+','naked','kawasaki-z500'),
    ('z650','Z650 (ab 2020)','Z650','Euro 5','naked','kawasaki-z650'),
    ('zh2','Z H2 (ab 2020)','Z H2','Euro 5','naked','kawasaki-z-h2'),
    ('ninja500','Ninja 500 (ab 2024)','Ninja 500','Euro 5+','sport','kawasaki-ninja-500'),
    ('ninja650','Ninja 650 (ab 2020)','Ninja 650','Euro 5','sport','kawasaki-ninja-650'),
    ('zx4rr','Ninja ZX-4RR (ab 2023)','ZX-4RR','Euro 5','sport','kawasaki-ninja-zx-4rr'),
    ('zx6r','Ninja ZX-6R (ab 2019)','ZX-6R','Euro 5','sport','kawasaki-ninja-zx-6r'),
    ('zx10r','Ninja ZX-10R (ab 2021)','ZX-10R','Euro 5','sport','kawasaki-ninja-zx-10r'),
    ('z650rs','Z650RS (ab 2022)','Z650RS','Euro 5','retro','kawasaki-z650rs'),
    ('z900rs','Z900RS (ab 2018)','Z900RS','Euro 5','retro','kawasaki-z900rs'),
    ('w800','W800 (ab 2019)','W800','Euro 5','retro','kawasaki-w800'),
    ('versys650','Versys 650 (ab 2022)','Versys 650','Euro 5','tour','kawasaki-versys-650'),
    ('ninja1000sx','Ninja 1000SX / 1100SX (ab 2020)','Ninja 1000SX','Euro 5','tour','kawasaki-ninja-1000sx'),
    ('versys1000','Versys 1000 / 1100 (ab 2019)','Versys 1000','Euro 5','tour','kawasaki-versys-1000'),
    ('elim500','Eliminator 500 (ab 2024)','Eliminator','Euro 5+','cruiser','kawasaki-eliminator-500'),
    ('vulcans','Vulcan S (ab 2015)','Vulcan S','Euro 5','cruiser','kawasaki-vulcan-s')]
    ent=''.join(f"\n {{id:'{i}',b:'Kawasaki',n:'{n}',s:'{sh}',tg:'',e:'{e}',k:'{k}',img:'',hs:{{}}}}," for i,n,sh,e,k,_ in NEW)
    anchor="\n {id:'z900',"
    assert s.count(anchor)==1
    s=s.replace(anchor,ent+anchor,1)
    o="adv:'Adventure / Reiseenduro'};"
    assert s.count(o)==1
    s=s.replace(o,"adv:'Adventure / Reiseenduro',cruiser:'Cruiser'};")
    s=s.replace("const SEO={","const SEO={"+''.join(f"{i}:'{sl}'," for i,_,_,_,_,sl in NEW),1)
    s=s.replace("MODELS.find(m=>m.b===b.dataset.b)","(MODELS.find(m=>m.b===b.dataset.b&&m.img)||MODELS.find(m=>m.b===b.dataset.b))",1)
    return s
