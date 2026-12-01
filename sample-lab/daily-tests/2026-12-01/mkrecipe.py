import json, sys
# "Home Base" - A minor, 88 BPM, 30 bars (2.727 s/bar) + 3 s tail; kick + bass at bar 4 = 10.9 s.
# TfBMKlJV96U home base + expand-and-return: steady tonic figure (A4/E5 two-voice, timbre-only motion, dry) for the whole piece;
#   distance ladder in A minor; piano excursions Am->C->Am, Am->F->Dm->Am, Am->G->Em->Bm7b5->Am; one key; late echo copy of the piano.
# W7EK9Y7io88 punchy bass: sine+tri, LP, filter-env punch, HP'd parallel hard-clip copy just audible, kick-keyed 1-band dip at ~79 Hz,
#   low/top split (top saturated + <1 s verb), fixed in-key ring-mod tone 165 Hz -> 220 Hz at a section boundary (mix 45 %), B-section notch+LP, mono lows.
# u76m19NKFmA band exciter on the piano/pad/echo bus: ~3 kHz band -> slight tanh -> HP 5k -> blend barely audible; freq sweep, stop before grit.
it = int(sys.argv[1]) if len(sys.argv) > 1 else 1
CH = {"Am": [[57, 60, 64, 69], 45], "C": [[55, 60, 64, 67], 48], "F": [[57, 60, 65, 69], 41], "Dm": [[57, 62, 65, 69], 38],
      "G": [[55, 59, 62, 67], 43], "Em": [[55, 59, 64, 67], 40], "Bm7b5": [[57, 59, 62, 65], 47]}
prog = [(0, "Am"), (4, "Am"), (6, "C"), (8, "Am"), (10, "F"), (12, "Dm"), (14, "Am"), (16, "G"), (18, "Em"), (20, "Bm7b5"), (22, "Am"), (24, "Am")]
ends = [p[0] for p in prog[1:]] + [30]
chords = [[b, e, n, CH[n][0], CH[n][1], 1.0] for (b, n), e in zip(prog, ends)]
R = {"name": "Home Base", "seed": 1201, "bpm": 88, "bars": 30, "tailSec": 3.0, "category": "pad", "key": "A minor", "drumsIn": 4,
 "chords": chords,
 # distance ladder (step 2): 0 home Am | 1 C (shares C,E) | 2 F, Dm (share A or A,F..) | 3 G, Em | 4 Bm7b5 (furthest diatonic)
 "ladder": {"Am": 0, "C": 1, "F": 2, "Dm": 2, "G": 3, "Em": 3, "Bm7b5": 4},
 "sections": [{"n": "intro-home", "b": [0, 4], "dist": 0}, {"n": "excursion1", "b": [4, 10], "dist": 1}, {"n": "excursion2", "b": [10, 16], "dist": 2},
              {"n": "excursion3", "b": [16, 24], "dist": 4}, {"n": "return", "b": [24, 28], "dist": 0}, {"n": "outro-home", "b": [28, 30], "dist": 0}],
 "home": {"notes": [69, 76], "pattern": [0, 1, 0, 1, 0, 1, 0, 1], "step": 0.5, "lpLo": 1800, "lpHi": 4200, "timbreHz": 0.05, "dec": 0.5},
 "piano": {"strikes": [0, 2], "partials": [1, 2, 3, 4, 5, 6], "decS": 2.6, "echo16": 1, "echoLp": 4500, "echoGain": 0.45, "echoVerb": 2.5},
 "pad": {"lp": 2500, "atk": 2.5, "rel": 3.0, "detuneC": 6},
 "kick": {"bars": [4, 28], "four": 10, "rootMidi": 33, "pitchSt": 24, "tau": 0.014, "dec": 0.2},
 "bass": {"bars": [4, 28], "hits": [0, 1.5, 2, 3], "len": [1.4, 0.45, 0.9, 0.9], "triMix": 0.5, "lp": 900, "punchHz": 2400, "punchMs": 25,
          "parDriveDb": 6, "parHp": 200, "parLp": 200, "parDb": -14, "dipHz": 79, "dipDepth": 0.5, "dipQ": 1.2, "split": 250,
          "topDrive": 3.0, "topVerbRt": 0.8, "topVerbMix": 0.3, "ring": [[4, 16, 165.0], [16, 28, 220.0]], "ringMix": 0.45,
          "bNotch": {"bars": [16, 24], "hz": 600, "lp": 1800}},
 "exciter": {"bands": [2000, 2500, 3000, 4000, 5000], "driveDb": 4.5, "hp2": 5000, "blendDb": -15},
 "levels": {"home": 0.16, "piano": 0.42, "pad": 0.22, "kick": 0.36, "bassLow": 0.22, "bassTop": 0.1},
 "master": {"targetLufs": -17.0, "tpCeil": -1.2, "fadeOutSec": 4.0, "sideHp": 120, "fadeInSec": 0.2}}

if it >= 2:   # iter1 86.75 FAIL: M6 tilt -11.0, M7 17.0; exciter sweep rise <0.2 dB (HP'd copy phase-cancelled the dry); piano onsets flagged by click scan
    R["exciter"].update({"harmOnly": True, "driveDb": 6.0}); R["piano"]["atkS"] = 0.009

if it >= 3:   # iter2 86.77 FAIL: stems show piano -99 dB @4k (only 6 partials), pad LP 2.5k -> nothing above 3k for the exciter to work on (sweep rise ~0)
    R["piano"].update({"partials": list(range(1, 17)), "rolloff": 0.85, "hiDecPow": 0.5}); R["pad"]["lp"] = 6000
    R["home"].update({"lpLo": 2500, "lpHi": 6500})

if it >= 4:   # iter3 97.57 pass but M7 10.9 (125 Hz octave hole -43 vs 250 -33, 8k -58), exciter still ~0 dB rise (peak-normalised drive = linear on most notes),
              # intro -33.7 LUFS (pad stem 25 dB under piano), piano onsets trip the 4 kHz click scan every strike
    R["piano"]["hiAtk"] = 0.15; R["levels"].update({"pad": 0.5, "bassLow": 0.3})

if it >= 5:   # iter4 99.28 pass, M7 9.66; exciter fixed (level-follow drive, zero-phase HP, no dry subtraction) -> rise only ~0.5 dB at -15 dB blend:
              # skill wants 'a few dB' at 6-10k, so blend -10 dB; piano onsets soften (15 ms, high partials slower)
    R["exciter"]["blendDb"] = -10; R["piano"].update({"atkS": 0.015, "hiAtk": 0.2})

if it >= 6:   # iter5 99.49 pass, M7 9.47 (125 Hz octave low), exciter rise ~1 dB, dip leaks -1.8 dB outside its band (Q 1.2 too wide on an LP'd low), intro -30.8 LUFS
    R["exciter"]["blendDb"] = -8; R["bass"]["dipQ"] = 2.5; R["levels"]["bassLow"] = 0.38; R["pad"]["homeOnlyBoost"] = 1.5

if it >= 7:   # iter6 100.0, but exciter fell back to 2 kHz (no band reached the 1.5 dB rise bar; 2-2.5 kHz add grit over dry) -> 'just before grit' rule:
              # lowest band with >= 1 dB 6-10k rise and grit <= dry + 5; dip check measured with mismatched filters (fixed in render)
    R["exciter"].update({"minRise": 1.0, "gritTol": 5})
json.dump(R, open("recipe.json", "w"), indent=1)
