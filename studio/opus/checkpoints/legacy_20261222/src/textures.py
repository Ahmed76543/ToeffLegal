"""Seamless surface maps, computed with numpy/scipy only (no photos, no third-party textures).

  python src/textures.py [name ...] [--sheet preview.png]      default: all maps into ../textures/

Per surface: <name>_height.png (16 bit), _normal.png (OpenGL, +Y up), _rough.png, _ao.png and _orm.png (glTF: R = occlusion,
G = roughness, B = 255). The roughness map is a multiplier around its mean, see `rough_mean` in textures.json:
glTF roughnessFactor = SPEC rough / rough_mean. The normal map is baked for `tile_mm` and `bump_mm` of NOMINAL; for other
SPEC values normalTexture.scale = (bump/tile) / (bump_mm/tile_mm).
"""
import json, sys
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
N = 1024; OUT = Path(__file__).resolve().parent.parent/'textures'
# name: (tile mm, height range mm) the normal map is baked for
NOMINAL = dict(leather=(28, .16), plastic=(22, .035), fine=(16, .006), cast=(30, .045), brushed=(30, .006), rubber=(16, .020), disc=(320, .03), prism=(9, .50), flake=(12, .012), carbon=(16, .10))
Y, X = np.mgrid[0:N, 0:N]; U, V = (X+.5)/N, 1-(Y+.5)/N                # V points up in the image
def rng(s): return np.random.default_rng(abs(hash_(s)))
def hash_(s): h = 2166136261; return [h := (h ^ b)*16777619 & 0xffffffff for b in s.encode()][-1]
def norm(a): return (a-a.min())/(a.max()-a.min())
def unit(a): return (a-a.mean())/a.std()
def smooth(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
FY, FX = np.meshgrid(np.fft.fftfreq(N, 1/N), np.fft.fftfreq(N, 1/N), indexing='ij')     # cycles per tile
def noise(seed, lo, hi, ax=1, ay=1, soft=.35):
    """periodic band-limited noise, wavelength 1/lo..1/hi tiles; ax, ay stretch (ax=20: features 20 times longer in x)"""
    f = np.hypot(FX*ax, FY*ay)+1e-9; w = np.exp(-.5*(np.maximum(np.log(lo/f), 0)/soft)**2-.5*(np.maximum(np.log(f/hi), 0)/soft)**2); w[0, 0] = 0
    return unit(np.fft.ifft2(np.fft.fft2(rng(seed).standard_normal((N, N)))*w/np.sqrt(f)).real)
def cells(seed, n, jitter=.8, warp=0, k=3):
    """periodic Worley: distances to the k nearest of n*n points in cell units, index of the nearest"""
    r = rng(seed); g = np.arange(n); p = np.stack(np.meshgrid(g, g), -1).reshape(-1, 2)+.5; p[:, 0] += .5*(p[:, 1].astype(int) % 2); p += jitter*(r.random(p.shape)-.5); p = p % n
    q = np.stack([U*n, V*n], -1)
    if warp: q = q+warp*np.stack([noise(seed+'wx', n*.15, n*.9), noise(seed+'wy', n*.15, n*.9)], -1)
    d, i = cKDTree(p, boxsize=n).query((q % n).reshape(-1, 2), k=k, workers=4); return d.reshape(N, N, k), i.reshape(N, N, k), p
def occlusion(h, tile, bump, r=12, gain=1.0):
    d = (gaussian_filter(h, r, mode='wrap')-h)*bump/(tile/N*r); return np.clip(1-gain*2.2*np.maximum(d, 0), .35, 1)

# each returns height 0..1, roughness multiplier (around 1), optional explicit normal
def leather():        # moulded vinyl: rounded pebbles of about 0.9 mm, valleys, pores in the junctions, soft long folds
    d, i, _ = cells('leather', 30, .95, .16); e = d[..., 1]-d[..., 0]; r = rng('lh').random(900)
    peb = smooth(0, .34, e)*(.74+.26*r[i[..., 0]]); d2, _, _ = cells('leather2', 74, .95, .2); sub = smooth(0, .4, d2[..., 1]-d2[..., 0])
    pore = np.exp(-(np.maximum(d[..., 2]-d[..., 0], 0)/.10)**2); fold = noise('fold', 3, 9, 2.6, 1); crease = np.exp(-(fold/.10)**2)*smooth(-.4, 1.2, noise('foldmask', 1, 3))
    h = .62*peb+.13*sub*peb+.07*noise('lsoft', 2, 8)-.20*pore-.16*crease+.018*noise('lfine', 120, 300); h = gaussian_filter(h, 1.0, mode='wrap')
    return norm(np.clip(h, *np.percentile(h, (.05, 99.95)))), 1.06-.12*peb+.03*noise('lr', 2, 30), None
def plastic():        # spark-eroded mould grain: flat-topped islands of 0.25 to 0.5 mm with a fine second structure
    a = noise('p1', 26, 52); h = np.tanh(1.15*a+.25*noise('p3', 8, 20))+.22*noise('p2', 80, 190); h = gaussian_filter(h, .8, mode='wrap')
    return norm(np.clip(h, *np.percentile(h, (.05, 99.95)))), 1+.05*np.tanh(a)+.025*noise('pr', 2, 12), None
def fine():           # fine matt finish, powder/anodic skin
    h = noise('f1', 70, 230)+.35*noise('f2', 18, 50); return norm(np.clip(h, -3.2, 3.2)), 1+.03*noise('fr', 2, 14)+.02*noise('fr2', 40, 120), None
def cast():           # die-cast skin under paint: flowing orange peel of 0.6 to 1.5 mm, few shallow dimples
    a = noise('c1', 16, 38); d, i, _ = cells('cast', 26, 1.0, .1); r = rng('cd').random(676); pit = np.exp(-(d[..., 0]/.30)**2)*(r[i[..., 0]] > .80)
    h = np.tanh(.8*a)+.28*noise('c2', 50, 120)+.3*noise('c3', 5, 12)-.9*pit; return norm(np.clip(gaussian_filter(h, 1.1, mode='wrap'), -3, 3)), 1+.05*noise('cr', 3, 14)+.03*noise('cr2', 30, 80), None
def brushed():        # linishing lines along U, different stroke lengths
    h = noise('b1', 60, 420, 70)+.8*noise('b2', 120, 480, 25)+.35*noise('b3', 12, 50, 40); rare = noise('b4', 150, 400, 45); h = h-.8*np.maximum(rare-2.1, 0)
    return norm(np.clip(h, -4, 4)), 1+.07*noise('br', 8, 70, 30)+.03*noise('br2', 2, 8), None
def rubber():         # tyre and hose skin from the mould: very fine, slightly blotchy
    h = np.tanh(.9*noise('r1', 55, 130))+.4*noise('r2', 150, 300)+.35*noise('r3', 10, 26); return norm(np.clip(gaussian_filter(h, .7, mode='wrap'), -3.2, 3.2)), 1+.05*noise('rr', 2, 9)+.03*noise('rr2', 30, 90), None
def disc():           # ground friction ring seen along the axle. Axis at the image CORNER: planar mapping from an origin on the axle hits it
    tile = NOMINAL['disc'][0]; x, y = ((U+.5) % 1-.5)*tile, ((V+.5) % 1-.5)*tile; r = np.hypot(x, y); t = np.arctan2(y, x); g = rng('disc')
    tab = gaussian_filter(g.standard_normal((2880, 720)), (14, .55), mode='wrap'); tab /= tab.std(); a = (t/(2*np.pi) % 1)*2880; b = np.clip(r/180*720, 0, 718.99); ai, bi = a.astype(int), b.astype(int); fa, fb = a-ai, b-bi
    s = lambda T: (T[ai % 2880, bi]*(1-fb)+T[ai % 2880, bi+1]*fb)*(1-fa)+(T[(ai+1) % 2880, bi]*(1-fb)+T[(ai+1) % 2880, bi+1]*fb)*fa
    cross = gaussian_filter(g.standard_normal((2880, 720)), (1.6, 5), mode='wrap'); cross /= cross.std(); h = s(tab)+.35*s(cross)
    return norm(np.clip(h, -3.5, 3.5)), 1+.06*s(tab)+.05*s(cross), None
def prism():          # corner-cube field of a moulded reflector: hexagons, three faces each
    nx, ny = 7, 4; px, py = U*nx, V*ny*np.sqrt(3); best = np.full((N, N), 9e9); ox = np.zeros((N, N)); oy = np.zeros((N, N))
    for off in (0, .5):
        cx = np.round(px-off)+off; cy = (np.round(py/np.sqrt(3)-off)+off)*np.sqrt(3); dx, dy = px-cx, py-cy; d = dx*dx+dy*dy; m = d < best; best = np.where(m, d, best); ox = np.where(m, dx, ox); oy = np.where(m, dy, oy)
    h = -np.max([ox*np.cos(a)+oy*np.sin(a) for a in np.deg2rad((30, 150, 270))], 0); h = gaussian_filter(norm(h), 1.2, mode='wrap'); hexd = np.max([np.abs(ox*np.cos(a)+oy*np.sin(a)) for a in np.deg2rad((0, 60, 120))], 0)
    return norm(h), 1+1.2*smooth(.46, .5, hexd), None
def flake():          # aluminium flakes of 60 to 120 micrometres lying almost flat: explicit normals
    d, i, _ = cells('flake', 130, 1.0, 0, 2); g = rng('fl'); m = 130*130; tilt = np.abs(g.normal(0, .16, m)); a = g.random(m)*2*np.pi; n = np.stack([np.sin(tilt)*np.cos(a), np.sin(tilt)*np.sin(a), np.cos(tilt)], -1)[i[..., 0]]
    return g.random(m)[i[..., 0]], .8+.4*g.random(m)[i[..., 0]], n
def carbon():         # 2/2 twill, eight tows of 2 mm per tile
    n = 8; x, y = U*n, V*n; i, j = x.astype(int), y.astype(int); fx, fy = x-i, y-j; warp = ((i+j) % 4) < 2; run = np.where(warp, ((y+i) % 4), ((x+j+2) % 4))
    across = np.where(warp, fx, fy)-.5; along = (run-1)/1.0; h = np.sqrt(np.maximum(1-(across/.52)**2, 0))*.45+.55*np.sqrt(np.maximum(1-(np.clip(along, -1, 1)*.93)**2, 0))
    fib = np.where(warp, noise('cw', 160, 480, 1, 60), noise('cf', 160, 480, 60, 1)); h = gaussian_filter(h, .8, mode='wrap')+.02*fib; return norm(h), np.where(warp, .94, 1.06)+.04*fib, None
MAPS = dict(leather=leather, plastic=plastic, fine=fine, cast=cast, brushed=brushed, rubber=rubber, disc=disc, prism=prism, flake=flake, carbon=carbon)

def normals(h, tile, bump):
    k = bump/(tile/N); dx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))*.5*k; dy = (np.roll(h, 1, 0)-np.roll(h, -1, 0))*.5*k; n = np.stack([-dx, -dy, np.ones_like(h)], -1); return n/np.linalg.norm(n, axis=-1, keepdims=True)
def bake(name):
    from PIL import Image
    h, r, n = MAPS[name](); tile, bump = NOMINAL[name]; n = normals(h, tile, bump) if n is None else n; ao = occlusion(h, tile, bump) if name != 'flake' else np.ones((N, N)); r = np.clip(r/r.mean()*.8, 0, 1)
    b8 = lambda a: np.clip(a*255+.5, 0, 255).astype(np.uint8); save = lambda a, s: Image.fromarray(a).save(OUT/f'{name}_{s}.png', optimize=True)
    save(np.clip(h*65535+.5, 0, 65535).astype(np.uint16), 'height'); save(b8(n*.5+.5), 'normal'); save(b8(r), 'rough'); save(b8(ao), 'ao'); save(np.dstack([b8(ao), b8(r), np.full((N, N), 255, np.uint8)]), 'orm')
    seam = max(np.abs(h[0]-h[-1]).mean()/np.abs(np.diff(h, axis=0)).mean(), np.abs(h[:, 0]-h[:, -1]).mean()/np.abs(np.diff(h, axis=1)).mean()); slope = float(np.degrees(np.sqrt((np.arccos(np.clip(n[..., 2], -1, 1))**2).mean())))
    return dict(tile_mm=tile, bump_mm=bump, size=N, rough_mean=round(float(r.mean()), 4), height_mean=round(float(h.mean()), 4), slope_rms_deg=round(slope, 2), seam_ratio=round(float(seam), 2))
if __name__ == '__main__':
    OUT.mkdir(exist_ok=True); a = sys.argv[1:]; sheet = None
    if '--sheet' in a: k = a.index('--sheet'); sheet = a[k+1]; del a[k:k+2]
    f = OUT/'textures.json'; J = json.loads(f.read_text('utf8')) if f.exists() else {}; J['_'] = 'computed by src/textures.py, own work, no third-party images'
    for n in a or MAPS: J[n] = bake(n); print(n, J[n])
    f.write_text(json.dumps(J, indent=1), 'utf8')
    if sheet:
        from PIL import Image
        L = a or list(MAPS); W = Image.new('RGB', (len(L)*340, 1360))
        for i, n in enumerate(L):
            for j, s in enumerate(('height', 'normal', 'rough', 'ao')):
                q = Image.open(OUT/f'{n}_{s}.png'); q = Image.fromarray((np.asarray(q)/257).astype(np.uint8)) if s == 'height' else q; W.paste(q.convert('RGB').crop((0, 0, 340, 340) if n != 'disc' else (0, 0, 1024, 1024)).resize((336, 336)), (i*340, j*340))
        W.save(sheet)
