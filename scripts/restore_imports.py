"""Stellt nur die lokalen Referenzdaten aus der privaten Übergabesicherung wieder her."""
import argparse
from hashlib import sha256
from pathlib import Path
import re
from zipfile import ZipFile

DEST = Path(__file__).resolve().parents[1] / '.local/imports/uebernahme'
ARCHIVE_SHA256 = '50adc745452c944cba3ae0aaafbfa0988e3de8225a870377dd7fc6b0027b5c87'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    args = parser.parse_args()
    if DEST.exists():
        parser.error(f'Ziel existiert bereits. Keine Änderung: {DEST}')
    with args.archive.open('rb') as source:
        if sha256(source.read()).hexdigest() != ARCHIVE_SHA256:
            parser.error('Falsches Archiv oder abweichende Prüfsumme.')
        source.seek(0)
        with ZipFile(source) as backup:
            files = {'index_pre54.html': backup.read('ToeffLegal/toeffcheck/index.html')}
            for name in backup.namelist():
                rel = name.removeprefix('Claude/scratchpad/')
                if re.fullmatch(r'louis/motea_R[A-Z]+(?:_part|_wip)?\.json|gen_P[A-Z]+\.json|'
                                r'parts_pre\d+\.js|build_seo_pre\d+\.py|index_before_[a-z]+\.html', rel):
                    files[rel] = backup.read(name)
    if len(files) != 43:
        parser.error('Unvollständige Referenzdaten.')
    DEST.mkdir(parents=True, exist_ok=False)
    (DEST / 'louis').mkdir()
    for rel, data in files.items():
        with (DEST / rel).open('xb') as file:
            file.write(data)
    print(f'{len(files)} Referenzdateien wiederhergestellt in {DEST}')


if __name__ == '__main__':
    main()
