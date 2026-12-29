"""Serves the unchanged viewer of the website with the new GLB files for a measurement in the browser. The website folder is only read.
  python -I scripts/viewer_bench.py [--port 8123]      then open (all levels, twice: &save=1&run=1&queue=MT09_2024_WEB_ULTRA.glb:1,...)
  python -I scripts/viewer_bench.py --report           writes the measured values to reports/performance.json
  single model: http://127.0.0.1:8123/bench.html?glb=MT09_2024_WEB.glb   (result: window.result and text below the picture)
Copies viewer.js, its libraries and the models into .bench/ (not delivered, may be deleted at any time)."""
import argparse, datetime, functools, http.server, json, shutil
from pathlib import Path
R = Path(__file__).resolve().parents[1]; SITE = R.parents[1]/'toeffcheck/img/studio'; B = R/'.bench'
def report():
    """measured values of the bench page (.bench/shots/bench_<run>_<file>.json) -> reports/performance.json, field viewer"""
    F = R/'reports/performance.json'; perf = json.loads(F.read_text('utf8')); D = {}; name = {'MT09_2024_WEB.glb': 'HIGH', 'MT09_2024_WEB_MOBILE.glb': 'MOBILE', 'MT09_2024_WEB_ULTRA.glb': 'ULTRA', 'ALT.glb': 'bisheriges Modell der Website'}
    for f in sorted((B/'shots').glob('bench_*.json')): _, run, g = f.stem.split('_', 2); D.setdefault(name.get(g+'.glb', name.get(g, g)), {})[run] = json.loads(f.read_text('utf8'))
    c = lambda x: f'{x:.1f}'.replace('.', ','); n = lambda x: f'{x:,}'.replace(',', "'"); L = []; size = {k: perf['export'][e]['gzip_bytes']/1e6 for k, e in (('HIGH', 'web'), ('MOBILE', 'mobile'), ('ULTRA', 'ultra'))}
    for k in ('HIGH', 'ULTRA', 'MOBILE', 'bisheriges Modell der Website'):
        a, b = D[k]['1'], D[k].get('2', D[k]['1']); L.append(f"| {k} | {a['mb']:.1f} MB | {a['first_picture_ms']/1000:.2f} s | {b['first_picture_ms']/1000:.2f} s | {n(b['triangles'])} | {b['draw_calls']} | {b['frame_ms_median']:.1f} ms | {b['frame_ms_p95']:.1f} ms |")
    x = D['HIGH']['1']; text = f"im unveränderten `viewer.js`, lokaler Server auf diesem Rechner ({x['gpu'].split(',')[1].strip() if ',' in x['gpu'] else x['gpu']}, Ansicht {x['view'].replace('x', ' × ')} Pixel), beim Drehen über 240 Bilder.\n\n| Stufe | Datei | erstes Bild, erster Aufruf | erstes Bild, danach | Dreiecke mit Schatten | Draw Calls | Bildzeit Median | Bildzeit 95 % |\n|---|---:|---:|---:|---:|---:|---:|---:|\n"+'\n'.join(L)+f"\n\nEine Bildzeit von 16,7 ms sind 60 Bilder pro Sekunde, die Grenze des Bildschirms. **Nicht gemessen:** Telefone und das Laden über das Internet. Gerechnet braucht die Übertragung (gzip) bei 20 Mbit/s für HIGH {c(size['HIGH']*8/20)} s, für MOBILE {c(size['MOBILE']*8/20)} s und für ULTRA {c(size['ULTRA']*8/20)} s."
    perf['viewer'] = dict(measured=datetime.datetime.now().isoformat(timespec='seconds'), method='scripts/bench/bench.html: unchanged viewer.js of the website, other GLB; run 1 = first visit, run 2 = repeated', runs=D, text=text); F.write_text(json.dumps(perf, indent=1, ensure_ascii=False), encoding='utf8'); print(text)
p = argparse.ArgumentParser(); p.add_argument('--port', type=int, default=8123); p.add_argument('--report', action='store_true', help='only evaluate the stored measurements'); a = p.parse_args()
if a.report: report(); raise SystemExit
(B/'models').mkdir(parents=True, exist_ok=True)
shutil.copytree(SITE, B/'img/studio', dirs_exist_ok=True, ignore=shutil.ignore_patterns('sound')); [shutil.copyfile(f, B/f.name) for f in (R/'scripts/bench').glob('*.html')]; shutil.copyfile(SITE/'mt09.glb', B/'models/ALT.glb')
for f in (R/'models').glob('MT09_2024_WEB*.glb'): shutil.copyfile(f, B/'models'/f.name)
http.server.SimpleHTTPRequestHandler.extensions_map.update({'.js': 'text/javascript', '.mjs': 'text/javascript', '.glb': 'model/gltf-binary', '.hdr': 'application/octet-stream'})
class H(http.server.SimpleHTTPRequestHandler):
    """also stores pictures of the viewer (PUT /shots/name.png), only below .bench/shots"""
    def do_PUT(s):
        n = Path(s.path).name; d = B/'shots'; d.mkdir(exist_ok=True); (d/n).write_bytes(s.rfile.read(int(s.headers['Content-Length']))); s.send_response(201); s.end_headers()
print('serving', B, 'on port', a.port, flush=True); http.server.ThreadingHTTPServer(('127.0.0.1', a.port), functools.partial(H, directory=str(B))).serve_forever()
