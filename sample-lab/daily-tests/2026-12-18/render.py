#!/usr/bin/env python3
"""Daily 3-skill test 2026-12-18 — Centerline (D minor, 90 BPM, 28 bars).
Skills:
  1. cinematic-synth-SibQOU0hInA — 150 Hz clean-sub / distorted-top crossover bass + harmonic call/response
  2. cinematic-synth-yd7_oy4vFXo — Ambient Mid-channel (Sum) complementary EQ unmasking
  3. cinematic-synth-kwd59edkWwM — Reverse-reverb buildup with downward HP sweep + wide-to-mono spread automation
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
C = np.ascontiguousarray
BEAT = 60.0 / BPM
BAR = R["beats"] * BEAT
tb = lambda bar: bar * BAR
T = tb(NB) + R["tailSec"]
N = int(round(T * SR))
t = np.arange(N) / SR

def bw(k, f, x, o=2):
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

def fade(y, ms=10):
    k = min(int(ms / 1000.0 * SR), len(y) // 2)
    if k > 0:
        w = (np.cos(np.linspace(0, np.pi / 2, k)) ** 2)
        if y.ndim == 2: w = w[:, None]
        y[-k:] *= w
    return y

def blep(p, dt):
    dt = np.asarray(dt) * np.ones_like(p)
    out = np.zeros_like(p)
    a = p < dt; x = p[a] / dt[a]; out[a] = x + x - x * x - 1
    b = p > 1 - dt; x = (p[b] - 1) / dt[b]; out[b] = x * x + x + x + 1
    return out

saw = lambda ph, f: 2 * ph - 1 - blep(ph, f / SR)

def verb(x, rt, seed, damp=8500.0, size=1.8, mod=0.0, diff=0.75, pre=0.02):
    l, r = dsp.fdn_reverb(C(x[:, 0]), C(x[:, 1]), SR, float(rt), size, damp, pre, mod, diff, 0.0, seed)
    return np.stack([l, r], 1)

def eqa(x, kind, f, q=0.707, gdb=0.0):
    return sg.sosfilt(dsp.biquad_sos(kind, f, q, gdb), x, axis=0)

def peq(x, f, gdb, q):
    return eqa(x, "peak", f, q, gdb)

def ms(x):
    return 0.5 * (x[:, 0] + x[:, 1]), 0.5 * (x[:, 0] - x[:, 1])

def from_ms(m, s):
    return np.stack([m + s, m - s], 1)

def env_gate(ranges, atk_s=0.15, rel_s=0.35):
    g = np.zeros(N)
    for a, b in ranges:
        i0, i1 = int(tb(a) * SR), min(int(tb(b) * SR), N)
        g[i0:i1] = 1.0
    # smooth attack/release
    out = np.zeros(N)
    a_atk = np.exp(-1.0 / max(atk_s * SR, 1.0))
    a_rel = np.exp(-1.0 / max(rel_s * SR, 1.0))
    # fast vectorized approximation via two-pass smoothing
    return np.clip(sm(g, max(atk_s, rel_s) * 400), 0, 1)

rng = np.random.default_rng(R["seed"])
HARM = R["harm"]; V = R["voicing"]; ROOT = R["roots"]; LV = R["levels"]
counts = {}

def chord_at(bar):
    for a, b, c in HARM:
        if a <= bar < b: return c
    return HARM[-1][2]

# ==============================================================================
# 1. FOCAL PAD & WIDE AMBIENT BED + SKILL 2 (yd7_oy4vFXo: Mid-channel EQ unmasking)
# ==============================================================================
focal_raw = np.zeros((N, 2))
bed_raw = np.zeros((N, 2))

for a, b, ch in HARM:
    t0, t1 = tb(a), tb(b)
    dur = (t1 - t0) + 0.6
    n = int(dur * SR)
    tt = np.arange(n) / SR
    env = np.sin(np.minimum(tt / 0.45, 1.0) * np.pi / 2) ** 2 * np.clip((dur - tt) / 0.6, 0, 1)
    # Focal pad: warm centered saw/sine blend, fixed pitches (no wobble)
    fp = np.zeros((n, 2))
    for k, m in enumerate(V[ch]):
        f = hz(m)
        ph = (rng.random() + np.arange(n) * f / SR) % 1.0
        v_sig = 0.65 * saw(ph, f) + 0.35 * np.sin(2 * np.pi * ph)
        pan_pos = -0.18 + 0.09 * k  # narrow focal image
        fp += pan2(v_sig, pan_pos) * (0.24 if k < 3 else 0.16)
    fp = bw("low", 4200, bw("high", 85, fp, 2), 2) * env[:, None]
    put(focal_raw, fp, t0)

    # Wide ambient bed: lush octave-up + fifth halo through wide reverb
    wb = np.zeros((n, 2))
    for k, m in enumerate(V[ch]):
        for oct_add, gain, pan_p in [(0, 0.18, -0.85 if k % 2 == 0 else 0.85), (12, 0.11, 0.9 if k % 2 == 0 else -0.9)]:
            f = hz(m + oct_add)
            ph = (rng.random() + np.arange(n) * f / SR) % 1.0
            wb += pan2(0.5 * saw(ph, f) + 0.5 * np.sin(2 * np.pi * ph), pan_p) * gain
    wb = bw("low", 7500, bw("high", 160, wb, 2), 2) * env[:, None]
    put(bed_raw, wb, t0)

# Give wide bed lush reverb + subtle stereo decorrelation
bed_wet = verb(bed_raw, 4.8, 101, damp=7200.0, size=2.1, diff=0.82, pre=0.03)
bed_raw = nm(0.45 * nm(bed_raw) + 0.85 * nm(bed_wet))
focal_raw = nm(0.85 * nm(focal_raw) + 0.25 * nm(verb(focal_raw, 2.2, 102, damp=5500.0, size=1.4, diff=0.7)))

# Apply Skill 2: yd7_oy4vFXo — Sum (Mid) only complementary EQ unmasking
MS = R["msUnmask"]
fm, fs = ms(focal_raw)
fm_eq = peq(peq(fm, MS["focalBodyHz"], MS["focalBodyDb"], MS["focalBodyQ"]), MS["focalPresHz"], MS["focalPresDb"], MS["focalPresQ"])
fs_eq = bw("high", MS["focalSideHpHz"], fs, 2)
focal_pad = from_ms(fm_eq, fs_eq)

bm, bs = ms(bed_raw)
bm_eq = peq(bm, MS["bedCutHz"], MS["bedCutDb"], MS["bedCutQ"])
# Targeted Side EQ (clean low-end + gentle 280 Hz dip, NOT broadband width collapse)
bs_eq = peq(bw("high", MS["bedSideHpHz"], bs, 2), MS["bedSideNotchHz"], MS["bedSideNotchDb"], 1.0)
wide_bed = from_ms(bm_eq, bs_eq)

# Diagnostic A/B for yd7_oy4vFXo: compare 350-700 Hz Side energy preserved vs Stereo-mode EQ
bp_side_ms = bw("band", [350, 700], bs_eq, 2)
bed_stereo_eq = peq(bed_raw, MS["bedCutHz"], MS["bedCutDb"], MS["bedCutQ"])
_, bs_st = ms(bed_stereo_eq)
bp_side_st = bw("band", [350, 700], bw("high", MS["bedSideHpHz"], bs_st, 2), 2)
counts["yd7_side_preserved_db"] = round(db(bp_side_ms) - db(bp_side_st), 2)
counts["yd7_mid_unmask_db"] = round(db(bw("band", [350, 700], bm_eq, 2)) - db(bw("band", [350, 700], bm, 2)), 2)

# Shape section dynamics for focal pad & wide bed (wide bed expands on wide_drop!)
bed_dyn = np.interp(t, [tb(b) for b in [0, 4, 12, 13.5, 15.7, 16.0, 24, 28]] + [T],
                       [0.85, 0.82, 0.85, 0.45, 0.14, 1.25, 0.95, 0.72, 0.0])
wide_bed = nm(wide_bed) * sm(bed_dyn, 80)[:, None] * LV["wideBed"]
focal_dyn = np.interp(t, [tb(b) for b in [0, 4, 12, 15.7, 16.0, 24, 28]] + [T],
                         [0.95, 0.82, 0.85, 0.55, 0.95, 0.85, 0.68, 0.0])
focal_pad = nm(focal_pad) * sm(focal_dyn, 120)[:, None] * LV["focalPad"]

# Subtle warm root drone under pad during intro/outro/buildup to keep spectral balance cohesive
root_f = np.zeros(N)
for a, b, ch in HARM: root_f[(t >= tb(a)) & (t < tb(b))] = hz(ROOT[ch])
root_f[root_f == 0] = hz(ROOT[HARM[-1][2]])
root_sig = np.sin(2 * np.pi * np.cumsum(root_f) / SR)
root_dyn = np.interp(t, [tb(b) for b in [0, 3.8, 4.2, 11.8, 12.2, 15.8, 16.2, 23.8, 24.2, 28]] + [T],
                        [0.55, 0.55, 0.08, 0.08, 0.42, 0.30, 0.08, 0.08, 0.50, 0.40, 0.0])
focal_pad = focal_pad + pan2(root_sig * sm(root_dyn, 120), 0) * 0.16

# ==============================================================================
# 2. SKILL 1: SibQOU0hInA — 150 Hz Crossover Distorted Bass + Call/Response
# ==============================================================================
B = R["bass"]
bass_sub_buf = np.zeros(N)
bass_top_buf = np.zeros((N, 2))
n_call, n_resp = 0, 0

for bar in range(NB):
    if not any(a <= bar < b for a, b in B["bars"]):
        continue
    ch = chord_at(bar)
    f0 = hz(ROOT[ch])
    # Alternate Call (even 2-bar phrases) and Response (odd 2-bar phrases)
    is_resp = ((bar // 2) % 2 == 1)
    harm_num = B["respHarmonic"] if is_resp else B["callHarmonic"]
    harm_lvl = B["respHarmLvl"] if is_resp else B["callHarmLvl"]
    # Rhythmic pattern: steady cinematic pulse (beats 0, 1.5, 2.5 on call; beats 0, 1, 2.5, 3.25 on response)
    steps = [(0.0, 1.35), (1.5, 0.9), (2.5, 1.35)] if not is_resp else [(0.0, 0.9), (1.0, 1.35), (2.5, 0.7), (3.25, 0.65)]
    for bt, dur_b in steps:
        n = int(dur_b * BEAT * SR)
        tt = np.arange(n) / SR
        # 1) Sine wavetable + targeted upper harmonic (18th for call, 17th for response)
        ph = 2 * np.pi * f0 * tt
        osc_sig = np.sin(ph) + harm_lvl * np.sin(harm_num * ph)
        # Subtle level LFO up to ~24%
        lvl_lfo = 1.0 - B["levelLfoDepth"] * 0.5 * (1.0 - np.cos(2 * np.pi * B["levelLfoHz"] * tt))
        # Quiet noise layer
        nz = bw("band", [400, 5000], rng.standard_normal(n), 2) * B["noiseLvl"]
        # Amp envelope (click-free 8 ms attack, 35 ms release)
        amp_env = np.sin(np.minimum(tt / 0.008, 1.0) * np.pi / 2) ** 2 * np.clip((n / SR - tt) / 0.035, 0, 1)
        src = (osc_sig * lvl_lfo + nz) * amp_env

        # Envelope-mode LFO modulating low-pass filter
        fcut = B["filtBaseHz"] + B["filtEnvHz"] * np.exp(-tt / B["filtEnvDec"])
        src_f = dsp.svf(C(src), C(np.clip(fcut, 80.0, 8000.0)), 0.85, 0, SR)

        # 2) Inside synth FX: subtle stereo dimension/chorus (fixed short delays, no pitch wobble)
        dL = int(0.007 * SR); dR = int(0.011 * SR)
        chL = np.pad(src_f, (dL, 0))[:n]
        chR = np.pad(src_f, (dR, 0))[:n]
        st = np.stack([src_f + B["chorusMix"] * chL, src_f + B["chorusMix"] * chR], 1)

        # Stacked overdrive (mix 92%), response adds +19% trigger-mode LFO drive modulation
        drv_base = B["overdriveDrive"]
        if is_resp:
            trig_lfo = 1.0 + B["respDriveMod"] * np.exp(-tt / 0.25)
            od_in = st * (drv_base * trig_lfo[:, None])
            n_resp += 1
        else:
            od_in = st * drv_base
            n_call += 1
        od_wet = np.tanh(od_in) / np.tanh(drv_base)
        st = (1.0 - B["overdriveMix"]) * st + B["overdriveMix"] * od_wet

        # Synth FX EQ: dip 200 Hz, boost 1 kHz
        st = peq(st, B["eqDipHz"], B["eqDipDb"], B["eqDipQ"])
        st = peq(st, B["eqBoostHz"], B["eqBoostDb"], B["eqBoostQ"])

        # 3) Parallel 150 Hz crossover rack:
        # Sub chain: LP 150 Hz, clean undistorted mono (taken from clean filtered src before overdrive!)
        sub_clean = bw("low", B["xoverHz"], src_f, 4)
        # No-Sub (Top) chain: HP 150 Hz -> amp + saturator
        top_hp = bw("high", B["xoverHz"], st, 4)
        # Asymmetric amp + soft saturator
        amp = np.where(top_hp >= 0, np.tanh(B["topAmpDrive"] * top_hp), 0.85 * np.tanh(B["topAmpDrive"] * 1.15 * top_hp))
        top_sat = np.tanh(B["topSatDrive"] * amp) / np.tanh(B["topSatDrive"])
        top_sat = bw("low", B["topLpHz"], bw("high", B["xoverHz"], top_sat, 2), 4)

        put(bass_sub_buf, fade(sub_clean, 15), tb(bar) + bt * BEAT)
        put(bass_top_buf, fade(top_sat, 15), tb(bar) + bt * BEAT)

bass_st = pan2(nm(bass_sub_buf) * B["subMix"], 0) + nm(bass_top_buf) * B["topMix"]
bass_st = nm(bass_st) * LV["bass"]
counts["bass_call_notes"] = n_call
counts["bass_resp_notes"] = n_resp
counts["bass_sub_side_db"] = round(db(bw("low", 120, ms(bass_st)[1], 4)) - db(bw("low", 120, ms(bass_st)[0], 4)), 1)

# ==============================================================================
# 3. SKILL 3: kwd59edkWwM — Reverse-Reverb Buildup + Downward HP + Wide-to-Mono
# ==============================================================================
RS = R["riser"]
riser_dur = tb(RS["endBar"]) - tb(RS["startBar"])
nr = int(round(riser_dur * SR))
tr = np.arange(nr) / SR

# Source chord hit (C major dominant leading into Dm drop) -> heavy reverb + flanger
src_hit = np.zeros((nr, 2))
hit_len = int(0.9 * SR)
th = np.arange(hit_len) / SR
henv = np.sin(np.minimum(th / 0.04, 1.0) * np.pi / 2) ** 2 * np.exp(-th / 0.28)
for k, m in enumerate([60, 64, 67, 72, 76]):
    f = hz(m)
    ph = (rng.random() + np.arange(hit_len) * f / SR) % 1.0
    src_hit[:hit_len] += pan2(0.55 * saw(ph, f) + 0.45 * np.sin(2 * np.pi * ph), -0.7 + 0.35 * k) * (0.22 * henv[:, None])

rev_tail = verb(src_hit, RS["reverbRt"], 303, damp=9500.0, size=2.3, diff=0.88, pre=0.01)
# Flanger on wet reverb tail (smooth comb sweep, fixed pitch)
d_ms = 0.5 * (RS["flangerMinMs"] + RS["flangerMaxMs"]) + 0.5 * (RS["flangerMaxMs"] - RS["flangerMinMs"]) * np.sin(2 * np.pi * RS["flangerRateHz"] * tr)
idx = np.arange(nr) - d_ms * SR / 1000.0
idx0 = np.clip(np.floor(idx).astype(int), 0, nr - 2)
frac = np.clip(idx - idx0, 0, 1)[:, None]
flanged = rev_tail[idx0] * (1 - frac) + rev_tail[idx0 + 1] * frac
wet_mod = rev_tail + RS["flangerMix"] * flanged

# Reverse the audio buffer to form reverse-reverb swell
rev_swell = wet_mod[::-1].copy()
# Smooth start & clean end fade right at bar 16.0
rev_swell *= (np.clip(tr / 0.4, 0, 1) ** 2)[:, None]
rev_swell *= (np.clip((riser_dur - tr) / 0.035, 0, 1) ** 2)[:, None]

# Single-band HP EQ automated downward across buildup (3200 Hz -> 160 Hz)
prog = tr / max(riser_dur, 1e-6)
hp_curve = RS["hpStartHz"] * (RS["hpEndHz"] / RS["hpStartHz"]) ** (prog ** 1.15)
rs_L = dsp.svf(C(rev_swell[:, 0]), C(hp_curve), 0.75, 2, SR)
rs_R = dsp.svf(C(rev_swell[:, 1]), C(hp_curve), 0.75, 2, SR)
rs_hp = np.stack([rs_L, rs_R], 1)

# Stereo-imaging utility after EQ: Spread automated wide (1.65) -> near-mono (0.05) right before drop
rm, rs_s = ms(rs_hp)
width_curve = RS["widthStart"] + (RS["widthEnd"] - RS["widthStart"]) * (prog ** 1.4)
rs_narrowed = from_ms(rm, rs_s * width_curve)
# Gentle loudness swell envelope so it builds smoothly into bar 16
rs_narrowed *= (0.28 + 0.72 * (prog ** 1.3))[:, None]

riser_buf = np.zeros((N, 2))
put(riser_buf, nm(rs_narrowed) * LV["riser"], tb(RS["startBar"]))

# Measure riser width ratio at start vs end
q1 = slice(int(0.1 * nr), int(0.35 * nr))
q4 = slice(int(0.75 * nr), int(0.95 * nr))
rm_n, rs_n = ms(rs_narrowed)
counts["riser_side_mid_start_db"] = round(db(rs_n[q1]) - db(rm_n[q1]), 1)
counts["riser_side_mid_end_db"] = round(db(rs_n[q4]) - db(rm_n[q4]), 1)

# ==============================================================================
# 4. WARM CLICK-FREE DRUMS (Kick + Snare, entering at bar 4 = 10.67 s)
# ==============================================================================
D = R["drums"]
# Kick
nk = int(0.55 * SR); tk = np.arange(nk) / SR
fk = D["kickHz"] * 2.0 ** (D["kickPitchOct"] * np.exp(-tk / D["kickPitchTau"]))
kk = np.sin(2 * np.pi * np.cumsum(fk) / SR) * np.exp(-tk / 0.17) * np.sin(np.minimum(tk / 0.005, 1.0) * np.pi / 2) ** 2
kk = np.tanh(1.5 * kk) / np.tanh(1.5)
kk = fade(bw("low", 2600, kk, 4), 20)

# Warm snare (body + band-limited brush noise, no sharp click transients)
ns = int(0.45 * SR); ts = np.arange(ns) / SR
fsn = D["snareBodyHz"] * 2.0 ** (0.4 * np.exp(-ts / 0.025))
s_body = np.sin(2 * np.pi * np.cumsum(fsn) / SR) * np.exp(-ts / 0.09) * np.sin(np.minimum(ts / 0.006, 1.0) * np.pi / 2) ** 2
s_noise = bw("band", [500, 3200], rng.standard_normal(ns), 3) * np.exp(-ts / 0.11) * np.sin(np.minimum(ts / 0.010, 1.0) * np.pi / 2) ** 2
sn = fade(np.tanh(1.4 * nm(0.65 * nm(s_body) + 0.45 * nm(s_noise))), 20)

kick_buf = np.zeros(N); snare_buf = np.zeros(N)
for bar in range(NB):
    if any(a <= bar < b for a, b in D["kickBars"]):
        for bt in (0, 2): put(kick_buf, kk, tb(bar) + bt * BEAT)
        if bar % 4 == 3: put(kick_buf, kk * 0.65, tb(bar) + 3.5 * BEAT)
    if any(a <= bar < b for a, b in D["snareBars"]):
        for bt in (1, 3): put(snare_buf, sn, tb(bar) + bt * BEAT)

snare_verb = verb(pan2(bw("high", 260, snare_buf, 2), 0), 1.8, 404, damp=4800.0, size=1.4, diff=0.75)
snare_st = pan2(snare_buf, 0) + 0.35 * nm(snare_verb) * np.max(np.abs(snare_buf))
drums_st = bw("low", D["drumLp"], pan2(nm(kick_buf) * LV["kick"], 0) + nm(snare_st) * LV["snare"], 6)

# ==============================================================================
# 5. STEADY FIXED-PITCH MELODIC LEAD ON WIDE DROP (bars 16-24)
# ==============================================================================
lead_buf = np.zeros((N, 2))
# Steady D natural minor melody (fixed pitch, no wobble/randomness)
melody = [
    (16.0, 69, 1.5), (16.5, 65, 1.0), (17.0, 67, 1.5), (17.5, 69, 1.5),
    (18.0, 70, 1.5), (18.5, 69, 1.0), (19.0, 65, 2.0),
    (20.0, 69, 1.5), (20.5, 72, 1.0), (21.0, 74, 1.5), (21.5, 72, 1.5),
    (22.0, 69, 1.5), (22.5, 67, 1.0), (23.0, 65, 1.5), (23.5, 62, 2.0),
]
for bpos, midi, dur_beats in melody:
    n = int(dur_beats * BEAT * SR); tt = np.arange(n) / SR
    f = hz(midi)
    ph = (np.arange(n) * f / SR) % 1.0
    sig = 0.55 * saw(ph, f) + 0.45 * np.sin(2 * np.pi * ph)
    env = np.sin(np.minimum(tt / 0.03, 1.0) * np.pi / 2) ** 2 * np.exp(-tt / max(dur_beats * BEAT * 0.7, 0.25)) * np.clip((n / SR - tt) / 0.04, 0, 1)
    sig = bw("low", 3400, bw("high", 260, sig * env, 2), 2)
    put(lead_buf, pan2(sig, 0.12), tb(bpos))
lead_wet = verb(lead_buf, 3.2, 505, damp=6000.0, size=1.7, diff=0.8)
lead_st = nm(0.65 * nm(lead_buf) + 0.55 * nm(lead_wet)) * LV["lead"]

# ==============================================================================
# 6. MIX, MASTER & SCORE
# ==============================================================================
stems = {
    "focalPad": focal_pad,
    "wideBed": wide_bed,
    "bass": bass_st,
    "riser": riser_buf,
    "drums": drums_st,
    "lead": lead_st,
}
mix = sum(stems.values())
Mm = R["master"]
mix = mix + Mm["verbMix"] * verb(mix, Mm["verbRt"], 901, damp=6000.0)
mix = eqa(mix, "highshelf", Mm["airHz"], 0.707, Mm["airDb"])
mix = eqa(mix, "lowshelf", Mm["lowHz"], 0.707, Mm["lowDb"])
mix = peq(mix, *Mm["presence"])
mix = np.tanh(Mm["drive"] * nm(mix)) / np.tanh(Mm["drive"])

# Clean sub-22 Hz DC/rumble & mono lows under 120 Hz (Side HP at 130 Hz)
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

# Also check wide drop contrast: riser end (bars 15-16) vs drop downbeat (bars 16-17)
s_pre = sec(15.0, 16.0); s_drop = sec(16.0, 17.5)
counts["pre_drop_side_mid_db"] = round(db(ms(s_pre)[1]) - db(ms(s_pre)[0]), 1)
counts["drop_side_mid_db"] = round(db(ms(s_drop)[1]) - db(ms(s_drop)[0]), 1)

res["checks"] = {
    "side_below_120Hz_db": round(db(bw("low", 120, side, 4)) - db(bw("low", 120, midc, 4)), 1),
    "click_scan_times_s": clicks[:30],
    "click_scan_n": len(clicks),
    "section_lufs": [round(meter.integrated_loudness(sec(a, b)), 1) for a, b in blocks],
    "section_centroid_hz": [round(c) for c in cents],
    "centroid_span_oct": round(float(np.log2(max(cents) / min(cents))), 2),
    "info": counts,
}
json.dump(res, open(OUT + ".stats.json", "w"), indent=1, default=float)
print(json.dumps({
    "score": res["score"], "pass": res["pass"], "lufs": res["lufs"],
    "tp": res["extra"].get("true_peak_dbtp"), "gates": res["gates"],
    "subs": {k: round(v, 3) for k, v in res["subs"].items()},
    "vals": {k: (round(v, 3) if isinstance(v, float) else v) for k, v in res["values"].items()},
    "gr": round(gr_max, 2), "len": res["lengthSec"], "drumsIn": res["drumsInSec"],
    "checks": res["checks"],
}, default=float))
