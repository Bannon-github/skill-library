import json
R = {
 "title": "Northern Tides", "slug": "northern-tides", "date": "2026-12-23", "key": "Ab major", "bpm": 128, "beats": 4, "bars": 52,
 "tailSec": 2.0, "drumsIn": 5, "category": "pad",
 "inspiration": {"song": "Clarity", "artist": "Zedd feat. Foxes"},
 "chosen_skills": [],
 "chordsBar": [
  {"name": "Fm9",    "bass": 29, "low": 41, "piano": [53, 56, 60, 63, 67], "strings": [60, 63, 67, 68], "saw": [53, 56, 60, 63, 67]},
  {"name": "Dbmaj9", "bass": 37, "low": 37, "piano": [49, 53, 56, 60, 65], "strings": [60, 61, 65, 68], "saw": [53, 56, 60, 61, 65]},
  {"name": "Ab",     "bass": 32, "low": 44, "piano": [56, 60, 63, 68, 72], "strings": [60, 63, 68, 72], "saw": [56, 60, 63, 68, 72]},
  {"name": "Eb6",    "bass": 39, "low": 39, "piano": [51, 55, 58, 60, 63], "strings": [58, 60, 63, 67], "saw": [55, 58, 60, 63, 67]}],
 "sections": [
  {"name": "intro", "b": [0, 5]},
  {"name": "groove_piano_verse", "b": [5, 13]},
  {"name": "build1", "b": [13, 17]},
  {"name": "drop1", "b": [17, 25]},
  {"name": "breakdown", "b": [25, 33]},
  {"name": "build2", "b": [33, 37]},
  {"name": "drop2_harmony", "b": [37, 47]},
  {"name": "outro", "b": [47, 52]}],
 "supersaw": {"voices": 7, "detuneCents": 22.0, "lpHz": 9000.0},
 "exciter": {"hpHz": 3000.0, "drive": 2.2, "relDb": -12.0},
 "levels": {"piano": 0.34, "strings": 0.30, "saw": 0.24, "lead": 0.22, "harm": 0.10, "bass": 0.30, "kick": 0.52, "snare": 0.22, "build": 0.10, "swell": 0.08},
 "master": {"verbMix": 0.05, "verbRt": 1.8, "airHz": 7000.0, "airDb": 4.0, "lowHz": 110.0, "lowDb": -2.0, "presence": [2800.0, 0.9, 1.0], "drive": 1.06, "sideHp": 140.0, "fadeInSec": 0.02, "fadeOutSec": 2.0, "targetLufs": -17.0, "tpCeil": -2.0}
}
json.dump(R, open("recipe.json", "w"), indent=2)
