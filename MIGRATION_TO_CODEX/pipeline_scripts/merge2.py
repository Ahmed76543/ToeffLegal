import io, json, re, sys
SP, WD = sys.argv[1], sys.argv[2]
louis = json.load(io.open(SP + '/louis/parts_off.json', encoding='utf-8'))
fcp = json.load(io.open(SP + '/louis/fc_parts.json', encoding='utf-8'))
mop = json.load(io.open(SP + '/louis/mo_parts.json', encoding='utf-8'))
IMG = json.load(io.open(SP + '/louis/all2.json', encoding='utf-8'))['img']

p = WD + '/tools/parts.js'; s = io.open(p, encoding='utf-8').read()
a = s.index(' // Louis bike-database')
HEAD = s[a:s.index(chr(10), a)]; b = s.index(' // Lücken gefüllt')
rest = s[:a] + s[b:]
# Bilder für manuelle Louis-Teile
def addimg(line):
    m = re.search(r'filter_article_number=(\d+)', line)
    if not m or 'img' in line or m.group(1) not in IMG: return line
    u = IMG[m.group(1)]
    if line.lstrip().startswith('{"'): return line.replace('{"c"', '{"img": %s, "c"' % json.dumps(u), 1)
    return line.replace('{c:', "{img:'%s',c:" % u, 1)
rest = '\n'.join(addimg(l) for l in rest.split('\n'))
present = set(re.findall(r'filter_article_number=(\d+)', rest)) | set(re.findall(r"url:'(https://www\.fc-moto[^']+)'", rest))
lines = []
for m, arr in list(louis.items()) + list(fcp.items()) + list(mop.items()):
    for o in arr:
        k = o['url'].split('filter_article_number=')[-1] if 'louis' in o['url'] else o['url']
        if k in present: continue
        present.add(k)
        lines.append(' ' + json.dumps(o, ensure_ascii=False, separators=(',', ':')) + ',')
blk = ' // Louis bike-database + FC-Moto + Motea CH, alle Modelle, Stand 06.12.2026\n' + '\n'.join(lines) + '\n'
s = rest[:a] + blk + rest[a:]
io.open(p, 'w', encoding='utf-8').write(s)
print('index Teile im Block:', len(lines), ' mit Bild:', sum('"img": "http' in l for l in lines))

q = WD + '/tools/build_seo.py'; bs = io.open(q, encoding='utf-8').read()
bak = io.open(SP + '/build_seo.bak.py', encoding='utf-8').read()
PV = {'mt07':'P_MT07','z900':'P_Z900','cb650r':'P_CB650R','st765':'P_ST765','monster':'P_MONSTER','gs1300':'P_GS1300','t700':'P_T700','adv890':'P_ADV890','duke390':'P_DUKE390','mt09':'P_MT09','trident':'P_TRIDENT'}
def seg(t, var):
    i = t.index(var + ' = ['); j = t.index('\n]', i); return i, j
for var in PV.values():
    i, j = seg(bs, var); bi, bj = seg(bak, var)
    bs = bs[:i] + bak[bi:bj] + bs[j:]
CK = {'kennzeichen': 'kennzeichenhalter'}
for m, arr in list(louis.items()) + list(fcp.items()) + list(mop.items()):
    var = PV[m]; i, j = seg(bs, var); sg = bs[i:j]; add = []
    for o in arr:
        if o['url'] in sg: continue
        note = o['info'].split('. ')[0].rstrip('.')
        nm = o['n'] + (' – ' + o['t'] if o['t'] and o['shop'] == 'Louis' else '')
        pr = ('EUR %.2f' if o['cur'] == 'EUR' else ('CHF %.2f' if o['shop'] == 'Motea CH' else 'CHF %.2f (ohne MWST)')) % o['v']
        add.append(' (%r,%r,%r,%r,%r,%r,%r,%r),' % (CK.get(o['c'], o['c']), o['br'], nm, pr, o['s'], note, o['shop'], o['url']))
    bs = bs[:j] + '\n' + '\n'.join(add) + bs[j:]
io.open(q, 'w', encoding='utf-8').write(bs)
print('seo ok')
