"""Historische Modellerweiterung für die Prüfung im Speicher."""


def replay(s):
    NEW=[('duke790', '790 Duke (ab 2023)', '790 Duke', 'Euro 5', 'naked', 'ktm-790-duke'),
    ('duke125', '125 Duke (ab 2021)', '125 Duke', 'Euro 5', 'small', 'ktm-125-duke'),
    ('rc125', 'RC 125 (ab 2022)', 'RC 125', 'Euro 5', 'small', 'ktm-rc-125'),
    ('duke890', '890 Duke / Duke R (ab 2021)', '890 Duke', 'Euro 5', 'naked', 'ktm-890-duke'),
    ('duke990', '990 Duke (ab 2024)', '990 Duke', 'Euro 5+', 'naked', 'ktm-990-duke'),
    ('superduke', '1290 / 1390 Super Duke R (ab 2020)', 'Super Duke R', 'Euro 5', 'naked', 'ktm-super-duke-r'),
    ('smc690', '690 SMC R (ab 2019)', '690 SMC R', 'Euro 5', 'naked', 'ktm-690-smc-r'),
    ('rc390', 'RC 390 (ab 2022)', 'RC 390', 'Euro 5', 'sport', 'ktm-rc-390'),
    ('sdgt', '1290 Super Duke GT (ab 2019)', 'Super Duke GT', 'Euro 5', 'tour', 'ktm-1290-super-duke-gt'),
    ('smt890', '890 SMT (ab 2023)', '890 SMT', 'Euro 5', 'tour', 'ktm-890-smt'),
    ('adv390', '390 Adventure (ab 2020)', '390 Adventure', 'Euro 5', 'adv', 'ktm-390-adventure'),
    ('adv790', '790 Adventure (ab 2023)', '790 Adventure', 'Euro 5', 'adv', 'ktm-790-adventure'),
    ('adv1290', '1290 / 1390 Super Adventure (ab 2021)', 'Super Adventure', 'Euro 5', 'adv', 'ktm-super-adventure'),
    ('enduro690', '690 Enduro R (ab 2019)', '690 Enduro R', 'Euro 5', 'adv', 'ktm-690-enduro-r')]
    ent=''.join(f"\n {{id:'{i}',b:'KTM',n:'{n}',s:'{sh}',tg:'',e:'{e}',k:'{k}',img:'',hs:{{}}}}," for i,n,sh,e,k,_ in NEW)
    anchor="\n {id:'duke390',"
    assert s.count(anchor)==1
    s=s.replace(anchor,ent+anchor,1)
    s=s.replace("const SEO={","const SEO={"+''.join(f"{i}:'{sl}'," for i,_,_,_,_,sl in NEW),1)
    return s
