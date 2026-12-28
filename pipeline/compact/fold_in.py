"""Fold a newly distilled music skill into an existing cluster skill as a variant (keeps library compact).
Usage: python3 pipeline/compact/fold_in.py distilled/<vid>/agent-skill-<id>.json <cluster-id>
Archives nothing; adds variant + source + alias, and rewrites the cluster's skills/<cluster>.md section.
2026-12-28: only steps not already covered are kept; old cluster ids are resolved through mcp-publish/aliases.json to the revised skill (EDM pillars edm-* or separated skills)."""
import json, sys
from pathlib import Path
R=Path('/workspace/skill-library'); new=json.load(open(sys.argv[1])); cid=sys.argv[2]
cid=json.load(open(R/'mcp-publish/aliases.json')).get('aliases',{}).get(cid,cid)
p=R/'mcp-publish/skills'/f'{cid}.json'; d=json.load(open(p))
for k in ('merged_from','aliases','variants'): d.setdefault(k,[])
if new['id'] not in d['merged_from']:
    s=new.get('source',{})
    d['source'].setdefault('sources',[]).append({"from_skill":new['id'],"video_id":s.get('video_id'),"url":s.get('url'),"title":s.get('title')})
    # Keep only steps not already covered by the target skill, so folded skills do not re-bloat the library.
    import re
    def toks(t): return {w for w in re.findall(r"[a-z0-9]+", t.lower()) if len(w) > 2}
    existing=[toks(x['action']) for x in d.get('steps',[])]+[toks(a) for v in d['variants'] for a in v.get('steps',[])]
    kept=[]
    for x in new['steps']:
        t=toks(x['action'])
        if t and any(len(t & e)/max(1,len(t | e)) >= 0.5 for e in existing): continue
        kept.append(x['action'])
    d['variants'].append({"from_skill":new['id'],"name":new['name'],"goal":new['goal'],"steps":kept})
    d['merged_from'].append(new['id']); d['aliases'].append(new['id'])
p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+"\n")
A=json.load(open(R/'mcp-publish/aliases.json')); A['aliases'][new['id']]=cid
(R/'mcp-publish/aliases.json').write_text(json.dumps(A,indent=2)+"\n")
md=R/'skills'/f'{cid}.md'
md.write_text(md.read_text()+f"\n### {new['name']}\nSource: [{new['source'].get('title')}]({new['source'].get('url')}) · was `{new['id']}`\n"+("".join(f"- {a}\n" for a in kept) if kept else "- No new steps beyond this skill's existing procedure.\n"))
print('folded',new['id'],'->',cid)
