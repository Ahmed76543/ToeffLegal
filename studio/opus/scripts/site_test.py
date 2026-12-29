"""Runs the website's own accessory test (tests/studio.mjs) against a new GLB without touching the website.

  python -I scripts/site_test.py models/MT09_2024_WEB.glb [more.glb ...]

The script copies the current tests/studio.mjs into a temporary folder, points its imports at the website files
(read only) and replaces only the GLB source by the given file. Prints the test's summary line per GLB and exits 1
if any test fails. Because the test is copied fresh on every run, changes Codex makes to tests/studio.mjs apply here.
"""
import subprocess, sys, tempfile, shutil, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = Path('C:/Töfflegal')


def run(glb):
    test = (SITE/'tests/studio.mjs').read_text(encoding='utf-8')
    base = (SITE/'toeffcheck').as_uri()
    t = test.replace("'../toeffcheck/", f"'{base}/")
    if "source('img/studio/mt09.glb')" not in t: raise SystemExit('tests/studio.mjs changed: GLB source line not found')
    t = t.replace("source('img/studio/mt09.glb')", 'readFileSync(process.argv[2])')
    node = shutil.which('node') or 'node'
    with tempfile.TemporaryDirectory() as d:
        f = Path(d)/'studio_check.mjs'; f.write_text(t, encoding='utf-8')
        r = subprocess.run([node, str(f), str(Path(glb).resolve())], capture_output=True, text=True, encoding='utf-8', timeout=600)
    out = [l for l in r.stdout.splitlines() if l.strip()]
    err = [l for l in r.stderr.splitlines() if l.strip() and "Couldn't load texture" not in l]
    return r.returncode, (out[-1] if out else ''), err[-6:]


def main():
    files = sys.argv[1:] or [str(ROOT/'models/MT09_2024_WEB.glb')]; bad = 0; res = {}
    for g in files:
        code, line, err = run(g); res[Path(g).name] = dict(exit=code, summary=line, errors=err)
        print(f"{Path(g).name}: {'ok' if code == 0 else 'FEHLER'} – {line}")
        for e in err if code else []: print('   ', e[:300])
        bad += code != 0
    (ROOT/'reports/site_test.json').write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding='utf-8')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
