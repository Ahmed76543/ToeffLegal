#!/bin/bash
# Everything after a good cycle (scripts/cycle.sh), resumable: finished pictures that are newer than the MASTER are skipped.
#   bash scripts/deliver.sh models      exports MOBILE, HIGH, ULTRA; completeness against the master; GLB check; accessory tests of the website; fit report; accessory map; accuracy report
#   bash scripts/deliver.sh pictures    colour data, studio pictures in white and grey for the three colours, 360-degree test series, WebP copies
#   bash scripts/deliver.sh finish      HANDOVER_TO_CODEX.md, delivery/ and its check
# "models" and "pictures" may run at the same time (two Blender processes). Settings: VIEWS (white), GREY (views in grey), SIZE, SAMPLES, STEP as environment variables.
cd "$(dirname "$0")/.."; BL="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; PY="/c/Users/ahmed/AppData/Local/Python/pythoncore-3.14-64/python.exe"; B="--factory-startup --disable-autoexec --python-exit-code 1"; bad=0
VIEWS=${VIEWS:-front_right,front_left,side_right,side_left,rear_right,rear_left}; SIZE=${SIZE:-2560x1440}; GREY=${GREY:-front_right,front_left,side_right,rear_left}; SAMPLES=${SAMPLES:-64}; STEP=${STEP:-45}; t0=$SECONDS
step() { local n="$1" t=$SECONDS; shift; "$@" > "reports/$n.log" 2>&1; local r=$?; echo "$n: exit $r, $((SECONDS-t)) s"; [ $r = 0 ] || { bad=1; grep -a "Error\|FEHLER\|assert" "reports/$n.log" | tail -3 | cut -c1-300; }; }
case "$1" in
models)
  for l in mobile web ultra; do step "export_$l" "$BL" -b $B -P export.py -- --level $l; done
  step web_coverage "$PY" -I scripts/web_coverage.py models/MT09_2024_WEB_MOBILE.glb models/MT09_2024_WEB.glb models/MT09_2024_WEB_ULTRA.glb; grep "covered" reports/web_coverage.log | cut -c1-200
  step glb_check "$BL" -b $B -P validate.py -- --glb-only
  step site_test "$PY" -I scripts/site_test.py models/MT09_2024_WEB_MOBILE.glb models/MT09_2024_WEB.glb models/MT09_2024_WEB_ULTRA.glb; grep -a "ok\|FEHLER" reports/site_test.log | cut -c1-200
  step accessory_fit "$PY" -I scripts/accessory_fit.py models/MT09_2024_WEB.glb
  step accessory_map "$PY" -I src/accessory_map.py; step accuracy "$PY" -I src/accuracy_report.py ;;
pictures)
  step variants "$BL" -b $B -P src/variants.py -- --json
  for c in midnight_cyan icon_blue tech_black; do for s in white grey; do V=$VIEWS; [ $s = grey ] && V=$GREY; step "render_${c}_$s" "$BL" -b models/MT09_2024_MASTER.blend $B -P render.py -- --view $V --size $SIZE --samples $SAMPLES --style $s --colour $c --out renders/$s; done; done
  step turntable "$BL" -b $B -P turntable.py -- --colours midnight_cyan,icon_blue,tech_black --step $STEP
  step web_images "$PY" -I scripts/web_images.py renders/360 --width 1600 --quality 84 ;;
finish) step handover "$PY" -I scripts/make_handover.py; step delivery "$PY" -I scripts/make_delivery.py; tail -8 reports/delivery.log | cut -c1-200; step delivery_check "$PY" -I scripts/make_delivery.py --check; tail -2 reports/delivery_check.log | cut -c1-200 ;;
*) echo "models | pictures | finish"; exit 2 ;;
esac
echo "$1: $((SECONDS-t0)) s, $([ $bad = 0 ] && echo ok || echo 'with errors')"; exit $bad
