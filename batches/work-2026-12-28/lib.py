import json,sys
from pathlib import Path
from datetime import datetime,timezone
R=Path('/workspace/skill-library'); now=datetime.now(timezone.utc).isoformat()
pairs=[a.rsplit(':',1) for a in sys.argv[1:]]  # distilled/<vid>/agent-skill-<id>.json:cluster
L=json.load(open(R/'LIBRARY.json')); added=[]
for f,cid in pairs:
    d=json.load(open(R/f)); vid=d['source']['video_id']
    eid=f'cinematic-synth-{vid}'; n=2
    while any(e['id']==eid and d['id'] not in e['summary'] for e in L['entries']): eid=f'cinematic-synth-{vid}-{n}'; n+=1
    if not any(e['id']==eid for e in L['entries']):
        L['entries'].append({"id":eid,"video_id":vid,"url":d['source']['url'],"title":d['source']['title'],"topic":"cinematic-hybrid-synth",
          "transcript_source":"youtube-provided","transcript_file":f"raw/{vid}/raw.txt","summary":f"Skills: {d['id']} (folded into {cid})","skills":[cid]})
    added.append({"video_id":vid,"skill":d['id'],"cluster":cid})
L['entry_count']=len(L['entries']); L['updated_at']=now
L.setdefault('merge_log',[]).append({"at":now,"batch":"2026-12-28-synth-youtube-skill-hunt","folded":added})
(R/'LIBRARY.json').write_text(json.dumps(L,indent=2,ensure_ascii=False)+"\n")
I=json.load(open(R/'mcp-publish/index.json'))
allj=[json.load(open(p)) for p in sorted((R/'mcp-publish/skills').glob('*.json'))]
I['skills']=[{k:x.get(k) for k in ('id','name','goal','domain','tags','mcp_resource')} for x in allj]; I['count']=len(allj); I['updated_at']=now
(R/'mcp-publish/index.json').write_text(json.dumps(I,indent=2,ensure_ascii=False)+"\n")
print(len(added),'entries; library',L['entry_count'],'index',I['count'])
