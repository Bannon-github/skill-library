import json, sys
# "Vowel Ascent" - D minor, 90 BPM, 30 bars (2.667 s/bar) + 3 s tail; kick + bass at bar 4 = 10.67 s.
# GiAAduRDexw intro-first: write the intro first; custom pad = 3 layers (mid / octave-down lows / octave-up highs w/ heavy delay), each EQ'd to one band;
#   hold the best idea back with an auto-filter LP in the intro, open it later; energy curve drawn per bar BEFORE arranging (min/max, ebb and flow).
# MfVGjR8NlzE rising pad: saw->square WT osc1 -1 oct, 6 unison, inverted 1-bar LFO opens LP cutoff + WT pos + PM depth (same-pitch modulator),
#   osc2 mirror, osc3 vowel -> resonant filter2 with looped env, a little noise, tube drive low, big bright verb, EQ, long-release sidechain, 169-sample delay width.
# YduLklXcofM background pad: sine + saw (pos ~67%), LP 460 12 dB, 3-voice unison 20%, HP 65 / LP 4.33k Q .63, M/S: mid HP 600, side HP 110 + shelf 1.35k, small bell cut.
it = int(sys.argv[1]) if len(sys.argv) > 1 else 1
CH = {"Dm": [[57, 62, 65, 69], 38], "Bb": [[58, 62, 65, 70], 34], "F": [[57, 60, 65, 69], 41], "C": [[55, 60, 64, 67], 36]}
prog = ["Dm", "Bb", "F", "C"]; chords = []
for b in range(0, 30, 2): n = prog[(b // 2) % 4]; chords.append([b, b + 2, n, CH[n][0], CH[n][1]])
# energy curve (s7), drawn first: min = intro start, max = peak bars 26-27, ebb at breakdown 20-23
E = [.15, .2, .25, .3, .45, .5, .55, .6, .65, .7, .75, .8, .88, .9, .92, .94, .96, .97, .95, .9, .5, .45, .5, .62, .9, .95, 1, 1, .55, .3]
R = {"name": "Vowel Ascent", "seed": 1202, "bpm": 90, "bars": 30, "tailSec": 3.0, "category": "pad", "key": "D minor", "drumsIn": 4,
 "chords": chords, "energy": E,
 "sections": [{"n": "intro", "b": [0, 4]}, {"n": "build", "b": [4, 12]}, {"n": "main", "b": [12, 20]}, {"n": "breakdown", "b": [20, 24]}, {"n": "peak", "b": [24, 28]}, {"n": "outro", "b": [28, 30]}],
 "custom": {"midHp": 200, "lowLp": 700, "lowHp": 70, "upHp": 1500, "upDelay16": 3, "upFb": 0.45, "upGain": 0.6, "lowGain": 0.7, "holdLo": 2500, "holdHi": 10000, "atk": 2.0, "rel": 2.5},
 "rise": {"lfoRiseFrac": 0.85, "cutLo": 500, "cutHi": 6000, "resLo": 0.8, "resHi": 1.4, "unison": 6, "detuneC": 14, "pmMax": 0.9, "atk": 1.0, "rel": 2.0,
          "vowelF": [700, 1150], "f2Lo": 800, "f2Hi": 2400, "f2QLo": 3, "f2QHi": 6, "f2LoopBars": 0.5, "f2AtkFrac": 0.6, "noise": 0.04,
          "tubeWet": 0.2, "tubeDrive": 1.6, "verbRt": 5.0, "verbMix": 0.3, "hp": 90, "trebleHz": 8000, "trebleDb": 2, "lowMidDb": 1.5,
          "scDepth": 0.35, "scRelMs": 600, "widthSamples": 169, "bars": [[0, 12, 1.0], [12, 20, 0.45], [20, 28, 1.0], [28, 30, 0.5]]},
 "bg": {"notes12": 12, "lp": 460, "unisonPct": 20, "voices": 3, "sawPos": 0.67, "hp": 65, "lp2": 4330, "lp2Q": 0.63, "midHp": 600, "sideHp": 110, "shelfHz": 1350, "shelfDb": 5, "bellHz": 300, "bellDb": -2, "bars": [4, 28]},
 "lead": {"bars": [[12, 20], [24, 28]], "notes": {"Dm": [81, 77], "Bb": [77, 74], "F": [84, 81], "C": [79, 76]}, "dec": 1.2, "atk": 0.006, "delay16": 3, "fb": 0.35},
 "kick": {"bars": [[4, 20], [24, 28]], "four": 12, "rootMidi": 33, "pitchSt": 24, "tau": 0.014, "dec": 0.2},
 "bass": {"bars": [[4, 20], [24, 28]], "lp": 400, "triMix": 0.3},
 "levels": {"custom": 0.5, "rise": 0.45, "bg": 0.35, "lead": 0.22, "kick": 0.55, "bass": 0.35},
 "master": {"targetLufs": -17.0, "tpCeil": -1.5, "sideHp": 120, "fadeInSec": 1.5, "fadeOutSec": 3.0}}
if it >= 2:   # iter1 99.73 pass but dark: section centroids 219-345 Hz, tilt -6.51 (edge), custom-pad stem led by the octave-down layer at 125 Hz (-25 dB),
              # M13 0.95 (0.5% dropout frames at the very start: pad 2 s attack under a 1.5 s fade-in)
    R["custom"].update({"lowGain": 0.4, "upGain": 0.9, "firstAtk": 0.6}); R["levels"]["bass"] = 0.28; R["rise"]["cutLo"] = 800; R["master"]["fadeInSec"] = 0.6
if it >= 3:   # iter2 99.87 pass, centroids 335-563 Hz; M13 0.975: dropout frames are 0-0.2 s only (pad still swelling under the fade-in)
    R["custom"]["firstAtk"] = 0.12; R["master"]["fadeInSec"] = 0.15
if it >= 4:   # iter3 100.0 but M5 -15.00 right on the gate (169-sample delay widens the rise pad's 100-200 Hz), build darkest at 335 Hz
    R["rise"]["widthAboveHz"] = 250; R["levels"]["bass"] = 0.25
json.dump(R, open("recipe.json", "w"), indent=1)
