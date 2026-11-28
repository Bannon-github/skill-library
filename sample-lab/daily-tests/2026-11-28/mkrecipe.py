import json
# Theme A F major -> 8-bar transition sentence (IV start, half cadence on A) -> Theme B D minor; 92 BPM, 32 bars (2.609 s/bar) + 3 s tail
# kick + bass enter bar 4 = 10.43 s; drone loop only before.
V={"Fmaj7":[[53,57,60,64],41],"Bbmaj9":[[50,53,57,60],34],"Csus4":[[53,55,60,65],36],"C":[[52,55,60,64],36],
   "Bbmaj7":[[50,53,57,62],34],"Gm7":[[50,53,55,58],43],"Em7b5":[[50,52,55,58],40],"Asus4":[[50,52,57,62],45],"A":[[49,52,57,61],45],
   "Dm9":[[50,53,57,64],38]}
CH=[[4,6,"Fmaj7"],[6,8,"Bbmaj9"],[8,10,"Fmaj7"],[10,11,"Csus4"],[11,12,"C"],
    [12,14,"Bbmaj7"],[14,15,"Bbmaj7"],[15,17,"Gm7"],[17,18,"Em7b5"],[18,19,"Asus4"],[19,20,"A"],
    [20,22,"Dm9"],[22,24,"Bbmaj7"],[24,26,"Gm7"],[26,27,"Asus4"],[27,28,"A"],[28,32,"Dm9"]]
CH=[[a,b,n]+V[n] for a,b,n in CH]
# (bar, 16th, midi, len16)
leadA=[(4,0,81,8),(4,8,79,8),(5,0,77,16),(6,0,81,8),(6,8,84,8),(7,0,81,16),(8,0,79,8),(8,8,77,8),(9,0,76,8),(9,8,77,8),
       (10,0,77,16),(11,0,76,16)]                      # signature figure: suspension F5 -> E5 over Csus4 -> C
trans=[(12,0,77,8),(12,8,76,8),(13,0,74,16),           # 2-bar idea opens with A's last figure (F->E)
       (14,0,77,8),(14,8,76,8),(15,0,74,8),(15,8,69,1),(15,9,70,1),(15,10,69,6),   # repeat/variation + foreshadow B's 16th half-step neighbour
       (16,0,70,8),(16,8,69,8),(17,0,67,8),(17,8,64,8),(18,0,62,16),(19,0,61,8)]  # continuation: register walks down to C#4 on V (A), breath on beats 3-4
leadB=[(20,0,69,1),(20,1,70,1),(20,2,69,6),(20,8,65,8),(21,0,62,16),(22,0,69,1),(22,1,70,1),(22,2,69,6),(22,8,67,8),(23,0,65,16),
       (24,0,69,1),(24,1,70,1),(24,2,69,6),(24,8,67,8),(25,0,62,16),(26,0,64,16),(27,0,61,8),(27,8,64,8),(28,0,62,24)]
R={"name":"Half Cadence","seed":1128,"bpm":92,"bars":32,"tailSec":3.0,"category":"pad","key":"F major -> D minor","drumsIn":4,
 "chords":CH,"leadA":leadA,"trans":trans,"leadB":leadB,
 "sections":[{"n":"intro","b":[0,4]},{"n":"A","b":[4,12]},{"n":"trans","b":[12,20]},{"n":"B","b":[20,28]},{"n":"outro","b":[28,32]}],
 "kickBeats":{"4-12":[0,2],"12-16":[0,2],"16-19":[0,1,2,3],"20-28":[0,1,2,3],"28-30":[0,2]},
 # 2faaqrLjTs8 empty-loop seamless drone: 4-bar counted loop, wet-only long reverb layers overdubbed (entries in beats, wrap at loop end)
 "drone":{"loopBars":4,"rt":9.0,"size":2.4,"damp":9500,"cycles":4,"lp":9000,
   "A":[[0,10,41,"sine",0.3],[0,12,48,"tri",0.45],[5,9,57,"tri",0.8],[9,8,64,"sine",0.7],[12,7,60,"tri",0.7],[2,10,72,"tri",0.4]],
   "B":[[0,10,38,"sine",0.3],[0,12,45,"tri",0.45],[5,9,53,"tri",0.8],[9,8,64,"sine",0.7],[12,7,57,"tri",0.7],[2,10,69,"tri",0.4]],
   "aBars":[0,14],"bBars":[20,32]},
 "pad":{"atk":0.7,"rel":1.4,"lp":7500,"detuneC":5,"verbRt":5.0,"verbMix":0.35},
 # mxUQyUs1eGo punch compression on a plain synth kick
 "kick":{"rootMidi":29,"pitchSt":30,"pitchTauS":0.02,"bodyDecayS":0.32,"leadBLp":2600,"noiseDb":-24,
         "comp":{"thrDb":-10.5,"ratio":3.0,"attS":0.040,"relS":0.200,"makeupDb":2.3}},
 # GXNWpGSkgBo dynamics through the transition: mp -> mf -> ff, decrescendo in the last bar, breath before B
 "transDyn":[[12,14,0.85],[14,16,1.05],[16,19,1.3]],"breath":{"bar":19,"downTo":0.35,"restBeat":2.0},
 "arp":{"bars":[12,19],"thinFrom":17,"lp":8000,"g":1.0},
 "levels":{"drone":0.55,"pad":0.5,"kick":0.42,"bass":0.15,"sub":0.15,"leadA":0.16,"trans":0.22,"leadB":0.17,"arp":0.07,"bassDuckDb":6,"verb":0.16},
 "master":{"targetLufs":-17.0,"tpCeil":-1.2,"sideHpHz":180,"fadeOutSec":4.0}}
json.dump(R,open("recipe.json","w"),indent=1)
