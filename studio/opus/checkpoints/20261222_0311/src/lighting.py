"""Headlight unit and front indicators of the MT-09 2024.

Painted mask (graphite) whose face wraps strongly backwards at the sides, projector window with one silver twin-lens
LED module (photo scheinwerfer_front_01: one module, two round lenses), the two daytime running lights along the lower
edge of the mask (lit V in the photo, below the projector), louvre fins below them, the upper cowl between mask and
TFT as a solid part with two screws, headlight stay to the top clamp, front indicators.
Frame mm: x forward, y up, z rider's right. Measured on frames 1, 5, 32, 34 (tri/pick, refcal) and the stereo cloud.
"""
import numpy as np
from sdf import *
from kit import mz

def unit(a): a = np.asarray(a, float); return a/np.linalg.norm(a)
# ---- measured -----------------------------------------------------------------------------------------------------
# face: centre line 5 (silhouette) top (580,918) .. chin (623,787). Sides wrap back (fit of 7 points, <= 5 mm):
# DRL outer end (524.8, 838.0, 114.3) tri 32/34 .05 px, DRL inner end (616.7, 793.6, 36.3) pick 34, top outer
# corner (460, 905, 130.5) tri 32/34, window corner (577.4, 914.9, 45.7) tri 32/1 .3 px
ZK, CK = 34.4, .01299
def gz(z): t = np.maximum(np.abs(z)-ZK, 0); return CK*t*t
def xface(y, z): return 881.1-.328*y-gz(z)
def FRONT(x, y, z):            # approximately the signed distance to the face (< 0 behind it)
    return (x-xface(y, z))/np.sqrt(1.1076+(2*CK*np.maximum(np.abs(z)-ZK, 0))**2)
def nface(y, z): return unit((1, .328, 2*CK*max(abs(z)-ZK, 0)*np.sign(z)))
NF = unit((1, .328, 0))                                    # face normal (centre)
# outline seen from the front (z, y), right half; lower edge = top edge of the DRL (32: 918,433 / 926,440 / 968,458)
OUTLINE = [(0, 918), (40, 918), (62, 913), (128, 906), (139, 899), (141, 857), (123, 843), (114, 837), (103, 830.5),
           (44, 805), (36, 796), (31, 788.5), (0, 786)]
WINDOW = (46.0, 864.0, 914.0)            # projector window half width, bottom, top (32: u 968..1032, v 380..413)
LENS_Y, LENS_Z, LENS_R = 889.3, 22.1, 14.0   # twin lenses of the one module (32: 984/1016, 397; photo)
DRL = [(116, 840), (103, 832), (44, 806.5), (36, 797.5), (32, 789), (40, 787.5), (110, 817), (118, 827)]   # (z, y)
FIN = [(112, 819), (40, 789.5), (30, 778.5), (34, 776), (70, 780.5), (98, 785.5), (114, 800), (119, 812)]  # 32/34 picks
COWL_SIDE = [(588, 918.5), (509, 976), (493, 976), (479, 961), (479, 904), (558, 904), (566, 912.5), (583, 912.5)]  # (x, y)
COWL_FRONT = [(-47, 893), (47, 893), (59, 985), (-59, 985)]     # (z, y), 32: side edges u 955..962
SCREW = np.array([537.2, 951.6, 44.5])   # cowl screws (tri 32/1, .5 px; pick 34)
SIG_ROOT = np.array([431.6, 719.7, 225.4])   # indicator lens root (tri 29/32, .5 px): lens points straight outwards
SIG_TIP = np.array([433.2, 720.3, 299.1])    # indicator tip (tri 5/29/32, .8 px)
SIG_BASE = np.array([412.1, 719.3, 200.5])   # rubber stalk at the radiator shroud (tri 29/32, .7 px)
# fork outer tubes (suspension.py): axis x 574.97 at y 600, z +-105.2, direction D, r 26 above the lower clamp
FD = unit((-0.4175, 0.9087, 0))
def fax(y): return np.array([574.97+(y-600)*FD[0]/FD[1], y, 105.2])
# top clamp front (suspension.clamp_shape): steering axis point at clamp mid height + 52 mm forward, z 0
CLAMP_FRONT = np.array([447.3, 942.8, 0.0])
ZX = ((0, 0, 0), (0, 0, 1), (0, 1, 0))   # prism plane: outline (z, y), extruded along -x (h = -x)

def mask_shape():
    poly = OUTLINE+[(-z, y) for z, y in OUTLINE[::-1][1:-1]]
    rad = [0, 6, 10, 10, 6, 6, 6, 3, 4, 6, 4, 4, 6]
    poly = round_poly(poly, rad+rad[::-1][1:-1], n=4)
    outline = prism(poly, -700, -420, plane=ZX)
    solid = inter(outline, FRONT, k=4)
    skin = shell(solid, 2.8)
    rear = lambda x, y, z: (970.7-.58*y-x)/1.156                                          # rear edge of the flanks (5)
    skin = inter(skin, rear, k=1.5)
    hw, yb, yt = WINDOW
    win = prism(round_poly([(-hw, yb), (hw, yb), (hw, yt), (-hw, yt)], 6, n=4), -700, -520, plane=ZX)
    fork = cyl(fax(700), fax(1000), 26+3)
    return cut(skin, win, lambda x, y, z: fork(x, y, np.abs(z)), k=1)

def build(K):
    g = 'head'
    K.cast('mask', mask_shape(), (425, 770, -145), (640, 924, 145), 'graphite', g, h=.75, tris=60000)
    # projector window bezel (black) and cover glass
    hw, yb, yt = WINDOW; yc = (yb+yt)/2; xc = xface(yc, 0)
    up = unit((-.328, 1, 0))
    frame_in = round_poly([(-hw+2.5, -(yt-yb)/2+2.5), (hw-2.5, -(yt-yb)/2+2.5), (hw-2.5, (yt-yb)/2-2.5), (-hw+2.5, (yt-yb)/2-2.5)], 4, n=3)
    frame_out = round_poly([(-hw-1, -(yt-yb)/2-1), (hw+1, -(yt-yb)/2-1), (hw+1, (yt-yb)/2+1), (-hw-1, (yt-yb)/2+1)], 6, n=3)
    o = np.array([xc, yc, 0])-NF*1.0                         # plane normal of (z, up) is -NF: h > 0 goes inwards
    K.plate('projector_bezel', [frame_out, frame_in[::-1]], 0, 14, 'trim', g, plane=(o, (0, 0, 1), up), bevel=.6)
    K.plate('projector_cover', [frame_in], .5, 2.1, 'lens', g, plane=(o, (0, 0, 1), up), bevel=.4)
    # one LED projector module (photo): black housing, silver face plate with two round openings, chrome lens rings
    K.cast('projector_housing', cut(box((xc-38, yc, 0), (56, 46, 2*hw-4), edge=4), box((xc-12, yc, 0), (20, 40, 2*hw-10), edge=3)),
           (xc-70, yc-30, -hw), (xc+0, yc+30, hw), 'black', g, h=.7, tris=6000)
    ring = lambda zc: [(zc+(LENS_R+.8)*np.cos(t), LENS_Y+(LENS_R+.8)*np.sin(t)) for t in np.linspace(0, 2*np.pi, 40, endpoint=False)]
    plate = prism(round_poly([(-hw+1.5, yb+1.5), (hw-1.5, yb+1.5), (hw-1.5, yt-1.5), (-hw+1.5, yt-1.5)], 5, n=3), -(xc-14), -(xc-11),
                  edge=.6, plane=ZX, holes=(ring(LENS_Z), ring(-LENS_Z)))
    K.cast('projector_module', plate, (xc-17, yb-2, -hw), (xc-8, yt+2, hw), 'chrome', g, h=.4, tris=12000)
    for s, n in ((1, 'right'), (-1, 'left')):
        c = np.array([xc-9, LENS_Y, LENS_Z*s])
        # aspheric lens: convex front, flat back (axis +x)
        prof = [(0, 0), (LENS_R*.55, -.6), (LENS_R*.85, -2.0), (LENS_R, -4.2), (LENS_R, -6.5), (0, -6.5)]
        K.lathe(f'projector_lens.{n}', prof, c, (1, 0, 0), 'lens', g, sides=48)
        K.lathe(f'projector_holder.{n}', [(LENS_R-.2, -1.2), (LENS_R+2.2, -1.8), (LENS_R+2.4, -3.5), (LENS_R+2.4, -6.6), (LENS_R-.2, -6.6)], c, (1, 0, 0),
                'chrome', g, sides=48, closed=True)
        K.lathe(f'projector_reflector.{n}', [(LENS_R-1, -6), (LENS_R-1.5, -14), (9, -22), (3, -26), (0, -26.5)], c, (1, 0, 0), 'reflector', g, sides=40, fine=True)
        K.cast(f'projector_shade.{n}', box(c+(-16, -4, 0), (2, 10, 2*LENS_R-6)), c-(20, 12, 16), c+(-12, 4, 16), 'black', g, h=.5, tris=800, fine=True)
    # daytime running lights along the lower mask edge: housing, light guide (led), clear lens; louvre fin below
    for s, n in ((1, 'right'), (-1, 'left')):
        P = np.array(DRL, float); P[:, 0] *= s
        poly = [tuple(p) for p in (P if s > 0 else P[::-1])]
        sh = prism(round_poly(poly, 2.5, n=3), -700, -400, plane=ZX)
        lo, hi = (480, 772, min(0, 124*s)), (640, 848, max(0, 124*s))
        house = inter(sh, lambda x, y, z: FRONT(x, y, z)+3.2, lambda x, y, z: (xface(y, z)-22)-x)
        pocket = inter(offset(sh, -1.6), lambda x, y, z: (xface(y, z)-20.4)-x)
        K.cast(f'drl_housing.{n}', cut(house, pocket), lo, hi, 'black', g, h=.5, tris=8000)
        guide = inter(offset(sh, -2.2), lambda x, y, z: FRONT(x, y, z)+5.2, lambda x, y, z: (xface(y, z)-9)-x)
        K.cast(f'drl_guide.{n}', guide, lo, hi, 'led', g, h=.4, tris=6000)
        lens = inter(offset(sh, -.2), lambda x, y, z: np.abs(FRONT(x, y, z)+1.6)-1.2)
        K.cast(f'drl_lens.{n}', lens, lo, hi, 'lens', g, h=.35, tris=8000)
        c = np.array([xface(811.0, 72.0)-1.5, 811.0, 72.0*s])
        K.mount(f'daylight_{n}', 'dayLight', c, axis=nface(811.0, 72.0*s), forward=(0, 0, s), part=f'drl_lens.{n}')
        F = np.array(FIN, float); F[:, 0] *= s
        fsh = prism(round_poly([tuple(p) for p in (F if s > 0 else F[::-1])], 3, n=3), -700, -400, plane=ZX)
        K.cast(f'fin.{n}', inter(fsh, lambda x, y, z: np.abs(FRONT(x, y, z)+4.2)-1.8, k=.8), (480, 770, min(0, 126*s)), (640, 826, max(0, 126*s)),
               'graphite', g, h=.45, tris=5000)
    # upper cowl between mask and TFT: solid, wedge-shaped in the side view (5: red region), two screws on top
    side = prism(round_poly(COWL_SIDE, [3, 4, 3, 6, 3, 3, 2, 2], n=3), -70, 70)
    front = prism(round_poly(COWL_FRONT, 4, n=3), -700, -400, plane=ZX)
    a, b = np.array(COWL_SIDE[1]), np.array(COWL_SIDE[0]); d = unit(np.r_[b-a, 0]); n_ = np.array([-d[1], d[0], 0]); n_ = n_ if n_[1] > 0 else -n_
    a3 = np.r_[a, 0]; nr = unit(n_+(0, 0, .08))       # top falls off to both sides from a centre ridge (screws 3.9 mm below it)
    ridge = lambda x, y, z: (x-a3[0])*nr[0]+(y-a3[1])*nr[1]+np.abs(z)*nr[2]
    K.cast('upper_cover', inter(side, front, ridge, k=3.5), (472, 898, -63), (594, 982, 63), 'satin', g, h=.6, tris=14000)
    for s, n in ((1, 'right'), (-1, 'left')):
        q = SCREW*(1, 1, s); ns = nr*(1, 1, s)
        q = q+n_*((-.4-(q-a3)@ns)/(n_@ns))                                              # head seated on the top face
        K.bolt(f'upper_cover_screw.{n}', q, ns, 5, 'button', 'dark_steel', g)
        K.mount(f'screen_mount_{n}', 'screen', q, axis=ns, forward=(1, 0, 0), part='upper_cover', size='M5', note='Schraube gemessen (tri 32/1), Gewinde geschaetzt')
    # stay from the projector housing to the front of the top clamp (hidden, estimated)
    K.rod('headlight_stay', np.array([xc-56, yc+6, 0]), CLAMP_FRONT, 9, 'black', g)
    indicators(K)

def indicators(K):
    """front indicators on the radiator shrouds: rubber stalk, housing, clear lens with prism reflector, amber LED"""
    D = unit(SIG_TIP-SIG_ROOT); Lt = np.linalg.norm(SIG_TIP-SIG_ROOT)
    for s, n in ((1, 'right'), (-1, 'left')):
        g = 'stock_frontSignal'; r0 = SIG_ROOT*(1, 1, s); d = D*(1, 1, s); base = SIG_BASE*(1, 1, s)
        ell = lambda t, i: 1/np.sqrt((np.cos(t)/1.3)**2+np.sin(t)**2)                # 16 tall, 21 deep (5: end-on view)
        K.hose(f'signal_stalk.{n}', [base-d*4, (base+r0)/2, r0-d*11], 6.0, 'hose', g, sides=20)
        K.lathe(f'signal_housing.{n}', [(0, -14), (6.2, -14), (6.8, -8), (7.8, 0), (8.2, 2), (7.4, 3)], r0, d, 'trim', g, sides=40, rfun=ell)
        prof = [(7.8, 1.5), (8.1, 4), (8.2, 30), (7.8, 46), (6.6, 58), (4.4, 67), (2.0, Lt-1.2), (0, Lt)]     # pointed tip (32, photo)
        K.lathe(f'signal_lens.{n}', prof, r0, d, 'lens', g, sides=48, rfun=ell)
        # prism reflector inside the clear lens (photos: faceted silver insert), amber LED seated in the prism
        K.lathe(f'signal_prism.{n}', [(0, 4), (5.6, 4), (5.6, 36), (4.2, 48), (0, 52)], r0, d, 'reflector', g, sides=36,
                rfun=lambda t, i: (1/np.sqrt((np.cos(t)/1.3)**2+np.sin(t)**2))*(1-.12*(np.abs(np.sin(5*t)) > .7)))
        K.lathe(f'signal_led.{n}', [(0, 20), (6.0, 20), (6.0, 24), (0, 24)], r0, d, 'led_amber', g, sides=16, fine=True)
        K.mount(f'front_signal_{n}', 'frontSignal', base, axis=-d, forward=(1, 0, 0), part=f'signal_stalk.{n}', size='M10',
                note='Stielende an der Kuehlerverkleidung trianguliert (29/32); Gewinde geschaetzt')
