import json
R = {
 "title": "Skyline Bloom", "date": "2026-12-22", "key": "F major", "bpm": 118, "beats": 4, "bars": 40,
 "tailSec": 1.6, "drumsIn": 5, "category": "pad",
 "chosen_skills": ["sparse-chord-complement-top-lead-with-unison-and-third-harmonies",
   "plucky-dual-octave-saw-top-lead-with-high-pass-long-reverb-and-air-shelf",
   "bass-lead-descending-from-sixth-octave-jumps-and-chromatic-glide",
   "brightness-and-air-at-the-source", "arrangement-loop-to-song-build-drop"],
 # 8-bar loop: F - C - Dm - Bb, 2 bars each
 "chords8": [
  {"name": "F",  "root": 53, "bass": 41, "notes": [65, 69, 72, 77]},
  {"name": "C",  "root": 48, "bass": 36, "notes": [64, 67, 72, 76]},
  {"name": "Dm", "root": 50, "bass": 38, "notes": [65, 69, 74, 77]},
  {"name": "Bb", "root": 46, "bass": 34, "notes": [65, 70, 74, 77]}],
 "sections": [
  {"name": "intro", "b": [0, 5]},
  {"name": "groove_a", "b": [5, 13]},
  {"name": "breakdown", "b": [13, 17]},
  {"name": "build", "b": [17, 21]},
  {"name": "drop", "b": [21, 37]},
  {"name": "outro", "b": [37, 40]}],
 "supersaw": {"voices": 7, "detuneCents": 14.0, "width": 0.85, "lpfHz": 8500.0, "hpHz": 180.0,
              "attackSec": 0.9, "releaseSec": 0.7, "verbMix": 0.28, "verbRt60": 2.6, "delayMix": 0.16},
 "octaveLayer": {"relDb": -12.0},
 "exciter": {"hpHz": 3000.0, "drive": 2.4, "relDb": -11.0},
 "air": {"hpHz": 8000.0, "relDb": -25.0},
 "pluckyLead": {"attackSec": 0.004, "decaySec": 0.30, "sustainDb": -48.0, "releaseSec": 0.6,
   "lpfHz": 7000.0, "lpf2Hz": 10000.0, "hpHz": 359.0, "verbHpHz": 830.0, "verbRt60": 4.5, "verbMix": 0.20},
 "levels": {"pad": 0.32, "supersaw": 0.34, "lead": 0.26, "lead2rel": 0.7, "bass": 0.40, "kick": 0.52, "snare": 0.26, "noiseSwell": 0.05},
 "master": {"verbMix": 0.07, "verbRt": 1.8, "airHz": 8000.0, "airDb": 3.0, "lowHz": 90.0, "lowDb": 0.0,
            "presence": [2800.0, 0.9, -0.4], "drive": 1.08, "sideHp": 140.0, "fadeInSec": 0.02, "fadeOutSec": 1.6,
            "targetLufs": -17.0, "tpCeil": -2.5}
}
json.dump(R, open("recipe.json", "w"), indent=2)
