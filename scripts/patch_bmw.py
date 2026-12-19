"""Historische Modellerweiterung für die Prüfung im Speicher."""


def replay(s):
    NEW=[('f900r', 'F 900 R (ab 2020)', 'F 900 R', 'Euro 5', 'naked', 'bmw-f-900-r'),
    ('g310r', 'G 310 R (ab 2021)', 'G 310 R', 'Euro 5', 'naked', 'bmw-g-310-r'),
    ('s1000r', 'S 1000 R (ab 2021)', 'S 1000 R', 'Euro 5', 'naked', 'bmw-s-1000-r'),
    ('s1000rr', 'S 1000 RR (ab 2019)', 'S 1000 RR', 'Euro 5', 'sport', 'bmw-s-1000-rr'),
    ('rninet', 'R nineT / R 12 nineT (ab 2017)', 'R nineT', 'Euro 5', 'retro', 'bmw-r-ninet'),
    ('f900xr', 'F 900 XR (ab 2020)', 'F 900 XR', 'Euro 5', 'tour', 'bmw-f-900-xr'),
    ('s1000xr', 'S 1000 XR (ab 2020)', 'S 1000 XR', 'Euro 5', 'tour', 'bmw-s-1000-xr'),
    ('r1250rt', 'R 1250 RT / R 1300 RT (ab 2019)', 'R 1250 RT', 'Euro 5', 'tour', 'bmw-r-1250-rt'),
    ('k1600', 'K 1600 GT / GTL / B (ab 2017)', 'K 1600', 'Euro 5', 'tour', 'bmw-k-1600'),
    ('g310gs', 'G 310 GS (ab 2021)', 'G 310 GS', 'Euro 5', 'adv', 'bmw-g-310-gs'),
    ('f800gs', 'F 800 GS (ab 2024)', 'F 800 GS', 'Euro 5+', 'adv', 'bmw-f-800-gs'),
    ('f900gs', 'F 900 GS (ab 2024)', 'F 900 GS', 'Euro 5+', 'adv', 'bmw-f-900-gs'),
    ('r1250gs', 'R 1250 GS / Adventure (2019–2023)', 'R 1250 GS', 'Euro 5', 'adv', 'bmw-r-1250-gs'),
    ('r18', 'R 18 (ab 2020)', 'R 18', 'Euro 5', 'cruiser', 'bmw-r-18')]
    ent=''.join(f"\n {{id:'{i}',b:'BMW',n:'{n}',s:'{sh}',tg:'',e:'{e}',k:'{k}',img:'',hs:{{}}}}," for i,n,sh,e,k,_ in NEW)
    anchor="\n {id:'gs1300',"
    assert s.count(anchor)==1
    s=s.replace(anchor,ent+anchor,1)
    s=s.replace("const SEO={","const SEO={"+''.join(f"{i}:'{sl}'," for i,_,_,_,_,sl in NEW),1)
    return s
