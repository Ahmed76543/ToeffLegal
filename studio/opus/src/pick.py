"""Which parts lie under a pixel? Prints the first hits along the calibrated viewing ray: object, material, bike coordinates (mm).

  blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/pick.py -- [--modules tail,bodywork] [--hits 4] 14:1000:391 11:720:395 ...
Pixels are frame:u:v in the 2000 x 1125 reference images. Reads the module caches."""
import bpy, sys, argparse
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE/'refcal')]
import dev, look, views
from mathutils import Vector
from kit import from_bl, to_bl
def main():
    p = argparse.ArgumentParser(); p.add_argument('px', nargs='+'); p.add_argument('--modules', default=''); p.add_argument('--hits', type=int, default=4)
    a = p.parse_args(sys.argv[sys.argv.index('--')+1:]); lock = dev.slot(); bpy.ops.wm.read_factory_settings(use_empty=True)
    [dev.append(m) for m in (a.modules.split(',') if a.modules else look.MODULES)]
    for o in bpy.data.objects:
        if o.get('optional'): o.hide_viewport = True
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene
    for q in a.px:
        k, u, v = (float(t) for t in q.split(':')[:3]); o, d = views.ray(int(k), (u, v)); o, d = np.atleast_2d(o)[0], np.atleast_2d(d)[0]; e = Vector((to_bl(o+d)-to_bl(o)).tolist()).normalized(); c = Vector(to_bl(o).tolist()); out = []
        for _ in range(a.hits):
            ok, h, n, f, ob, _m = sc.ray_cast(dg, c, e)
            if not ok: break
            out.append(f"{ob.name} [{ob.data.materials[0].name if ob.data.materials else '-'}] {np.round(from_bl(np.array(h)), 1).tolist()}"); c = h+e*2e-4
        print('PICK', q, ' | '.join(out) or 'nothing')
if __name__ == '__main__': main()
