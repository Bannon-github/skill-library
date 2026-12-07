#!/bin/bash
cd /workspace/skill-library
for v in "$@"; do
  echo "## $v"
  .venv/bin/yt-dlp --skip-download --write-subs --write-auto-subs --sub-langs "en-orig,en" --sub-format vtt --write-info-json --extractor-args youtube:player_client=tv,web_safari -o "/tmp/yt/%(id)s" "https://www.youtube.com/watch?v=$v" 2>&1 | grep -E "Destination|ERROR|no subtitles" | sed 's/\[download\].*Destination/Dest/' | head -4
  f=$(ls /tmp/yt/$v.en-orig.vtt /tmp/yt/$v.en.vtt 2>/dev/null | head -1)
  if [ -n "$f" ]; then .venv/bin/python batches/work-2026-12-07/vtt2raw.py $v $f; python3 -c "import json;d=json.load(open('/tmp/yt/$v.info.json'));print(d['title'],'|',d['channel'],d['duration'])" 2>/dev/null; else echo "NO_TRANSCRIPT $v"; fi
  sleep 40
done
