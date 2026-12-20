#!/usr/bin/env python3
"""Daily 3-skill test 2026-12-20 — Amber Split (D minor, 90 BPM, 28 bars).
Skills:
  1. cinematic-synth-rK-LuD36vJQ — Filtered verse drums, 100%-wet dark 1.5 s bus reverb in chorus, snare 1/16 delay + short chamber
  2. cinematic-synth-lORu0zmSKzc — Parallel Mid/Side rack split (100% M + 100% S), independent side HP/sat, complementary 1 kHz EQ
  3. cinematic-synth-SSmkACHd67E — Subtractive 3-element breakdown, delay-freeze build, quiet impact, post-limiter -1.5 dB dip, 2nd drop mute/return
usage: render.py recipe.json out.wav
"""
import sys, os, json, numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy import signal as sg
from scipy.signal import lfilter

LAB = os.environ.get("LAB", "/workspace/skill-library/sample-lab")
sys.path.insert(0, LAB + "/engine")
import dsp, metrics

SR = 48000
R = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
NB = R["bars"]
BPM = R["bpm"]
hz = lambda m: 440.0 * 2.0 ** ((m - 69) / 12.0)
BEAT = 60.0 / BPM
BAR = R["beats"] * BEAT
tb = lambda bar: bar * BAR
T = tb(NB) + R["tailSec"]
N = int(round(T * SR))
t = np.arange(N) / SR
rng = np.random.default_rng(20261220)

def bw(k, f, x, o=2):
    f = np.clip(f, 10.0, SR * 0.45)
    return sg.sosfilt(sg.butter(o, f, k, fs=SR, output="sos"), x, axis=0)

def pan2(x, p):
    return np.stack([x * np.cos((p + 1) * np.pi / 4), x * np.sin((p + 1) * np.pi / 4)], 1) * np.sqrt(2)

def put(buf, y, s, g=1.0):
    i = int(round(s * SR)); j = 0
    if i < 0: j = -i; i = 0
    L = min(len(y) - j, len(buf) - i)
    if L > 0: buf[i:i+L] += y[j:j+L] * g

nm = lambda x: x / (np.max(np.abs(x)) + 1e-9)
db = lambda x: float(20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12))

def sm(x, ms):
    a = np.exp(-1.0 / (ms / 1000.0 * SR))
    return lfilter([1 - a], [1, -a], x, axis=0)

def ms(x):
    return 0.5 * (x[:, 0] + x[:, 1]), 0.5 * (x[:, 0] - x[:, 1])

def from_ms(m, s):
    return np.stack([m + s, m - s], 1)

def biquad_peq(x, f0, q, gdb):
    A = 10.0 ** (gdb / 40.0)
    w0 = 2.0 * np.pi * f0 / SR
    al = np.sin(w0) / (2.0 * q)
    b = np.array([1 + al * A, -2 * np.cos(w0), 1 - al * A])
    a = np.array([1 + al / A, -2 * np.cos(w0), 1 - al / A])
    return lfilter(b / a[0], a / a[0], x, axis=0)

def biquad_shelf(x, kind, f0, q, gdb):
    A = 10.0 ** (gdb / 40.0)
    w0 = 2.0 * np.pi * f0 / SR
    cw = np.cos(w0); sw = np.sin(w0)
    al = sw / (2.0 * q)
    sq = 2.0 * np.sqrt(A) * al
    if kind == "lowshelf":
        b = np.array([A * ((A + 1) - (A - 1) * cw + sq), 2 * A * ((A - 1) - (A + 1) * cw), A * ((A + 1) - (A - 1) * cw - sq)])
        a = np.array([(A + 1) + (A - 1) * cw + sq, -2 * ((A - 1) + (A + 1) * cw), (A + 1) + (A - 1) * cw - sq])
    else:
        b = np.array([A * ((A + 1) + (A - 1) * cw + sq), -2 * A * ((A - 1) + (A + 1) * cw), A * ((A + 1) + (A - 1) * cw - sq)])
        a = np.array([(A + 1) - (A - 1) * cw + sq, 2 * ((A - 1) - (A + 1) * cw), (A + 1) - (A - 1) * cw - sq])
    return lfilter(b / a[0], a / a[0], x, axis=0)

def fdn_verb(x, rt60, seed, damp=4500.0):
    """Simple clean deterministic stereo FDN/comb-allpass reverb."""
    r = np.random.default_rng(seed)
    n_len = len(x)
    out = np.zeros((n_len, 2))
    # Generate dense stereo exponential decay IR and convolve via FFT (fast, click-free)
    ir_len = min(int((rt60 * 1.4 + 0.2) * SR), SR * 5)
    tt = np.arange(ir_len) / SR
    env = np.exp(-6.907755 * tt / max(rt60, 0.05))
    # Smooth onset (12 ms) so reverb never clicks
    onset = np.minimum(tt / 0.012, 1.0) ** 2
    ir = r.standard_normal((ir_len, 2)) * (env * onset)[:, None]
    ir = bw("low", damp, bw("high", 90.0, ir, 2), 2)
    ir /= (np.sqrt(np.mean(ir ** 2)) * np.sqrt(ir_len) + 1e-9)
    for ch in range(2):
        y = sg.fftconvolve(x[:, ch], ir[:, ch], mode="full")[:n_len]
        out[:, ch] = y
    return out

def saw_bl(ph):
    """Band-limited-ish warm saw using additive harmonics (fixed pitch, zero wobble)."""
    out = np.zeros_like(ph)
    for k in range(1, 26):
        out += ((-1) ** (k + 1)) * np.sin(2.0 * np.pi * k * ph) / k
    return out * 0.62

LV = R["levels"]
MS = R["msRack"]
DR = R["drums"]
AR = R["arrangement"]
counts = {}

# ==============================================================================
# 1. STEREO PAD + SKILL 2 (cinematic-synth-lORu0zmSKzc): PARALLEL MID/SIDE RACK
# ==============================================================================
pad_dry = np.zeros((N, 2))
for ch in R["chords"]:
    b0, b1 = ch["b"]
    s0, s1 = tb(b0), tb(b1)
    dur = (s1 - s0) + 0.65
    n = int(dur * SR); tt = np.arange(n) / SR
    atk = np.sin(np.minimum(tt / (0.14 if b0 == 0 else 0.40), 1.0) * np.pi / 2) ** 2
    rel = np.clip((dur - tt) / 0.55, 0, 1) ** 2
    env = atk * rel
    chord_st = np.zeros((n, 2))
    pans = np.linspace(-0.34, 0.34, len(ch["notes"]))
    for idx, midi in enumerate(ch["notes"]):
        f = hz(midi)
        # Fixed-pitch warm stereo voices (slight fixed L/R phase/harmonic spread, zero LFO pitch wobble)
        ph_l = (tt * f + 0.07 * idx) % 1.0
        ph_r = (tt * f + 0.13 * idx + 0.08) % 1.0
        vl = 0.55 * saw_bl(ph_l) + 0.45 * np.sin(2 * np.pi * ph_l)
        vr = 0.55 * saw_bl(ph_r) + 0.45 * np.sin(2 * np.pi * ph_r)
        p = pans[idx]
        gl = np.cos((p + 1) * np.pi / 4); gr = np.sin((p + 1) * np.pi / 4)
        chord_st[:, 0] += vl * gl * 0.26
        chord_st[:, 1] += vr * gr * 0.26
    chord_st = bw("low", 8500.0, bw("high", 150.0, chord_st * env[:, None], 2), 2)
    put(pad_dry, chord_st, s0)

# Gentle pad space before M/S rack so side channel has rich stereo content
pad_dry = pad_dry + 0.34 * fdn_verb(pad_dry, 2.4, 101, damp=7800.0)

# Skill 2: Parallel Mid/Side rack split
M_chain, S_chain = ms(pad_dry)
# Verification 1: transparent null test when flat
null_err = float(np.max(np.abs(from_ms(M_chain, S_chain) - pad_dry)))
# Verification 2: solo side collapsed to mono -> exact silence
side_only_st = from_ms(np.zeros_like(M_chain), S_chain)
side_mono_rms = float(np.sqrt(np.mean((0.5 * (side_only_st[:, 0] + side_only_st[:, 1])) ** 2)))

# Independent Side chain: HP -> saturator -> LP -> +compEQ @ 1 kHz -> gain
S_proc = bw("high", MS["sideHpHz"], S_chain, 2)
S_proc = np.tanh(MS["sideSatDrive"] * (S_proc / (np.std(S_proc) + 1e-9))) * (np.std(S_proc) + 1e-9) / np.tanh(MS["sideSatDrive"])
S_proc = bw("low", MS["sideLpHz"], S_proc, 2)
S_proc = biquad_peq(S_proc, MS["compEqHz"], MS["compEqQ"], MS["compEqDb"])
S_proc = S_proc * (10.0 ** (MS["sideGainDb"] / 20.0))

# Independent Mid chain: complementary -compEQ @ 1 kHz
M_proc = biquad_peq(M_chain, MS["compEqHz"], MS["compEqQ"], -MS["compEqDb"])

pad_st = from_ms(M_proc, S_proc)
# Verification 3: post-processing mono check weight vs dry mono
mono_before_db = db(0.5 * (pad_dry[:, 0] + pad_dry[:, 1]))
mono_after_db = db(0.5 * (pad_st[:, 0] + pad_st[:, 1]))
pad_st = nm(pad_st) * LV["pad"]

counts["ms_null_err"] = round(null_err, 9)
counts["ms_side_mono_rms"] = round(side_mono_rms, 9)
counts["ms_mono_delta_db"] = round(mono_after_db - mono_before_db, 2)

# ==============================================================================
# 2. MONO SUB / BASS (Verse bars 4-12, Drops bars 16-24; subtracted in intro/breakdown/outro)
# ==============================================================================
bass_m = np.zeros(N)
for ch in R["chords"]:
    b0, b1 = ch["b"]
    if (4 <= b0 < 12) or (16 <= b0 < 24):
        s0, s1 = tb(b0), tb(b1)
        dur = (s1 - s0)
        n = int(dur * SR); tt = np.arange(n) / SR
        f = hz(ch["root"])
        # Pure fixed-pitch sub + gentle 2nd harmonic warmth
        ph = (tt * f) % 1.0
        sig = 0.78 * np.sin(2 * np.pi * ph) + 0.22 * np.sin(4 * np.pi * ph)
        env = (np.sin(np.minimum(tt / 0.035, 1.0) * np.pi / 2) ** 2) * np.clip((dur - tt) / 0.06, 0, 1)
        sig = bw("low", 210.0, bw("high", 32.0, sig * env, 2), 2)
        put(bass_m, sig, s0)
bass_st = np.stack([bass_m, bass_m], 1)
bass_st = nm(bass_st) * LV["bass"]

# ==============================================================================
# 3. SKILL 1 (cinematic-synth-rK-LuD36vJQ): FILTERED VERSE DRUMS + DARK 1.5s BUS VERB + SNARE 1/16 DELAY + SHORT CHAMBER
# ==============================================================================
def make_kick():
    dur = 0.38; n = int(dur * SR); tt = np.arange(n) / SR
    f = 46.0 + 72.0 * np.exp(-tt / 0.028)
    ph = 2 * np.pi * np.cumsum(f) / SR
    env = (np.sin(np.minimum(tt / 0.004, 1.0) * np.pi / 2) ** 2) * np.exp(-tt / 0.125) * np.clip((dur - tt) / 0.02, 0, 1)
    y = np.sin(ph) * env
    # Skill 1: filter kick down slightly so not abrasive
    y = bw("low", DR["kickLpHz"], bw("high", 30.0, y, 2), 2)
    return nm(y)

def make_snare():
    dur = 0.26; n = int(dur * SR); tt = np.arange(n) / SR
    f = 185.0 + 55.0 * np.exp(-tt / 0.014)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-tt / 0.065)
    nz = bw("band", [500.0, 3200.0], rng.standard_normal(n), 2) * (np.sin(np.minimum(tt / 0.016, 1.0) * np.pi / 2) ** 2) * np.exp(-tt / 0.085)
    env = (np.sin(np.minimum(tt / 0.012, 1.0) * np.pi / 2) ** 2) * np.clip((dur - tt) / 0.02, 0, 1)
    y = (0.58 * body + 0.42 * nm(nz)) * env
    return nm(y)

def make_warm_tom(freq_hz=125.0):
    dur = 0.22; n = int(dur * SR); tt = np.arange(n) / SR
    f = freq_hz + 28.0 * np.exp(-tt / 0.022)
    ph = 2 * np.pi * np.cumsum(f) / SR
    # Smooth 12 ms attack -> zero clicks
    env = (np.sin(np.minimum(tt / 0.012, 1.0) * np.pi / 2) ** 2) * np.exp(-tt / 0.085) * np.clip((dur - tt) / 0.02, 0, 1)
    y = bw("low", 900.0, np.sin(ph) * env, 2)
    return nm(y)

kick_s = make_kick()
snare_s = make_snare()
tom_lo = make_warm_tom(110.0)
tom_hi = make_warm_tom(146.8)

# One consistent drum pattern across verse (bars 4-12) and drops (bars 16-24)
# Pattern per bar: kick on 0, 1.5, 2.5; snare on 1, 3; warm tom ghost pulses on 0.75, 2.75, 3.5 (varied vel & pan; muted bars 20-22 per Skill 3 step 7)
kick_buf = np.zeros((N, 2))
snare_dry = np.zeros((N, 2))
perc_buf = np.zeros((N, 2))

for bar in list(range(4, 12)) + list(range(16, 24)):
    for beat_off, vel in [(0.0, 1.0), (1.5, 0.72), (2.5, 0.88)]:
        put(kick_buf, np.stack([kick_s, kick_s], 1) * vel, tb(bar) + beat_off * BEAT)
    for beat_off, vel in [(1.0, 0.92), (3.0, 0.96)]:
        put(snare_dry, pan2(snare_s * vel, 0.0), tb(bar) + beat_off * BEAT)
    # Skill 3 step 7: mute percussion layer during bars 20-22 (2nd drop contrast), restore bars 22-24
    if not (20 <= bar < 22):
        for idx, (beat_off, vel, pan_val, tom) in enumerate([
            (0.75, 0.36 + 0.06 * ((bar % 3) - 1), -0.35 + 0.10 * (bar % 2), tom_lo),
            (2.75, 0.32 + 0.05 * ((bar % 2)), 0.35 - 0.08 * (bar % 2), tom_hi),
            (3.50, 0.28 + 0.06 * ((bar % 3) - 1), -0.20 + 0.12 * (bar % 2), tom_lo),
        ]):
            put(perc_buf, pan2(tom * vel, pan_val), tb(bar) + beat_off * BEAT)

# Skill 1 step 4: Snare -> 1/16-note repeating delay -> short-decay chamber reverb (~0.35 s gated-style whoosh)
d16 = int(round((BEAT / 4.0) * SR))
snare_del = np.zeros_like(snare_dry)
fb = DR["snareDelayFb"]
for tap in range(1, 5):
    shift = tap * d16
    if shift < N:
        g = fb ** tap
        # Slight alternating pan on 1/16 taps for loose multi-hit feel
        if tap % 2 == 1:
            snare_del[shift:, 0] += snare_dry[:-shift, 0] * g * 1.1
            snare_del[shift:, 1] += snare_dry[:-shift, 1] * g * 0.7
        else:
            snare_del[shift:, 0] += snare_dry[:-shift, 0] * g * 0.7
            snare_del[shift:, 1] += snare_dry[:-shift, 1] * g * 1.1
snare_del = bw("low", 3400.0, bw("high", 240.0, snare_del, 2), 2)
snare_pre_chamber = snare_dry + DR["snareDelayWet"] * snare_del
snare_chamber = fdn_verb(snare_pre_chamber, DR["snareChamberRt"], 202, damp=3200.0)
snare_bus = snare_pre_chamber + DR["snareChamberWet"] * snare_chamber

drums_raw = 0.75 * kick_buf + 0.92 * snare_bus + 0.45 * perc_buf

# Skill 1 step 2: Drum-bus filter automation — verse filtered (cuts highs & some lows), chorus/drop open
drums_verse_filt = bw("low", DR["verseLpHz"], bw("high", DR["verseHpHz"], drums_raw, 2), 2)
drums_chorus_open = bw("low", DR["chorusLpHz"], bw("high", DR["chorusHpHz"], drums_raw, 2), 2)

# Smooth crossfade mask: 0 in verse (bars 4-12), 1 in chorus/drops (bars 16-24)
chorus_mask = np.clip((t - tb(15.8)) / 0.2, 0.0, 1.0)
drums_bus = drums_verse_filt * (1.0 - chorus_mask[:, None]) + drums_chorus_open * chorus_mask[:, None]

# Skill 1 step 5: 100%-wet dark ~1.5 s drum bus reverb, enabled in chorus/drop (bars 16-24)
drums_chorus_only = drums_chorus_open * chorus_mask[:, None]
drums_dark_verb = fdn_verb(drums_chorus_only, DR["busVerbRt"], 303, damp=DR["busVerbLpHz"])
drums_dark_verb = bw("low", DR["busVerbLpHz"], bw("high", 110.0, drums_dark_verb, 2), 2)
# Measure verse vs chorus drum centroid for verification
drums_st = nm(drums_bus + DR["busVerbSend"] * drums_dark_verb) * LV["drums"]

# ==============================================================================
# 4. WARM PIANO-LIKE PLUCK (Verse, Breakdown, Drops, Outro — part of 3-element breakdown)
# ==============================================================================
pluck_buf = np.zeros((N, 2))
arp_pattern = [0, 2, 1, 3, 2, 4, 3, 1]  # steady melodic arpeggio over chord tones
for ch in R["chords"]:
    b0, b1 = ch["b"]
    if b0 < 4:
        continue  # intro is pad ONLY per Matt's rule
    notes = ch["notes"]
    for bar in range(b0, b1):
        # In outro bar 27, let final chord ring softly
        steps = 4 if bar >= 26 else 8
        for step in range(steps):
            beat_pos = step * 0.5
            midi = notes[arp_pattern[step % len(arp_pattern)] % len(notes)]
            f = hz(midi)
            dur = 0.52; n = int(dur * SR); tt = np.arange(n) / SR
            ph = (tt * f) % 1.0
            # Warm electric-piano-like tone (fixed pitch, smooth 10 ms attack, zero clicks)
            sig = 0.65 * np.sin(2 * np.pi * ph) + 0.25 * np.sin(4 * np.pi * ph) + 0.10 * np.sin(6 * np.pi * ph)
            env = (np.sin(np.minimum(tt / 0.010, 1.0) * np.pi / 2) ** 2) * np.exp(-tt / 0.22) * np.clip((dur - tt) / 0.03, 0, 1)
            sig = bw("low", 5800.0, bw("high", 220.0, sig * env, 2), 2)
            vel = 0.65 if bar >= 24 else (0.90 if 12 <= bar < 16 else 0.78)
            put(pluck_buf, pan2(sig * vel, -0.22 if step % 2 == 0 else 0.22), tb(bar) + beat_pos * BEAT)
pluck_wet = fdn_verb(pluck_buf, 1.8, 404, damp=3200.0)
pluck_st = nm(0.70 * pluck_buf + 0.35 * pluck_wet) * LV["pluck"]

# ==============================================================================
# 5. STEADY FIXED-PITCH D MINOR LEAD MELODY (Breakdown 12-14.5, Drop 1 16-20, Drop 2 return 22-24; MUTED 20-22 per Skill 3 step 8)
# ==============================================================================
lead_dry = np.zeros((N, 2))
# Steady, singing D natural minor melody (fixed pitch, zero wobble)
melody_phrase = [
    (0.0, 69, 1.5), (1.5, 65, 1.0), (2.5, 67, 1.5),                   # A4 F4 G4
    (4.0, 69, 1.5), (5.5, 72, 1.0), (6.5, 70, 1.5),                   # A4 C5 Bb4
    (8.0, 69, 1.5), (9.5, 67, 1.0), (10.5, 65, 1.5),                  # A4 G4 F4
    (12.0, 64, 1.5), (13.5, 62, 2.5),                                 # E4 D4
]
# Breakdown melody (bars 12-14.5, ends on sustained A4 at bar 14.5 for delay freeze!)
breakdown_melody = [
    (12.0, 69, 1.5), (12.375, 65, 1.0), (12.625, 67, 1.5),
    (13.0, 70, 1.5), (13.375, 69, 1.0), (13.625, 65, 1.5),
    (14.0, 67, 2.0), (14.5, 69, 2.0),  # last note at bar 14.5 triggers delay freeze!
]

def synth_lead_note(midi, dur_beats):
    dur = dur_beats * BEAT
    n = int(dur * SR); tt = np.arange(n) / SR
    f = hz(midi)
    ph = (tt * f) % 1.0
    sig = 0.45 * saw_bl(ph) + 0.55 * np.sin(2 * np.pi * ph)
    env = (np.sin(np.minimum(tt / 0.032, 1.0) * np.pi / 2) ** 2) * np.exp(-tt / max(dur * 0.85, 0.30)) * np.clip((dur - tt) / 0.045, 0, 1)
    return bw("low", 6200.0, bw("high", 260.0, sig * env, 2), 2)

for bar_pos, midi, dur_b in breakdown_melody:
    put(lead_dry, pan2(synth_lead_note(midi, dur_b), 0.12), tb(bar_pos))

# Drop 1 (bars 16-20)
for beat_off, midi, dur_b in melody_phrase:
    put(lead_dry, pan2(synth_lead_note(midi, dur_b), 0.12), tb(16) + beat_off * BEAT)

# Drop 2: bars 20-22 lead MUTED (Skill 3 step 8); bars 22-24 lead RETURNS (2nd half of phrase resolving to D4)
for beat_off, midi, dur_b in melody_phrase[6:]:
    put(lead_dry, pan2(synth_lead_note(midi, dur_b), 0.12), tb(22) + (beat_off - 8.0) * BEAT)

lead_wet = fdn_verb(lead_dry, 2.4, 505, damp=6800.0)
lead_st = nm(0.65 * lead_dry + 0.42 * lead_wet) * LV["lead"]

# ==============================================================================
# 6. SKILL 3 (cinematic-synth-SSmkACHd67E): DELAY-FREEZE BUILD (bars 14.5-16.0) + QUIET IMPACT (bar 16.0)
# ==============================================================================
# Capture the last breakdown note (A4 at bar 14.5) into a 1/4-note frozen stereo delay loop
# and automate send/level & filter rise up to bar 16.0
f_s0 = tb(AR["freezeStartBar"])
f_s1 = tb(AR["freezeEndBar"])
f_dur = f_s1 - f_s0
fn = int((f_dur + 0.8) * SR)
# Grab 1 beat of the last breakdown note + pluck snippet as the freeze grain
g_len = int(BEAT * SR)
src_start = int(f_s0 * SR)
grain = (lead_dry[src_start:src_start + g_len] + 0.5 * pluck_buf[src_start:src_start + g_len]).copy()
# Crossfade grain edges so frozen delay loop is 100% seamless & click-free
xf = int(0.06 * SR)
win = np.ones(g_len)
win[:xf] = np.sin(np.linspace(0, np.pi / 2, xf)) ** 2
win[-xf:] = np.cos(np.linspace(0, np.pi / 2, xf)) ** 2
grain *= win[:, None]

freeze_loop = np.zeros((fn, 2))
step_g = g_len - xf
pos = 0; flip = False
while pos + g_len <= fn:
    g_use = grain[:, ::-1] if flip else grain  # subtle L/R ping-pong on frozen repeats
    freeze_loop[pos:pos + g_len] += g_use
    pos += step_g
    flip = not flip

# Automate level & brightness rising into bar 16.0, then smooth tail release into drop
ft = np.arange(fn) / SR
rise = np.clip(ft / f_dur, 0.0, 1.0)
env_fr = (np.sin(np.minimum(ft / 0.15, 1.0) * np.pi / 2) ** 2) * (0.35 + 0.65 * (rise ** 1.6)) * np.clip((f_dur + 0.65 - ft) / 0.65, 0.0, 1.0)
# Crossfade dark->bright filtered freeze return to simulate return EQ sweep
fr_lo = bw("low", 1400.0, bw("high", 260.0, freeze_loop, 2), 2)
fr_hi = bw("low", 4800.0, bw("high", 420.0, freeze_loop, 2), 2)
fr_swept = (fr_lo * (1.0 - rise[:, None]) + fr_hi * rise[:, None]) * env_fr[:, None]
fr_swept = fr_swept + 0.45 * fdn_verb(fr_swept, 1.8, 606, damp=4200.0)
freeze_buf = np.zeros((N, 2))
put(freeze_buf, nm(fr_swept) * LV["freeze"], f_s0)

# Skill 3 step 5: Quiet impact on bar 16.0 routed through dark reverb return so drop doesn't spike 3-4 dB
imp_dur = 1.4; imp_n = int(imp_dur * SR); itt = np.arange(imp_n) / SR
imp_sub = np.sin(2 * np.pi * np.cumsum(38.0 + 48.0 * np.exp(-itt / 0.08)) / SR) * np.exp(-itt / 0.35)
imp_air = bw("band", [180.0, 1400.0], rng.standard_normal(imp_n), 2) * np.exp(-itt / 0.42)
imp_env = np.sin(np.minimum(itt / 0.015, 1.0) * np.pi / 2) ** 2
imp_mono = (0.70 * nm(imp_sub) + 0.30 * nm(imp_air)) * imp_env
imp_st = np.stack([imp_mono, imp_mono], 1)
imp_st = 0.55 * imp_st + 0.65 * fdn_verb(imp_st, 1.6, 707, damp=1800.0)
impact_buf = np.zeros((N, 2))
put(impact_buf, nm(imp_st) * LV["impact"], tb(AR["impactBar"]))

# ==============================================================================
# 7. MIX, MASTER, POST-LIMITER -1.5 dB DIP (Skill 3 step 6) & SCORE
# ==============================================================================
mix = pad_st + bass_st + drums_st + pluck_st + lead_st + freeze_buf + impact_buf
Mm = R["master"]
mix = mix + Mm["verbMix"] * fdn_verb(mix, Mm["verbRt"], 901, damp=7500.0)
mix = biquad_shelf(mix, "highshelf", Mm["airHz"], 0.707, Mm["airDb"])
mix = biquad_shelf(mix, "lowshelf", Mm["lowHz"], 0.707, Mm["lowDb"])
mix = biquad_peq(mix, *Mm["presence"])
mix = np.tanh(Mm["drive"] * nm(mix)) / np.tanh(Mm["drive"])

# Clean sub-22 Hz & mono lows under 120 Hz (Side HP at 135 Hz)
mix = sg.sosfiltfilt(sg.butter(2, 22, "high", fs=SR, output="sos"), mix, axis=0)
Mn, Sd = ms(mix)
Sd = sg.sosfiltfilt(sg.butter(4, Mm["sideHp"], "high", fs=SR, output="sos"), Sd)
mix = from_ms(Mn, Sd)

mix *= (np.clip(t / Mm["fadeInSec"], 0, 1) ** 2)[:, None]
fo = np.clip((T - 0.3 - t) / Mm["fadeOutSec"], 0, 1) ** 2
mix *= fo[:, None]
mix -= mix.mean(0)

meter = pyln.Meter(SR); gr_max = 0.0
for _ in range(6):
    mix *= 10 ** ((Mm["targetLufs"] - meter.integrated_loudness(mix)) / 20)
    tp = np.maximum(dsp.true_peak_env(mix[:, 0]), dsp.true_peak_env(mix[:, 1]))
    ceil = 10 ** (Mm["tpCeil"] / 20); la = int(0.005 * SR)
    g0_ = np.minimum(1, ceil / np.maximum(tp, 1e-9))
    gg = np.minimum.reduce([np.roll(g0_, k) for k in range(-la, la + 1, 24)])
    gg = np.minimum(sg.filtfilt(np.ones(la) / la, [1], gg), 1)
    gr_max = max(gr_max, -20 * np.log10(max(gg.min(), 1e-9)))
    mix *= gg[:, None]
    if abs(meter.integrated_loudness(mix) - Mm["targetLufs"]) < 0.25:
        break

# Skill 3 step 6: Post-limiter gain dip of -1.5 dB at end of breakdown (bars 14.5 -> 16.0), returning to 0 dB at bar 16.0
dip_gain_db = np.zeros(N)
d0 = tb(AR["dipStartBar"]); d1 = tb(AR["dipEndBar"])
# Ramp down over bars 14.5->15.94 to -1.5 dB, then smooth 60 ms return to 0 dB right at bar 16.0
m_down = (t >= d0) & (t < d1 - 0.06)
dip_gain_db[m_down] = AR["postLimiterDipDb"] * ((t[m_down] - d0) / max(d1 - 0.06 - d0, 0.01))
m_up = (t >= d1 - 0.06) & (t < d1)
dip_gain_db[m_up] = AR["postLimiterDipDb"] * (1.0 - (t[m_up] - (d1 - 0.06)) / 0.06)
mix *= (10.0 ** (dip_gain_db / 20.0))[:, None]

mix -= mix.mean(0)
mix[-int(0.3 * SR):] = 0
mix[:int(0.002 * SR)] = 0
sf.write(OUT, mix.astype(np.float32), SR, subtype="PCM_24")

res = metrics.compute(mix, {"limiter_gr_db": gr_max}, R.get("category", "pad"), False, tb(NB), start_body_s=0.0, f_low=hz(28), bar_s=BAR)
res["lengthSec"] = round(T, 2)
res["lufs"] = round(meter.integrated_loudness(mix), 2)
res["drumsInSec"] = round(tb(R["drumsIn"]), 2)

side = 0.5 * (mix[:, 0] - mix[:, 1]); midc = 0.5 * (mix[:, 0] + mix[:, 1])
e3 = sm(np.abs(bw("high", 4000, midc, 4)), 3); e200 = sm(np.abs(bw("high", 4000, midc, 4)), 200)
clk = np.where(e3[int(0.5 * SR):] > 2.5 * (e200[int(0.5 * SR):] + 1e-6))[0]
clicks = sorted(set(round((i + int(0.5 * SR)) / SR, 1) for i in clk))

def cent(x):
    f_, tt_, Z = sg.stft(x.mean(1), SR, nperseg=4800)
    P_ = np.abs(Z) ** 2
    c_ = (P_ * f_[:, None]).sum(0) / (P_.sum(0) + 1e-12)
    return float(np.median(c_))

blocks = [s["b"] for s in R["sections"]]
sec = lambda b0, b1: mix[int(tb(b0) * SR):int(min(tb(b1), T) * SR)]
cents = [cent(sec(a, b)) for a, b in blocks]
lufs_s = [round(meter.integrated_loudness(sec(a, b)), 1) for a, b in blocks]
peaks_s = [round(float(20 * np.log10(np.max(np.abs(sec(a, b))) + 1e-12)), 1) for a, b in blocks]
counts["section_peaks_dbfs"] = peaks_s
counts["verse_drum_cent_hz"] = round(cent(drums_st[int(tb(4)*SR):int(tb(12)*SR)]), 0)
counts["drop_drum_cent_hz"] = round(cent(drums_st[int(tb(16)*SR):int(tb(20)*SR)]), 0)

res["checks"] = {
    "click_scan_n": len(clicks),
    "click_scan_times_s": clicks[:20],
    "section_lufs": lufs_s,
    "section_centroid_hz": [round(c, 0) for c in cents],
    "centroid_span_oct": round(np.log2(max(cents) / max(min(cents), 1.0)), 2),
    "side_lt_120_db": round(db(bw("low", 120, side, 4)) - db(bw("low", 120, midc, 4)), 1),
    "info": counts,
}
with open(OUT + ".stats.json", "w") as f:
    json.dump(res, f, indent=2)
print(json.dumps(res))
