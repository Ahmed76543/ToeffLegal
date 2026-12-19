"""Erzeugt eine vollständige Website in einem neuen, lokalen Ordner."""
import argparse
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
ROOT = SCRIPTS.parent
SITE = ROOT / 'toeffcheck'
PYTHON = [sys.executable, '-I', '-B', '-X', 'utf8']


def run(command, cwd, input_text=None):
    result = subprocess.run(command, cwd=cwd, input=input_text, capture_output=True,
                            encoding='utf-8', errors='replace')
    if result.returncode:
        sys.stderr.write(result.stdout + result.stderr)
        raise SystemExit(result.returncode)
    if result.stderr:
        sys.stderr.write(result.stderr)
    return result.stdout.strip()


def check_js(node, directory):
    html = (directory / 'toeffcheck/index.html').read_text(encoding='utf-8')
    blocks = re.findall(r'<script>(.*?)</script>', html, re.S)
    if not blocks:
        raise SystemExit('Inline-JavaScript fehlt in index.html.')
    for code in blocks:
        run([node, '--check', '-'], directory, code)
    for script in ('split_parts.js', 'parts.js'):
        run([node, '--check', 'tools/' + script], directory)


def compare(candidate):
    def files(base):
        return {p.relative_to(base) for p in base.rglob('*') if p.is_file()}

    old, new = files(SITE), files(candidate)
    changes = sorted((old ^ new) | {p for p in old & new
                                    if (SITE / p).read_bytes() != (candidate / p).read_bytes()})
    if changes:
        for rel in changes[:15]:
            print('  ', 'fehlt' if rel not in new else 'neu' if rel not in old else 'abweichend', rel)
        raise SystemExit(f'{len(changes)} Unterschiede zur Website. Original unverändert.')
    print(f'Alle {len(new)} Dateien stimmen bytegenau überein.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Bytevergleich mit toeffcheck/')
    args = parser.parse_args()
    node = shutil.which('node')
    if not node:
        raise SystemExit('Node.js fehlt im Suchpfad.')
    out = ROOT / '.local/builds' / datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    out.mkdir(parents=True, exist_ok=False)
    target = out / 'toeffcheck'
    print('Lokaler Build:', target, flush=True)
    # Ausschliesslich Kopien verwenden. build_seo.py kann Kategorieseiten löschen.
    shutil.copytree(ROOT / 'tools', out / 'tools', ignore=shutil.ignore_patterns('__pycache__'))
    target.mkdir()
    for item in SITE.iterdir():
        if item.is_file() and item.name != 'sitemap.xml':
            shutil.copy2(item, target / item.name)
    for folder in ('img', 'fonts'):
        shutil.copytree(SITE / folder, target / folder)
    check_js(node, out)
    print(run([node, 'tools/split_parts.js'], out).splitlines()[-1])
    run(PYTHON + ['tools/build_seo.py'], out)
    check_js(node, out)
    print(run(PYTHON + [str(SCRIPTS / 'audit.py'), 'toeffcheck'], out))
    data = list((target / 'data').glob('*.json'))
    if not data:
        raise SystemExit('Keine Modelldaten erzeugt.')
    for file in data:
        parts = json.loads(file.read_text(encoding='utf-8'))
        if not parts or any(p['fit'] != [file.stem] for p in parts):
            raise SystemExit(f'Fehlende oder falsch zugeordnete Teile in {file.name}')
    print(f'{len(data)} Modelldateien geprüft.')
    if args.check:
        compare(target)


if __name__ == '__main__':
    main()
