import json
r=json.load(open('recipe_base.json'))
r.update(title="Fading Coast",slug="fading-coast",date="2026-12-27",key="E minor",bpm=90,bars=40,drumsIn=4,inspiration={"song":"Faded","artist":"Alan Walker"})
def ch(name,bass,rh,st): return {"name":name,"bass":bass,"low":bass+12,"rhodes":rh,"strings":st,"saw":st}
r["chordsBar"]=[ch("Em9",40,[52,55,59,62,66],[55,59,64,67]),ch("Am7",33,[52,57,60,64,67],[57,60,64,69]),
 ch("Cmaj7",36,[52,55,59,60,64],[55,60,64,67]),ch("Dadd9",38,[50,54,57,62,64],[54,57,62,66])]
r["sections"]=[{"name":n,"b":b} for n,b in [("intro",[0,4]),("groove_verse",[4,8]),("build1",[8,12]),("drop1",[12,20]),("breakdown",[20,24]),("build2",[24,28]),("drop2_lift",[28,36]),("outro",[36,40])]]
r["chosen_skills"]=["arrangement-loop-to-song-build-drop","harmony-chords-voicing-and-slow-motion","scales-modes-and-melody-writing","pad-supersaw-unison-detune-width","synth-strings-choir-ensemble-layers","bass-design-sub-reese-808-and-layering","drum-groove-programming-swing-and-ghosts","sidechain-ducking-per-element","risers-impacts-transition-fx","reverb-delay-space-and-shimmer","brightness-and-air-at-the-source","stereo-width-haas-midside-mono-safe"]
json.dump(r,open('recipe.json','w'),indent=2)
