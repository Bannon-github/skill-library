#!/usr/bin/env python3
"""Generate recipe.json for 2026-12-21 — Fifth Swell."""
import json

recipe = {
    "date": "2026-12-21",
    "title": "Fifth Swell",
    "slug": "fifth-swell-2026-12-21",
    "category": "pad",
    "key": "E minor",
    "bpm": 84,
    "beats": 4,
    "bars": 28,
    "tailSec": 2.0,
    "drumsIn": 4,
    "skills": [
        "cinematic-synth-DG8mZi4mlUM",
        "cinematic-synth-UCIIQJSGw3w",
        "cinematic-synth-2a6eIEKy0BM",
    ],
    "clusters": [
        "bass-design-sub-reese-808-and-layering",
        "drum-synthesis-and-hybrid-percussion",
        "risers-impacts-transition-fx",
    ],
    # E minor: Em9 - Cmaj7 - G6 - Dsus4 (2 bars each), resolving G6 - Em9 in outro
    "chords": [
        {"b": [0, 2], "root": 40, "notes": [52, 59, 62, 66, 67, 74]},   # Em9 (intro)
        {"b": [2, 4], "root": 36, "notes": [48, 55, 59, 64, 67, 71]},   # Cmaj7
        {"b": [4, 6], "root": 40, "notes": [52, 59, 62, 66, 67, 74]},   # Em9 (groove A)
        {"b": [6, 8], "root": 36, "notes": [48, 55, 59, 64, 67, 71]},   # Cmaj7
        {"b": [8, 10], "root": 43, "notes": [55, 59, 62, 64, 67, 71]},  # G6
        {"b": [10, 12], "root": 38, "notes": [50, 57, 62, 67, 69, 74]}, # Dsus4
        {"b": [12, 14], "root": 40, "notes": [52, 59, 62, 66, 67, 74]}, # Em9 (lift B: lead enters)
        {"b": [14, 16], "root": 36, "notes": [48, 55, 59, 64, 67, 71]}, # Cmaj7
        {"b": [16, 18], "root": 43, "notes": [55, 59, 62, 64, 67, 71]}, # G6
        {"b": [18, 20], "root": 38, "notes": [50, 57, 62, 67, 69, 74]}, # Dsus4
        {"b": [20, 22], "root": 40, "notes": [52, 59, 62, 66, 67, 74]}, # Em9 (climax C: bell + full)
        {"b": [22, 24], "root": 36, "notes": [48, 55, 59, 64, 67, 71]}, # Cmaj7
        {"b": [24, 26], "root": 43, "notes": [55, 59, 62, 64, 67, 71]}, # G6 (outro)
        {"b": [26, 28], "root": 40, "notes": [52, 59, 62, 66, 67, 74]}, # Em9 (resolve)
    ],
    "sections": [
        {"name": "intro", "b": [0, 4]},
        {"name": "groove_a", "b": [4, 12]},
        {"name": "lift_b", "b": [12, 20]},
        {"name": "climax_c", "b": [20, 24]},
        {"name": "outro", "b": [24, 28]},
    ],
    # Skill 1: DG8mZi4mlUM — Punchy synth bass (shared percussive env -> amp, 1-pole LP, osc2 +7 st PD)
    "bassSkill": {
        "osc1Pd": 1.0,             # demo: 100/100 (full sawtooth phase distortion)
        "osc1Fractal": 0.08,       # demo: 0.08 stacked/fractal saw thickening
        "osc2Semi": 7,             # +7 semitones (perfect fifth)
        "osc2PdBase": 0.477,       # demo: 61/128
        "osc2PdMod": 0.469,        # demo: +60/128 modulated by shared env 1
        "osc2Level": 0.35,         # demo: 35/100 (~1/3 of osc 1)
        "envAttackMs": 5.0,        # attack 0 (1.5 ms anti-click micro-ramp)
        "envDecaySec": 0.26,       # demo: decay 36/128 (short percussive)
        "envReleaseSec": 0.14,     # demo: release 30/128
        "filterCutBaseHz": 95.0,   # cutoff closed at rest
        "filterCutEnvHz": 2600.0,  # demo: mod 116/128 strong sweep
        "filterRes": 0.38,         # demo: res 49/128 (~40% moderate)
        "filterGain": 1.35,        # demo: filter gain up (40/128)
    },
    # Skill 2: UCIIQJSGw3w — Drum layering (missing piece: transient + HP'd texture + phase check; snare tail/clap/whip/foley)
    "drumSkill": {
        "kickRootHz": 41.2,        # E1
        "kickBodyLpHz": 320.0,
        "kickTransMs": 22.0,
        "kickTransLpHz": 2100.0,
        "kickTexHpHz": 240.0,      # high-passed to avoid low-end phase conflict
        "kickTexFadeInMs": 18.0,
        "kickTexLevel": 0.24,
        "kickGlueDrive": 1.35,
        "snareHpHz": 135.0,
        "snareTailHpHz": 1400.0,
        "snareTailLpHz": 4200.0,
        "clapLevel": 0.34,
        "preSnareLeadMs": 38.0,
        "preSnareLevel": 0.26,
        "foleyHpHz": 650.0,
        "foleyAirDb": 2.0,
        "foleyDelayMs": 12.0,
        "foleyLevel": 0.20,
    },
    # Skill 3: 2a6eIEKy0BM — Reverse-reverbed first-note preview transitions
    "previewSkill": {
        "wet": 0.90,               # demo: ~90% wet keeping ~10% transient
        "rt60": 2.6,
        "dampHz": 6200.0,
        "boostDb": 6.8,            # demo: ~+7 dB (guarded against clipping)
        "fadeMs": 35.0,
    },
    "levels": {
        "pad": 0.46,
        "bass": 0.38,
        "drums": 0.42,
        "lead": 0.30,
        "bell": 0.26,
        "preview": 0.35,
    },
    "master": {
        "verbMix": 0.08,
        "verbRt": 2.4,
        "airHz": 3800.0,
        "airDb": 2.6,
        "lowHz": 120.0,
        "lowDb": -0.5,
        "presence": [2400.0, 0.85, 2.2],
        "drive": 1.12,
        "sideHp": 135.0,
        "fadeInSec": 0.05,
        "fadeOutSec": 1.5,
        "targetLufs": -17.0,
        "tpCeil": -2.0,
    },
}

with open("recipe.json", "w") as f:
    json.dump(recipe, f, indent=2)
print("Wrote recipe.json")
