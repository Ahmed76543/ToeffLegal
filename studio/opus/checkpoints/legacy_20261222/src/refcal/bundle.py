"""Refine the turntable camera with automatically tracked features (numpy/scipy only)."""
import numpy as np, json, sys
from pathlib import Path
from PIL import Image
from scipy.ndimage import gaussian_filter, maximum_filter, map_coordinates
from scipy.optimize import least_squares
from cam import project, ray
REF=Path(__file__).resolve().parents[2]/'references/yamaha_press'
rng=np.random.default_rng(3)
def load(k,c='Midnight_Cyan'):
    return np.asarray(Image.open(REF/f'2024-Yamaha-MT09-EU-{c}-360-Degrees-{k:03d}-03.jpg').convert('L'),float)
G={k:gaussian_filter(load(k),.7) for k in range(1,37)}
def corners(g,n=260):
    a=gaussian_filter(g,1);ix=np.gradient(a,axis=1);iy=np.gradient(a,axis=0)
    A=gaussian_filter(ix*ix,2);B=gaussian_filter(iy*iy,2);C=gaussian_filter(ix*iy,2)
    h=(A*B-C*C)/(A+B+1e-3); m=(h==maximum_filter(h,15))
    m[:20]=m[-20:]=0;m[:,:20]=m[:,-20:]=0
    y,x=np.nonzero(m);o=np.argsort(-h[y,x])[:n]
    return np.stack([x[o],y[o]],1).astype(float)
W=5; gy,gx=np.mgrid[-W:W+1,-W:W+1]; OFF=np.stack([gx.ravel(),gy.ravel()],1)
def patch(k,uv):
    q=uv[...,None,:]+OFF
    v=map_coordinates(G[k],[q[...,1],q[...,0]],order=1,mode='nearest')
    v=v-v.mean(-1,keepdims=True); return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-6)
wrap=lambda k:(k-1)%36+1
def unstep(p,k,j):  # keep continuous angle over the wrap
    return k+j
def refine(k,uv,T,r=3):
    # sub-pixel translation search of template T around uv in frame k
    d=np.arange(-r,r+1); dy,dx=np.meshgrid(d,d,indexing='ij')
    q=uv[:,None]+np.stack([dx.ravel(),dy.ravel()],1)[None]
    s=(patch(wrap(k),q)*T[:,None]).sum(-1).reshape(len(uv),2*r+1,2*r+1)
    m=s.reshape(len(uv),-1).argmax(1); iy,ix=np.unravel_index(m,s.shape[1:]); n=np.arange(len(uv))
    ok=(iy>0)&(iy<2*r)&(ix>0)&(ix<2*r); iy=iy.clip(1,2*r-1);ix=ix.clip(1,2*r-1)
    c=s[n,iy,ix]
    def sub(a,b): den=a-2*c+b; return np.where(abs(den)>1e-9,.5*(a-b)/np.where(den==0,1,den),0).clip(-.6,.6)
    ox=sub(s[n,iy,ix-1],s[n,iy,ix+1]);oy=sub(s[n,iy-1,ix],s[n,iy+1,ix])
    return uv+np.stack([ix-r+ox,iy-r+oy],1),c,ok
def midpoint(p,obs):   # obs (N,V,2), frames list ks (N,V)
    uv,ks,w=obs; N,V=uv.shape[:2]; A=np.zeros((N,3,3));b=np.zeros((N,3))
    for k in np.unique(ks):
        i,j=np.nonzero(ks==k); o,d=ray(p,k,uv[i,j]); M=(np.eye(3)-d[:,:,None]*d[:,None])*w[i,j,None,None]
        np.add.at(A,i,M); np.add.at(b,i,M@o)
    return np.linalg.solve(A,b[...,None])[...,0]
def reproj(p,X,obs):
    uv,ks,w=obs; r=np.zeros_like(uv)
    for k in np.unique(ks):
        i,j=np.nonzero(ks==k); r[i,j]=(project(p,k,X[i])[0]-uv[i,j])*w[i,j,None]
    return r
def collect(p,thr=.88,ncc2=4):
    UV=[];KS=[];WW=[]
    for k in range(1,37):
        c=corners(G[k]); T=patch(k,c); o,d=ray(p,k,c)
        # depth sweep: distance along the ray covering the bike's box
        s0=-(o@d.T) if 0 else None
        base=np.linalg.norm(o-np.array([0,600,0])); S=base+np.linspace(-1150,1150,385)
        P3=o+d[:,None]*S[None,:,None]
        inside=(abs(P3[...,0])<1130)&(abs(P3[...,2])<480)&(P3[...,1]>-5)&(P3[...,1]<1300)
        sc=np.zeros(P3.shape[:2])
        for j in (-1,1):
            q=project(p,k+j,P3)[0]; sc+=(patch(wrap(k+j),q)*T[:,None]).sum(-1)
        sc=np.where(inside,sc/2,-1); b=sc.argmax(1); n=np.arange(len(c)); best=sc[n,b]
        # uniqueness
        far=abs(np.arange(385)[None]-b[:,None])>8; second=np.where(far,sc,-1).max(1)
        good=(best>.80)&(best-second>.04)
        X=P3[n,b][good]; T=T[good]; c=c[good]
        uv=[c];ks=[np.full(len(c),k)];w=[np.ones(len(c))]
        for j in (-1,1,-2,2,-3,3)[:ncc2]:
            q,s,ok=refine(k+j,project(p,k+j,X)[0],T); uv.append(q);ks.append(np.full(len(c),k+j));w.append((ok&(s>thr))*1.)
        uv=np.stack(uv,1);ks=np.stack(ks,1);w=np.stack(w,1); g=w.sum(1)>=4
        UV.append(uv[g]);KS.append(ks[g]);WW.append(w[g])
    return np.concatenate(UV),np.concatenate(KS),np.concatenate(WW)
p=np.array(json.load(open('init.json'))); p[[0,1,2,5,6,10]]=6655,1000,562.5,.0402,0,np.pi/18
SC=np.r_[1000,30,30,1000,300,.02,.01,50,50,.02,.005]
for it in range(1,4):
    obs=collect(p); n0=len(obs[0])
    for _ in range(3):
        def f(v): return reproj(v,midpoint(v,obs),obs).ravel()
        # gauge (bike frame choice): D,H,ax,az,phi0 stay fixed here, gauge.py sets them from the wheels
        FREE=[0,5] if it<3 else [0,2,5,10]   # level CG camera: centre of image, no roll, exact 10-degree steps; last pass checks that
        def full(u): v=p.copy(); v[FREE]=u; return v
        q=least_squares(lambda u:f(full(u)),p[FREE],x_scale=SC[FREE],loss='soft_l1',f_scale=.5)
        p=full(q.x); r=np.linalg.norm(f(p).reshape(obs[0].shape),axis=-1)
        bad=r.max(1)>max(1.2,3*np.median(r.max(1))); obs=tuple(a[~bad] for a in obs)
    r=np.linalg.norm(f(p).reshape(obs[0].shape),axis=-1)
    print(it,'tracks',n0,'->',len(obs[0]),'rms px',round(float(np.sqrt((r**2).sum()/obs[2].sum())),3),np.round(p,5),flush=True)
    if it==2: p3=p.copy(); X=midpoint(p,obs); keep=obs
np.savez('tracks.npz',X=X,uv=keep[0],ks=keep[1],w=keep[2])
json.dump(list(p3),open('bundle.json','w'))
