"""Historische Modellerweiterung für die Prüfung im Speicher."""


def replay(s):
    NEW=[('cb125r','CB125R (ab 2021)','CB125R','Euro 5','small','honda-cb125r'),
    ('grom','MSX125 Grom (ab 2021)','Grom','Euro 5','small','honda-msx125-grom'),
    ('monkey','Monkey 125 (ab 2018)','Monkey','Euro 5','small','honda-monkey-125'),
    ('cb500f','CB500 Hornet / CB500F (ab 2022)','CB500 Hornet','Euro 5+','naked','honda-cb500-hornet'),
    ('hornet750','CB750 Hornet (ab 2023)','CB750 Hornet','Euro 5','naked','honda-cb750-hornet'),
    ('cb1000hornet','CB1000 Hornet (ab 2025)','CB1000 Hornet','Euro 5+','naked','honda-cb1000-hornet'),
    ('cb1000r','CB1000R (ab 2021)','CB1000R','Euro 5','naked','honda-cb1000r'),
    ('cbr500r','CBR500R (ab 2022)','CBR500R','Euro 5','sport','honda-cbr500r'),
    ('cbr650r','CBR650R (ab 2021)','CBR650R','Euro 5','sport','honda-cbr650r'),
    ('cbr600rr','CBR600RR (ab 2024)','CBR600RR','Euro 5+','sport','honda-cbr600rr'),
    ('fireblade','CBR1000RR-R Fireblade (ab 2020)','Fireblade','Euro 5','sport','honda-cbr1000rr-r-fireblade'),
    ('cl500','CL500 (ab 2023)','CL500','Euro 5','retro','honda-cl500'),
    ('nt1100','NT1100 (ab 2022)','NT1100','Euro 5','tour','honda-nt1100'),
    ('goldwing','Gold Wing (ab 2018)','Gold Wing','Euro 5','tour','honda-gold-wing'),
    ('nx500','NX500 / CB500X (ab 2022)','NX500','Euro 5+','adv','honda-nx500'),
    ('transalp','XL750 Transalp (ab 2023)','Transalp','Euro 5','adv','honda-xl750-transalp'),
    ('africatwin','CRF1100L Africa Twin (ab 2020)','Africa Twin','Euro 5','adv','honda-africa-twin'),
    ('rebel500','Rebel 500 (ab 2020)','Rebel 500','Euro 5','cruiser','honda-rebel-500'),
    ('rebel1100','Rebel 1100 (ab 2021)','Rebel 1100','Euro 5','cruiser','honda-rebel-1100')]
    ent=''.join(f"\n {{id:'{i}',b:'Honda',n:'{n}',s:'{sh}',tg:'',e:'{e}',k:'{k}',img:'',hs:{{}}}}," for i,n,sh,e,k,_ in NEW)
    anchor="\n {id:'cb650r',"
    assert s.count(anchor)==1
    s=s.replace(anchor,ent+anchor,1)
    s=s.replace("const SEO={","const SEO={"+''.join(f"{i}:'{sl}'," for i,_,_,_,_,sl in NEW),1)
    return s
