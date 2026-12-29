#!/bin/bash
# Schnelltest einer Baugruppe aus den Modul-Caches (ohne MASTER zu schreiben):  bash src/quick.sh TAG module[,module2]
cd "$(dirname "$0")/.."; PY="/c/Users/ahmed/AppData/Local/Python/pythoncore-3.14-64/python.exe"; T="$1"; F="$2"
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup --disable-autoexec --python-exit-code 1 -P validate.py -- --cache "$T" --focus "$F" 2>&1 | grep -a "  REVIEW\|Traceback\|Error:" | grep -v "winding\|open edges\|triangles\|mount points\|seat height\|symmetry" | cut -c1-900
"$PY" -I src/refcal/compare.py --tag "$T" 2>&1 | cut -c1-330
"$PY" -I src/refcal/locate.py --tag "$T" --module "$F" --top ${3:-14} 2>&1 | cut -c1-170
