#!/usr/bin/env python3
"""Recipe for 2026-12-15 (B minor, 120 BPM, 4/4, 40 bars).
Skills: u2V7FaccThA rhythmic phaser pad (saw -> low-pass, modest level, phaser driven by a drawn half-ramp LFO: rise over the first half,
flat for the second, synced to tempo; optional harmonizer copies; mirrored 'going backwards' shape for the nostalgic/transition section);
_8dGQGJf4sg ambient dub-techno movement (offbeat silent 'offset' ghost-kick as sidechain key on the pad compressor, 5-bar free LFO on pad
cutoff against 4-bar phrases, saw stab 24 dB LP + res + filter env + chord gen, chorus low wet, dotted-1/8 delay with feedback dying before
the next stab, 100%-wet parallel reverb, 4-on-floor LP+res kick with ghost notes, square sub with decaying LP env, tone-chasing lead a 5th then
an octave above the tail's fundamental; shaker skipped = Matt's no-clicking rule); YwfMpeXHotM smooth breakdown entry (kick+bass LP down +
HP up converge into a short reverb tail, ~50%-ducked filtered noise bed, quiet faded sub drop at the seam, reverse HP/LP open to bring
parts back 'from nowhere')."""
import json
V = {"Bm": [47, 54, 59, 62], "G": [47, 55, 59, 62], "D": [45, 54, 57, 62], "A": [45, 52, 57, 61]}
ROOT = {"Bm": 35, "G": 31, "D": 38, "A": 33}
STAB = {"Bm": [47, 50, 54], "G": [43, 47, 50], "D": [45, 50, 54], "A": [45, 49, 52]}
# tone chasing: 5th above the tail's fundamental, then the octave (fixed pitches, steady)
LEAD = {"Bm": [[0, 66, 3], [3, 71, 5]], "G": [[0, 62, 3], [3, 67, 5]], "D": [[0, 69, 3], [3, 74, 5]], "A": [[0, 64, 3], [3, 69, 3], [6, 66, 2]]}
PROG = ["Bm", "G", "D", "A"]
harm = [[2 * i, 2 * i + 2, PROG[i % 4]] for i in range(19)] + [[38, 40, "Bm"]]
R = {
 "name": "Offset Tide", "seed": 1215, "bpm": 120, "beats": 4, "bars": 40, "tailSec": 5.0, "category": "pad", "drumsIn": 5,
 "key": "B minor, i-VI-III-VII (Bm G D A), 2 bars per chord, 4/4", "voicing": V, "roots": ROOT, "stabNotes": STAB, "leadNotes": LEAD, "harm": harm,
 "sections": [{"n": "intro (phaser pad alone)", "b": [0, 5]}, {"n": "A (kick+ghosts, sub, ghost-key duck; stab bar 9)", "b": [5, 13]},
              {"n": "B (tone-chasing lead)", "b": [13, 21]}, {"n": "transition (HP/LP converge, noise bed, sub drop)", "b": [21, 24]},
              {"n": "breakdown (mirrored reverse-swell phaser, stab, lead)", "b": [24, 30]}, {"n": "re-entry (HP/LP open from nowhere)", "b": [30, 32]},
              {"n": "C (full)", "b": [32, 38]}, {"n": "outro (pad + delay tails)", "b": [38, 40]}],
 "pad": {"unisonC": [-7, 0, 7], "lp": 1500, "lpQ": 0.8, "lfo5bar": 5, "lfoOct": 0.6, "subLvl": 0.25, "atk": 1.2, "rel": 1.5, "introAtk": 3.5,
         "harmonizer": {"semis": 12, "lvl": 0.3}, "phaser": {"stages": 6, "fLo": 300, "oct": 3.5, "fb": 0.45, "mix": 0.4, "cycleBeats": 2, "smoothMs": 25},
         "mirrorBars": [24, 30], "verbRt": 4.5, "wet": 0.35, "sideHp": 200,
         "duck": {"fromBar": 5, "thrDb": -8, "ratio": 3, "attMs": 4, "relMs": 140, "makeupDb": 2.0}},
 "stab": {"bars": [9, 38], "steps": [0.75, 2.5], "atkMs": 18, "dec": 0.24, "cutHi": 1800, "cutLo": 380, "fDec": 0.12, "res": 0.35, "lfoHz": 0.03,
          "chorusWet": 0.2, "delayBeats": 0.75, "fb": 0.35, "verbRt": 5.0, "verbLvl": 0.35},
 "lead": {"bars": [[13, 24], [26, 30], [32, 38]], "atk": 0.12, "rel": 0.4, "lp": 2400, "delayLvl": 0.25},
 "kick": {"bars": [5, 38], "f0": 110, "fEnd": 46.2, "drop": 0.035, "atkMs": 5, "dec": 0.28, "lp": 1100, "lpQ": 1.4, "drive": 1.5,
          "ghosts": [[1, 3.75], [3, 3.75], [3, 2.5]], "ghostVel": 0.35},
 "bass": {"bars": [5, 38], "steps": [0.5, 1.5, 2.5, 3.5], "dec": 0.32, "fHi": 520, "fLo": 120, "fDec": 0.12},
 "trans": {"outBars": [21, 24], "inBars": [30, 32], "lpFrom": 16000, "cross": 220, "hpFrom": 20, "tailRt": 1.2, "tailLvl": 0.25,
           "noise": [[20, 25], [28, 32]], "noiseBp": [400, 6000], "noiseLvl": 0.05, "duckDepth": 0.5, "subDrop": {"bar": 24, "f0": 70, "f1": 34, "len": 1.8, "lvl": 0.25}},
 "levels": {"pad": 0.55, "stab": 0.28, "lead": 0.2, "kick": 0.14, "bass": 0.06},
 "master": {"targetLufs": -17.0, "tpCeil": -1.5, "sideHp": 180, "verbRt": 2.5, "verbMix": 0.04, "fadeInSec": 0.05, "fadeOutSec": 5.0, "airHz": 6000, "airDb": 6.5, "drive": 1.2}
}
json.dump(R, open("recipe.json", "w"), indent=1); print("recipe ok")
