#!/usr/bin/env python3
"""Recipe for 2026-12-04 'Cents Apart' (C major / Csus2 home, 72 BPM, 22 bars = FM7 binaural progression x2 + held home)."""
import json, sys, math
# binaural chord-instrument voicings (lowest note D3 so every partial sits above the 120 Hz mono line)
V = {"Fmaj7": [53, 57, 60, 64], "Cmaj7": [55, 59, 60, 64], "Csus2": [55, 60, 62, 67], "Ebmaj7": [51, 55, 58, 62], "G7": [55, 59, 62, 65], "Dm7": [50, 53, 57, 60]}
ROOT = {"Fmaj7": 41, "Cmaj7": 36, "Csus2": 36, "Ebmaj7": 39, "G7": 43, "Dm7": 38}
LOWROOT = {"Fmaj7": 53, "Cmaj7": 60, "Csus2": 60, "Ebmaj7": 51, "G7": 55, "Dm7": 50}
# XiuEzb7ze4E progression: Fmaj7<->Cmaj7 twice, Csus2, Ebmaj7 (borrowed), Cmaj7, G7 (pull), Dm7, back to Csus2
prog = ["Fmaj7", "Cmaj7", "Fmaj7", "Cmaj7", "Csus2", "Ebmaj7", "Cmaj7", "G7", "Dm7", "Csus2"]
seq = [(c, 1) for c in prog] * 2 + [("Csus2", 2)]
chords = []; b = 0
for n, L in seq: chords.append([b, b + L, n, V[n], ROOT[n]]); b += L
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
target = 1.5                                              # delta-band beat at the lowest root (source ~1.6 Hz)
low = min(min(v) for v in V.values()); froot = hz(min(LOWROOT.values()))
cents = 1200 * math.log2(1 + target / froot)              # skill step 1
R = {"name": "Cents Apart", "seed": 1204, "bpm": 72, "bars": 22, "tailSec": 3.5, "category": "pad", "key": "C major (Csus2 home, borrowed Ebmaj7)", "drumsIn": 3,
     "chords": chords,
     "sections": [{"n": "intro pad", "b": [0, 3]}, {"n": "prog1 a", "b": [3, 7]}, {"n": "prog1 b", "b": [7, 10]}, {"n": "prog2 a", "b": [10, 15]}, {"n": "prog2 b", "b": [15, 20]}, {"n": "home", "b": [20, 22]}],
     "binaural": {"targetHz": target, "rootHz": round(froot, 2), "cents": round(cents, 2), "mode": "cents" if cents <= 30 else "fixedHz",
                  "atk": 0.35, "rel": 1.6, "fmRatio": 1.0, "fmIdx0": 1.2, "fmIdx1": 0.55, "fmTau": 1.4, "bright": 0.10,
                  "runs": [[3.5, 11.25], [13.5, 21.75]], "verbSend": 0.18, "relDb": -9.0},
     "wt": {"o1Voices": 3, "o1Pans": [-0.6, 0.05, 0.6], "o1Oct": 12, "pw": 0.22, "tableSpread": [0.15, 0.5, 0.85], "posBase": 0.5, "posRand": 0.3,
            "ringSt": -7, "ringMix": 0.3, "o3Voices": 16, "o3Detune": 0.20, "o3Oct": 0, "o3Level": 0.55, "centreDrop": -12, "fmIdx": 0.35,
            "distSpread": [0.6, 1.2], "atk": 0.35, "rel": 2.2, "hp": 110,
            "cutoff": 2300, "keyTrack": 0.5, "res": 0.75, "lfoBars": 32, "lfoOct": 0.6, "randOct": 0.35, "randHz": 0.07, "envOct": 0.3,
            "noise": {"hp": 420, "lp": 8500, "level": 0.08, "atk": 2.5, "dip": 0.6, "rel": 6.0},
            "chorusMix": 0.22, "phaserStages": 6, "phaserFc": 1400, "phaserSpread": 2.0, "phaserMix": 0.35, "phaserStereo": 0.08, "dist": 1.4, "distMix": 0.18,
            "mbXover": 300, "mbMix": 0.5, "eqCutDb": -5.0, "eqQ": 3.0, "eqOct": 24, "dlyMix": 0.16, "dlyFb": 0.55, "verbRt": 4.5, "verbMix": 0.22,
            "ride": [[0, 7, 1.0], [7, 9.5, 0.62], [9.5, 15.0, 1.0], [15.0, 17.0, 0.55], [17.0, 22, 1.0]]},
     "desq": {"bed": [[5.25, 8.5], [10.75, 13.0], [16.5, 19.75]], "field": [[8.75, 11.5], [14.25, 17.0], [19.5, 22.0]],
              "fsShift": [-90, 35], "fsFb": 0.45, "fsLp": 6000, "grainHz": [380, 620, 900, 1250, 1700], "grainLen": [0.5, 1.3],
              "lead": [[5.5, 72], [6.75, 76], [8.25, 79], [9.6, 74], [14.25, 76], [15.4, 74], [16.9, 79], [18.15, 72], [19.7, 74], [21.0, 79]],
              "leadAtk": 0.018, "leadLp": 3200, "leadDry": 0.5, "wetSend": 1.0, "octUp": 0.35, "fade": 0.9},
     "kick": {"rootMidi": 36, "pitchSt": 22, "tau": 0.03, "dec": 0.30, "bars": [[3, 12.5], [14, 20.5]]},
     "bass": {"bars": [[3, 21]], "triMix": 0.25, "lp": 360},
     "levels": {"pad": 0.62, "bin": 0.0, "binverb": 0.12, "bed": 0.16, "field": 0.12, "lead": 0.30, "leadwet": 0.26, "bass": 0.30, "kick": 0.48},
     "master": {"targetLufs": -17.0, "tpCeil": -1.5, "sideHp": 120, "fadeInSec": 0.05, "fadeOutSec": 2.5}}
R["levels"]["bin"] = round(R["levels"]["pad"] * 10 ** (R["binaural"]["relDb"] / 20), 3)
# beat-rate table (skill step 5): beat Hz = f x (2^(cents/1200)-1) for every chord tone and its octave
k = 2 ** (cents / 1200) - 1
R["beatTable"] = {n: [[m, round(hz(m) * k, 2), round(2 * hz(m) * k, 2)] for m in v] for n, v in V.items()}
json.dump(R, open(sys.argv[1] if len(sys.argv) > 1 else "recipe.json", "w"), indent=1)
print("cents", round(cents, 2), "root", round(froot, 1))
