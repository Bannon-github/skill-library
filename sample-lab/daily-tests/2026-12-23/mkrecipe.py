#!/usr/bin/env python3
"""Build recipe.json for 2026-12-23 — Crossed Grain (9Ba2boGeznQ + Ft1S-dD2Z04 + QDtuk85EgSY)."""
import json

recipe = {
    "date": "2026-12-23",
    "title": "Crossed Grain",
    "slug": "crossed-grain-2026-12-23",
    "category": "pad",
    "key": "C minor",
    "bpm": 90.0,
    "beats": 4,
    "bars": 32,
    "tailSec": 2.5,
    "drumsIn": 4,
    "seed": 20261223,
    "skills": [
        "cinematic-synth-9Ba2boGeznQ",
        "cinematic-synth-Ft1S-dD2Z04",
        "cinematic-synth-QDtuk85EgSY",
    ],
    "clusters": [
        "bass-design-sub-reese-808-and-layering",
        "drum-synthesis-and-hybrid-percussion",
        "arrangement-loop-to-song-build-drop",
    ],
    # 8-bar doubled master loop: Cm9 - Abmaj7 - Ebmaj7 - Gm7 (2 bars each)
    "chords": [
        {"bars": [0, 2], "root": 36, "notes": [48, 51, 55, 58, 62]},  # Cm9
        {"bars": [2, 4], "root": 32, "notes": [44, 48, 51, 55, 60]},  # Abmaj7
        {"bars": [4, 6], "root": 39, "notes": [51, 55, 58, 62, 67]},  # Ebmaj7
        {"bars": [6, 8], "root": 31, "notes": [43, 46, 50, 53, 58]},  # Gm7
    ],
    "sections": [
        {"name": "intro_page1a", "b": [0, 4]},
        {"name": "small_drop_page1b", "b": [4, 12]},
        {"name": "octave_lift_page2", "b": [12, 16]},
        {"name": "granular_arp_bridge", "b": [16, 20]},
        {"name": "peak_drop_page3", "b": [20, 28]},
        {"name": "outro_reset", "b": [28, 32]},
    ],
    # Skill 1: 9Ba2boGeznQ — attack-offset pluck bass + dual-osc crossover spectral-smear wide bass
    "bass": {
        "pluck": {
            "attackOffsetMs": 14.0,
            "releaseMs": 45.0,
            "lpfOrder": 4,
            "cutoffBaseHz": 160.0,
            "cutoffPeakHz": 1450.0,
            "envDecaySec": 0.24,
            "envCurve": 2.4,
            "osc2Unison": 5,
            "osc2DetuneCents": 10.0,
            "osc2Level": 0.22,
            "gain": 0.27,
        },
        "crossover": {
            "xoverHz": 240.0,
            "osc2Unison": 10,
            "osc2DetuneCents": 9.0,
            "osc2Level": 0.42,
            "smearRate1Hz": 0.19,
            "smearRate2Hz": 0.27,
            "smearDepth1": 0.45,
            "smearDepth2": 0.60,
            "chorusMix": 0.14,
            "reverbHpfHz": 320.0,
            "reverbMix": 0.12,
            "softClipDrive": 1.35,
            "postLpfMinHz": 900.0,
            "postLpfMaxHz": 2600.0,
            "gain": 0.29,
        },
    },
    # Skill 2: Ft1S-dD2Z04 — 4-layer snare + bus dynamic EQ + parallel comp + reverb
    "snare": {
        "l1TransientHpfHz": 420.0,
        "l1TransientLpfHz": 2700.0,
        "l1LenMs": 32.0,
        "l1Gain": 0.78,
        "l2BodyFreqHz": 195.0,
        "l2BodyLpfHz": 520.0,
        "l2DelayMs": 3.5,
        "l2Gain": 0.85,
        "l3TailTrimMs": 18.0,
        "l3TailXfadeMs": 15.0,
        "l3TailHpfHz": 380.0,
        "l3TailLpfHz": 2700.0,
        "l3TailLenMs": 240.0,
        "l3Gain": 0.46,
        "l4PreShiftMs": 45.0,
        "l4PreFadeOutMs": 9.0,
        "l4Gain": 0.28,
        "busDynEqHz": 170.0,
        "busDynEqMaxCutDb": -4.5,
        "busParallelMix": 0.36,
        "busParallelRatio": 6.0,
        "busReverbSend": 0.22,
        "gain": 0.34,
    },
    # Skill 3: QDtuk85EgSY — 8-bar page arrangement, octave+formant doubling, dotted arp, granular vocal drone
    "arrangement": {
        "padLpfStartHz": 950.0,
        "padLpfEndHz": 8200.0,
        "padGain": 0.95,
        "leadLowGain": 0.58,
        "leadOctFormantShift": 1.25,
        "leadOctGain": 0.56,
        "dottedArpGain": 0.52,
        "dottedArpLpfHz": 3800.0,
        "droneGrainMs": 140.0,
        "droneHopMs": 42.0,
        "droneLpfStartHz": 650.0,
        "droneLpfEndHz": 4800.0,
        "droneGain": 0.72,
    },
    "kick": {
        "fStartHz": 135.0,
        "fEndHz": 49.0,
        "lenSec": 0.24,
        "gain": 0.34,
    },
    "master": {
        "targetLufs": -17.0,
        "ceilingDb": -2.5,
        "monoBelowHz": 120.0,
        "airShelfHz": 3800.0,
        "airShelfDb": 5.2,
    },
}

with open("recipe.json", "w") as f:
    json.dump(recipe, f, indent=2)
    f.write("\n")
print("wrote recipe.json")
