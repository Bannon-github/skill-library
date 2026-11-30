import json, sys
# "Ember Map" — G minor, 84 BPM, 28 bars (2.857 s/bar) + 3 s tail; kick + bass at bar 4 = 11.43 s.
# 3KHYguJIz48 outline-first: section bar map + per-track bar ranges + one-line role, full-length parts then subtraction,
#   two 1/8 arps (ping-pong dotted 1/8) that hand over, short synth kick 2-bar clip + variation, SFX only in the breakdown.
# mmn6iSBKdp8 evolving pad: 2 triangles, smooth wander LFO ~0.2 Hz on shape + LP cutoff (LP 430, HP 40, res .5), velocity -> LFO rate,
#   amp 3 s / 6 s / 50 % / slow rel, parallel lanes dry/doubler 40 ms/grain delay spray 260 fb 30 %/100 % wet reverb, -10 dB trim, glue verb, outer LP, foley bed.
# B_Vc694xk0E hybrid impact: sine+noise co-distorted, LP, comp, low boost, Haas, one-shot env, very low note, reverb 50 % BEFORE heavy distortion,
#   EQ lows, transient shaper, LP + comp into soft clip, -12 st duplicate tail, mono transient on top; short variant.
it = int(sys.argv[1]) if len(sys.argv) > 1 else 1
CH = {"Gm9": [[58, 62, 65, 69], 43], "Ebmaj9": [[55, 58, 62, 65], 39], "Cm9": [[55, 58, 62, 63], 36], "Dm11": [[57, 60, 62, 65], 38]}
loop = ["Gm9", "Ebmaj9", "Cm9", "Dm11"]; vel = {"Gm9": 0.75, "Ebmaj9": 0.95, "Cm9": 0.6, "Dm11": 1.0}
chords = []
for b in range(0, 28, 2):
    n = loop[(b // 2) % 4] if b < 26 else "Gm9"; chords.append([b, b + 2, n, CH[n][0], CH[n][1], vel[n]])
R = {"name": "Ember Map", "seed": 1130, "bpm": 84, "bars": 28, "tailSec": 3.0, "category": "pad", "key": "G minor", "drumsIn": 4,
 "chords": chords,
 # outline (step 2-3): sections by start bar; tracks with bar ranges + one-line role
 "sections": [{"n": "intro", "b": [0, 4]}, {"n": "build", "b": [4, 10]}, {"n": "main", "b": [10, 16]}, {"n": "breakdown", "b": [16, 20]},
              {"n": "return", "b": [20, 26]}, {"n": "outro", "b": [26, 28]}],
 "outline": {
   "pad1":  {"bars": [[0, 28]], "role": "evolving tri pad, the bed under everything"},
   "pad2":  {"bars": [[10, 16], [20, 26]], "role": "same pad +12 st, lifts main and return"},
   "drone": {"bars": [[0, 28]], "role": "deep G1/G2 sine drone, mono"},
   "seq1":  {"bars": [[4, 10], [20, 26]], "role": "1/8 up-down arp, warm pluck, build + return"},
   "seq2":  {"bars": [[10, 16]], "role": "1/8 up arp +12 bell, takes over in main"},
   "kick":  {"bars": [[4, 16], [20, 26]], "role": "short synth kick, 2-bar clip + variation"},
   "bass":  {"bars": [[4, 16], [20, 26]], "role": "root saw + sine sub"},
   "sfx":   {"bars": [[16, 20]], "role": "hybrid impacts in key (G1, short D2) - breakdown only"},
   "foley": {"bars": [[14, 22]], "role": "smooth wind bed, looped, low"}},
 "kickClip": {"A": [0, 2], "B": [0, 2, 2.5]}, "kickClip4": {"A": [0, 1, 2, 3], "B": [0, 1, 2, 3, 3.5]}, "kick4From": 10,
 "pad": {"atk": 3.0, "dec": 6.0, "sus": 0.5, "rel": 5.0, "lfoHz": 0.2, "shapeDepth": 1.0, "lp": 430, "lpModOct": 1.0, "hp": 40, "q": 1.2,
         "pad2Lp": 430, "doublerMs": [20, 40], "grain": {"lenMs": 100, "hopMs": 25, "sprayMs": 260, "minBackMs": 130, "fb": 0.3},
         "lanes": {"dry": 1.0, "doubler": 0.6, "grain": 0.18, "verb": 0.6}, "verbRt": 6.0, "trimDb": -10, "glueRt": 3.0, "glueMix": 0.25, "outerLp": 9000},
 "foley": {"loopSec": 6.0, "xfadeSec": 2.0, "bp": [300, 3000], "level": 0.05},
 "seq": {"dly16": 3, "fb": 0.38, "mix": 0.32, "lp": 7000},
 "kick": {"rootMidi": 31, "pitchSt": 24, "pitchTauS": 0.015, "decayS": 0.18, "compThrDb": -12, "ratio": 4, "attMs": 5, "relMs": 80, "makeupDb": 3},
 "impact": {"midi": 31, "shortMidi": 38, "bars": [16, 18], "srcDrive": 4.0, "srcLp": 5000, "lowBoostDb": 6, "haasMs": 15, "decayS": 1.2, "verbRt": 4.0,
            "verbMix": 0.5, "dist": 6.0, "postLp": 2500, "softClip": 1.5, "downSt": -12, "transientDb": -6, "shortLenS": 0.6},
 "levels": {"pad1": 0.5, "pad2": 0.3, "drone": 0.08, "seq1": 0.16, "seq2": 0.13, "kick": 0.42, "bass": 0.14, "sub": 0.14, "impact": 0.35,
            "padDuckDb": 4, "bassDuckDb": 6},
 "master": {"targetLufs": -17.0, "tpCeil": -1.2, "fadeOutSec": 4.0, "sideHp": 120}}
if it >= 2:   # iter1 93.07 FAIL M6 tilt -9.68 (skill's LP 430 Hz pad far too dark in a full mix), M13 .925 (silent first frames)
    R["pad"].update({"lp": 1800, "pad2Lp": 3200}); R["levels"].update({"kick": 0.34, "bass": 0.11, "sub": 0.11, "drone": 0.05, "seq1": 0.2, "seq2": 0.16})
    R["droneAlwaysOn"] = True; R["master"]["fadeInSec"] = 0.4
if it >= 3:   # iter2 92.0 FAIL M6 -8.94: octave bands 250 Hz -26.9 vs 2k -48.4 dB; triangle fundamentals dominate even with LP 1.8k
    R["padTone"] = {"loSplit": 400, "loGain": 0.55, "presHz": 2000, "presGain": 1.2}; R["pad"]["shapeDepth"] = 1.0
    R["seq"]["pluckLp"] = 6000; R["levels"].update({"drone": 0.03, "kick": 0.3, "pad2": 0.38, "seq1": 0.22})
if it >= 4:   # iter3 93.7 FAIL M6 -8.08; stem bands: bass+sub -31 dB @63 Hz (loudest stem), pad1 -31 @250 vs -65 @4k, plucks dark, impact barely audible
    R["padTone"].update({"loGain": 0.35, "presHz": 1500, "presGain": 2.5}); R["seq"]["pluckLp"] = 9000; R["seq2Harm"] = True
    R["levels"].update({"bass": 0.06, "sub": 0.055, "impact": 0.6})
if it >= 5:   # iter4 95.64 pass but M6 -7.38 (out of band, sub .56) and M7 10.3: kick now loudest @63 Hz, 125 Hz hole, pad still 15 dB down 250->2k
    R["padTone"].update({"loGain": 0.22, "presHz": 1200, "presGain": 4.0}); R["levels"].update({"kick": 0.24, "drone": 0.02})
if it >= 6:   # iter5 96.06 pass, M6 -7.18 / M7 10.5: 8 kHz octave -61 dB (20 dB under 2k), stacked LPs at 6-9 kHz
    R["pad"].update({"outerLp": 12000, "pad2Lp": 4500}); R["seq"]["lp"] = 11000; R["levels"]["bass"] = 0.075
if it >= 7:   # iter6 97.53 pass, M6 -6.99 (just outside), M7 9.73; pad1 core LP still tops out at 3.4 kHz; M13 .988 = quiet first frames
    R["pad"]["lp"] = 2600; R["master"]["fadeInSec"] = 0.15
if it >= 8:   # iter7 97.9 pass, M6 -6.91; band densities 125 -51.7 (hole) / 250 -46.8 ... 4k -78 / 8k -91 dB
    R["master"]["air"] = {"hz": 3500, "gain": 0.9, "lp": 11500}; R["levels"]["bass"] = 0.09
json.dump(R, open("recipe.json", "w"), indent=1)
