#!/bin/bash
cd /workspace/skill-library
while IFS= read -r q; do
  [ -z "$q" ] && continue
  echo "## $q $(date -Iseconds)"
  timeout 400 .venv/bin/python pipeline/search_youtube_topics.py "$q" --per-query 12 --top 8 --min-dur 240 --max-dur 3600 --skip-known 2>&1 | grep -viE 'older than 90' | tee -a batches/work-2026-12-11/search.log | tail -12
  sleep 8
done < batches/work-2026-12-11/queries_rest.txt
echo "SEARCH_DONE $(date -Iseconds)"
