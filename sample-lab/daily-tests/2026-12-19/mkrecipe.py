#!/usr/bin/env python3
"""Recipe generator for 2026-12-19 daily 3-skill test: Phase Anchor (F# minor, 92 BPM, 28 bars)."""
import json

recipe = {
    "title": "Phase Anchor",
    "date": "2026-12-19",
    "key": "F# minor",
    "bpm": 92,
    "beats": 4,
    "bars": 28,
    "tailSec": 1.6,
    "seed": 20261219,
    "category": "pad",
    "drumsIn": 4,
    "skills": [
        "cinematic-synth-nglKhCUJiJY",
        "cinematic-synth-TbqMvaZ905Y",
        "cinematic-synth-kxmRjfMTw7A",
    ],
    "harm": [
        [0, 2, "F#m"], [2, 4, "D"],
        [4, 6, "F#m"], [6, 8, "D"], [8, 10, "A"], [10, 12, "E"],
        [12, 14, "F#m"], [14, 16, "E"],
        [16, 18, "F#m"], [18, 20, "D"], [20, 22, "A"], [22, 24, "E"],
        [24, 26, "D"], [26, 28, "F#m"],
    ],
    "voicing": {
        "F#m": [54, 57, 61, 66, 69],  # F#3 A3 C#4 F#4 A4
        "D":   [50, 57, 62, 66, 69],  # D3 A3 D4 F#4 A4
        "A":   [52, 57, 61, 64, 69],  # E3 A3 C#4 E4 A4
        "E":   [52, 56, 59, 64, 68],  # E3 G#3 B3 E4 G#4
    },
    "roots": {
        "F#m": 42,
        "D":   38,
        "A":   45,
        "E":   40,
    },
    "sections": [
        {"name": "intro", "b": [0, 4]},
        {"name": "grooveA", "b": [4, 12]},
        {"name": "breakBuild", "b": [12, 16]},
        {"name": "drop", "b": [16, 24]},
        {"name": "outro", "b": [24, 28]},
    ],
    # Skill 1: nglKhCUJiJY — Locked-phase sine body (F#2), 1/32 pitch transient (~68% depth), 1/8 white-noise spike
    "snare": {
        "fundamentalMidi": 42,       # F#2 = 92.50 Hz
        "phaseRand": 0.0,            # 0% phase randomization (locked phase)
        "bodyRateBeats": 1.0,        # LFO 1 Envelope mode, 1/4 rate
        "bodyCurve": 2.2,
        "pitchRateBeats": 0.125,     # LFO 2 Envelope mode, 1/32 rate
        "pitchModDepth": 0.68,       # ~65-70% mod depth
        "pitchMaxOct": 3.0,
        "pitchCurve": 3.0,
        "noiseRateBeats": 0.5,       # LFO 3 Envelope mode, 1/8 rate
        "noiseSpikeFrac": 0.16,
        "noiseHpHz": 480.0,
        "noiseLpHz": 2600.0,         # warm band-limited noise (avoids >4 kHz click hits)
        "postLpHz": 3200.0,
        "bodyMix": 0.68,
        "noiseMix": 0.46,
        "satDrive": 1.35,
        "snareBars": [[4, 12], [16, 24]],
    },
    # Skill 2: TbqMvaZ905Y — 8-stage all-pass phaser (4 notches), center freq, spread, L/R offset, LFO <10 Hz, feedback, dry/wet
    "phaser": {
        "stages": 8,                 # 8 stages -> 4 notches
        "centerHz": 760.0,
        "spread": 1.48,
        "lrOffsetOct": 0.44,         # stereo L/R center frequency offset
        "lfoRateHz": 0.24,           # slow LFO (<10 Hz)
        "lfoGainOct": 0.58,
        "feedback": 0.38,
        "dryWet": 0.52,
        "padHpHz": 140.0,
        "padLpHz": 5200.0,
    },
    # Skill 3: kxmRjfMTw7A — Transition FX from track material
    "transitions": {
        "revSwellStartBar": 13.5,
        "revSwellEndBar": 16.0,
        "revSwellRt": 12.0,
        "revSwellHpHz": 260.0,
        "revSwellToneStartHz": 850.0,
        "revSwellToneEndHz": 4200.0,
        "revSwellDrive": 1.75,
        "noiseRiserStartBar": 13.0,
        "noiseRiserEndBar": 16.0,
        "noiseRiserHpHz": 280.0,
        "noiseRiserCutStartHz": 380.0,
        "noiseRiserCutEndHz": 3400.0,
        "noiseRiserQStart": 0.9,
        "noiseRiserQEnd": 2.6,
        "reverbHitBars": [12.0, 24.0],
        "reverbHitRt": 10.5,
        "reverbHitHpHz": 300.0,
        "reverbHitDrive": 1.35,
        "splashBar": 16.0,
        "splashDurSec": 3.8,
        "splashCutStartHz": 3400.0,
        "splashCutEndHz": 420.0,
        "splashQ": 1.4,
        "splashWidthStart": 0.15,
        "splashWidthEnd": 1.40,
    },
    "drums": {
        "kickHz": 46.25,             # F#1
        "kickPitchOct": 1.65,
        "kickPitchTau": 0.032,
        "kickBars": [[4, 12], [16, 24]],
        "drumLp": 3500.0,
    },
    "levels": {
        "pad": 0.72,
        "bass": 0.24,
        "kick": 0.28,
        "snare": 0.36,
        "lead": 0.42,
        "revSwell": 0.30,
        "noiseRiser": 0.22,
        "reverbHit": 0.26,
        "splash": 0.24,
    },
    "master": {
        "verbMix": 0.10,
        "verbRt": 2.4,
        "airHz": 4200.0,
        "airDb": 2.2,
        "lowHz": 110.0,
        "lowDb": -0.5,
        "presence": [1800.0, -0.8, 1.2],
        "drive": 1.15,
        "sideHp": 135.0,
        "fadeInSec": 0.05,
        "fadeOutSec": 1.2,
        "targetLufs": -17.0,
        "tpCeil": -2.5,
    },
}

with open("recipe.json", "w") as f:
    json.dump(recipe, f, indent=2)
print("wrote recipe.json")
