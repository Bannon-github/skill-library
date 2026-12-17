#!/bin/bash
# usage: run.sh iterN
cd "$(dirname "$0")"; export LAB=/workspace/skill-library/sample-lab; P=/home/box/audio-tools/bin/python
$P mkrecipe.py >/dev/null && $P render.py recipe.json $1.wav 2>&1 | tail -1 | python3 -c "import json,sys;d=json.loads(sys.stdin.read());c=d['checks'];print(d['score'],d['pass'],d['lufs'],d['tp'],{k:v for k,v in d['subs'].items() if v<1},'M6',d['vals']['M6'],'M7',d['vals']['M7'],'clicks',c['click_scan_n'],c['click_scan_times_s'][:12],c['section_lufs'],c['section_centroid_hz'])"
$P bands.py $1.wav
