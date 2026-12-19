"""Bereitet die Teile einer Marke offline vor. Die Website bleibt unverändert."""
import argparse
from collections import Counter
from datetime import datetime
import importlib
import json
from pathlib import Path
import re
import sys

SCRIPTS = Path(__file__).resolve().parent
LOCAL = SCRIPTS.parent / '.local'
SUFFIXES = {'yamaha': '', 'kawa': 'K', 'honda': 'H', 'suzuki': 'S', 'ktm': 'T',
            'bmw': 'B', 'ducati': 'D', 'triumph': 'TR'}


def run_name(value):
    if not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}', value):
        raise argparse.ArgumentTypeError('Laufname ungültig.')
    return value


def load(file, optional=False):
    if not file.is_file():
        if optional:
            return {}
        raise SystemExit(f'Rohdaten fehlen: {file}. Kein Export erstellt.')
    raw = file.read_text(encoding='utf-8').strip()
    return json.loads(raw.removeprefix('x='))


def generate(brand, folder):
    # Jede Marke konfiguriert das Modul gen_yamaha für genau diesen Prozess.
    sys.path.insert(0, str(SCRIPTS))
    g = importlib.import_module('gen_yamaha')
    if brand == 'yamaha':
        rows = load(folder / 'motea_R.json')
        extra = load(folder / 'motea_R2.json', optional=True)
        for key, values in extra.items():
            rows.setdefault(key, []).extend(values)
        if 'xsr900' in extra:
            rows.setdefault('xsr900gp', []).extend(extra['xsr900'])
        parts = g.motea(rows) + g.wemoto(load(folder / 'wemoto_W.json', optional=True))
    else:
        importlib.import_module('gen_' + brand)
        raw = load(folder / f'motea_R{SUFFIXES[brand]}.json')
        products = list(raw['P'].values())
        errors = Counter(p['err'] for p in products if p.get('err'))
        if errors:
            print('Hinweis: Fehler in den Rohdaten, übersprungen:', dict(errors), flush=True)
        parts = g.motea({model: products for model in g.NAME})
    if not parts:
        raise SystemExit('Leeres Ergebnis. Kein Export erstellt.')
    return [[x.replace('ß', 'ss') if isinstance(x, str) and i not in (10, 11) else x
             for i, x in enumerate(part)] for part in parts]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('brand', choices=SUFFIXES)
    parser.add_argument('--run', type=run_name, default='uebernahme',
                        help='Ordner unter .local/imports/ mit Unterordner louis/')
    parser.add_argument('--check', action='store_true', help='Nur mit der letzten Übergabe vergleichen')
    args = parser.parse_args()
    batch = LOCAL / 'imports' / args.run
    parts = generate(args.brand, batch / 'louis')
    filename = f'gen_P{SUFFIXES[args.brand]}.json'
    if args.check:
        reference = LOCAL / 'imports' / 'uebernahme' / filename
        if not reference.is_file() or load(reference) != parts:
            raise SystemExit(f'Abweichung oder fehlende Referenz: {reference}')
        print(f'{args.brand}: {len(parts)} Einträge identisch.')
    else:
        out = LOCAL / 'prepared' / args.run / datetime.now().strftime('%Y%m%d-%H%M%S-%f')
        out.mkdir(parents=True, exist_ok=False)
        with (out / filename).open('x', encoding='utf-8') as file:
            json.dump(parts, file, ensure_ascii=False, indent=0)
        print(f'{len(parts)} Einträge zur Prüfung: {out / filename}')


if __name__ == '__main__':
    main()
