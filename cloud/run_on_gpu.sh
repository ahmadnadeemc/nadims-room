#!/usr/bin/env bash
# Render on a Linux GPU machine. Run from the unzipped package:  bash cloud/run_on_gpu.sh
# Optional: VIEWS=01 WIDTH=2200 SAMPLES=160 BLENDER=/path/to/blender
# One object instead of the room: ASSET=iphone_cosmic_orange
set -euo pipefail
cd "$(dirname "$0")/.."
B="${BLENDER:-blender}"
run() {
  "$B" -b --factory-startup --python-exit-code 1 --python blender/render.py -- --device gpu \
    --model "out/models/$1.json" --views "$2" --width "${WIDTH:-2200}" --samples "${SAMPLES:-160}" --out out/renders
}
if [ -n "${ASSET:-}" ]; then
  run "asset_$ASSET" "${VIEWS:-all}"
elif [ -n "${VIEWS:-}" ]; then
  run model "$VIEWS"
else
  run model all
  run model_stand 12
  run model_walk 13
fi
echo "ALL DONE"
