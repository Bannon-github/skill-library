import json
R = {
 "title": "Stringtide", "date": "2026-12-22", "key": "G# minor", "bpm": 121, "beats": 4, "bars": 46,
 "tailSec": 2.0, "drumsIn": 5, "category": "pad",
 "inspiration": {"song": "Rather Be", "artist": "Clean Bandit feat. Jess Glynne"},
 "chosen_skills": ["synth-strings-choir-ensemble-layers", "reverb-delay-space-and-shimmer",
   "sparse-chord-complement-top-lead-with-unison-and-third-harmonies", "brightness-and-air-at-the-source",
   "sidechain-ducking-per-element", "stereo-width-haas-midside-mono-safe", "arrangement-loop-to-song-build-drop"],
 "chordsBar": [
  {"name": "G#m", "bass": 32, "cello": 44, "strings": [56, 59, 63, 68], "pizz": [68, 71, 75]},
  {"name": "F#",  "bass": 30, "cello": 42, "strings": [54, 58, 61, 66], "pizz": [66, 70, 73]},
  {"name": "E",   "bass": 28, "cello": 40, "strings": [52, 56, 59, 64], "pizz": [64, 68, 71, 77]},
  {"name": "B",   "bass": 35, "cello": 47, "strings": [54, 59, 63, 66], "pizz": [66, 71, 75]}],
 "sections": [
  {"name": "intro", "b": [0, 5]},
  {"name": "groove_a", "b": [5, 13]},
  {"name": "breakdown_violin", "b": [13, 17]},
  {"name": "build", "b": [17, 21]},
  {"name": "drop1", "b": [21, 29]},
  {"name": "drop2_bridge", "b": [29, 35]},
  {"name": "final_chorus", "b": [35, 43]},
  {"name": "outro", "b": [43, 46]}],
 "octaveLayer": {"relDb": -12.0},
 "exciter": {"hpHz": 3000.0, "drive": 2.2, "relDb": -11.0},
 "levels": {"strings": 0.42, "pizz": 0.22, "violin": 0.32, "viola": 0.14, "bass": 0.27, "kick": 0.55, "snare": 0.26, "swell": 0.10},
 "master": {"verbMix": 0.06, "verbRt": 2.0, "airHz": 7000.0, "airDb": 4.5, "lowHz": 110.0, "lowDb": -2.5,
            "presence": [2800.0, 0.9, 0.0], "drive": 1.06, "sideHp": 140.0, "fadeInSec": 0.02, "fadeOutSec": 2.0,
            "targetLufs": -17.0, "tpCeil": -2.0}
}
json.dump(R, open("recipe.json", "w"), indent=2)
