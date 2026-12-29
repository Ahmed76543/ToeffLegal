import numpy as np, json
from scipy.optimize import least_squares
from cam import project
P={ # hand-read tie points
'rear_axle_R':{1:(594,765),3:(537,772),5:(524,787),8:(619,800)},
'front_axle_R':{1:(1347,823),3:(1461,808),5:(1507,797),8:(1462,773)},
'reflector_R':{1:(1273,733),3:(1375,727),5:(1422,717),8:(1399,702)},
'emblem_R':{1:(1021,417),3:(1107,416),5:(1181,415),8:(1242,414)},
'acg_R':{1:(960,729),3:(1017,729),5:(1072,731),8:(1137,727)},
'bar_R':{1:(957,277),3:(1077,276),5:(1180,275),8:(1290,274)},
'caliper_R':{1:(1284,782),3:(1377,773),5:(1418,764),8:(1387,746)},
'tip_R':{1:(492,573),3:(361,583),5:(297,595),8:(357,612)}}
names=list(P)
X0={'rear_axle_R':(-715,315,110),'front_axle_R':(715,300,90),'reflector_R':(600,420,110),'emblem_R':(240,840,170),
 'acg_R':(80,400,190),'bar_R':(230,1060,400),'caliper_R':(590,350,110),'tip_R':(-1050,600,60)}
def unpack(v):
    return v[:11],v[11:].reshape(-1,3)
def res(v):
    p,X=unpack(v); r=[]
    for n,x in zip(names,X):
        for k,uv in P[n].items(): r+=list(project(p,k,x)[0]-uv)
    r+=[ (X[1]-X[0])[0]-1430, ]          # wheelbase
    r+=[(X[0][1]-315)*.5,(X[1][1]-300)*.5,(X[0][0]+715)]
    r+=[p[6]*300,(p[1]-1000)*.02,(p[2]-562.5)*.02]
    return r
best=None
for s in (1,-1):
  for D in (4000,7000,12000):
    v0=np.r_[.69*D,1000,562,D,700,0,0,0,0,0,s*np.pi/18,np.array([X0[n] for n in names]).ravel()]
    S=np.r_[1000,100,100,1000,300,.05,.02,100,100,.05,.02,np.full(len(names)*3,50)]
    q=least_squares(res,v0,x_scale=S,loss='soft_l1',max_nfev=400)
    if best is None or q.cost<best.cost: best=q
    print(s,D,round(q.cost,2),np.round(q.x[:11],4))
p,X=unpack(best.x)
for n,x in zip(names,X): print(n,np.round(x,1))
json.dump(list(p),open('init.json','w'))
