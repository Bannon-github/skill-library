#!/usr/bin/env python3
"""Recipe for 2026-12-12 'Common Glade' (A minor, 87 BPM, 3/4, 39 bars).
Skills: YtGqFx2W_FQ-2 two-chord idea -> period A B A C, triads only, top line = pseudo-melody, half cadence;
xO9CiDa3324 phaser as mix/arrangement tool (static-notch bass, slow-swirl pad, phaser after delay send, bus phaser section);
CP0yk0TVR2Q cinematic lofi arrangement (layer swaps, reversed bass swells, string reverb swell-outs, FX one-shots, ambience in/out, master width/reverb wash)."""
import json
# voicings by ear (YtGq 'rule of cool'): last element = top voice = pseudo-melody note
V = {"Am": [57, 64, 69, 72, 76], "C": [60, 67, 72, 76, 79], "F": [53, 60, 65, 72, 81], "G": [55, 62, 67, 71, 79],
     "Dm": [50, 57, 62, 65, 77], "E": [52, 59, 64, 68, 80]}
ROOT = {"Am": 33, "C": 36, "F": 29, "G": 31, "Dm": 38, "E": 28}   # A1 55, C2 65.4, F1 43.7, G1 49, D2 73.4, E1 41.2
# top-line motif per 2-bar chord (6 beats): [beat, midi, durBeats]; chord tones only, fixed pitch
MOT = {"Am": [[0, 76, 3], [3, 72, 2], [5, 69, 1]], "C": [[0, 79, 3], [3, 76, 2], [5, 72, 1]], "F": [[0, 81, 3], [3, 77, 2], [5, 72, 1]],
       "G": [[0, 79, 3], [3, 74, 2], [5, 71, 1]], "Dm": [[0, 77, 3], [3, 74, 2], [5, 69, 1]], "E": [[0, 80, 4], [4, 76, 2]]}
PERIOD = ["Am", "C", "F", "G", "Am", "C", "Dm", "E"]          # A (Am-C, common tones C/E) B (F-G) A C (Dm-E half cadence)
harm = [[0, 3, "Am"], [3, 5, "C"]]
for s0 in (5, 21):
    for i, c in enumerate(PERIOD): harm.append([s0 + 2 * i, s0 + 2 * i + 2, c])
harm.append([37, 39, "Am"])
R = {
 "name": "Common Glade", "seed": 1212, "bpm": 87, "beats": 3, "bars": 39, "tailSec": 5.0, "category": "pad", "drumsIn": 5,
 "key": "A minor, period Am-C | F-G | Am-C | Dm-E (half cadence), 2 bars per chord, 3/4",
 "voicing": V, "roots": ROOT, "motif": MOT, "harm": harm,
 "sections": [{"n": "intro (main pad alone)", "b": [0, 5]}, {"n": "S1 first half (piano A+B, keys pad, reversed bass)", "b": [5, 13]},
              {"n": "S1 second half (+strings)", "b": [13, 21]}, {"n": "S2 first half (+mallet, guitar, root bass, keys pad)", "b": [21, 29]},
              {"n": "S2 second half (keys pad + ambience out, electric guitar pair)", "b": [29, 37]}, {"n": "outro (bus phaser, reverb wash)", "b": [37, 39]}],
 "S1": [5, 21], "S2": [21, 37], "outro": [37, 39],
 "pad": {"lowRootGain": 1.2, "voices": 3, "detuneCents": 6, "lp": 7000, "hp": 60, "atk": 1.2, "overlap": 1.2, "topGain": 0.35},
 "keysPad": {"bars": [5, 29], "lp": 1400, "hp": 180, "atk": 0.25, "pan": 0.0},
 "pianoA": {"hfDecay": 0.2, "atk": 0.06, "lp": 5000, "satDrive": 1.4, "verbRt": 1.6, "verbMix": 0.18, "pan": -0.15},
 "pianoB": {"topHz": 5000, "hp": 700, "verbRt": 3.2, "verbMix": 0.30, "pan": 0.2},
 "mallet": {"atk": 0.03, "bars": [21, 37], "hp": 400, "exciterDb": 2.0, "pan": 0.35},
 "guitar": {"atk": 0.02, "bars": [21, 37], "pan": -0.4, "hp": 200},
 "eGtrPair": {"bars": [29, 37], "pan": 0.7, "glue": {"ratio": 2.0, "attMs": 30, "relMs": 300, "grDb": 2.0}},
 "bassSwell": {"bars": [5, 21], "lenBars": 1.5, "lp": 800, "sendVerb": 0.35},
 "bass": {"sawLevel": 0.7, "bars": [21, 37], "lp": 900, "atk": 0.05},
 "strings": {"bars": [13, 37], "hp": 80, "lp": 7000, "atk": 1.0, "verbRt": 4.0, "swellBars": [[20, 21], [28, 29], [36, 37]], "dryDuringSwell": 0.35, "wetBase": 0.12, "wetSwell": 0.75},
 "fx": {"atBars": [5, 21, 37], "lenSec": 3.0, "hp": 500, "lpStart": 800, "lpEnd": 6000, "verbRt": 5.0, "delaySec": 0.517},
 "ambience": {"bars": [0, 29], "lp": 2500, "hp": 200, "levelDb": -40},
 "drums": {"bars": [5, 37], "kick": {"f0": 58, "drop": 0.6, "atkMs": 6, "dec": 0.35, "hits": [[0, 112], [2, 60]]},
           "brush": {"bpLo": 400, "bpHi": 1800, "atkMs": 25, "dec": 0.16, "hits": [[1, 50], [2, 74]]}, "verbRt": 1.8, "verbMix": 0.12},
 "phaser": {
   "bass": {"notches": 3, "centre": 450, "spreadOct": 1.5, "lfoOct": 0.0, "rate": 0.0, "fb": 0.0, "mix": 0.5, "auditioned": [250, 450, 800]},
   "pad": {"notches": 3, "centre": 900, "spreadOct": 3.0, "lfoOct": 1.2, "rate": 0.07, "lrPhaseDeg": 90, "fb": 0.2, "mix": 0.5},
   "delaySend": {"notches": 4, "centre": 1200, "spreadOct": 2.0, "lfoOct": 1.0, "rate": 0.05, "lrPhaseDeg": 90, "fb": 0.25, "mix": 0.5, "delaySec": 0.517, "fb_delay": 0.35, "send": 0.22},
   "bus": {"notches": 4, "centre": 700, "spreadOct": 2.0, "lfoOct": 1.5, "rate": 0.12, "lrPhaseDeg": 90, "fb": 0.3, "mix": 0.5, "bars": [[20.66, 21.0], [37, 39]]}},
 "levels": {"pad": 0.5, "keysPad": 0.16, "pianoA": 0.22, "pianoB": 0.3, "mallet": 0.25, "guitar": 0.2, "eGtr": 0.18, "bassSwell": 0.22, "bass": 0.2,
            "strings": 0.35, "fx": 0.2, "amb": 1.0, "kick": 0.34, "brush": 0.12},
 "master": {"targetLufs": -17.0, "tpCeil": -1.5, "sideHp": 150, "widthStart": 0.4, "widthBars": 5, "verbRt": 3.5, "verbIntro": 0.25, "verbBody": 0.06, "verbOutro": 0.3,
            "fadeInSec": 0.1, "fadeOutSec": 5.0, "airHz": 6000, "airDb": 6.0, "tapeNoiseDb": -62, "tapeDrive": 1.3}
}
json.dump(R, open("recipe.json", "w"), indent=1)
print("recipe ok")
