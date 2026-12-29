"""Dense plane-sweep stereo over the 36 calibrated views. usage: mvs.py k0 k1  |  mvs.py fuse"""
import sys, numpy as np
from pathlib import Path
from PIL import Image
from scipy.ndimage import uniform_filter, map_coordinates, zoom, gaussian_filter
from views import P, pose
from crop import path
C=Path(__file__).resolve().parents[2]/'references/cache'; C.mkdir(parents=True,exist_ok=True)
wrap=lambda k:(k-1)%36+1
S=2
def img(k,c='Midnight_Cyan'):
    return np.asarray(Image.open(path(wrap(k),c)).convert('L').resize((1000,562),Image.BOX),np.float32)
f,cx,cy=P[0]/S,(P[1]+.5)/S-.5,(P[2]+.5)/S-.5
def sweep(k):
    I=img(k); m=np.argwhere(I<247); y0,x0=m.min(0)-4; y1,x1=m.max(0)+5; y0=max(y0,0);y1=min(y1,562)
    I=I[y0:y1,x0:x1]; v,u=np.mgrid[y0:y1,x0:x1].astype(np.float32)
    d=np.stack([(u-cx)/f,-(v-cy)/f,-np.ones_like(u)],-1)      # camera space, depth 1
    Rk,tk=pose(k); nb=(-1,1,-2,2); J=[img(k+j) for j in nb]
    rel=[]
    for j in nb:
        Rj,tj=pose(k+j); R=Rj@Rk.T; rel.append((R.astype(np.float32),(tj-R@tk).astype(np.float32)))
    mean=lambda a:uniform_filter(a,9,mode='nearest')
    mI=mean(I); sI=np.sqrt(np.maximum(mean(I*I)-mI*mI,0))+1.5
    c=-(Rk@np.array([0,600,0.])+tk)[2]; a=np.deg2rad(10*(k-5)); half=abs(np.cos(a))*470+abs(np.sin(a))*1130
    D=np.arange(c-half,c+half,4.,dtype=np.float32)
    best=np.full(I.shape,-2,np.float32); bi=np.zeros(I.shape,np.int32); prev=np.full(I.shape,-2,np.float32); sl=best.copy();sr=best.copy(); pend=np.zeros(I.shape,bool)
    for n,z in enumerate(D):
        s=[]
        for (R,t),Ij in zip(rel,J):
            q=d@(R.T*z)+t
            w=map_coordinates(Ij,[cy-f*q[...,1]/-q[...,2],cx+f*q[...,0]/-q[...,2]],order=1,mode='nearest',output=np.float32)
            mw=mean(w); sw=np.sqrt(np.maximum(mean(w*w)-mw*mw,0))+1.5
            s.append((mean(I*w)-mI*mw)/(sI*sw))
        t=np.maximum.reduce([(s[0]+s[2])/2,(s[1]+s[3])/2,(s[0]+s[1])/2])
        sr=np.where(pend,t,sr); u_=t>best; sl=np.where(u_,prev,sl); best=np.where(u_,t,best); bi=np.where(u_,n,bi); pend=u_; prev=t
    den=sl-2*best+sr; off=np.where(abs(den)>1e-5,.5*(sl-sr)/np.where(den==0,1,den),0).clip(-.5,.5)
    np.savez_compressed(C/f'depth_{k:02d}.npz',z=(D[bi]+off*4).astype(np.float32),s=best,sd=sI,y0=y0,x0=x0)
    print(k,I.shape,len(D),'good',round(float((best>.8).mean()),3),flush=True)
def fuse():
    M={k:np.load(C/f'depth_{k:02d}.npz') for k in range(1,37)}; M={k:{n:m[n] for n in m.files} for k,m in M.items()}
    out=[]
    for k,m in M.items():
        z,s,sd=m['z'],m['s'],m['sd']; v,u=np.mgrid[:z.shape[0],:z.shape[1]]+np.array([m['y0'],m['x0']])[:,None,None]
        ok=(s>.72)&(sd>3)
        X=np.stack([(u-cx)/f*z,-(v-cy)/f*z,-z],-1); R,t=pose(k); W=(X-t)@R
        gy=np.gradient(W,axis=0);gx=np.gradient(W,axis=1); N=np.cross(gx,-gy) ; N/=np.linalg.norm(N,axis=-1,keepdims=True)+1e-9
        cnt=np.zeros(z.shape)
        for j in (-2,-1,1,2):
            q=M[wrap(k+j)]; Rj,tj=pose(k+j); Y=W@Rj.T+tj; zz=-Y[...,2]
            uu=np.rint(cx+f*Y[...,0]/zz-q['x0']).astype(int);vv=np.rint(cy-f*Y[...,1]/zz-q['y0']).astype(int)
            g=(uu>=0)&(vv>=0)&(uu<q['z'].shape[1])&(vv<q['z'].shape[0]); e=np.full(z.shape,99.); e[g]=abs(q['z'][vv[g],uu[g]]-zz[g]); cnt+=e<4
        ok&=cnt>=2
        rgb=np.asarray(Image.open(path(k)).convert('RGB').resize((1000,562),Image.BOX))[m['y0']:m['y0']+z.shape[0],m['x0']:m['x0']+z.shape[1]]
        out.append(np.c_[W[ok],N[ok],rgb[ok],np.full(ok.sum(),k),s[ok]].astype(np.float32))
    A=np.concatenate(out); A=A[(abs(A[:,2])<480)&(A[:,1]>-3)&(A[:,1]<1300)]
    key=np.floor(A[:,:3]/1.5).astype(np.int64); h=(key[:,0]+4000)*10**8+(key[:,1]+4000)*10**4+key[:,2]+4000
    o=np.argsort(-A[:,10]); _,i=np.unique(h[o],return_index=True); B=A[o][i]
    np.savez_compressed(C/'cloud.npz',p=B[:,:3],n=B[:,3:6],rgb=B[:,6:9].astype(np.uint8),k=B[:,9].astype(np.uint8),s=B[:,10]); print('cloud',len(A),'->',len(B))
if __name__=='__main__':
    if sys.argv[1]=='fuse': fuse()
    else:
        for k in range(int(sys.argv[1]),int(sys.argv[2])+1): sweep(k)
