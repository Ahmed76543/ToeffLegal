"""Automatic quality control of the MASTER model and the web files.

blender -b --factory-startup --python-exit-code 1 -P validate.py -- [--master f.blend] [--skip-projection]
then:  python src/refcal/compare.py      (system Python with scipy: silhouettes, accuracy report)

Writes reports/validation.json, references/cache/scan_dist.npz and the model silhouettes for compare.py.
"""
import bpy, bmesh, sys, json, argparse, time, math, struct
from collections import defaultdict
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT = Path(__file__).resolve().parent; SRC = ROOT/'src'; sys.path[:0] = [str(SRC), str(SRC/'refcal'), str(ROOT)]
import dev, kit, materials, pack_glb, seen as visible, qa_checks as qa
CACHE = ROOT/'references/cache'
OFFICIAL = dict(wheelbase=1430, length=2090, width=820, height=1145, seat=825, tyre_front_radius=300, tyre_rear_radius=315)
REQUIRED = 'chassis swingarm cp3 fork tank tail head controls frontWheel rearWheel frontAxle rearAxle stock_exhaust stock_chain stock_rearDisc stock_frontDisc stock_frontFender stock_rearFender stock_seat stock_passengerSeat stock_tailLight stock_plate stock_rearSignal stock_frontSignal stock_handlebar stock_grip stock_levers__left stock_levers__right stock_mirror stock_riderPegs stock_passengerPegs'.split()
LOADER = {'KHR_mesh_quantization', 'KHR_texture_transform', 'KHR_materials_clearcoat', 'KHR_materials_emissive_strength', 'KHR_materials_ior', 'KHR_materials_specular', 'KHR_materials_transmission', 'KHR_materials_anisotropy', 'EXT_texture_webp'}
checks = []
def check(name, ok, value, limit=None, note=None): checks.append(dict(check=name, status='ok' if ok else 'review', value=value, limit=limit, **({'note': note} if note else {}))); print(('  ok     ' if ok else '  REVIEW '), name, value if len(str(value)) < 200 else str(value)[:200]+' …', flush=True)

class Part:
    def __init__(s, o, dg):
        e = o.evaluated_get(dg); me = e.to_mesh(); n = len(me.vertices); v = np.empty(n*3, np.float32); me.vertices.foreach_get('co', v); M = np.array(o.matrix_world); s.o = o; s.name = o.name; s.group = o['group']; s.mat = o.data.materials[0].name if o.data.materials and o.data.materials[0] else None
        s.v = kit.from_bl(v.reshape(-1, 3)@M[:3, :3].T+M[:3, 3]).astype(np.float32); s.f = [tuple(p.vertices) for p in me.polygons]; s.tris = sum(len(p)-2 for p in s.f); e.to_mesh_clear(); s.lo, s.hi = s.v.min(0), s.v.max(0); s._t = None; s.neg = np.linalg.det(M[:3, :3]) < 0
        E = defaultdict(int); D = 0
        for p in s.f:
            for i in range(len(p)): a, b = p[i], p[(i+1) % len(p)]; E[(a, b)] += 1
        s.open = sum(1 for (a, b), c in E.items() if (b, a) not in E); s.winding = sum(1 for c in E.values() if c > 1); s.edges = len(E)
    @property
    def tree(s):
        if s._t is None: s._t = BVHTree.FromPolygons([Vector(a) for a in s.v.tolist()], s.f)
        return s._t
    def volume(s):
        t = np.array([(p[0], p[i], p[i+1]) for p in s.f for i in range(1, len(p)-1)]); a, b, c = s.v[t[:, 0]].astype(float), s.v[t[:, 1]].astype(float), s.v[t[:, 2]].astype(float); return float((a*np.cross(b, c)).sum()/6)*(-1 if s.neg else 1)
def near(a, b, limit, n=300):
    """smallest distance between two parts, sampled (mm); early out"""
    if (a.lo-limit > b.hi).any() or (b.lo-limit > a.hi).any(): return 9e9
    if a.tree.overlap(b.tree): return 0.0
    best = 9e9
    for p, q in ((a, b), (b, a)):
        v = p.v; m = ((v > q.lo-limit) & (v < q.hi+limit)).all(1); v = v[m]
        if len(v):
            for k in np.linspace(0, len(v)-1, min(n, len(v))).astype(int):
                d = q.tree.find_nearest(Vector(v[k].tolist()), limit+.01)[3]
                if d is not None and d < best: best = d
                if best < .05: return best
    return best
def inside_depth(a, b, n=250, pierce=None):
    """how deep points of a lie inside closed part b (mm); pierce collects surface points of b where a passes through"""
    m = ((a.v > b.lo) & (a.v < b.hi)).all(1); v = a.v[m]; deep = 0
    if not len(v) or b.open: return 0
    for k in np.linspace(0, len(v)-1, min(n, len(v))).astype(int):
        p = Vector(v[k].tolist()); h, nr, _, d = b.tree.find_nearest(p)
        if (p-h).dot(nr) < 0 and (d > deep or (pierce is not None and d < 3 and len(pierce) < 24)):
            c = 0; q = p.copy(); D = Vector((.3713, .8517, .3697))       # parity test against false hits at sharp edges
            while c < 40:
                r = b.tree.ray_cast(q, D)
                if r[0] is None: break
                c += 1; q = r[0]+D*.01
            if c % 2:
                deep = max(deep, d)
                if pierce is not None and d < 3 and len(pierce) < 24: pierce.append(np.array(h))
    return deep
def glb_checks(rep):
    old = ROOT.parents[1]/'toeffcheck/img/studio/mt09.glb'; names0 = {n['name'].split('__')[0] for n in pack_glb.read(old)[0]['nodes']} if old.exists() else set()
    for f in sorted((ROOT/'models').glob('MT09_2024_WEB*.glb')):
        j, raw = pack_glb.read(f); names = [n['name'] for n in j['nodes']]; base = {n.split('__')[0] for n in names}; lo, hi = np.full(3, 9e9), -np.full(3, 9e9)
        for n in j['nodes']:
            for p in j['meshes'][n['mesh']]['primitives']: a = j['accessors'][p['attributes']['POSITION']]; lo = np.minimum(lo, np.array(a['min'])/32767*1.4); hi = np.maximum(hi, np.array(a['max'])/32767*1.4)
        big = len(j['nodes']); size = f.stat().st_size; tri = sum(j['accessors'][p['indices']]['count']//3 for m in j['meshes'] for p in m['primitives'])
        check(f'{f.name}: size', size < 15e6 or 'HIGH' in f.name, size, '15 MB main file'); check(f'{f.name}: triangles / draw calls', True, [tri, big]); check(f'{f.name}: unique node names', len(set(names)) == len(names), len(names))
        check(f'{f.name}: website groups', not names0-base, sorted(names0-base) or 'all present'); need = [g for g in REQUIRED if not any(n.startswith(g+'__') for n in names)]; check(f'{f.name}: required groups', not need, need or 'all present')
        check(f'{f.name}: extensions known to the local GLTFLoader', set(j['extensionsUsed']) <= LOADER, j['extensionsUsed']); check(f'{f.name}: bounds m (x fwd, y up, z right)', True, [lo.round(3).tolist(), hi.round(3).tolist()])
        bad = 0
        for n in j['nodes']:
            for p in j['meshes'][n['mesh']]['primitives']: v = pack_glb.acc(j, raw, p['attributes']['NORMAL'])[:, :3].astype(float); bad += int((np.linalg.norm(v, axis=1) < 90).sum())
        check(f'{f.name}: degenerate normals', bad < 50, bad, 50); rep['glb'][f.name] = dict(bytes=size, triangles=tri, nodes=big, materials=[m['name'] for m in j['materials']], node_names=names)
def main():
    p = argparse.ArgumentParser(); p.add_argument('--master', default=str(ROOT/'models/MT09_2024_MASTER.blend')); p.add_argument('--skip-projection', action='store_true'); p.add_argument('--glb-only', action='store_true'); p.add_argument('--cache', default='', metavar='TAG', help='test the module caches instead of the MASTER; results in references/cache/quick/TAG'); p.add_argument('--focus', default='', help='with --cache: comma list of modules, pair tests only for these'); p.add_argument('--frames', default='', help='comma list; default: all 36, with --cache every third one (2, 5 right, ..., 14 rear, 23 left, 32 front)'); a = p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    lock = dev.slot(1); t0 = time.time(); rep = dict(generated=time.strftime('%Y-%m-%d %H:%M'), glb={}); out = ROOT/'reports/validation.json'
    if a.glb_only: rep = json.loads(out.read_text(encoding='utf8')) if out.exists() else rep; rep['glb'] = {}; glb_checks(rep); rep['checks'] = [c for c in rep.get('checks', []) if '.glb' not in c['check']]+checks; out.write_text(json.dumps(rep, indent=1, ensure_ascii=False), encoding='utf8'); return
    OUT = CACHE; foc = set(a.focus.split(',')) if a.focus else None; inf = lambda *q: foc is None or any(x.name.split('.')[0] in foc for x in q)
    if a.cache:
        import build
        OUT = CACHE/'quick'/a.cache; OUT.mkdir(parents=True, exist_ok=True); out = OUT/'validation.json'; bpy.ops.wm.read_factory_settings(use_empty=True)
        for m in build.MODULES: dev.append(m)
        dev.unify()
    else: bpy.ops.wm.open_mainfile(filepath=a.master)
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    P = [Part(o, dg) for o in bpy.data.objects if o.type == 'MESH' and 'group' in o and not o.get('optional')]; by = defaultdict(list); [by[q.group].append(q) for q in P]; print(len(P), 'parts', f'{time.time()-t0:.0f} s')
    # -- dimensions
    box = lambda ps: (np.min([q.lo for q in ps], 0), np.max([q.hi for q in ps], 0)); body = [q for q in P if q.group not in ('stock_mirror',)]; lo, hi = box(body); L, H, B = (hi-lo)
    check('length mm (without plate)', abs(L-OFFICIAL['length']) <= 25, round(float(L), 1), '2090 ±25', 'official length; the Yamaha render shows no number plate'); bq = by['stock_handlebar']+by['stock_grip']+by['stock_levers__left']+by['stock_levers__right']; bar = box(bq) if bq else None
    if bar: check('width at the handlebar mm', abs(bar[1][2]-bar[0][2]-OFFICIAL['width']) <= 15, round(float(bar[1][2]-bar[0][2]), 1), '820 ±15')
    else: check('width at the handlebar mm', False, 'no handlebar parts')
    mi = box(by['stock_mirror']) if by['stock_mirror'] else None
    if mi: check('mirror height / width mm', True, [round(float(mi[1][1]), 1), round(float(mi[1][2]-mi[0][2]), 1)], note='official height 1145 mm is measured without mirrors')
    check('height without mirrors mm', abs(hi[1]-OFFICIAL['height']) <= 25, round(float(hi[1]), 1), '1145 ±25'); check('lowest point mm', -3 <= lo[1] <= 3, round(float(lo[1]), 2), '0 ±3')
    ty = {}
    for g, x0, r0 in (('rearWheel', -715, 315), ('frontWheel', 715, 300)):
        t = [q for q in by[g] if q.mat in ('rubber', 'tread')]
        if t: a0, b0 = box(t); ty[g] = [round(float(v), 1) for v in ((a0[0]+b0[0])/2, (a0[1]+b0[1])/2, (b0[0]-a0[0])/2, b0[2]-a0[2])]; check(f'{g}: axle x,y, radius, width mm', abs(ty[g][0]-x0) < 1 and abs(ty[g][2]-r0) < 2, ty[g], f'{x0}, {r0}')
    if len(ty) == 2: wb = ty['frontWheel'][0]-ty['rearWheel'][0]; check('wheelbase mm', abs(wb-1430) < 1.5, round(wb, 1), '1430 ±1.5')
    # -- further official dimensions (data/dimensions.json); the measuring rules are approximations of the manufacturer's
    sv = np.concatenate([q.v for q in by['stock_seat']]) if by['stock_seat'] else None
    if sv is not None:
        c = sv[np.abs(sv[:, 2]) < 40]; x0, x1 = np.percentile(c[:, 0], [30, 80]); bins = np.arange(x0, x1, 10.0)
        def first(x, z): h = [q.tree.ray_cast(Vector((x, 1300., z)), Vector((0, -1, 0)))[0] for q in by['stock_seat']]; return max((p.y for p in h if p), default=-9e9)          # surface, not vertices: flat areas have few of them
        top = [t for t in (max(first(b+5, z) for z in range(-35, 36, 10)) for b in bins) if t > 0]
        seat = float(min(top)); check('seat height mm (lowest top of the rider seat, |z| < 40)', abs(seat-OFFICIAL['seat']) <= 15, round(seat, 1), '825 ±15', 'approximate: lowest point of the seat top between 30 % and 80 % of its length')
    wheel = lambda q: any(abs((q.lo[0]+q.hi[0])/2-x) < r+15 and q.hi[1] < 2*r+20 for x, r in ((-715, 315), (715, 300)))
    under = [q for q in P if q.group not in ('frontWheel', 'rearWheel', 'frontAxle', 'rearAxle', 'stock_frontDisc', 'stock_rearDisc') and 'stand' not in q.name and not wheel(q)]
    if under: g = min(under, key=lambda q: q.lo[1]); check('ground clearance mm', abs(g.lo[1]-140) <= 15, [round(float(g.lo[1]), 1), g.name], '140 ±15', 'lowest part outside the wheels, discs and the side stand')
    for g, d0 in (('stock_frontDisc', 298), ('stock_rearDisc', 245)):
        ring = [q for q in by[g] if q.mat == 'disc']
        if ring: d = max(float(min(q.hi[0]-q.lo[0], q.hi[1]-q.lo[1])) for q in ring); check(f'{g}: disc diameter mm', abs(d-d0) <= 2, round(d, 1), f'{d0} ±2')
    st = [q for q in P if 'inner_tube' in q.name or 'stanchion' in q.name]
    if st:
        q = max(st, key=lambda q: len(q.v)); v = q.v.astype(float)-q.v.mean(0); ax = np.linalg.svd(v, full_matrices=False)[2][0]; ax *= np.sign(ax[1]) or 1
        caster = math.degrees(math.atan2(-ax[0], ax[1])); r = np.linalg.norm(v-np.outer(v@ax, ax), axis=1)
        check('fork: caster angle deg / stanchion diameter mm', abs(caster-24.67) <= 1 and abs(2*np.percentile(r, 50)-41) <= 1.5, [round(caster, 2), round(float(2*np.percentile(r, 50)), 1), q.name], '24.7 ±1 / 41 ±1.5', 'axis by PCA of the stanchion vertices')
    # -- topology
    inv = [q.name for q in P if q.open == 0 and q.volume() < 0]; check('closed parts with inverted normals', not inv, inv or 0); w = [q.name for q in P if q.winding > 4]; check('parts with inconsistent face winding', not w, w or 0)
    if (visible.G/'parts.json').exists():          # every part where the calibrated views see it: the viewer draws one side only, a face turned inward is invisible there
        nm = visible.names(); X, N, I = visible.points(); o = np.argsort(I, kind='stable'); at = np.searchsorted(I[o], np.arange(len(nm)+1)); q_ = {q.name: q for q in P}; back = {}; rng = np.random.default_rng(1)
        for i, p in enumerate(nm):
            if not p or at[i+1]-at[i] < 8 or p[0] not in q_: continue
            k = o[at[i]:at[i+1]]; k = k[rng.permutation(len(k))[:300]]; d = [max(float(np.dot(h[1], n)) for h in H) for x, n in zip(X[k], N[k]) if (H := q_[p[0]].tree.find_nearest_range(Vector(x), 1.2))]
            if len(d) >= 6 and np.mean(np.array(d) < -.1) > .7: back[p[0]] = round(float(np.mean(np.array(d) < -.1)), 2)
        check('visible parts that face inward', not back, back or 0, 0, 'share of the visible points; thin sheets seen from both sides (radiator fins) are allowed')
    sheets = {q.name: q.open for q in P if q.open > 0 and q.mat not in ('stripe', 'print', 'white', 'sidewall')}; check('parts with open edges', len(sheets) == 0, dict(count=len(sheets), largest=dict(sorted(sheets.items(), key=lambda t: -t[1])[:25])), note='decals excluded; open rims hidden inside neighbouring parts are acceptable')
    sig = defaultdict(list); [sig[(len(q.v), tuple(np.round(q.lo, 1)), tuple(np.round(q.hi, 1)))].append(q.name) for q in P]; dup = [v for v in sig.values() if len(v) > 1]; check('duplicate parts', not dup, dup or 0)
    dg_ = qa.degenerate(P); check('degenerate triangles (area < 0.001 mm2 or edge < 0.0001 mm)', not dg_, dict(count=sum(dg_.values()), parts=dict(sorted(dg_.items(), key=lambda t: -t[1])[:25])) if dg_ else 0)
    sc, mir = qa.scales(P); check('objects with non-unit scale', not sc, sc or 0, note=f'{len(mir)} mirrored objects with |det| = 1 (allowed)')
    tx = qa.textures(); check('missing textures', not tx, tx or 0)
    S = qa.SceneTree(P); CAMS = qa.cameras(); RULES = qa.overlaps(); print(f'  scene tree {time.time()-t0:.0f} s')
    # -- contact graph
    n = len(P); par = list(range(n))
    def find(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    LO = np.array([q.lo for q in P]); HI = np.array([q.hi for q in P]); gap = 1.6; order = sorted(range(n), key=lambda i: -P[i].tris)
    for i in range(n):
        c = np.nonzero(((LO < HI[i]+gap) & (HI > LO[i]-gap)).all(1))[0]
        for k in c:
            if k > i and find(i) != find(k) and near(P[i], P[k], gap) <= gap: par[find(i)] = find(k)
    comp = defaultdict(list); [comp[find(i)].append(i) for i in range(n)]; main_c = max(comp.values(), key=len); loose = [c for c in comp.values() if c is not main_c and inf(*(P[i] for i in c))]; vis_loose = []
    for c in loose:
        pts = np.concatenate([P[i].v[np.linspace(0, len(P[i].v)-1, min(12, len(P[i].v))).astype(int)] for i in c])
        if any(qa.visible(S, p, CAMS) for p in pts[np.linspace(0, len(pts)-1, min(30, len(pts))).astype(int)]): vis_loose.append([P[i].name for i in c])
    check('floating components (gap > 1.6 mm)', not loose, dict(count=sum(map(len, loose)), groups=[[P[i].name for i in c] for c in loose][:60]))
    check('visible floating components', not vis_loose, dict(count=len(vis_loose), groups=vis_loose[:60]), note='seen from at least one of 36 turntable or 12 high configurator cameras'); print(f'  contact graph {time.time()-t0:.0f} s')
    pairs = [(i, int(k)) for i in range(n) for k in np.nonzero(((LO < HI[i]+.05) & (HI > LO[i]-.05)).all(1))[0] if k > i and inf(P[i], P[k])]
    zf = qa.zfight(P, pairs); check('z-fighting: coincident parallel faces of different parts', not zf, dict(count=len(zf), list=zf[:40]) if zf else 0, note='< 0.04 mm apart, the quantisation step of the web file'); print(f'  z-fighting ({len(pairs)} pairs) {time.time()-t0:.0f} s')
    # -- interpenetration between modules
    hits = []; skip = {'steel', 'dark_steel', 'stripe', 'print', 'white', 'hose'}; big = [q for q in P if q.mat not in skip and max(q.hi-q.lo) > 25]      # by size: large plain panels have few triangles
    for i, x in enumerate(big):
        for y in big[i+1:]:
            if x.name.split('.')[0] == y.name.split('.')[0] or not inf(x, y) or (x.lo > y.hi).any() or (y.lo > x.hi).any() or not x.tree.overlap(y.tree): continue
            pi = []; d = max(inside_depth(x, y, pierce=pi), inside_depth(y, x, pierce=pi))
            if d > 4:
                why = qa.intended(RULES, x.name, y.name, d); seen = any(qa.visible(S, p, CAMS, 3.) for p in pi[:12])
                hits.append((round(float(d), 1), x.name, y.name, 'intended: '+why if why else ('visible' if seen else 'hidden')))
    hits.sort(reverse=True); un = [h for h in hits if not h[3].startswith('intended')]; vis = [h for h in un if h[3] == 'visible']
    check('interpenetration between modules > 4 mm', len(hits) == 0, dict(count=len(hits), list=hits[:60]), note='all hits; intended joints listed in data/intended_overlaps.json')
    check('unintended interpenetrations > 4 mm', not un, dict(count=len(un), visible=len(vis), list=un[:60]))
    check('unintended visible interpenetrations > 4 mm', not vis, dict(count=len(vis), list=vis[:40])); print(f'  penetration {time.time()-t0:.0f} s')
    # -- symmetry of the tank group
    t = [q for q in by['tank'] if q.tris > 300 and abs(q.lo[2]+q.hi[2]) < 8 and 'logo' not in q.name]          # lettering cannot be mirror symmetric
    if t:
        d = []
        for q in t:
            for k in np.linspace(0, len(q.v)-1, 1200).astype(int):
                if not qa.visible(S, q.v[k], CAMS, .5): continue      # outer surface only: the inside is cut around the asymmetric frame
                v = q.v[k]*[1, 1, -1]; d.append(q.tree.find_nearest(Vector(v.tolist()))[3])
        if d: check('tank symmetry mm (95 %, visible surface)', np.percentile(d, 95) < 1.5, round(float(np.percentile(d, 95)), 2), 1.5, f'{len(d)} visible sample points')
    # -- materials, names, budgets
    un = [q.name for q in P if q.mat not in materials.SPEC]; check('materials known to SPEC', not un, un or 'all'); miss = [g for g in REQUIRED if g not in by]; check('web groups present', not miss, miss or 'all'); other = sorted(set(by)-set(REQUIRED)); check('unexpected groups', not other, other or 'none'); tot = sum(q.tris for q in P); check('master triangles', tot < 8e6, tot, 8e6); rep['triangles_by_module'] = {}
    for q in P: m = q.name.split('.')[0]; rep['triangles_by_module'][m] = rep['triangles_by_module'].get(m, 0)+q.tris
    if not a.cache: check('master file MB', True, round(Path(a.master).stat().st_size/1e6, 1))
    mp = ROOT/'data/mount_points.json'
    if mp.exists():
        far = []; V = BVHTree.FromPolygons([Vector(v) for q in P for v in q.v.tolist()] if False else [], []) if False else None
        named = {r.name: r for r in P}; loose_m = []
        for q in json.loads(mp.read_text(encoding='utf8'))['mounts']:
            if q.get('part') in named:
                r_ = named[q['part']]; pm = np.array(q['position_mm']); dn = r_.tree.find_nearest(Vector(q['position_mm']), 200)[3]
                inside = bool(((pm > r_.lo-1) & (pm < r_.hi+1)).all())      # centres of rings, discs and bores lie inside the part's box
                if not inside and (dn is None or dn > q.get('tolerance_mm', 15)): loose_m.append([q['id'], q['part'], None if dn is None else round(dn, 1)])
            x = Vector(q['position_mm']); dist_ = lambda r: (lambda q: 80 if q is None else q)(r.tree.find_nearest(x, 80)[3]); d = min(dist_(r) for r in P if (np.array(q['position_mm']) > r.lo-80).all() and (np.array(q['position_mm']) < r.hi+80).all()) if any((np.array(q['position_mm']) > r.lo-80).all() and (np.array(q['position_mm']) < r.hi+80).all() for r in P) else 80
            if d > q.get('tolerance_mm', 12): far.append([q['id'], round(d, 1)])
        check('mount points next to the bike', not far, far or 'all', '12 mm unless stated')
        check('mount points next to their named part', not loose_m, loose_m or 'all', '15 mm unless stated')
    # -- distance of the stereo cloud to the model
    if (CACHE/'cloud.npz').exists():
        c = np.load(CACHE/'cloud.npz'); s = c['s'] > .85; pts, nrm = c['p'][s], c['n'][s]; r = np.random.default_rng(1).choice(len(pts), min(90000, len(pts)), replace=False); pts = pts[r]; V, F, own, b = [], [], [], 0
        T, own = S.tree, S.own; d = np.full(len(pts), 60., np.float32); o = np.full(len(pts), -1)
        for k, x in enumerate(pts.tolist()):
            h = T.find_nearest(Vector(x), 60)
            if h[0] is not None: d[k] = h[3]; o[k] = own[h[2]]
        mod = np.array([q.name.split('.')[0] for q in P]+['none']); np.savez_compressed(OUT/'scan_dist.npz', p=pts, d=d, module=mod[o], part=np.array([q.name for q in P]+['none'])[o]); res = {'all': [round(float(v), 2) for v in np.percentile(d, (50, 75, 90, 95))]+[round(float((d < 3).mean()), 3), round(float((d < 5).mean()), 3)]}
        for m in sorted(set(mod[o])): k = mod[o] == m; res[m] = [round(float(v), 2) for v in np.percentile(d[k], (50, 75, 90, 95))]+[round(float((d[k] < 3).mean()), 3), round(float((d[k] < 5).mean()), 3), int(k.sum())]
        rep['scan_distance_mm'] = dict(columns=['median', 'p75', 'p90', 'p95', 'share<3mm', 'share<5mm', 'points'], **res); check('stereo cloud to model: median mm', res['all'][0] < 3, res['all'], '3'); print(f'  scan {time.time()-t0:.0f} s')
    mp_, mm_, pp_ = qa.model_points(P); np.savez_compressed(OUT/'model_points.npz', p=mp_, module=mm_, part=pp_)
    if not a.cache: glb_checks(rep)
    rep['checks'] = checks; rep['summary'] = dict(ok=sum(c['status'] == 'ok' for c in checks), review=sum(c['status'] != 'ok' for c in checks)); out.parent.mkdir(exist_ok=True); out.write_text(json.dumps(rep, indent=1, ensure_ascii=False, default=float), encoding='utf8')
    # -- silhouettes for compare.py
    if not a.skip_projection:
        for o in list(bpy.data.objects):
            if o.type in ('LIGHT', 'CAMERA') or (o.type == 'MESH' and ('group' not in o or o.get('optional'))): bpy.data.objects.remove(o, do_unlink=True)
        s = bpy.context.scene; s.render.engine = 'CYCLES'; m = bpy.data.materials.new('flat'); m.use_nodes = True; s.view_layers[0].material_override = m; s.render.film_transparent = True; s.cycles.use_denoising = False; s.cycles.max_bounces = 0; s.cycles.use_adaptive_sampling = False; s.render.use_persistent_data = True; s.cycles.device = 'CPU'; cam = dev.camera(); M = {}
        s.render.use_compositing = False; s.use_nodes = False if hasattr(s, 'use_nodes') else None
        for k in ([int(x) for x in a.frames.split(',')] if a.frames else range(2, 37, 3) if a.cache else range(1, 37)): dev.frame_pose(cam, k); M[f'm{k}'] = (dev.render(OUT/'mask.png', 1000, 562, None, 8)[..., 3]*255).astype(np.uint8)
        np.savez_compressed(OUT/'model_masks.npz', **M)
    print(f"{rep['summary']} {time.time()-t0:.0f} s")
if __name__ == '__main__': main()
