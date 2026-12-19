set -e
SP=/c/Users/ahmed/AppData/Local/Temp/claude/s/072953885659/scratchpad; A=/c/Users/ahmed/AppData/Local/Temp/claude/s/072953885659
cd /c/Users/ahmed/AppData/Local/Claude-Data/claude_pzs8sxrjxfjjc/scratch-workspaces/1ddca0e7-fbf7-4ef5-a3d1-729d36820e77/e1e89587-bccf-468c-9332-7df06962169a/scratch-2026-12-05-8514b4
(cd $SP && python -I gen_triumph.py) | tail -1
cp $SP/parts_pre53.js tools/parts.js; cp $SP/build_seo_pre53.py tools/build_seo.py
python -I $A/add53.py | tail -1
node tools/split_parts.js | tail -1
PYTHONIOENCODING=utf-8 python tools/build_seo.py | tail -1
python -I $SP/audit.py toeffcheck | tail -1
python -I $SP/make_preview.py
