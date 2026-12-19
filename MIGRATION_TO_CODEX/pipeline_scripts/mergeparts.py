import io, json, re, sys
SP, WD = sys.argv[1], sys.argv[2]
parts = json.load(io.open(SP + '/louis/parts.json', encoding='utf-8'))
p = WD + '/toeffcheck/index.html'; s = io.open(p, encoding='utf-8').read()
present = set(re.findall(r'filter_article_number=(\d+)', s))
lines, n = [], 0
for m, arr in parts.items():
    for o in arr:
        art = o['url'].split('filter_article_number=')[-1]
        if art in present: continue
        lines.append(' ' + json.dumps(o, ensure_ascii=False) + ',')
        n += 1
a = 'const PARTS=[\n'
assert s.count(a) == 1
s = s.replace(a, a + ' // Louis bike-database, alle Modelle, Stand 06.12.2026\n' + '\n'.join(lines) + '\n')
io.open(p, 'w', encoding='utf-8').write(s)
print('index +', n)
q = WD + '/tools/build_seo.py'; b = io.open(q, encoding='utf-8').read()
PV = {'mt07':'P_MT07','z900':'P_Z900','cb650r':'P_CB650R','st765':'P_ST765','monster':'P_MONSTER','gs1300':'P_GS1300','t700':'P_T700','adv890':'P_ADV890','duke390':'P_DUKE390','mt09':'P_MT09','trident':'P_TRIDENT'}
CK = {'kennzeichen':'kennzeichenhalter'}
for m, arr in parts.items():
    var = PV[m]
    i = b.index(var + ' = [')
    j = b.index('\n]', i)
    seg = b[i:j]
    add = []
    for o in arr:
        if o['url'] in seg: continue
        note = o['info'].split('. ')[0].rstrip('.')
        add.append(' (%r,%r,%r,%r,%r,%r,%r,%r),' % (CK.get(o['c'], o['c']), o['br'], o['n'] + (' – ' + o['t'] if o['t'] else ''), 'EUR %.2f' % o['v'], o['s'], note, 'Louis', o['url']))
    b = b[:j] + '\n' + '\n'.join(add) + b[j:]
io.open(q, 'w', encoding='utf-8').write(b)
print('seo ok')
