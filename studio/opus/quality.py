"""Quality cycle: compares the current measurements with the best state so far and keeps checkpoints.

  python -I quality.py [--label text] [--no-checkpoint] [--keep]

Reads reports/validation.json (validate.py + src/refcal/compare.py, unchanged measuring method and cameras).
Writes reports/history/<stamp>.json, reports/quality.md (now / best / target / trend), reports/best.json and, when the
state is a new best one, a checkpoint
checkpoints/<stamp>/ with the MASTER, the web files, data, reports and the module sources. Regressions are listed,
never hidden. The best state is never overwritten by a worse one.

New best state: no metric of the first group (MAIN: what a customer sees and what the web viewer needs) is worse than the best state
beyond its tolerance, at least one is better, and no other metric (counts of hidden details, p95) is worse by more than 25 %.
Until 22.12.2026 03:40 every single metric had to be at least equal: one more open edge blocked a clearly better model. The
measurements themselves are unchanged.
"""
import argparse, json, shutil, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
H = ROOT/'reports/history'; BEST = ROOT/'reports/best.json'


def chk(v, name):
    return next((c for c in v.get('checks', []) if c['check'] == name), None)


def count(v, name):
    c = chk(v, name)
    if c is None: return None
    x = c['value']
    if isinstance(x, dict): return x.get('count', len(x))
    if isinstance(x, list): return len(x)
    return 0 if x in (0, 'all', 'none') else x if isinstance(x, (int, float)) else None


def val(v, name, f=lambda x: x):
    c = chk(v, name)
    try: return None if c is None else f(c['value'])
    except Exception: return None


def glb_errors(v):
    n = [c for c in v.get('checks', []) if '.glb' in c['check'] and c['status'] != 'ok' and 'size' not in c['check']]
    return len(n) if any('.glb' in c['check'] for c in v.get('checks', [])) else None


# name, extractor, better, tolerance, target
KEY = [
    ('silhouette IoU (36 views)', lambda v: v.get('silhouette_mean', {}).get('iou'), 'max', .001, .98),
    ('edge distance mean mm', lambda v: v.get('silhouette_mean', {}).get('mean_mm'), 'min', .2, 3.0),
    ('edge distance p95 mm', lambda v: v.get('silhouette_mean', {}).get('p95_mm'), 'min', 1.0, None),
    ('stereo cloud median mm', lambda v: v.get('scan_distance_mm', {}).get('all', [None])[0], 'min', .1, 2.0),
    ('wheelbase deviation mm', lambda v: val(v, 'wheelbase mm', lambda x: abs(x-1430)), 'min', .2, 1.0),
    ('length deviation mm', lambda v: val(v, 'length mm (without plate)', lambda x: abs(x-2090)), 'min', 1.0, None),
    ('unintended penetrations > 4 mm', lambda v: count(v, 'unintended interpenetrations > 4 mm') if chk(v, 'unintended interpenetrations > 4 mm') else count(v, 'interpenetration between modules > 4 mm'), 'min', 0, None),
    ('visible unintended penetrations', lambda v: count(v, 'unintended visible interpenetrations > 4 mm'), 'min', 0, 0),
    ('floating components', lambda v: count(v, 'floating components (gap > 1.6 mm)'), 'min', 0, None),
    ('visible floating components', lambda v: count(v, 'visible floating components'), 'min', 0, 0),
    ('closed parts with inverted normals', lambda v: count(v, 'closed parts with inverted normals'), 'min', 0, 0),
    ('parts with inconsistent winding', lambda v: count(v, 'parts with inconsistent face winding'), 'min', 0, None),
    ('parts with open edges', lambda v: count(v, 'parts with open edges'), 'min', 0, None),
    ('degenerate triangles', lambda v: count(v, 'degenerate triangles (area < 0.001 mm2 or edge < 0.0001 mm)'), 'min', 0, None),
    ('z-fighting pairs', lambda v: count(v, 'z-fighting: coincident parallel faces of different parts'), 'min', 0, 0),
    ('missing textures', lambda v: count(v, 'missing textures'), 'min', 0, 0),
    ('brightness difference dL (reference photos)', lambda v: (v.get('appearance') or {}).get('dL'), 'min', .3, 5.0),
    ('inner edges correlation', lambda v: (v.get('appearance') or {}).get('edges'), 'max', .005, .80),
    ('GLB check failures', glb_errors, 'min', 0, 0),
]


MAIN = {'silhouette IoU (36 views)', 'edge distance mean mm', 'stereo cloud median mm', 'wheelbase deviation mm', 'visible unintended penetrations', 'visible floating components', 'closed parts with inverted normals',
        'z-fighting pairs', 'missing textures', 'brightness difference dL (reference photos)', 'inner edges correlation', 'GLB check failures'}


def metrics(v):
    m = {k: f(v) for k, f, *_ in KEY}
    m['frames_iou'] = {str(r['frame']): r['iou'] for r in v.get('silhouettes', [])}
    m['modules_cloud_median'] = {k: r[0] for k, r in v.get('scan_distance_mm', {}).items() if k not in ('columns', 'all', 'none')}
    m['modules_silhouette_error_mm2'] = {k: sum(r['total']) for k, r in v.get('silhouette_error_by_module_mm2', {}).get('modules', {}).items()}
    return m


def compare(now, best):
    better, worse = [], []
    for k, _, d, tol, _ in KEY:
        a, b = now.get(k), best.get(k)
        if a is None or b is None: continue
        diff = (a-b) if d == 'max' else (b-a)
        if diff > tol: better.append(k)
        elif diff < -tol: worse.append(k)
    reg = [f'frame {f}: IoU {best["frames_iou"][f]:.4f} -> {i:.4f}' for f, i in now['frames_iou'].items() if f in best.get('frames_iou', {}) and i < best['frames_iou'][f]-.005]
    reg += [f'{m}: cloud median {best["modules_cloud_median"][m]:.2f} -> {x:.2f} mm' for m, x in now['modules_cloud_median'].items() if m in best.get('modules_cloud_median', {}) and x > best['modules_cloud_median'][m]+.5]
    reg += [f'{m}: silhouette error {best["modules_silhouette_error_mm2"][m]:.0f} -> {x:.0f} mm2' for m, x in now['modules_silhouette_error_mm2'].items() if best.get('modules_silhouette_error_mm2', {}).get(m) and x > 1.2*best['modules_silhouette_error_mm2'][m]+2000]
    return better, worse, reg


def checkpoint(stamp):
    d = ROOT/'checkpoints'/stamp; d.mkdir(parents=True, exist_ok=True)
    for f in [ROOT/'models/MT09_2024_MASTER.blend', *sorted((ROOT/'models').glob('MT09_2024_WEB*.glb')), *sorted((ROOT/'data').glob('*.json')), ROOT/'reports/validation.json']:
        if f.exists(): (d/f.parent.name).mkdir(exist_ok=True); shutil.copy2(f, d/f.parent.name/f.name)
    (d/'src').mkdir(exist_ok=True)
    for f in [*ROOT.glob('*.py'), *(ROOT/'scripts').glob('*.*'), *(ROOT/'src').rglob('*.py'), *(ROOT/'src').rglob('*.json')]:           # every script, so that a checkpoint can be rebuilt on its own
        if '__pycache__' not in f.parts: t = d/f.relative_to(ROOT); t.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, t)
    return d


def fmt(x):
    return '–' if x is None else (f'{x:.4f}' if isinstance(x, float) and x < 1 else f'{x:.2f}' if isinstance(x, float) else str(x))


def main():
    sys.stdout.reconfigure(encoding='utf-8'); ap = argparse.ArgumentParser(); ap.add_argument('--label', default=''); ap.add_argument('--no-checkpoint', action='store_true'); ap.add_argument('--keep', action='store_true', help='store this state although the gate says no; best.json stays'); a = ap.parse_args()
    v = json.loads((ROOT/'reports/validation.json').read_text(encoding='utf-8')); ap_ = ROOT/'reports/appearance.json'
    if ap_.exists() and ap_.stat().st_mtime >= (ROOT/'models/MT09_2024_MASTER.blend').stat().st_mtime: v['appearance'] = json.loads(ap_.read_text(encoding='utf-8'))['mean']      # src/appearance.py --json, only if it belongs to this MASTER
    stamp = time.strftime('%Y%m%d_%H%M'); now = metrics(v)
    H.mkdir(parents=True, exist_ok=True); (H/f'{stamp}.json').write_text(json.dumps(dict(label=a.label, validation=v.get('generated'), metrics=now), indent=1, ensure_ascii=False), encoding='utf-8')
    best = json.loads(BEST.read_text(encoding='utf-8')) if BEST.exists() else None
    better, worse, reg = compare(now, best['metrics']) if best else ([k for k, *_ in KEY], [], [])
    hard = [k for k in worse if k in MAIN or (best and abs(now[k]-best['metrics'][k]) > .25*max(abs(best['metrics'][k]), 4))]; new_best = not hard and any(k in MAIN for k in better)
    if new_best:
        cp = None if a.no_checkpoint else checkpoint(stamp)
        BEST.write_text(json.dumps(dict(stamp=stamp, label=a.label, checkpoint=str(cp.relative_to(ROOT)) if cp else None, metrics=now), indent=1, ensure_ascii=False), encoding='utf-8')
    elif a.keep: print('kept as', checkpoint(stamp).relative_to(ROOT), '(not the best state by the gate)')
    ref = best['metrics'] if best else {}
    L = [f'# Qualitätszyklus – Stand {stamp} {a.label}'.rstrip(), '', f"Validierung vom {v.get('generated')}. Bester Stand bisher: {best['stamp'] if best else 'keiner'}. Ergebnis: **{'neuer bester Stand' if new_best else 'kein neuer bester Stand'}**.", '',
         '| Messgrösse | jetzt | bester Stand | Ziel | Trend |', '|---|---:|---:|---:|:-:|']
    for k, _, d, tol, tgt in KEY:
        t = '▲' if k in better else '▼' if k in worse else '='
        L.append(f'| {k} | {fmt(now.get(k))} | {fmt(ref.get(k))} | {fmt(tgt)} | {t} |')
    if reg: L += ['', '## Regressionen je Ansicht bzw. Baugruppe', ''] + [f'- {r}' for r in reg]
    se = sorted(now['modules_silhouette_error_mm2'].items(), key=lambda t: -t[1])
    if se: L += ['', '## Grösste Silhouettenfehler je Baugruppe (Summe über 36 Ansichten, mm²)', ''] + [f'- {m}: {x:,.0f}'.replace(',', "'") for m, x in se[:11]]
    worst = sorted(now['frames_iou'].items(), key=lambda t: t[1])[:6]
    if worst: L += ['', 'Schwächste Ansichten (IoU): ' + ', '.join(f'{f} ({i:.3f})' for f, i in worst)]
    (ROOT/'reports/quality.md').write_text('\n'.join(L)+'\n', encoding='utf-8')
    print('\n'.join(L[2:]))


if __name__ == '__main__':
    main()
