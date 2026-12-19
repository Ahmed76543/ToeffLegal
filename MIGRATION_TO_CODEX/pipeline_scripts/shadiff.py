# Diff preview/ gegen list_files-Ausgabe (sha256); _headers/robots.txt nie publizieren
import json,hashlib,os,sys
d=json.load(open(sys.argv[1],encoding='utf-8'))
live={f['path']:f.get('sha256') for f in d['files']}
W='C:/Users/ahmed/AppData/Local/Claude-Data/claude_pzs8sxrjxfjjc/scratch-workspaces/1ddca0e7-fbf7-4ef5-a3d1-729d36820e77/e1e89587-bccf-468c-9332-7df06962169a/scratch-2026-12-05-8514b4/preview/'
SKIP={'_headers','robots.txt'}
loc={os.path.relpath(os.path.join(r,f),W).replace(os.sep,'/') for r,_,fs in os.walk(W) for f in fs}-SKIP
ch=sorted(f for f in loc if live.get(f)!=hashlib.sha256(open(W+f,'rb').read()).hexdigest())
rm=sorted(set(live)-loc)
print(len(live),len(loc),'changed',len(ch),'remove',rm, file=sys.stderr)
print(json.dumps([{'as':f,'path':W+f} for f in ch]))
