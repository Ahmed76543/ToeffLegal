"""Rebuilds the module caches that are older than their source, in two parallel Blender processes (balanced by the last build times).
  python -I scripts/prebuild.py [--all | module ...]      build.py afterwards only assembles the caches"""
import json, subprocess, sys, time
from pathlib import Path
R = Path(__file__).resolve().parents[1]; C = R/'models/cache'; T = C/'build_times.json'; BL = r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
M = ['chassis', 'suspension', 'wheels', 'brakes', 'engine', 'exhaust', 'cooling', 'bodywork', 'tail', 'cockpit', 'lighting']; cost = dict(bodywork=240, engine=150, chassis=90, wheels=60, exhaust=60, suspension=60); cost.update(json.loads(T.read_text()) if T.exists() else {})
arg = sys.argv[1:]; todo = M if '--all' in arg else [m for m in arg if m in M] or [m for m in M if not (C/f'{m}.blend').exists() or (R/f'src/{m}.py').stat().st_mtime > (C/f'{m}.blend').stat().st_mtime]
G = [[], []]
for m in sorted(todo, key=lambda m: -cost.get(m, 40)): min(G, key=lambda g: sum(cost.get(q, 40) for q in g)).append(m)
code = "import sys,time; sys.path[:0]=[r'%s',r'%s']; import bpy,dev; L=dev.slot(); bpy.ops.wm.read_factory_settings(use_empty=True)\nimport traceback; bad=0\nfor m in %r:\n    t=time.time()\n    try: dev.build(m,None,1); print('TIME',m,round(time.time()-t),flush=True)\n    except Exception: traceback.print_exc(); bad=1\nsys.exit(bad)"
if subprocess.run([sys.executable, '-I', str(R/'scripts/lint.py')]).returncode: sys.exit(1)
old = [m for m in M if m not in todo and max((R/f'src/{q}.py').stat().st_mtime for q in ('kit', 'sdf', 'signals')) > (C/f'{m}.blend').stat().st_mtime]
if old: print('note: kit, sdf or signals changed after', ', '.join(old), '(--all rebuilds them)')
t = time.time(); print('stale:', ', '.join(todo) or 'none', flush=True); P = [subprocess.Popen([BL, '-b', '--factory-startup', '--disable-autoexec', '--python-exit-code', '1', '--python-expr', code % (R/'src', R, g)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf8', errors='replace') for g in G if g]; bad = 0
for p in P:
    out = p.communicate()[0]; bad |= p.returncode != 0
    for l in out.splitlines():
        if l.startswith('TIME'): _, m, s = l.split(); cost[m] = int(s)
        if any(k in l for k in ('WARNING', 'Error', 'Traceback', 'objects,', 'File "')) and 'CUEW' not in l: print(l[:220], flush=True)
T.write_text(json.dumps(cost)); print(f'prebuild {time.time()-t:.0f} s'); sys.exit(int(bad))
