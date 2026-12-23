#!/usr/bin/env python3
import json
R = {
 "title": "Sunrise Lift", "date": "2026-12-22", "key": "D major", "bpm": 104, "beats": 4, "bars": 36,
 "tailSec": 1.4, "drumsIn": 4, "category": "pad",
 "chosen_skills": ["brightness-and-air-at-the-source", "unison-odd-even-detune-width-clean-supersaw", "arrangement-loop-to-song-build-drop"],
 # 8-bar loop: D - A - Bm - G, 2 bars each
 "chords8": [
  {"name": "D",  "root": 50, "bass": 38, "notes": [62, 66, 69, 74]},
  {"name": "A",  "root": 45, "bass": 33, "notes": [61, 64, 69, 73]},
  {"name": "Bm", "root": 47, "bass": 35, "notes": [62, 66, 71, 74]},
  {"name": "G",  "root": 43, "bass": 31, "notes": [62, 67, 71, 74]}],
 "sections": [
  {"name": "intro", "b": [0, 4]},
  {"name": "groove_a", "b": [4, 12]},
  {"name": "breakdown", "b": [12, 16]},
  {"name": "build", "b": [16, 20]},
  {"name": "drop", "b": [20, 32]},
  {"name": "outro", "b": [32, 36]}],
 "supersaw": {"voices": 7, "detuneCents": 16.0, "width": 0.85, "lpfHz": 7500.0, "hpHz": 160.0,
              "attackSec": 0.9, "releaseSec": 0.7, "verbMix": 0.30, "verbRt60": 2.6, "delayMix": 0.18},
 "octaveLayer": {"relDb": -14.0},
 "exciter": {"hpHz": 3000.0, "drive": 2.4, "relDb": -12.0},
 "air": {"hpHz": 8000.0, "relDb": -26.0},
 "bell": {"relDb": -13.0},
 "levels": {"pad": 0.34, "supersaw": 0.40, "bell": 0.28, "lead": 0.30, "pluck": 0.15, "bass": 0.34, "kick": 0.52, "snare": 0.30, "tom": 0.16, "noiseSwell": 0.05},
 "master": {"verbMix": 0.07, "verbRt": 1.8, "airHz": 7000.0, "airDb": 2.5, "lowHz": 90.0, "lowDb": 0.0,
            "presence": [2800.0, 0.9, -0.6], "drive": 1.08, "sideHp": 140.0, "fadeInSec": 0.02, "fadeOutSec": 1.4,
            "targetLufs": -17.0, "tpCeil": -2.5}
}
json.dump(R, open("recipe.json", "w"), indent=2)
