"""Turntable camera model shared by calibration, measuring and overlay tools.

Bike frame (mm): origin on the ground midway between the axles,
+x forward, +y up, +z rider's right (same convention as the web view, there in metres).
Pixel frame: 2000 x 1125 Yamaha 360-degree series, x right, y down.
"""
import numpy as np
def rays_setup(p, k):
    """p: f, cx, cy, dist, height, pitch, roll, ax, az, phi0, step.  k: frame number 1..36"""
    f,cx,cy,D,H,pitch,roll,ax,az,phi0,step = p
    a = phi0 + step*(k-5)
    c,s = np.cos(a),np.sin(a)
    # rotate bike about the vertical axis through (ax,az): right side view has camera on +z
    Ry = np.array([[c,0,s],[0,1,0],[-s,0,c]])
    cp,sp = np.cos(pitch),np.sin(pitch)
    Rp = np.array([[1,0,0],[0,cp,-sp],[0,sp,cp]])
    cr,sr = np.cos(roll),np.sin(roll)
    Rr = np.array([[cr,-sr,0],[sr,cr,0],[0,0,1]])
    R = Rr@Rp@Ry
    # camera centre in the stage frame: (0,H,D); bike point q -> Ry(q-axis)
    t = Rr@Rp@np.array([0,-H,-D]) - R@np.array([ax,0,az])
    return R,t
def project(p,k,X):
    R,t = rays_setup(p,k)
    Y = X@R.T + t
    f,cx,cy = p[:3]
    return np.stack([cx + f*Y[...,0]/-Y[...,2], cy - f*Y[...,1]/-Y[...,2]],-1), -Y[...,2]
def centre(p,k):
    R,t = rays_setup(p,k)
    return -R.T@t
def ray(p,k,uv):
    R,t = rays_setup(p,k)
    f,cx,cy = p[:3]
    uv=np.asarray(uv,float)
    d = np.stack([(uv[...,0]-cx)/f, -(uv[...,1]-cy)/f, -np.ones(uv.shape[:-1])],-1)@R
    return centre(p,k), d/np.linalg.norm(d,axis=-1,keepdims=True)
def triangulate(p,obs):
    """obs: {frame:(u,v)} -> point, rms reprojection error in px"""
    A=np.zeros((3,3));b=np.zeros(3)
    for k,uv in obs.items():
        o,d=ray(p,k,uv); M=np.eye(3)-np.outer(d,d); A+=M;b+=M@o
    X=np.linalg.solve(A,b)
    for _ in range(4):          # Gauss-Newton on pixels
        J=[];r=[]
        for k,uv in obs.items():
            q,_d=project(p,k,X); r+=list(q-np.asarray(uv,float))
            J+=[ (project(p,k,X+e)[0]-q)/1e-2 for e in np.eye(3)*1e-2 ]
        J=np.array(J).reshape(len(obs),3,2).transpose(0,2,1).reshape(-1,3)
        X=X-np.linalg.lstsq(J,np.array(r),rcond=None)[0]
    e=np.array([project(p,k,X)[0]-np.asarray(uv,float) for k,uv in obs.items()])
    return X,float(np.sqrt((e**2).sum(1).mean()))
