import re,sys,json
from pathlib import Path
R=Path('/workspace/skill-library')
vid,vtt=sys.argv[1],sys.argv[2]
lines=[];prev=None
for l in open(vtt,encoding='utf-8'):
    l=l.strip()
    if not l or '-->' in l or l.startswith(('WEBVTT','Kind:','Language:')) or l.isdigit(): continue
    l=re.sub(r'<[^>]+>','',l).strip()
    if l and l!=prev and (not lines or l!=lines[-1]): lines.append(l)
    prev=l
# drop rolling-caption duplicates
out=[]
for l in lines:
    if out and l.startswith(out[-1]): out[-1]=l
    elif out and out[-1].endswith(l): continue
    else: out.append(l)
d=R/'raw'/vid; d.mkdir(parents=True,exist_ok=True)
txt=' '.join(out)
(d/'raw.txt').write_text(txt+"\n"); (d/'transcript.txt').write_text("\n".join(out)+"\n")
(d/'fetch_note.json').write_text(json.dumps({"source":"youtube-provided captions via yt-dlp","file":Path(vtt).name},indent=1))
print(vid,len(txt.split()),'words')
