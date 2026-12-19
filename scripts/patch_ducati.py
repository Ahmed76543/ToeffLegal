"""Historische Modellerweiterung für die Prüfung im Speicher."""


def replay(s):
    NEW=[('sfv2', 'Streetfighter V2 (ab 2022)', 'Streetfighter V2', 'Euro 5', 'naked', 'ducati-streetfighter-v2'),
    ('sfv4', 'Streetfighter V4 (ab 2020)', 'Streetfighter V4', 'Euro 5', 'naked', 'ducati-streetfighter-v4'),
    ('hyper950', 'Hypermotard 950 (ab 2019)', 'Hypermotard 950', 'Euro 5', 'naked', 'ducati-hypermotard-950'),
    ('hyper698', 'Hypermotard 698 Mono (ab 2024)', 'Hypermotard 698', 'Euro 5+', 'naked', 'ducati-hypermotard-698'),
    ('paniv2', 'Panigale V2 (ab 2020)', 'Panigale V2', 'Euro 5', 'sport', 'ducati-panigale-v2'),
    ('paniv4', 'Panigale V4 (ab 2018)', 'Panigale V4', 'Euro 5', 'sport', 'ducati-panigale-v4'),
    ('supersport', 'SuperSport 950 (ab 2021)', 'SuperSport 950', 'Euro 5', 'sport', 'ducati-supersport-950'),
    ('scrambler', 'Scrambler 800 (ab 2015)', 'Scrambler', 'Euro 5', 'retro', 'ducati-scrambler-800'),
    ('mtsv2', 'Multistrada V2 / 950 (ab 2019)', 'Multistrada V2', 'Euro 5', 'adv', 'ducati-multistrada-v2'),
    ('mtsv4', 'Multistrada V4 (ab 2021)', 'Multistrada V4', 'Euro 5', 'adv', 'ducati-multistrada-v4'),
    ('desertx', 'DesertX (ab 2022)', 'DesertX', 'Euro 5', 'adv', 'ducati-desertx'),
    ('diavel', 'Diavel V4 / Diavel 1260 (ab 2019)', 'Diavel', 'Euro 5', 'cruiser', 'ducati-diavel'),
    ('xdiavel', 'XDiavel (ab 2016)', 'XDiavel', 'Euro 5', 'cruiser', 'ducati-xdiavel')]
    ent=''.join(f"\n {{id:'{i}',b:'Ducati',n:'{n}',s:'{sh}',tg:'',e:'{e}',k:'{k}',img:'',hs:{{}}}}," for i,n,sh,e,k,_ in NEW)
    anchor="\n {id:'monster',"
    assert s.count(anchor)==1
    s=s.replace(anchor,ent+anchor,1)
    s=s.replace("const SEO={","const SEO={"+''.join(f"{i}:'{sl}'," for i,_,_,_,_,sl in NEW),1)
    return s
