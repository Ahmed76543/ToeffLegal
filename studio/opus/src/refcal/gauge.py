"""Place the bike frame: axles, centre plane, ground, scale 1430 mm wheelbase."""
import numpy as np, json, sys
from scipy.optimize import least_squares
from cam import triangulate, project
from PIL import Image
from crop import path
p=np.array(json.load(open('bundle.json')))
O={'RR':{1:(589.3,763),2:(552.9,769),3:(529.5,774.2),5:(524.8,787),6:(544.5,792.4)},
'RL':{22:(1456.5,792.7),23:(1477.5,787.3),24:(1483.5,780.2)},
'FR':{1:(1348.2,818.5),2:(1409.5,813.6),3:(1456.7,808),4:(1488.9,801.7),5:(1504.8,794.5),6:(1505.4,788.4)},
'FL':{22:(495,788.9),23:(496.3,795.5),24:(512.7,802.4),25:(545.2,808.6),26:(593.2,814.5)}}
# tyre silhouette edges in the rear (14) and front (32) views, tyre bottom rows
def solve(p):
    return {n:triangulate(p,o) for n,o in O.items()}
for _ in range(3):
    T=solve(p); X={n:t[0] for n,t in T.items()}
    s=1430/np.linalg.norm(((X['FR']+X['FL'])/2-(X['RR']+X['RL'])/2)[[0]])
    # scale camera gauge
    p[[3,4,7,8]]*=s; X={n:x*s for n,x in X.items()}
    r=(X['RR']+X['RL'])/2; f=(X['FR']+X['FL'])/2
    # yaw so that both axles are parallel to z on average
    d=(X['RR']-X['RL'])/np.linalg.norm(X['RR']-X['RL'])+(X['FR']-X['FL'])/np.linalg.norm(X['FR']-X['FL'])
    yaw=np.arctan2(d[0],d[2]); c,sn=np.cos(-yaw),np.sin(-yaw); R=np.array([[c,0,sn],[0,1,0],[-sn,0,c]])
    # new = R(old - o);  old frame rotated into the camera by phi -> phi0 += yaw
    mid=(r+f)/2; o=np.array([mid[0],0,0])
    ax=R@(np.array([p[7],0,p[8]])-o); p[7],p[8]=ax[0],ax[2]; p[9]+=yaw
    dy=r[1]-315; p[4]-=dy
# centre plane: tyre silhouettes are symmetric about z=0 in the rear (14) and front (32) views
def mid(fr,y):
    a=np.asarray(Image.open(path(fr)).convert('L'),float)[y,700:1300]
    e=[]
    i=np.nonzero(a<150)[0]
    for q,s in ((i.min(),-1),(i.max(),1)):     # sub-pixel crossing of grey 150
        u,v=a[q+s],a[q]; e.append(700+q+s*(150-v)/(u-v))
    return sum(e)/2
m14=np.mean([mid(14,y) for y in range(930,985,5)]); m32=np.mean([mid(32,y) for y in range(945,985,5)])
def g(u):
    q=p.copy(); q[8]+=u[0]; q[9]+=u[1]
    return [project(q,14,np.array([-1000.,150,0]))[0][0]-m14, project(q,32,np.array([1000.,150,0]))[0][0]-m32]
u=least_squares(g,[0,0],x_scale=[10,.01]).x; p[8]+=u[0]; p[9]+=u[1]; print('tyre centre columns',round(m14,2),round(m32,2),'shift mm/rad',u)
T=solve(p)
for n,(x,e) in T.items(): print(n,np.round(x,1),'rms px',round(e,2))
print(np.round(p,4)); json.dump(dict(f=p[0],cx=p[1],cy=p[2],dist=p[3],height=p[4],pitch=p[5],roll=p[6],ax=p[7],az=p[8],phi0=p[9],step=p[10]),open('camera.json','w'),indent=1)
