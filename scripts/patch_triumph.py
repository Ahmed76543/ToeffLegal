"""Historische Modellerweiterung für die Prüfung im Speicher."""


def replay(s):
    NEW=[('speedtriple', 'Speed Triple 1200 RS / RR (ab 2021)', 'Speed Triple 1200', 'Euro 5', 'naked', 'triumph-speed-triple-1200'),
    ('daytona660', 'Daytona 660 (ab 2024)', 'Daytona 660', 'Euro 5+', 'sport', 'triumph-daytona-660'),
    ('speed400', 'Speed 400 (ab 2024)', 'Speed 400', 'Euro 5+', 'retro', 'triumph-speed-400'),
    ('scrambler400', 'Scrambler 400 X (ab 2024)', 'Scrambler 400 X', 'Euro 5+', 'retro', 'triumph-scrambler-400-x'),
    ('speedtwin900', 'Speed Twin 900 / Street Twin (ab 2019)', 'Speed Twin 900', 'Euro 5', 'retro', 'triumph-speed-twin-900'),
    ('speedtwin1200', 'Speed Twin 1200 (ab 2019)', 'Speed Twin 1200', 'Euro 5', 'retro', 'triumph-speed-twin-1200'),
    ('bonneville', 'Bonneville T100 / T120 (ab 2017)', 'Bonneville', 'Euro 5', 'retro', 'triumph-bonneville'),
    ('scrambler1200', 'Scrambler 900 / 1200 (ab 2019)', 'Scrambler 1200', 'Euro 5', 'retro', 'triumph-scrambler-1200'),
    ('tigersport660', 'Tiger Sport 660 (ab 2022)', 'Tiger Sport 660', 'Euro 5', 'tour', 'triumph-tiger-sport-660'),
    ('tigersport800', 'Tiger Sport 800 (ab 2025)', 'Tiger Sport 800', 'Euro 5+', 'tour', 'triumph-tiger-sport-800'),
    ('tiger900', 'Tiger 900 (ab 2020)', 'Tiger 900', 'Euro 5', 'adv', 'triumph-tiger-900'),
    ('tiger1200', 'Tiger 1200 (ab 2022)', 'Tiger 1200', 'Euro 5', 'adv', 'triumph-tiger-1200'),
    ('bobber', 'Bonneville Bobber (ab 2017)', 'Bobber', 'Euro 5', 'cruiser', 'triumph-bonneville-bobber'),
    ('rocket3', 'Rocket 3 (ab 2019)', 'Rocket 3', 'Euro 5', 'cruiser', 'triumph-rocket-3')]
    ent=''.join(f"\n {{id:'{i}',b:'Triumph',n:'{n}',s:'{sh}',tg:'',e:'{e}',k:'{k}',img:'',hs:{{}}}}," for i,n,sh,e,k,_ in NEW)
    anchor="\n {id:'trident',"
    assert s.count(anchor)==1
    s=s.replace(anchor,ent+anchor,1)
    s=s.replace("const SEO={","const SEO={"+''.join(f"{i}:'{sl}'," for i,_,_,_,_,sl in NEW),1)
    return s
