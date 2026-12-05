#!/usr/bin/env python3
"""Recipe for 2026-12-05 'Common Tone' (C-G-Bb-F parallel maj7, 90 BPM, 30 bars).
Skills: ET1CvImwzxw (one progression -> ambient layers), XAch1Q0Iodc (sampler loop chord-scrub / parallel-harmony pad),
27ewHn5SAiI (interval-aware kick+bass low end)."""
import json, sys
ROOTS = [("Cmaj7", 48), ("Gmaj7", 43), ("Bbmaj7", 46), ("Fmaj7", 41)]          # ET step 1: one maj7 shape moved in parallel
SHAPE = [0, 4, 7, 11]
KICK_MIDI = 28                                                                   # 27e step 1: kick fundamental E1 41.2 Hz
KICK_OVERTONE_RATIO = 2.245                                                      # stray body mode ~F#2 (92.5 Hz)
chords = []; prev = None
for b in range(30):
    name, r = ROOTS[b % 4]
    up = [r + 4, r + 7, r + 11 - 12]                                             # ET step 3: drop bass, top voice down an octave
    best = None
    for o in (0, 12, 24):                                                        # ...then raise whole pad for register, smallest motion
        v = sorted(n + o for n in up)
        cost = abs(sum(v) / 3 - 62) if prev is None else sum(abs(a - c) for a, c in zip(v, prev))
        if 52 <= v[0] <= 64 and (best is None or cost < best[0]): best = (cost, v)
    v = best[1]; prev = v
    rootpad = r % 12 + 48                                                        # XA step 5: roots kept close (C3..B3 octave)
    ninth = r % 12 + 2 + 72                                                      # XA step 5: 9th an octave+ up -> scrubs faster
    # ET step 2 bass (lowest note) + alt bass D under Fmaj7 on the 2nd pass of section C; 27e step 2 octave fix
    bass = r % 12 + 24 if r % 12 + 24 >= 28 else r % 12 + 36
    if name == "Fmaj7" and b == 23: bass = 38                                    # alt bass D2 under Fmaj7 (kept: sounds good)
    moved = False
    if abs(bass - KICK_MIDI) <= 2: bass += 12; moved = True                      # semitone/tone from kick in same octave -> up an octave
    chords.append({"bar": b, "name": name, "root": r, "pad": v, "rootPad": rootpad, "ninth": ninth, "bass": bass, "bassMoved": moved})
# ET step 4: common-tone set D-G-A fits all four chords; arp root-4th-5th-octave
R = {"name": "Common Tone", "seed": 1205, "bpm": 90, "bars": 30, "tailSec": 3.0, "category": "pad", "key": "C (mixolydian colour: C-G-Bb-F parallel maj7)", "drumsIn": 4,
     "chords": chords,
     "sections": [{"n": "intro pad", "b": [0, 4]}, {"n": "A", "b": [4, 12]}, {"n": "B dyads", "b": [12, 16]}, {"n": "C full", "b": [16, 24]}, {"n": "outro", "b": [24, 30]}],
     "sampler": {"srcMidi": 60, "srcSec": 3.6, "loop": [0.9, 2.9], "pingpong": True, "saws": 5, "detuneC": 7, "srcLp": [1800, 7000], "atk": 0.6, "firstAtk": 0.12, "rel": 1.8,
                 "lfoBars": 4, "cut": 3600, "lfoOct": 0.5, "q": 0.8, "hp": 140, "bars": [[0, 12.3], [16, 30]],
                 "resample": {"chord": 0, "sec": 4.2, "loop": [1.0, 3.8], "shift": {"Cmaj7": 0, "Gmaj7": -5, "Bbmaj7": -2, "Fmaj7": 5}, "bars": [[16, 24], [26, 30]], "hp": 300}},
     "arp": {"notes": [62, 67, 69, 74], "step": 0.5, "bars": [[4, 12], [16, 26]], "fmIdx": 2.0, "dec": 0.45, "lp": 6500, "pan": 0.28, "dly": 0.75, "dlyFb": 0.35},
     "dyads": {"pairs": {"Cmaj7": [72, 76], "Gmaj7": [71, 74], "Bbmaj7": [70, 74], "Fmaj7": [69, 72]}, "step": 1.0, "bars": [[8, 24]], "dec": 1.3, "pan": -0.3},
     "melody": {"loop": [[0, 76, 2], [2, 67, 1.5], [3.5, 71, 2.5], [6, 69, 1.5], [7.5, 74, 2.5], [10, 67, 1.5], [11.5, 69, 2.5], [14, 67, 1.5], [15.5, 76, 2.5]],
                "bars": [12, 24], "atk": 0.045, "lp": 5000, "double": {"bars": [16, 24], "oct": -12, "lateMs": 14, "lp": 3000}},
     "swells": {"notes": [67, 69], "at": [[6, 67], [13, 69], [18, 67], [21, 69], [26, 67]], "atk": 2.0, "hold": 3.0, "rel": 2.5, "verbRt": 6.5},
     "kick": {"midi": KICK_MIDI, "pitchSt": 24, "tau": 0.035, "dec": 0.32, "modeRatio": KICK_OVERTONE_RATIO, "modeLevel": 0.35, "modeDec": 0.12,
              "satBias": 0.35, "satDrive": 2.2, "notchQ": 6, "notchDb": -10, "exciteHp": 1200, "exciteLp": 3800, "exciteMix": 0.10, "transient": 0.6, "transientMs": 25,
              "bars": [[4, 12], [12, 16, "one"], [16, 28]]},
     "bass": {"bars": [[4, 29]], "triMix": 0.3, "lp": 320, "exciteHp": 700, "exciteLp": 3000, "exciteMix": 0.12, "transient": 0.4, "duck": 0.3},
     "levels": {"pad": 0.55, "resample": 0.22, "arp": 0.20, "dyad": 0.18, "mel": 0.26, "dbl": 0.14, "swell": 0.20, "bass": 0.26, "kick": 0.44, "verb": 0.18},
     "master": {"targetLufs": -17.0, "tpCeil": -1.5, "sideHp": 120, "fadeInSec": 0.05, "fadeOutSec": 2.5, "air": {"gain": 1.1, "hz": 2500, "lp": 14000}}}
json.dump(R, open(sys.argv[1] if len(sys.argv) > 1 else "recipe.json", "w"), indent=1)
print([(c["name"], c["pad"], c["bass"], c["bassMoved"]) for c in chords[:4]], chords[23]["bass"])
