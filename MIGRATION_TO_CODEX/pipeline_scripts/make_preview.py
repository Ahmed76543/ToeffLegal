# Vorschau-Build fuer das Artifact (max. 512 Dateien): Kategorieseiten der neuen Modelle weglassen,
# Links darauf in Text umwandeln, SEO-Map in index.html kuerzen.
import os, re, io, shutil, sys
W = 'C:/Users/ahmed/AppData/Local/Claude-Data/claude_pzs8sxrjxfjjc/scratch-workspaces/1ddca0e7-fbf7-4ef5-a3d1-729d36820e77/e1e89587-bccf-468c-9332-7df06962169a/scratch-2026-12-05-8514b4/'
SP = 'C:/Users/ahmed/AppData/Local/Temp/claude/s/072953885659/scratchpad/'
SRC, DST = W + 'toeffcheck', W + 'preview'
drop = set(re.findall(r"'((?:yamaha|kawasaki|honda|suzuki|ktm|bmw|ducati|triumph)-[a-z0-9-]+)'\)", io.open(SP + 'patch_yamaha.py', encoding='utf-8').read() + io.open(SP + 'patch_kawa.py', encoding='utf-8').read() + io.open(SP + 'patch_honda.py', encoding='utf-8').read() + io.open(SP + 'patch_suzuki.py', encoding='utf-8').read() + io.open(SP + 'patch_ktm.py', encoding='utf-8').read() + io.open(SP + 'patch_bmw.py', encoding='utf-8').read() + io.open(SP + 'patch_ducati.py', encoding='utf-8').read() + io.open(SP + 'patch_triumph.py', encoding='utf-8').read()))
assert len(drop) == 122, len(drop)
if os.path.exists(DST): shutil.rmtree(DST)
for r, ds, fs in os.walk(SRC):
    rel = os.path.relpath(r, SRC).replace(os.sep, '/')
    top = rel.split('/')[0]
    if rel != '.' and (top in drop or top.startswith(('tools', '.'))): ds[:] = []; continue
    for f in fs:
        if f.startswith('.'): continue
        os.makedirs(os.path.join(DST, rel), exist_ok=True)
        shutil.copy2(os.path.join(r, f), os.path.join(DST, rel, f))
alt = '|'.join(map(re.escape, sorted(drop, key=len, reverse=True)))
A = re.compile(r'<a href="(?:\.\./|/)?(?:' + alt + r')/[^"]*"[^>]*>(.*?)</a>', re.S)
n = 0
for r, _, fs in os.walk(DST):
    for f in fs:
        if not f.endswith('.html'): continue
        p = os.path.join(r, f); s = io.open(p, encoding='utf-8').read()
        t, k = A.subn(r'\1', s)
        if f == 'index.html' and r == DST:
            t = re.sub(r"(\w+):'(?:" + alt + r")',", '', t)
        if t != s: io.open(p, 'w', encoding='utf-8').write(t); n += k
cnt = sum(len(fs) for _, _, fs in os.walk(DST))
print('Dateien', cnt, 'Links entfernt', n)
