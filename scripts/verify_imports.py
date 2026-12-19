"""Vergleicht die sechs vollständig vorhandenen Rohdatenbestände offline."""
from pathlib import Path
import importlib
import json
import re
import subprocess
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
from prepare import LOCAL, SUFFIXES

BRANDS = ('honda', 'suzuki', 'ktm', 'bmw', 'ducati', 'triumph')
SNAPSHOT = LOCAL / 'imports/uebernahme'


def read(name):
    path = SNAPSHOT / name
    if not path.is_file():
        raise SystemExit(f'Lokale Sicherung fehlt: {path}. Siehe ENTWICKLUNG.md.')
    return path.read_text(encoding='utf-8')


def model_data(index):
    models = re.search(r'const MODELS=\[(.*?)\n\];', index, re.S)
    slugs = re.search(r'const SEO=\{([^}]*)\}', index)
    if not models or not slugs:
        raise SystemExit('Modell- oder SEO-Liste fehlt.')
    # Bei Suzuki änderte sich die Reihenfolge der Schlüssel.
    return models[1], sorted(re.findall(r"(\w+):'([^']+)'", slugs[1]))


def replay():
    # Die alten Vorher-Stände sind Eingabedaten. Kein Zurückkopieren nach tools/.
    for n, brand in enumerate(('kawa', *BRANDS), 47):
        parts = json.loads(read('gen_P' + SUFFIXES[brand] + '.json'))
        add = importlib.import_module(f'brand_add.add{n}')
        js, py = add.replay(parts, read(f'parts_pre{n}.js'), read(f'build_seo_pre{n}.py'))
        if js != read(f'parts_pre{n+1}.js') or py != read(f'build_seo_pre{n+1}.py'):
            raise SystemExit(f'{brand}: Abweichung in den historischen Teilelisten.')
    for i, brand in enumerate(BRANDS):
        after = f'index_before_{BRANDS[i+1]}.html' if i+1 < len(BRANDS) else 'index_pre54.html'
        patch = importlib.import_module('patch_' + brand)
        index = patch.replay(read(f'index_before_{brand}.html'))
        if model_data(index) != model_data(read(after)):
            raise SystemExit(f'{brand}: Abweichung in den historischen Modelllisten.')
    print('7 historische Teileimporte und 6 Modellerweiterungen stimmen überein.')


def main():
    if not SNAPSHOT.is_dir():
        raise SystemExit('Lokale Sicherung fehlt. Wiederherstellung siehe ENTWICKLUNG.md.')
    for brand in BRANDS:
        result = subprocess.run([sys.executable, '-I', '-B', '-X', 'utf8',
                                 str(SCRIPTS / 'prepare.py'), brand, '--check'])
        if result.returncode:
            raise SystemExit(result.returncode)
    print('Alle sechs Importe entsprechen der Übergabe.')
    replay()


if __name__ == '__main__':
    main()
