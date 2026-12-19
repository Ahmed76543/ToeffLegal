set -e
SP=/c/Users/ahmed/AppData/Local/Temp/claude/s/072953885659/scratchpad; A=/c/Users/ahmed/AppData/Local/Temp/claude/s/072953885659
cd /c/Users/ahmed/AppData/Local/Claude-Data/claude_pzs8sxrjxfjjc/scratch-workspaces/1ddca0e7-fbf7-4ef5-a3d1-729d36820e77/e1e89587-bccf-468c-9332-7df06962169a/scratch-2026-12-05-8514b4
(cd $SP && python -I gen_suzuki.py) | tail -1
cp $SP/parts_pre49.js tools/parts.js; cp $SP/build_seo_pre49.py tools/build_seo.py
python -I $A/add49.py | tail -1
node tools/split_parts.js | tail -1
PYTHONIOENCODING=utf-8 python tools/build_seo.py | tail -1
python -I $SP/audit.py toeffcheck | tail -1
rm -rf preview_live; cp -r preview preview_live; python -I $SP/make_preview.py
python -I - <<'PY'
import os,filecmp,json
W='C:/Users/ahmed/AppData/Local/Claude-Data/claude_pzs8sxrjxfjjc/scratch-workspaces/1ddca0e7-fbf7-4ef5-a3d1-729d36820e77/e1e89587-bccf-468c-9332-7df06962169a/scratch-2026-12-05-8514b4/'
def ls(d): return {os.path.relpath(os.path.join(r,f),d).replace(os.sep,'/') for r,_,fs in os.walk(d) for f in fs}
a,b=ls(W+'preview_live'),ls(W+'preview')
ch=sorted(f for f in b if f not in a or not filecmp.cmp(W+'preview_live/'+f,W+'preview/'+f,shallow=False))
json.dump({'files':[{'as':f,'path':W+'preview/'+f} for f in ch],'remove':sorted(a-b)},open('C:/Users/ahmed/AppData/Local/Temp/claude/s/072953885659/scratchpad/pubs.json','w'))
print('geaendert',len(ch),'entfernt',len(a-b))
PY
