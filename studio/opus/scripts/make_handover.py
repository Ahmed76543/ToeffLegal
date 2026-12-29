"""Writes HANDOVER_TO_CODEX.md from scripts/handover_template.md and the reports, so that no number is typed by hand.
  python -I scripts/make_handover.py        run after validate.py, export.py, site_test.py, render.py and turntable.py; before make_delivery.py
Texts that need judgement live in scripts/handover_website.md and scripts/handover_review.md. An unknown or empty field stops the script."""
import datetime, json, re, sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R)); import quality
J = lambda p, d=None: json.loads((R/p).read_text(encoding='utf8')) if (R/p).exists() else d
T = lambda p: (R/p).read_text(encoding='utf8').strip()
n = lambda x: f'{x:,}'.replace(',', "'")
def levels():
    E = J('reports/performance.json', {}).get('export', {}); rows = []
    for key, name in (('ultra', 'ULTRA'), ('web', 'HIGH'), ('mobile', 'MOBILE')):
        e = E[key]; rows.append(f"| `MT09_2024_{name}.glb` | {dict(ultra='grosse Bildschirme', web='Website', mobile='Telefone')[key]} | {e['bytes']/1e6:.2f} MB (gzip {e['gzip_bytes']/1e6:.2f}) | {n(e['glb_triangles'])} | {e['draw_calls']} | {e['materials']} |")
    M = J('data/components.json'); C = M['components']; tri = M['triangles']
    return '\n'.join([f"| `MT09_2024_MASTER.blend` | Blender-Quelle, {M['objects']} Objekte | {(R/'models/MT09_2024_MASTER.blend').stat().st_size/1e6:.0f} MB | {n(tri)} | – | {len({c.get('material') for c in C})} |"]+rows)
def turntable():
    out = []
    for f in sorted((R/'renders/360').glob('*/series.json')):
        s = json.loads(f.read_text(encoding='utf8')); im = [p for p in f.parent.glob('MT09_2024_*.png') if '.part' not in p.name and '.raw' not in p.name]
        if im: out.append((f.parent.name, len(im), sum(p.stat().st_size for p in im)/len(im)/1e6, s))
    if not out: raise SystemExit('renders/360 is empty')
    sec = [x.get('seconds') for _, _, _, s in out for x in s['pictures'].values() if x.get('seconds')]
    t = sum(sec)/len(sec) if sec else None; mb = sum(m for _, _, m, _ in out)/len(out); w = [p for p in (R/'renders/360_web').rglob('*.webp')]; kb = sum(p.stat().st_size for p in w)/max(len(w), 1)/1e3
    a = '; '.join(f'{c}: {k} Bilder' for c, k, _, _ in out)+f'. Je Bild {mb:.1f} MB PNG'+(f' und {kb:.0f} kB WebP' if w else '')
    return a+(f", Renderzeit {t:.0f} s. Hochgerechnet auf 1'080 Bilder: {t*1080/3600:.0f} Stunden, {mb*1.08:.1f} GB PNG, {kb*1080/1e6:.2f} GB WebP." if t else '.')
LABEL = {'silhouette IoU (36 views)': ('Umriss-Übereinstimmung (IoU, 36 Ansichten)', '{:.4f}'), 'edge distance mean mm': ('Kantenabstand im Mittel, mm', '{:.2f}'), 'edge distance p95 mm': ('Kantenabstand, 95 % darunter, mm', '{:.1f}'),
         'stereo cloud median mm': ('Abstand zur Stereo-Punktwolke, Median, mm', '{:.2f}'), 'wheelbase deviation mm': ('Radstand, Abweichung, mm', '{:.2f}'), 'length deviation mm': ('Länge, Abweichung vom Datenblatt, mm', '{:.1f}'),
         'unintended penetrations > 4 mm': ('ungewollte Durchdringungen über 4 mm', '{}'), 'visible unintended penetrations': ('davon sichtbar', '{}'), 'floating components': ('schwebende Teile', '{}'), 'visible floating components': ('davon sichtbar', '{}'),
         'closed parts with inverted normals': ('geschlossene Teile mit verkehrten Normalen', '{}'), 'parts with inconsistent winding': ('Teile mit uneinheitlicher Flächenrichtung', '{}'), 'parts with open edges': ('Teile mit offenen Kanten (meist gewollt: Rohre, Decals)', '{}'),
         'degenerate triangles': ('entartete Dreiecke', '{}'), 'z-fighting pairs': ('Z-Fighting-Paare', '{}'), 'missing textures': ('fehlende Texturen', '{}'), 'brightness difference dL (reference photos)': ('Helligkeitsabstand zu den Fotos, dL', '{:.2f}'),
         'inner edges correlation': ('Übereinstimmung der inneren Kanten', '{:.3f}'), 'GLB check failures': ('Fehler in der GLB-Prüfung', '{}')}
def table():
    v = J('reports/validation.json'); v['appearance'] = J('reports/appearance.json')['mean']; rows = ['| Messgrösse | Ist | Ziel | erreicht |', '|---|---:|---:|:-:|']
    for name, get, better, _, target in quality.KEY:
        x = get(v); label, fmt = LABEL[name]
        if x is None: raise SystemExit('metric missing: '+name)
        ok = '–' if target is None else 'ja' if (x >= target if better == 'max' else x <= target) else 'nein'
        rows.append(f"| {label} | {fmt.format(x)} | {'–' if target is None else ('≥ ' if better == 'max' else '≤ ' if target else '')+str(target)} | {ok} |")
    return '\n'.join(rows)
def fit():
    j = J('reports/accessory_fit.json'); g = j['groups']; tol = j['tolerance_mm']; loose = lambda k: [r for r in g if (r[k] or 0) > tol]; N, A = loose('worst_gap_new_mm'), loose('worst_gap_old_mm')
    worse = [r for r in N if r['worst_gap_new_mm'] > (r['worst_gap_old_mm'] or 0)+1]; better = [r for r in A if r['worst_gap_new_mm'] < r['worst_gap_old_mm']-1]; name = lambda L: ', '.join(f"`{r['slot']}/{r['variant']}` ({r['worst_gap_old_mm']:.0f} → {r['worst_gap_new_mm']:.0f} mm)" for r in L)
    return (f"Von {len(g)} Varianten stehen {len(N)} an mindestens einer Stelle mehr als {tol:.0f} mm vom Motorrad ab (mit dem alten Modell {len(A)}); das liegt an der vereinfachten Bauform der Zubehörteile und an festen Zahlen in `accessories.js`."
            +(f" Grösser geworden ist der Abstand bei: {name(worse)}." if worse else ' Bei keiner Variante ist der Abstand grösser geworden.')+(f" Kleiner geworden ist er bei: {name(better)}." if better else ''))
def look():
    j = J('reports/viewer_look.json'); name = dict(midnight_cyan='Midnight Cyan', icon_blue='Icon Blue', tech_black='Tech Black'); a = lambda c: sum(r['pixels']*abs(r['dL']) for r in c.values())/sum(r['pixels'] for r in c.values())
    return ', '.join(f"{name[c]} {a(j[c]):.1f}" for c in name)
def coverage():
    j = J('reports/web_coverage.json'); return ', '.join(f"{k} {100*j[f]['covered']:.1f} %" for k, f in (('ULTRA', 'MT09_2024_WEB_ULTRA.glb'), ('HIGH', 'MT09_2024_WEB.glb'), ('MOBILE', 'MT09_2024_WEB_MOBILE.glb')))
def gloss():
    j = J('reports/web_coverage.json'); return ', '.join(f"{k} {j[f]['paint_direction_error_deg']['median']:.1f}° im Mittel und höchstens {j[f]['paint_direction_error_deg']['p80']:.1f}° auf 80 % der Fläche" for k, f in (('ULTRA', 'MT09_2024_WEB_ULTRA.glb'), ('HIGH', 'MT09_2024_WEB.glb'), ('MOBILE', 'MT09_2024_WEB_MOBILE.glb')))
def main():
    val = J('reports/validation.json'); get = {k: q for k, q, *_ in quality.KEY}; vw = sorted(val.get('silhouettes', []), key=lambda s: s.get('iou', 1)) if isinstance(val.get('silhouettes'), list) else sorted(({'frame': k, **v} for k, v in (val.get('silhouettes') or {}).items()), key=lambda s: s.get('iou', 1))
    F = dict(date=datetime.datetime.now().strftime('%d.%m.%Y, %H:%M'), levels=levels, turntable=turntable, quality=table, website=lambda: T('scripts/handover_website.md'), review=lambda: T('scripts/handover_review.md'),
             mounts=lambda: len(J('data/mount_points.json')['mounts']), validated=lambda: J('reports/validation.json')['generated'],
             site_high=lambda: '«'+J('reports/site_test.json')['MT09_2024_WEB.glb']['summary']+'»', viewer=lambda: J('reports/performance.json')['viewer']['text'], fit=fit, look=look, coverage=coverage, gloss=gloss, ceiling=lambda: f"{100*J('reports/mask_ceiling.json')['iou_ceiling']:.1f} %", floor=lambda: f"{J('reports/mask_ceiling.json')['edge_floor_mm']:.1f}",
             iou=lambda: f"{100*get['silhouette IoU (36 views)'](val):.1f} %", edge=lambda: f"{get['edge distance mean mm'](val):.1f}", cloud=lambda: f"{get['stereo cloud median mm'](val):.1f}", weak=lambda: ', '.join(f"{s.get('frame', s.get('view'))} ({s['iou']:.3f})" for s in vw[:4]))
    t = T('scripts/handover_template.md')
    def fill(m):
        v = F[m.group(1)]; v = v() if callable(v) else v
        if v in (None, '', 0): raise SystemExit('empty field '+m.group(1))
        return str(v)
    t = re.sub(r'\{\{(\w+)\}\}', fill, re.sub(r'\{\{(\w+)\}\}', fill, t)); (R/'HANDOVER_TO_CODEX.md').write_text(t+'\n', encoding='utf8'); print('HANDOVER_TO_CODEX.md', len(t.splitlines()), 'lines')
if __name__ == '__main__': main()
