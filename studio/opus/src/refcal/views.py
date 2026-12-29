"""Calibrated views: load camera.json once, offer params vector, project(), ray()."""
import json, numpy as np
from pathlib import Path
import cam
_c=json.load(open(Path(__file__).with_name('camera.json')))
P=np.array([_c[k] for k in ('f','cx','cy','dist','height','pitch','roll','ax','az','phi0','step')])
P[[8,9]]=0       # fitted -0.6 mm and 0.02 degrees: the turntable is symmetric
def project(k,X): return cam.project(P,k,np.asarray(X,float))
def ray(k,uv): return cam.ray(P,k,np.asarray(uv,float))
def triangulate(obs): return cam.triangulate(P,obs)
def pose(k): return cam.rays_setup(P,k)
