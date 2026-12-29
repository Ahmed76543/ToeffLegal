"""Collects the finished state in delivery/ (brief 2, section 15) and writes delivery/manifest.json with size and SHA-256 of every file.
  python -I scripts/make_delivery.py [--check]        --check: only compare delivery/ with its manifest and with the current sources
Nothing from references/ is copied (the manufacturer's pictures are internal); only changed files are written; files no longer produced are reported, not deleted."""
import argparse, datetime, hashlib, json, shutil, sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]; D = R/'delivery'; J = lambda p: json.loads((R/p).read_text(encoding='utf8')) if (R/p).exists() else None
def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()
def plan():
    """delivery path -> source path or JSON object"""
    P = {}
    for a, b in (('MT09_2024_MASTER.blend', 'MT09_2024_MASTER.blend'), ('MT09_2024_WEB_ULTRA.glb', 'MT09_2024_ULTRA.glb'), ('MT09_2024_WEB.glb', 'MT09_2024_HIGH.glb'), ('MT09_2024_WEB_MOBILE.glb', 'MT09_2024_MOBILE.glb')): P['models/'+b] = R/'models'/a
    P['materials/materials.json'] = R/'data/materials.json'; P['materials/web_look.json'] = R/'data/web_look.json'; P['materials/color_variants.json'] = P['data/color_variants.json'] = R/'data/color_variants.json'
    for f in sorted((R/'textures').glob('*')):
        if f.suffix.lower() in ('.png', '.webp', '.json', '.jpg'): P['textures/'+f.name] = f
    for style in ('white', 'grey'):
        for f in sorted((R/'renders'/style).glob('*.*')) if (R/'renders'/style).exists() else []:
            if f.suffix in ('.png', '.webp') and '.part' not in f.name and '.raw' not in f.name: P[f'renders/{style}/{f.name}'] = f
    for base in ('360', '360_web'):
        for f in sorted((R/'renders'/base).rglob('*.*')) if (R/'renders'/base).exists() else []:
            if f.suffix in ('.png', '.webp', '.json') and '.part' not in f.name and '.raw' not in f.name: P[f'renders/{base}/'+f.relative_to(R/'renders'/base).as_posix()] = f
    for n in ('dimensions', 'mount_points', 'components', 'intended_overlaps'): P[f'data/{n}.json'] = R/f'data/{n}.json'
    for f in sorted((R/'accessories').glob('*')): P['data/accessories/'+f.name] = f
    V, A, S, perf = J('reports/validation.json') or {}, J('reports/appearance.json') or {}, J('reports/site_test.json'), J('reports/performance.json') or {}; C = {c['check']: c for c in V.get('checks', [])}
    P['validation/metrics.json'] = dict(generated=V.get('generated'), silhouette=V.get('silhouette_mean'), cloud_mm=V.get('scan_distance_mm'), appearance=A.get('mean', A), summary=V.get('summary'), checks=[{k: c.get(k) for k in ('check', 'status', 'value', 'limit', 'note')} for c in V.get('checks', []) if not isinstance(c.get('value'), (dict, list)) or len(str(c.get('value'))) < 300])
    P['validation/comparison.json'] = dict(generated=V.get('generated'), method='36 calibrated views, masks and measure unchanged (src/refcal/compare.py); appearance: src/appearance.py', silhouettes=V.get('silhouettes'), error_by_module_mm2=V.get('silhouette_error_by_module_mm2'), appearance=A, web_viewer=J('reports/viewer_look.json'))
    P['validation/geometry_errors.json'] = dict(generated=V.get('generated'), open=[c for c in V.get('checks', []) if c['status'] != 'ok'], web_completeness=J('reports/web_coverage.json'))
    P['validation/performance.json'] = {**perf, 'site_test': S} if S else perf
    for f in ['build.py', 'export.py', 'pack_glb.py', 'render.py', 'turntable.py', 'validate.py', 'quality.py', 'README.md']+[str(p.relative_to(R)) for q in ('src', 'scripts') for p in sorted((R/q).rglob('*')) if p.is_file() and p.suffix in ('.py', '.sh', '.md', '.json', '.mjs', '.html') and '__pycache__' not in p.parts]: P['scripts/'+Path(f).as_posix()] = R/f
    P['HANDOVER_TO_CODEX.md'] = R/'HANDOVER_TO_CODEX.md'; return P
def main():
    a = argparse.ArgumentParser(); a.add_argument('--check', action='store_true'); a = a.parse_args(); P = plan(); old = J('delivery/manifest.json') or dict(files={}); F = {}; new = 0; missing = [k for k, v in P.items() if isinstance(v, Path) and not v.exists()]; bad = []
    for k, v in P.items():
        if k in missing: continue
        q = D/k; b = None if isinstance(v, Path) else json.dumps(v, indent=1, ensure_ascii=False).encode('utf8'); h = sha(v) if b is None else hashlib.sha256(b).hexdigest()
        same = q.exists() and q.stat().st_size == (v.stat().st_size if b is None else len(b)) and sha(q) == h
        if a.check and not same: bad.append(k)
        if not a.check and not same:
            q.parent.mkdir(parents=True, exist_ok=True); t = q.with_name(q.name+'.tmp'); shutil.copyfile(v, t) if b is None else t.write_bytes(b); t.replace(q); new += 1
        F[k] = dict(bytes=v.stat().st_size if b is None else len(b), sha256=h)
    extra = [p.relative_to(D).as_posix() for p in D.rglob('*') if p.is_file() and p.name != 'manifest.json' and p.relative_to(D).as_posix() not in F] if D.exists() else []
    if not a.check:
        perf = J('reports/performance.json') or {}; M = dict(schemaVersion=1, bike='yamaha-mt-09-2024', title='Yamaha MT-09 Standard 2024', colours=['midnight_cyan', 'icon_blue', 'tech_black'], created=datetime.datetime.now().isoformat(timespec='seconds'), units='metre; +X forward, +Y up, +Z right side of the rider, origin on the ground midway between the axles',
            entry=dict(web='models/MT09_2024_HIGH.glb', desktop='models/MT09_2024_ULTRA.glb', phone='models/MT09_2024_MOBILE.glb', colours='data/color_variants.json', mounts='data/mount_points.json', handover='HANDOVER_TO_CODEX.md'), export=perf.get('export'), licence='own work; the pictures of the manufacturer were used for measuring only and are not included', files=dict(sorted(F.items())))
        D.mkdir(exist_ok=True); (D/'manifest.json').write_text(json.dumps(M, indent=1, ensure_ascii=False), encoding='utf8')
    print(f'delivery: {len(F)} files, {sum(f["bytes"] for f in F.values())/1e6:.1f} MB, {"different" if a.check else "written"} {len(bad) if a.check else new}'); [print('missing', m) for m in missing]; [print('not from the current state', e) for e in extra]; [print('differs', b) for b in bad]; sys.exit(1 if a.check and (bad or missing) else 0)
if __name__ == '__main__': main()
