"""Assemble the MASTER model from the modules in src/.

blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P build.py -- [--rebuild all|wheels,engine] [--h 1.0] [--out file.blend]

Modules whose source is newer than their cache are rebuilt, everything else is taken from models/cache. Result:
models/MT09_2024_MASTER.blend (textures packed), data/components.json, data/materials.json.
"""
import bmesh, bpy, sys, json, argparse, time
from pathlib import Path
import numpy as np
from mathutils import Matrix
ROOT = Path(__file__).resolve().parent; SRC = ROOT/'src'; sys.path[:0] = [str(SRC), str(SRC/'refcal')]
import dev, kit, materials
MODULES = ['chassis', 'suspension', 'wheels', 'brakes', 'engine', 'exhaust', 'cooling', 'bodywork', 'tail', 'cockpit', 'lighting']
SHARED = ['kit.py', 'sdf.py']

def stale(m):
    c = dev.CACHE/f'{m}.blend'
    return not c.exists() or (SRC/f'{m}.py').stat().st_mtime > c.stat().st_mtime
def stats(ob, dg):
    e = ob.evaluated_get(dg); me = e.to_mesh(); n = len(me.vertices); v = np.empty(n*3, np.float32); me.vertices.foreach_get('co', v); M = np.array(ob.matrix_world)
    v = v.reshape(-1, 3)@M[:3, :3].T+M[:3, 3]; p = kit.from_bl(v); t = sum(len(q.vertices)-2 for q in me.polygons); e.to_mesh_clear()
    return t, (p.min(0).round(1).tolist(), p.max(0).round(1).tolist()) if n else None
FIXED = [dict(id='rear_axle', slot='rearDisc', module='calibration', part=None, position_mm=[-715, 315, 0], axis=[0, 0, 1], forward=[1, 0, 0], size=None, tolerance_mm=14,
              note='axle centre from the calibrated 360-degree frames (+-0.5 mm); lowering pivot of accessories.js'),
         dict(id='front_axle', slot='frontWheel', module='calibration', part=None, position_mm=[715, 300, 0], axis=[0, 0, 1], forward=[1, 0, 0], size=None,
              note='axle centre from the calibrated 360-degree frames (+-0.5 mm)')]
def quat(y, x):
    """quaternion (x, y, z, w) of the frame with local +Y = y and local +X = x (orthogonalised), axes as in the web frame"""
    y = np.asarray(y, float); y /= np.linalg.norm(y); x = np.asarray(x, float)-y*np.dot(x, y)
    if np.linalg.norm(x) < 1e-6: x = np.cross(y, [0, 0, 1]) if abs(y[2]) < .9 else np.cross(y, [1, 0, 0])
    x /= np.linalg.norm(x); z = np.cross(x, y); m = np.array([x, y, z]).T; t = np.trace(m)
    if t > 0: w = np.sqrt(1+t)/2; q = [(m[2, 1]-m[1, 2])/(4*w), (m[0, 2]-m[2, 0])/(4*w), (m[1, 0]-m[0, 1])/(4*w), w]
    else:
        i = int(np.argmax(np.diag(m))); j, k = (i+1) % 3, (i+2) % 3; r = np.sqrt(1+m[i, i]-m[j, j]-m[k, k]); q = [0, 0, 0, 0]
        q[i] = r/2; q[j] = (m[j, i]+m[i, j])/(2*r); q[k] = (m[k, i]+m[i, k])/(2*r); q[3] = (m[k, j]-m[j, k])/(2*r)
    return [round(float(v), 5) for v in q]
def write_mounts(bike, names):
    """data/mount_points.json from the K.mount() calls of all modules (models/cache/<module>.mounts.json) plus the axles"""
    out = {q['id']: q for q in FIXED}
    for m in MODULES:
        f = dev.CACHE/f'{m}.mounts.json'
        if f.exists():
            for q in json.loads(f.read_text(encoding='utf8')):
                if q['id'] in out and out[q['id']]['module'] != 'calibration': print('duplicate mount id', q['id'], 'from', m)
                out[q['id']] = q
    res = []
    for q in out.values():
        p = np.asarray(q['position_mm'], float)
        res.append(dict(q, part_exists=(q['part'] in names) if q['part'] else None, position_web_m=(p/1000).round(5).tolist(),
                        position_accessories_mm=(p+[715, 0, 0]).round(2).tolist(), rotation_quat_xyzw=quat(q['axis'], q['forward']), scale=[1, 1, 1]))
    res.sort(key=lambda q: (q['slot'], q['id']))
    (ROOT/'data/mount_points.json').write_text(json.dumps(dict(
        units='position_mm: bike frame in mm (x forward, y up, z rider right, origin on the ground midway between the axles). '
              'position_web_m: the same in metres = glTF/three.js frame of MT09_2024_WEB.glb. position_accessories_mm: frame of '
              'toeffcheck/img/studio/accessories.js (origin below the rear axle). rotation_quat_xyzw: local +Y = axis, local +X = forward.',
        mounts=res), indent=1, ensure_ascii=False), encoding='utf8')
    c = bpy.data.collections.new('mount_points'); bike.children.link(c)
    for q in res:
        e = bpy.data.objects.new('mount.'+q['id'], None); e.empty_display_type = 'ARROWS'; e.empty_display_size = .03; e.location = kit.to_bl(q['position_mm'])
        y, x = kit.to_bl(q['axis'])*1000, kit.to_bl(q['forward'])*1000; x = x-y*np.dot(x, y)
        if np.linalg.norm(x) < 1e-6: x = np.cross(y, (0, 0, 1)) if abs(y[2]) < .9 else np.cross(y, (1, 0, 0))     # axis parallel to forward
        x /= np.linalg.norm(x); z = np.cross(x, y)
        e.rotation_mode = 'QUATERNION'; e.rotation_quaternion = Matrix(np.array([x, y, z]).T.tolist()).to_quaternion(); e['slot'] = q['slot']; c.objects.link(e)
    print(len(res), 'mount points')
def repair(bm):
    """fins (two faces on the same three points, left by decimation) are removed; patches wound against their neighbours are turned, the outside stays outside"""
    seen = {}; dead = set()
    for f in bm.faces:
        k = tuple(sorted(v.index for v in f.verts)); g = seen.pop(k, None)
        if g is None: seen[k] = f
        else: dead |= {f, g}
    if dead: bmesh.ops.delete(bm, geom=list(dead), context='FACES')
    if any(e.is_manifold and not e.is_contiguous for e in bm.edges):
        bm.faces.ensure_lookup_table(); old = [f.normal.copy() for f in bm.faces]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.normal_update()
        if sum(f.calc_area()*(1 if f.normal.dot(n) > 0 else -1) for f, n in zip(bm.faces, old)) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        return len(dead), 1
    return len(dead), 0

def main():
    p = argparse.ArgumentParser(); p.add_argument('--rebuild', default=''); p.add_argument('--h', type=float, default=1); p.add_argument('--out', default=str(ROOT/'models/MT09_2024_MASTER.blend')); p.add_argument('--only-cache', action='store_true')
    a = p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []); lock = dev.slot(); t0 = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True); todo = MODULES if a.rebuild == 'all' else a.rebuild.split(',')
    for m in MODULES:
        if m in todo or (stale(m) and not a.only_cache): dev.build(m, None, a.h)
        else: dev.append(m)
    dev.unify()
    for name in list(materials.SPEC):      # the caches carry the materials of their build date: rebuild every material from the current SPEC
        old = bpy.data.materials.get(name)
        if old: new = materials.make(name); old.user_remap(new); bpy.data.materials.remove(old); new.name = name
    fixed = fins = turned = 0
    for me in {o.data for o in bpy.data.objects if o.type == 'MESH'}:     # zero-length edges and zero-area faces left by decimation (0.001 mm)
        bm = bmesh.new(); bm.from_mesh(me); n0 = len(bm.faces)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6); bmesh.ops.dissolve_degenerate(bm, dist=1.5e-5, edges=bm.edges[:])
        n1 = len(bm.faces); bm.verts.index_update(); r = repair(bm); fins += r[0]; turned += r[1]
        if n1 != n0 or any(r): bm.to_mesh(me); me.update(); fixed += n0-n1
        bm.free()
    print(f'degenerate faces removed: {fixed}, double faces: {fins}, parts with turned patches: {turned}')
    bike = bpy.data.collections.new('MT09_2024'); bpy.context.scene.collection.children.link(bike)
    for m in MODULES:
        c = bpy.data.collections.get(m)
        if c: bpy.context.scene.collection.children.unlink(c); bike.children.link(c)
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); comp = []; total = 0
    for m in MODULES:
        for o in sorted([o for o in bpy.data.collections[m].objects if o.type == 'MESH'], key=lambda o: o.name) if m in bpy.data.collections else []:
            t, bb = stats(o, dg); total += t; o['triangles'] = t
            comp.append(dict(name=o.name, module=m, web_node=f"{o['group']}__{o.data.materials[0].name}", group=o['group'], material=o.data.materials[0].name, triangles=t, bounds_mm=bb, master_only=bool(o.get('fine')), optional=bool(o.get('optional'))))
    (ROOT/'data').mkdir(exist_ok=True)
    (ROOT/'data/components.json').write_text(json.dumps(dict(units='mm', axes='x forward, y up, z rider right; origin on the ground midway between the axles', objects=len(comp), triangles=total, components=comp), indent=1, ensure_ascii=False), encoding='utf8')
    used = {c['material'] for c in comp}; spec = {k: {**{q: (list(w) if isinstance(w, tuple) else w) for q, w in v.items()}, 'used': k in used} for k, v in materials.SPEC.items()}
    (ROOT/'data/materials.json').write_text(json.dumps(dict(color_space='sRGB hex', materials=spec), indent=1, ensure_ascii=False), encoding='utf8')
    write_mounts(bike, {c['name'] for c in comp})
    s = bpy.context.scene; s.unit_settings.system = 'METRIC'; s.unit_settings.length_unit = 'MILLIMETERS'
    try:
        import studio; studio.setup('white')
    except ImportError: dev.studio(); dev.frame_pose(dev.camera(), 1)
    for i in bpy.data.images:
        if i.source == 'FILE' and not i.packed_file and i.users:
            try: i.pack()
            except RuntimeError as e: print('not packed', i.name, e)
    bpy.ops.wm.save_as_mainfile(filepath=a.out, compress=True, relative_remap=False)
    print(f'MASTER {len(comp)} objects, {total} triangles, {Path(a.out).stat().st_size/1e6:.1f} MB, {time.time()-t0:.0f} s')
if __name__ == '__main__': main()
