#!/bin/bash
# full quality cycle: build (changed modules), validate, silhouettes, appearance, quality report.   bash scripts/cycle.sh "label"
cd "$(dirname "$0")/.."; BL="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; PY="/c/Users/ahmed/AppData/Local/Python/pythoncore-3.14-64/python.exe"; B="-b --factory-startup --disable-autoexec --python-exit-code 1"; F="grep --line-buffered -aE ^(MASTER|WARNING|APP|Error|Traceback|[0-9]+.mount|degenerate|[a-z]+:.[0-9]+.objects)|Error|fail"
t0=$SECONDS; "$PY" -I scripts/prebuild.py || { echo "prebuild failed"; exit 1; }; "$BL" $B -P build.py 2>&1 | $F | cut -c1-200; echo "build $((SECONDS-t0)) s"; t1=$SECONDS
("$BL" $B -P src/appearance.py -- --json reports/appearance.json --top 0 2>&1 | grep -a "APP mean\|Error" | cut -c1-200) & "$BL" $B -P validate.py > reports/validate.log 2>&1; v=$?; echo "validate exit $v $((SECONDS-t1)) s"; wait; [ $v = 0 ] || { grep -a "Error" reports/validate.log | tail -3; echo "validate failed: no report written"; exit 1; }
"$PY" -I src/refcal/compare.py | cut -c1-300; "$PY" -I quality.py --label "${1:-}" | head -60; echo "cycle $((SECONDS-t0)) s"
