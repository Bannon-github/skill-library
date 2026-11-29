import json
# "Meta Chord" — C minor ambient meta-chord loop, 90 BPM, 32 bars (2.667 s/bar) + 3 s tail; kick + bass at bar 4 = 10.67 s.
# MycI9ZOSPRk: i - bVI - iv - bVII loop, colour via stacked 3rd+5th on the chord's third, mostly one-step voice leading,
# no dominant 7th, bVII add2 in first inversion (D | C F Bb = m7 + two P4s, add2 C on top), one 3-note line repeated unchanged.
V={"Cm9":[[51,55,58,62],36],"Abmaj9":[[51,55,58,60],32],"Fm11":[[51,56,58,60],29],"Bb/D":[[48,53,58,60],38]}
loop=["Cm9","Abmaj9","Fm11","Bb/D"]
CH=[]
for b in range(0,32,2): n=loop[(b//2)%4]; CH.append([b,b+2,n]+V[n])
CH[-1][2:]= ["Cm9"]+V["Cm9"]; CH[-2][2:]=["Cm9"]+V["Cm9"]          # outro rests on i
ost=[(0,79,4),(4,75,4),(8,74,8)]      # (16th, midi, len16): G5 - Eb5 - D5 every bar, unchanged over every chord
R={"name":"Meta Chord","seed":1129,"bpm":90,"bars":32,"tailSec":3.0,"category":"pad","key":"C minor","drumsIn":4,
 "chords":CH,"ost":ost,"ostBars":[8,30],"ostHiBars":[16,28],
 "sections":[{"n":"intro","b":[0,4]},{"n":"A","b":[4,12]},{"n":"break","b":[12,16]},{"n":"B","b":[16,28]},{"n":"outro","b":[28,32]}],
 "kickBeats":{"4-12":[0,2],"16-28":[0,1,2,3],"28-30":[0,2]},
 # X2xijc3S8cc pad/drone layering
 "pad":{"atk":0.9,"rel":1.6,"unisonC":[-7,0,7],"wave2":"tri","wave2Mix":0.5,"subOctMix":0.18,"lpStart":4200,"lpEnd":8000,"lpOpenBars":[0,16],
        "lfoHz":0.06,"lfoDepth":0.12,"panLfoHz":0.05},
 "aux":{"rt":6.0,"lowCut":250,"octUpMix":0.35,"odDrive":2.0,"odMixLfo":[0.1,0.3],"odLfoHz":0.04},
 "split":{"lowOct":-1,"highOct":2,"loopSec":0.35,"xfadeSec":0.06,"atk":0.6,"rel":1.5},
 "drone":{"midi":60,"q":60,"copyDownOct":2,"lowCut":60,"duckDb":2.0},
 "padDuckDb":4.0,"padHp":150,
 # LcAcmBKryxE width: mono pad -> stereo phaser -> M/S side gain; multiband width map
 "phaser":{"stages":4,"fL":[300,900,2200,5000],"fR":[420,1250,3000,6800],"mix":0.5,"corrTarget":0.45},
 "widthMap":{"monoBelow":110,"lowMidTo":1600,"lowMidSide":0.85,"upperMidTo":7000,"upperMidSide":1.45,"upperMidMinCorr":0.05,"highSide":0.9},
 "kick":{"rootMidi":31,"pitchSt":28,"pitchTauS":0.02,"bodyDecayS":0.30,"noiseDb":-24},
 "lowTrim":[[16,28,0.75]],
 "levels":{"pad":0.55,"split":0.20,"aux":0.30,"drone":0.06,"kick":0.42,"bass":0.15,"sub":0.15,"ost":0.13,"ostHi":0.11,"bassDuckDb":6,"verb":0.14},
 "master":{"targetLufs":-17.0,"tpCeil":-1.2,"fadeOutSec":4.0}}
json.dump(R,open("recipe.json","w"),indent=1)
