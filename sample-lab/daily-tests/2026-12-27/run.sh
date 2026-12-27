#!/bin/bash
set -e
cd "$(dirname "$0")"
export LAB=/workspace/skill-library/sample-lab
P=/home/box/audio-tools/bin/python
$P mkrecipe.py >/dev/null
$P render.py recipe.json "$1.wav" 2>&1 | tail -1 | python3 -c "import json,sys;d=json.loads(sys.stdin.read());c=d['checks'];v=d['values'];print('score',d['score'],'pass',d['pass'],'lufs',d['lufs'],'tp',round(d['extra']['true_peak_dbtp'],2),'sub<1', {k:round(val,3) for k,val in d['subs'].items() if val<1},'M3',round(v['M3'],2),'M4',round(v['M4'],2),'M5',round(v['M5'],2),'M6',round(v['M6'],2),'M7',round(v['M7'],2),'M8',round(v['M8'],2),'M9',round(v['M9'],2),'M10',round(v['M10'],2),'M12',round(v['M12'],2),'clicks',c['click_scan_n'],c['click_scan_times_s'][:8],'sec_lufs',c['section_lufs'],'sec_cent',c['section_centroid_hz'],'info',c['info'])"
$P bands.py "$1.wav"
