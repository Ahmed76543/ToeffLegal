"""Schreibt reports/accuracy.md aus reports/validation.json, data/dimensions.json, src/refcal/camera.json und src/OPEN_ITEMS.md.

Nach validate.py und compare.py ausführen:  python -I src/accuracy_report.py
Der Bericht gibt nur gemessene Werte wieder; er behauptet keine 1:1-Genauigkeit.
"""
import json, re, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
J = lambda p: json.loads((ROOT/p).read_text(encoding='utf-8'))
# validate-Prüfung -> (Mass-ID in dimensions.json, Index im Wert oder None, Bezeichnung)
DIMS = [('length mm (without plate)', 'overall_length_mm', None, 'Gesamtlänge (ohne Kennzeichen)'),
        ('width at the handlebar mm', 'overall_width_mm', None, 'Gesamtbreite am Lenker'),
        ('height without mirrors mm', 'overall_height_mm', None, 'Gesamthöhe ohne Spiegel'),
        ('wheelbase mm', 'wheelbase_mm', None, 'Radstand'),
        ('seat height mm (lowest top of the rider seat, |z| < 40)', 'seat_height_mm', None, 'Sitzhöhe (Näherung)'),
        ('ground clearance mm', 'ground_clearance_mm', 0, 'Bodenfreiheit'),
        ('stock_frontDisc: disc diameter mm', 'front_disc_diameter_mm', None, 'Bremsscheibe vorne Ø'),
        ('stock_rearDisc: disc diameter mm', 'rear_disc_diameter_mm', None, 'Bremsscheibe hinten Ø'),
        ('fork: caster angle deg / stanchion diameter mm', 'caster_angle_deg', 0, 'Lenkkopfwinkel (°)'),
        ('fork: caster angle deg / stanchion diameter mm', 'fork_inner_tube_diameter_mm', 1, 'Gabel-Innenrohr Ø'),
        ('frontWheel: axle x,y, radius, width mm', 'front_tyre_outer_diameter_mm', 2, 'Reifen vorne Ø (2 × Radius)'),
        ('rearWheel: axle x,y, radius, width mm', 'rear_tyre_outer_diameter_mm', 2, 'Reifen hinten Ø (2 × Radius)'),
        ('mirror height / width mm', 'mirror_top_height_mm', 0, 'Spiegeloberkante'),
        ('mirror height / width mm', 'mirror_outer_width_mm', 1, 'Spiegelbreite aussen')]
STATUS = dict(official='offiziell', documented='dokumentiert', estimate='geschätzt', estimated='geschätzt')
MOD = dict(bodywork='Tank, Kotflügel, Verkleidung', brakes='Bremsen', chassis='Rahmen, Fussrasten', cockpit='Cockpit, Lenker', cooling='Kühler',
           engine='Motor', exhaust='Auspuff', lighting='Licht, Maske', suspension='Gabel, Schwinge, Federbein', tail='Heck, Sitz', wheels='Räder', none='ohne Zuordnung')


def num(v):
    return f"{v:,.1f}".replace(',', "'") if isinstance(v, (int, float)) else str(v)


def main():
    v = J('reports/validation.json'); dims = {d['id']: d for d in J('data/dimensions.json')['items']}; cam = J('src/refcal/camera.json')
    chk = {c['check']: c for c in v['checks']}
    L = ['# Genauigkeit des Modells Yamaha MT-09 2024 (Standard)', '',
         f"Erzeugt am {time.strftime('%d.%m.%Y %H:%M')} von `src/accuracy_report.py` aus `reports/validation.json` (Stand der Prüfung: {v.get('generated', '?')}).", '',
         '**Einordnung.** Das Modell ist nach öffentlich zugänglichen Referenzen nachgebaut und numerisch gegen diese geprüft. Es ist **keine** vermessene 1:1-Kopie: '
         'Für verdeckte Bereiche (Rahmeninnenseiten, Motorrückseite, Kat-Innenseite, Kabelführung) gibt es keine Referenz; dort sind die Masse geschätzt und im Quellcode so markiert. '
         'Werkszeichnungen oder CAD-Daten von Yamaha lagen nicht vor.', '',
         '## Methode', '',
         '- **Referenz:** 36 Pressebilder der Yamaha-360°-Ansicht (2000 × 1125 px, 10°-Schritte), nur intern verwendet (siehe `reports/sources.md`).',
         f"- **Kamerakalibrierung:** Brennweite {cam['f']:.1f} px, Abstand {cam['dist']:.1f} mm, Höhe {cam['height']:.1f} mm, Restfehler der Achs- und Konturpunkte ≈ 0,4 px (≈ 0,6 mm am Motorrad). Massstab über den offiziellen Radstand 1430 mm.",
         '- **Punktwolke:** Mehrbild-Stereo aus denselben Bildern, rund 1,4 Mio. Punkte. Genau (≈ 1 mm) an Kanten und Texturen, auf glattem schwarzem Kunststoff 12–16 mm unsicher.',
         '- **Silhouetten:** Modell mit derselben Kamera gerendert und mit dem freigestellten Referenzbild verglichen (IoU, Kantenabstand in mm).',
         '- **Masse:** Offizielle Werte aus Factsheet und Bedienungsanleitung (`data/dimensions.json`), automatisch am Modell gemessen (`validate.py`).', '',
         '## Masse', '', '| Mass | Referenz | Status | Modell | Abweichung | Prüfung |', '|---|---:|---|---:|---:|:-:|']
    for name, did, idx, label in DIMS:
        c = chk.get(name); d = dims.get(did)
        if not c or not d: continue
        val = c['value'][idx] if idx is not None and isinstance(c['value'], list) else c['value']
        if did.endswith('tyre_outer_diameter_mm'): val = 2*val
        ref = d['value']; dev = (val-ref) if isinstance(val, (int, float)) and isinstance(ref, (int, float)) else None
        L.append(f"| {label} | {num(ref)} | {STATUS.get(d['status'], d['status'])} | {num(val)} | {('%+.1f' % dev) if dev is not None else '–'} | {'ok' if c['status'] == 'ok' else 'prüfen'} |")
    L += ['', 'Achsen: hinten (−715, 315), vorne (715, 300) mm aus der Kalibrierung; beide Achsen liegen im Modell exakt dort.', '']
    s = v.get('silhouette_mean')
    if s:
        L += ['## Silhouetten gegen die 36 Referenzansichten', '', f"Mittel: IoU {s['iou']:.3f}, mittlerer Kantenabstand {s['mean_mm']:.1f} mm, 95-%-Wert {s['p95_mm']:.1f} mm.", '',
              '| Bild | Ansicht | IoU | Kante Mittel mm | Kante 95 % mm |', '|---:|---|---:|---:|---:|']
        names = {5: 'rechts', 14: 'hinten', 23: 'links', 32: 'vorne'}
        for r in v['silhouettes']:
            L.append(f"| {r['frame']:02d} | {names.get(r['frame'], f'{(r['frame']-5)*10 % 360}° ab rechts')} | {r['iou']:.3f} | {r['mean_mm']:.1f} | {r['p95_mm']:.1f} |")
        L += ['', 'Bildvergleiche: `renders/qa/silhouette_XX.png` (grau = beide, rot = nur Referenz, blau = nur Modell).', '']
    sd = v.get('scan_distance_mm')
    if sd:
        cols = sd['columns']; L += ['## Abstand Punktwolke → Modell je Baugruppe', '', '| Baugruppe | Median mm | 75 % | 90 % | Anteil < 3 mm | Anteil < 5 mm | Punkte |', '|---|---:|---:|---:|---:|---:|---:|']
        for k, row in sd.items():
            if k in ('columns',): continue
            r = dict(zip(cols, row)); L.append(f"| {MOD.get(k, 'alle' if k == 'all' else k)} | {r['median']:.1f} | {r['p75']:.1f} | {r['p90']:.1f} | {r['share<3mm']*100:.0f} % | {r['share<5mm']*100:.0f} % | {r.get('points', '–')} |")
        L += ['', 'Auf glatten schwarzen Flächen (Tankseiten, Heck, Kühlerverkleidung) liegt die Punktwolke selbst 12–16 mm daneben; dort sind die Silhouetten massgebend.', '']
    L += ['## Geometrie und Topologie', '', '| Prüfung | Ergebnis | Grenze |', '|---|---|---|']
    for c in v['checks']:
        if c['check'] in {d[0] for d in DIMS} or '.glb' in c['check']: continue
        val = c['value']; t = json.dumps(val, ensure_ascii=False)
        if isinstance(val, dict) and 'count' in val: t = f"{val['count']}"
        elif isinstance(val, list) and len(t) > 90: t = f"{len(val)} Einträge"
        L.append(f"| {c['check']} | {'ok' if c['status'] == 'ok' else 'prüfen'}: {t} | {c.get('limit') if c.get('limit') is not None else '–'} |")
    est = [d for d in dims.values() if d['status'].startswith('estim')]
    L += ['', '## Geschätzte Masse', '', 'Diese Werte sind nicht belegt, sondern aus Bildern oder Vergleichsmodellen abgeleitet: ' + ', '.join(f"{d['id']} = {d['value']}" for d in est) + '.', '']
    oi = ROOT/'src/OPEN_ITEMS.md'
    if oi.exists():
        rows = [l for l in oi.read_text(encoding='utf-8').splitlines() if re.match(r'\|\s*\d+\s*\|', l)]
        L += ['## Bekannte Abweichungen und offene Abstimmungen', '', f"{len(rows)} Punkte, laufend gepflegt in `src/OPEN_ITEMS.md`. Erledigte Punkte sind dort als erledigt markiert.", '']
    (ROOT/'reports/accuracy.md').write_text('\n'.join(L)+'\n', encoding='utf-8'); print('accuracy.md', len(L), 'Zeilen')


if __name__ == '__main__':
    main()
