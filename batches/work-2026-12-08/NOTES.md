# 2026-12-08 morning hunt
- Env: .venv / mcp-server/.venv / sample-lab/.venv were missing (box refresh) -> rebuilt with SKILL_LIBRARY_TRANSLATE=0 bash scripts/ensure_env.sh (log: ensure_env.log).
- Search: search.sh over queries.txt (8 queries) -> search.out
- Router: route1.log, route2.log (9 ids; 8 CANDIDATES_READY, wC7rc_53NiM STOP no transcript track)
- Distilled: make_skills.py (7 skills), all quality OK + novelty NOVEL, folded via pipeline/compact/fold_in.py, LIBRARY/index via lib.py
- Rejected: zYYtvQayXHc (distilled/zYYtvQayXHc/REJECTED.md)
- pre-fold-backup/: copies of LIBRARY.json, index.json, aliases.json and touched cluster json/md before folding
- Nothing committed or pushed.
