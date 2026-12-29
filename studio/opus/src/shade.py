"""Shading normals for meshes with triangles of very different size. A large flat triangle whose corners lie on the rounded edge of the part gets tilted corner normals when
these are read at the corners: the flat face shows fan-shaped shadows, gloss shows facets. Here the true surface direction is read at three points inside every triangle and
continued to its corners, so the shading is right where the triangle is seen. numpy only, used by kit.py (master) and webmesh.py (web levels)."""
import numpy as np
W = np.array([[4, 1, 1], [1, 4, 1], [1, 1, 4]])/6.
def unit(a): return a/np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)
def fitted(V, T, true, near=14., wide=60., small=.15):
    """corner normals (triangles x 3 x 3). true(points, face normals) -> surface directions. Corners of one point are joined when they differ by less than near degrees,
    or less than wide degrees when their triangle is much smaller (the rounding takes the direction of the large face beside it): mean weighted by area"""
    P = V[T].astype(float); F = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); A = np.linalg.norm(F, axis=1)/2; F = unit(F); S = true(np.einsum('kj,njd->nkd', W, P).reshape(-1, 3), np.repeat(F, 3, 0)).reshape(-1, 3, 3)
    C = unit(2*S-S.sum(1, keepdims=True)/3); wild = (C*unit(S.sum(1))[:, None]).sum(-1) < .3; C[wild] = S[wild]
    c = T.ravel(); N = C.reshape(-1, 3); w = np.repeat(A, 3)+1e-15; M = np.zeros_like(N); free = np.lexsort((-w, c)); a, b = np.cos(np.radians(near)), np.cos(np.radians(wide))
    while len(free):          # the corner of the largest triangle first
        u, first = np.unique(c[free], return_index=True); s = free[first]; k = np.searchsorted(u, c[free]); d = (N[free]*N[s][k]).sum(1); j = (d >= a) | ((d >= b) & (w[free] < small*w[s][k])); j[first] = True
        i = free[j]; m = np.zeros((len(u), 3)); np.add.at(m, k[j], N[i]*w[i, None]); M[i] = unit(m)[k[j]]; free = free[~j]
    return M.reshape(-1, 3, 3)
