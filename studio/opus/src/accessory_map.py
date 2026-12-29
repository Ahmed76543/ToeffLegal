"""Zubehör-Kompatibilität: ordnet jede Zubehörgruppe der Website den Serienteilen und Ankerpunkten des Modells zu.

Liest nur: data/components.json, data/mount_points.json (aus build.py) und die Website-Skripte accessories.js und fit.js.
Schreibt: accessories/compatibility.json und accessories/README.md. Ausführen mit isoliertem Python:
  python -I src/accessory_map.py [--site C:/Töfflegal/toeffcheck/img/studio]
"""
import argparse, json, re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Gruppen, die accessories.js beim Aktivieren eines Slots zusätzlich ausblendet, verschiebt oder festhält (Stand accessories.js, Zeilen 190–210)
EXTRA_HIDE = {'seatCover': ['stock_passengerSeat'], 'rearFender': ['stock_rearFender']}
RISER_MOVES = ['handlebar', 'grip', 'levers', 'mirror', 'controls']
LOWERING_MOVES = ['swingarm', 'stock_chain', 'stock_rearFender']
FIXED = ['frontWheel', 'rearWheel', 'rearAxle', 'frontAxle', 'stock_rearDisc']
# Slots, die laut accessories.js keinen Serienteil ersetzen, sondern ergänzen (keine stock_-Gruppe nötig)
ADDITIVE_NOTE = 'ergänzt das Serienmodell, kein Serienteil auszublenden'
# Slots mit Serienteil, deren Zubehör laut accessories.js am Serienteil bleibt (z. B. Kotflügelverlängerung)
KEEPS_STOCK = {'frontFender': 'Verlängerung am Serienkotflügel, Serienteil bleibt sichtbar'}
# Slots ohne eigenen Ankerpunkt, deren Zubehör einen Ankerpunkt eines anderen Slots nutzt
SHARED = {'rearSlider': 'rearDisc', 'frontWing': None}


def site_slots(js):
    slots = sorted(set(re.findall(r"case '([A-Za-z]+)'", js)))
    m = re.search(r"const replace = new Set\(\[(.*?)\]\)", js, re.S)
    replace = re.findall(r"'([A-Za-z]+)'", m.group(1)) if m else []
    return slots, replace


def fit_articles(fit):
    arts = defaultdict(list)
    for slot, variant, visible in re.findall(r'"slot": "([A-Za-z]+)", "variant": "([^"]*)"[^}]*?"visible": (true|false)', fit):
        arts[slot].append((variant, visible == 'true'))
    return arts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--site', default='C:/Töfflegal/toeffcheck/img/studio')
    a = ap.parse_args()
    site = Path(a.site)
    js = (site/'accessories.js').read_text(encoding='utf-8'); fit = (site/'fit.js').read_text(encoding='utf-8')
    slots, replace = site_slots(js); arts = fit_articles(fit)
    comps = json.loads((ROOT/'data/components.json').read_text(encoding='utf-8'))['components']
    mounts = json.loads((ROOT/'data/mount_points.json').read_text(encoding='utf-8'))['mounts']
    groups = defaultdict(lambda: dict(objects=0, triangles=0, web_nodes=set(), master_only=0))
    for c in comps:
        g = groups[c['group'].split('__')[0]]; g['objects'] += 1; g['triangles'] += c['triangles']
        if c.get('web_node'): g['web_nodes'].add(c['web_node'])
        if c.get('master_only'): g['master_only'] += 1
    by_slot = defaultdict(list)
    for m in mounts: by_slot[m['slot']].append(m)
    model_slots = sorted({g[6:] for g in groups if g.startswith('stock_') and g != 'stock_passengerSeat'} | set(by_slot))
    out = []
    for s in sorted(set(slots) | set(model_slots)):
        stock = [f'stock_{s}'] + EXTRA_HIDE.get(s, [])
        present = {g: groups[g] for g in stock if g in groups}
        ms = by_slot.get(s, [])
        a_s = arts.get(s, [])
        hides = s in replace or s in EXTRA_HIDE
        issues = []
        if s not in slots: issues.append('Slot nicht in accessories.js (neu im Modell)')
        if hides and not present: issues.append('accessories.js blendet einen Serienteil aus, den das Modell nicht hat')
        if present and not hides and s in slots and s not in KEEPS_STOCK: issues.append('Serienteil vorhanden, wird beim Zubehör nicht ausgeblendet (Überlagerung prüfen)')
        if not ms and s in SHARED and SHARED[s]: issues.append(f'kein eigener Ankerpunkt, nutzt die Ankerpunkte von {SHARED[s]}')
        elif not ms: issues.append('keine Ankerpunkte')
        missing = [m['id'] for m in ms if m.get('part') and not m.get('part_exists', True)]
        if missing: issues.append('Ankerpunkte ohne Bauteil: '+', '.join(missing))
        out.append(dict(
            slot=s, in_website=s in slots, website_hides_stock=hides,
            articles=len(a_s), visible_variants=sum(1 for v, vis in a_s if vis),
            stock_groups={g: dict(objects=d['objects'], triangles=d['triangles'], web_nodes=sorted(d['web_nodes']), master_only=d['master_only']) for g, d in present.items()},
            mounts=[dict(id=m['id'], part=m.get('part'), size=m.get('size'), position_mm=m['position_mm'], position_accessories_mm=m['position_accessories_mm'],
                         axis=m['axis'], forward=m['forward'], note=m.get('note', '')) for m in ms],
            moved_by_riser=s in RISER_MOVES, moved_by_lowering=f'stock_{s}' in LOWERING_MOVES,
            note=KEEPS_STOCK.get(s) or (ADDITIVE_NOTE if not hides and s in slots else ''), issues=issues))
    other = sorted(g for g in groups if not g.startswith('stock_'))
    res = dict(source=dict(accessories_js=str(site/'accessories.js'), fit_js=str(site/'fit.js'), components='data/components.json', mount_points='data/mount_points.json'),
               frame='Bike-Rahmen mm: x vorwärts, y oben, z rechts, Ursprung Boden zwischen den Achsen; accessories.js: x+715 (Ursprung unter der Hinterachse)',
               totals=dict(website_slots=len(slots), articles=sum(len(v) for v in arts.values()), visible_variants=sum(1 for k in arts for v, vis in arts[k] if vis),
                           model_slots_with_stock=sum(1 for r in out if r['stock_groups']), mounts=len(mounts)),
               riser_moves=RISER_MOVES, lowering_moves=LOWERING_MOVES, fixed_groups=FIXED, fixed_groups_present=[g for g in FIXED if g in groups],
               non_stock_groups=other, slots=out)
    dst = ROOT/'accessories'; dst.mkdir(exist_ok=True)
    (dst/'compatibility.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
    L = ['# Zubehör-Kompatibilität MT-09 2024', '',
         'Automatisch erzeugt von `src/accessory_map.py` aus `data/components.json`, `data/mount_points.json` sowie `accessories.js` und `fit.js` der Website (nur gelesen). Nicht von Hand bearbeiten; nach jedem `build.py` neu erzeugen.', '',
         f"Website: {res['totals']['website_slots']} Slots, {res['totals']['articles']} Artikel, {res['totals']['visible_variants']} sichtbare Varianten. Modell: {res['totals']['model_slots_with_stock']} Slots mit Serienteil, {res['totals']['mounts']} Ankerpunkte.", '',
         'Koordinaten: '+res['frame']+'. Ankerpunkte: lokale +Y = Achse (Schraubrichtung bzw. Flächennormale), lokale +X = Vorwärtsrichtung; Werte in `data/mount_points.json`.', '',
         f"Feste Gruppen für die Tieferlegung (accessories.js): {', '.join(FIXED)}; im Modell vorhanden: {', '.join(res['fixed_groups_present']) or 'keine'}.", '',
         '| Slot | Artikel | Varianten | Serienteil (Objekte / Dreiecke) | Blendet aus | Ankerpunkte | Hinweise |', '|---|---:|---:|---|:-:|---:|---|']
    for r in out:
        st = '<br>'.join(f"`{g}` ({d['objects']} / {d['triangles']:,})".replace(',', "'") for g, d in r['stock_groups'].items()) or '–'
        L.append(f"| {r['slot']} | {r['articles']} | {r['visible_variants']} | {st} | {'ja' if r['website_hides_stock'] else 'nein'} | {len(r['mounts'])} | {'; '.join(r['issues']) or r['note'] or 'ok'} |")
    L += ['', '## Ankerpunkte je Slot', '']
    for r in out:
        if not r['mounts']: continue
        L.append(f"**{r['slot']}**: " + '; '.join(f"`{m['id']}` {m['size'] or ''} @ {tuple(round(q) for q in m['position_mm'])}".replace('  ', ' ') for m in r['mounts']))
        L.append('')
    (dst/'README.md').write_text('\n'.join(L)+'\n', encoding='utf-8')
    n_issue = sum(1 for r in out if r['issues'])
    print(f"accessories: {len(out)} Slots, {n_issue} mit Hinweisen -> {dst}")


if __name__ == '__main__':
    main()
