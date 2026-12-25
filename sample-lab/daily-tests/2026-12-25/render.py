#!/usr/bin/env python3
"""Render 2026-12-25 — Comb Cathedral (CPlLPFNRFJk + pJ_mM8s3Cyo + sAdmSxajm-I)."""
import json, os, sys
import numpy as np
import scipy.signal as sg
from scipy.signal import lfilter
import soundfile as sf
import pyloudnorm as pyln

LAB = os.environ.get("LAB", "/workspace/skill-library/sample-lab")
sys.path.insert(0, LAB + "/engine")
import metrics

SR = 48000
R = json.load(open(sys.argv[1]))
OUT = sys.argv[2]

BPM = R["bpm"]
BEATS = R["beats"]
NB = R["bars"]
BEAT = 60.0 / BPM
BAR = BEAT * BEATS
T = NB * BAR + R["tailSec"]
N = int(round(T * SR))
t = np.arange(N) / SR
tb = lambda b: b * BAR
hz = lambda m: 440.0 * (2.0 ** ((m - 69.0) / 12.0))

rng = np.random.default_rng(R["seed"])
info = {}

def bw(k, f, x, o=2):
    f = np.clip(f, 10.0, SR * 0.45)
    return sg.sosfilt(sg.butter(o, f, k, fs=SR, output="sos"), x, axis=0)

def bw0(k, f, x, o=2):
    """Zero-phase Butterworth split so complementary bands sum cleanly with no phase cancellation."""
    f = np.clip(f, 10.0, SR * 0.45)
    return sg.sosfiltfilt(sg.butter(o, f, k, fs=SR, output="sos"), x, axis=0)

def bwbp(f0, f1, x, o=2):
    f0 = np.clip(f0, 15.0, SR * 0.42)
    f1 = np.clip(f1, f0 + 20.0, SR * 0.45)
    return sg.sosfilt(sg.butter(o, [f0, f1], "band", fs=SR, output="sos"), x, axis=0)

def pan2(x, p):
    return np.stack([x * np.cos((p + 1) * np.pi / 4), x * np.sin((p + 1) * np.pi / 4)], 1) * np.sqrt(2)

def put(buf, y, s, g=1.0):
    i = int(round(s * SR))
    j = 0
    if i < 0:
        j = -i
        i = 0
    L = min(len(y) - j, len(buf) - i)
    if L > 0:
        buf[i:i+L] += y[j:j+L] * g

def db(x):
    return float(20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12))

def sm(x, ms_val):
    a = np.exp(-1.0 / (max(ms_val, 0.1) / 1000.0 * SR))
    return lfilter([1 - a], [1, -a], x, axis=0)

def ms(x):
    return 0.5 * (x[:, 0] + x[:, 1]), 0.5 * (x[:, 0] - x[:, 1])

def from_ms(m, s):
    return np.stack([m + s, m - s], 1)

def biquad_shelf(x, f0, gdb, high=True):
    if abs(gdb) < 1e-4:
        return x
    A = 10.0 ** (gdb / 40.0)
    w0 = 2.0 * np.pi * f0 / SR
    cw, sw = np.cos(w0), np.sin(w0)
    alpha = sw / np.sqrt(2.0)
    sq = 2.0 * np.sqrt(A) * alpha
    if high:
        b0 = A * ((A + 1) + (A - 1) * cw + sq)
        b1 = -2 * A * ((A - 1) + (A + 1) * cw)
        b2 = A * ((A + 1) + (A - 1) * cw - sq)
        a0 = (A + 1) - (A - 1) * cw + sq
        a1 = 2 * ((A - 1) - (A + 1) * cw)
        a2 = (A + 1) - (A - 1) * cw - sq
    else:
        b0 = A * ((A + 1) - (A - 1) * cw + sq)
        b1 = 2 * A * ((A - 1) - (A + 1) * cw)
        b2 = A * ((A + 1) - (A - 1) * cw - sq)
        a0 = (A + 1) + (A - 1) * cw + sq
        a1 = -2 * ((A - 1) + (A + 1) * cw)
        a2 = (A + 1) + (A - 1) * cw - sq
    return lfilter([b0/a0, b1/a0, b2/a0], [1.0, a1/a0, a2/a0], x, axis=0)

def soft_reverb(x, rt60=2.2, wet=0.22, lp_hz=8500.0, hp_hz=180.0, seed_off=0):
    ir_len = int(min(rt60 * 1.15, 3.6) * SR)
    tr = np.arange(ir_len) / SR
    decay = np.exp(-6.9078 * tr / max(rt60, 0.2))
    env = np.minimum(1.0, tr / 0.020) * decay
    r_rng = np.random.default_rng(R["seed"] + int(rt60 * 1000) + int(lp_hz) + seed_off)
    ir_l = bw("low", lp_hz, bw("high", hp_hz, r_rng.standard_normal(ir_len) * env, 2), 2)
    ir_r = bw("low", lp_hz, bw("high", hp_hz, r_rng.standard_normal(ir_len) * env, 2), 2)
    ir_l /= (np.sqrt(np.sum(ir_l ** 2)) + 1e-12)
    ir_r /= (np.sqrt(np.sum(ir_r ** 2)) + 1e-12)
    wl = sg.fftconvolve(x[:, 0], ir_l, mode="full")[:len(x)]
    wr = sg.fftconvolve(x[:, 1], ir_r, mode="full")[:len(x)]
    return x * (1.0 - wet) + np.stack([wl, wr], 1) * wet

def shimmer_reverb(x, rt60=2.8, wet=0.35, lp_hz=9800.0, duck_depth=0.42, seed_off=100):
    """Lush stereo reverb + octave-up harmonic shimmer with dry-signal ducking."""
    # Octave-up harmonic excitation via smooth full-wave rectified + bandpassed copy (no pitch wobble)
    oct_src = np.abs(bw("high", 280.0, bw("low", 4200.0, x, 2), 2))
    oct_src -= oct_src.mean(0)
    oct_src = bw("high", 650.0, bw("low", 9200.0, oct_src, 2), 2) * 2.2
    # Gentle upper-air shimmer sheen (octave + 5th)
    air_src = biquad_shelf(oct_src, 5200.0, 4.5, high=True)
    rev_in = x * 0.62 + air_src * 0.38
    rev_only = soft_reverb(rev_in, rt60=rt60, wet=1.0, lp_hz=lp_hz, hp_hz=220.0, seed_off=seed_off)
    if duck_depth > 0.0:
        dry_env = sm(np.max(np.abs(x), axis=1), 65.0)
        norm_env = dry_env / (np.percentile(dry_env, 95) + 1e-6)
        duck = 1.0 - duck_depth * np.clip(norm_env, 0.0, 1.0)
        rev_only *= duck[:, None]
    return x * (1.0 - wet * 0.50) + rev_only * wet

def stereo_comp(x, thresh_db=-14.0, ratio=8.0, atk_ms=4.0, rel_ms=110.0):
    det = np.max(np.abs(x), axis=1)
    env = np.maximum(sm(det, atk_ms), sm(det, rel_ms))
    env_db = 20.0 * np.log10(env + 1e-9)
    over = np.maximum(0.0, env_db - thresh_db)
    gr_db = over * (1.0 - 1.0 / max(ratio, 1.0))
    gain = 10.0 ** (-gr_db / 20.0)
    return x * gain[:, None], float(np.max(gr_db))

def chord_at(b):
    return R["chords"][(int(b) // 2) % len(R["chords"])]

def env_curve(points):
    xs = [tb(b) for b, _ in points]
    ys = [v for _, v in points]
    return np.interp(t, xs, ys)

def formant_vowel(sig_mono, formants, bw_hz=140.0):
    out = np.zeros_like(sig_mono)
    for f0, gain in formants:
        out += bwbp(max(60.0, f0 - bw_hz), min(SR * 0.44, f0 + bw_hz), sig_mono, 2) * gain
    return out

def bandlimited_saw(f, tn, max_hz=11000.0, rolloff=0.82):
    max_k = min(28, int(max_hz / max(f, 20.0)))
    sig = np.zeros_like(tn)
    for k in range(1, max_k + 1):
        sig += (1.0 / (k ** rolloff)) * np.sin(2 * np.pi * k * f * tn)
    return sig

# ==============================================================================
# SKILL 1: CPlLPFNRFJk — Dual Series Comb-Filter Pad
# ==============================================================================
CP = R["combPad"]
pad_dry = np.zeros((N, 2))
vocal_layer = np.zeros((N, 2))

for b in range(0, NB, 2):
    ch = chord_at(b)
    dur = 2 * BAR + CP["releaseSec"]
    n = int(round(dur * SR))
    tn = np.arange(n) / SR
    att = np.minimum(1.0, tn / CP["attackSec"])
    dec = CP["sustain"] + (1.0 - CP["sustain"]) * np.exp(-np.maximum(0.0, tn - CP["attackSec"]) / CP["decaySec"])
    rel_start = 2 * BAR
    rel = np.where(tn <= rel_start, 1.0, np.exp(-3.0 * (tn - rel_start) / CP["releaseSec"]))
    env = att * dec * rel

    chord_st = np.zeros((n, 2))
    notes_all = [ch["bass"]] + ch["mid"] + ch["hi"]
    for idx_n, m in enumerate(notes_all):
        f0 = hz(m)
        for u_i, cents in enumerate(CP["unisonDetuneCents"]):
            fu = f0 * (2.0 ** (cents / 1200.0))
            pan = -0.75 + 1.50 * (u_i / max(1, len(CP["unisonDetuneCents"]) - 1))
            if idx_n == 0:
                # Osc 2: square wave 1 octave down
                f_sq = fu * 0.5
                sig = sum((1.0 / k) * np.sin(2 * np.pi * k * f_sq * tn) for k in (1, 3, 5, 7, 9))
                wt = 0.16
            else:
                # Osc 1 & 3: rich band-limited analog saw with airy upper harmonics up to 11 kHz
                sig = bandlimited_saw(fu, tn, max_hz=11000.0, rolloff=0.80)
                wt = 0.18 if idx_n >= 3 else 0.15
            chord_st += pan2(sig * wt, pan)
    chord_st *= (env[:, None] * 0.24)
    put(pad_dry, chord_st, tb(b))

    # Step 4: secondary soft vocal formant layer + airy breath sheen
    voc_m = np.zeros(n)
    for m in ch["mid"] + ch["hi"][:2]:
        voc_m += bandlimited_saw(hz(m), tn, max_hz=10000.0, rolloff=0.75)
    vowels = [(650, 0.85), (1150, 0.78), (2650, 0.62), (4800, 0.42)] if ((b // 2) % 2 == 0) else [(490, 0.85), (960, 0.78), (2550, 0.60), (4600, 0.40)]
    voc_f = formant_vowel(voc_m * env, vowels, bw_hz=180.0) * 0.16
    put(vocal_layer, pan2(voc_f, 0.24 if ((b // 2) % 2 == 0) else -0.24), tb(b))

pad_in = pad_dry + vocal_layer * CP["vocalLayerMix"]
# Step 2a: pre-compressor EQ (clean muddy low-end buildup, gently lift upper presence)
pad_eq = bw("high", CP["preHpHz"], pad_in, 2)
pad_eq = pad_eq - bwbp(190.0, 420.0, pad_eq, 2) * 0.42
pad_eq = biquad_shelf(pad_eq, 4500.0, 2.0, high=True)

# Step 3: Dual series comb filters (smooth multi-tap feedback comb interpolation, zero block clicks!)
def apply_smooth_comb_feedback(x, f_hz_arr, fb=0.44):
    """Click-free feedback comb via 5-tap geometric delay sum with smooth fractional interpolation."""
    idx = np.arange(len(x), dtype=np.float64)
    d_arr = SR / np.clip(f_hz_arr, 120.0, 8000.0)
    y = x.copy()
    gain = fb
    norm = 1.0
    for k in range(1, 6):
        pos = np.clip(idx - k * d_arr, 0.0, len(x) - 1.0)
        p0 = np.floor(pos).astype(np.int64)
        p1 = np.minimum(p0 + 1, len(x) - 1)
        frac = (pos - p0)[:, None]
        delayed = x[p0] * (1.0 - frac) + x[p1] * frac
        y += delayed * gain
        norm += gain * 0.55
        gain *= fb
    return y / norm

def apply_comb_feedforward(x, fc_hz=261.63, ff=0.42):
    d = max(4, int(round(SR / fc_hz)))
    y = np.copy(x)
    y[d:] = (x[d:] + ff * x[:-d]) / (1.0 + ff)
    return y

comb1_hz = env_curve([
    (0, CP["comb1StartHz"]), (4, 820.0), (12, 2400.0),
    (18, CP["comb1PeakHz"]), (20, 1200.0), (24, CP["comb1PeakHz"]), (30, 620.0),
])
pad_c1 = apply_smooth_comb_feedback(pad_eq, comb1_hz, fb=CP["comb1Feedback"])
pad_c2 = apply_comb_feedforward(pad_c1, fc_hz=CP["comb2Hz"], ff=CP["comb2Feedforward"])
info["comb_pre_safety_peak_db"] = round(float(20 * np.log10(np.max(np.abs(pad_c2)) + 1e-12)), 2)

# Step 2b: 8:1 safety compressor
pad_safe, pad_safety_gr = stereo_comp(pad_c2, thresh_db=CP["safetyCompThreshDb"], ratio=CP["safetyCompRatio"], atk_ms=3.0, rel_ms=95.0)
info["comb_safety_comp_gr_db"] = round(pad_safety_gr, 2)

# Step 5: Stereo chorus (~28% wet)
idx_all = np.arange(N)
d_l = np.clip(idx_all - (0.011 + 0.0007 * np.sin(2 * np.pi * 0.14 * t)) * SR, 0, N - 1)
d_r = np.clip(idx_all - (0.014 + 0.0007 * np.cos(2 * np.pi * 0.14 * t)) * SR, 0, N - 1)
ch_l = np.interp(d_l, idx_all, pad_safe[:, 0])
ch_r = np.interp(d_r, idx_all, pad_safe[:, 1])
pad_chor = pad_safe * (1.0 - CP["chorusWet"]) + np.stack([ch_l, ch_r], 1) * CP["chorusWet"]

# Step 6: Post-FX low-pass multi-filter AFTER chorus and BEFORE delay/shimmer reverb
# Smooth crossfade between two continuous 2-pole resonant LP filters (zero block artifacts!)
lp_lo, lp_hi = CP["macroLpRangeHz"]
macro1 = env_curve([
    (0, 0.35), (4, 0.55), (12, 0.85), (18, 0.90),
    (19, 0.35), (22, 0.45), (24, 1.00), (26, 0.82), (30, 0.28),
])
env2 = np.sin(np.pi * ((t % (2 * BAR)) / (2 * BAR))) ** 1.4
m_blend = np.clip(macro1 * 0.82 + env2 * 0.18, 0.0, 1.0)[:, None]

def res_lp(x, fc, Q):
    w0 = 2 * np.pi * fc / SR
    cw, sw = np.cos(w0), np.sin(w0)
    alpha = sw / (2.0 * Q)
    b0 = (1 - cw) / 2; b1 = 1 - cw; b2 = (1 - cw) / 2
    a0 = 1 + alpha; a1 = -2 * cw; a2 = 1 - alpha
    return lfilter([b0/a0, b1/a0, b2/a0], [1.0, a1/a0, a2/a0], x, axis=0)

pad_lp = res_lp(pad_chor, lp_lo, CP["macroQ"]) * (1.0 - m_blend) + res_lp(pad_chor, lp_hi, CP["macroQ"]) * m_blend

# Step 7: High-passed stereo delay (34% wet) + ducked shimmer reverb (47% wet)
del_in = bw("high", CP["delayHpHz"], pad_lp, 2)
del_out = np.zeros_like(pad_lp)
dl_s = int(round(0.75 * BEAT * SR))
dr_s = int(round(1.00 * BEAT * SR))
for tap, fb_g in [(1, 0.55), (2, 0.28), (3, 0.13)]:
    if dl_s * tap < N:
        del_out[dl_s * tap:, 0] += del_in[:-dl_s * tap, 0] * fb_g
    if dr_s * tap < N:
        del_out[dr_s * tap:, 1] += del_in[:-dr_s * tap, 1] * fb_g
pad_del = pad_lp * (1.0 - CP["delayWet"] * 0.45) + del_out * CP["delayWet"]
pad_bus = shimmer_reverb(pad_del, rt60=2.8, wet=CP["shimmerWet"], lp_hz=10200.0, duck_depth=CP["shimmerDuckDepth"], seed_off=11)
pad_bus = bw("high", 150.0, pad_bus, 2)

# ==============================================================================
# SKILL 3: sAdmSxajm-I — Cinematic Hybrid Arrangement
# ==============================================================================
def piano_note(midi_n, dur_s, vel=0.72):
    n = int(round((dur_s + 0.65) * SR))
    tn = np.arange(n) / SR
    f = hz(midi_n)
    # Smooth 16 ms attack so no >4 kHz click spikes, warm acoustic harmonic richness
    env_body = np.minimum(1.0, tn / 0.016) * np.exp(-tn / max(0.55, dur_s * 0.85))
    sig = sum((1.0 / (k ** 1.15)) * np.sin(2 * np.pi * k * f * tn) * np.exp(-tn / max(0.18, 1.4 / k)) for k in range(1, 10)) * env_body
    return bw("low", 5800.0, sig * vel * 0.44, 2)

melody_8bar = [
    (0.0, 2.0, 62, 0.78), (2.0, 1.0, 65, 0.74), (3.0, 1.0, 69, 0.80),
    (4.0, 2.5, 67, 0.76), (6.5, 1.5, 65, 0.70),
    (8.0, 2.0, 64, 0.76), (10.0, 1.0, 67, 0.74), (11.0, 1.0, 64, 0.72),
    (12.0, 3.0, 62, 0.74), (15.0, 1.0, 60, 0.68),
    (16.0, 2.0, 64, 0.76), (18.0, 1.5, 67, 0.78), (19.5, 0.5, 69, 0.75),
    (20.0, 2.5, 67, 0.76), (22.5, 1.5, 64, 0.70),
    (24.0, 2.0, 65, 0.78), (26.0, 1.0, 62, 0.72), (27.0, 1.0, 65, 0.75),
    (28.0, 2.5, 64, 0.76), (30.5, 1.5, 65, 0.72),
]

piano_bus = np.zeros((N, 2))
pluck_bus = np.zeros((N, 2))

for b in range(4, 28):
    if 18 <= b < 22:
        continue
    ch = chord_at(b)
    if b % 2 == 0:
        for ni, m in enumerate(ch["mid"] + [ch["hi"][0]]):
            y = piano_note(m, 1.9 * BAR, vel=0.50)
            put(piano_bus, pan2(y, -0.25 + 0.25 * ni), tb(b))
    y_acc = piano_note(ch["hi"][0], 0.9 * BEAT, vel=0.34)
    put(piano_bus, pan2(y_acc, -0.18), tb(b) + 2.0 * BEAT)

for start_b, end_b in [(4, 12), (12, 18), (22, 26), (26, 28)]:
    for bt, dur_b, m, vel in melody_8bar:
        t_ev = tb(start_b) + bt * BEAT
        if t_ev < tb(end_b):
            y_p = piano_note(m, dur_b * BEAT, vel=vel)
            put(piano_bus, pan2(y_p, 0.16), t_ev)
            n_pl = int(round((0.45 * BEAT + 0.25) * SR))
            tp = np.arange(n_pl) / SR
            fp = hz(m)
            ep = np.minimum(1.0, tp / 0.015) * np.exp(-tp / 0.24)
            yp = sum((1.0 / (k ** 1.1)) * np.sin(2 * np.pi * k * fp * tp) for k in range(1, 7)) * ep * vel * 0.40
            put(pluck_bus, pan2(bw("low", 3800.0, yp, 2), -0.34), t_ev)

piano_bus = bw("high", 180.0, piano_bus, 2)
piano_bus = shimmer_reverb(piano_bus, rt60=2.5, wet=R["arrangement"]["shimmerPianoWet"], lp_hz=8800.0, duck_depth=0.22, seed_off=22)

pl_del = np.zeros_like(pluck_bus)
pp_s = int(round(0.75 * BEAT * SR))
for tap, g in [(1, 0.52), (2, 0.26), (3, 0.12)]:
    if pp_s * tap < N:
        if tap % 2 == 1:
            pl_del[pp_s * tap:, 1] += pluck_bus[:-pp_s * tap, 0] * g
        else:
            pl_del[pp_s * tap:, 0] += pluck_bus[:-pp_s * tap, 1] * g
pluck_bus = soft_reverb(pluck_bus + pl_del * R["arrangement"]["pluckPingPongWet"], rt60=2.0, wet=0.26, lp_hz=5200.0, seed_off=33)

# Pulsing warm analog bass
bass_bus = np.zeros((N, 2))
for b in list(range(4, 18)) + list(range(22, 26)):
    ch = chord_at(b)
    f0 = hz(ch["root"])
    for step in range(8):
        dur = 0.46 * BEAT
        n_b = int(round((dur + 0.08) * SR))
        tb_n = np.arange(n_b) / SR
        vel = 0.90 if step in (0, 4) else (0.74 if step in (2, 6) else 0.60)
        eb = np.minimum(1.0, tb_n / 0.015) * np.exp(-tb_n / 0.25)
        sub = np.sin(2 * np.pi * f0 * tb_n)
        mid = sum((1.0 / k) * np.sin(2 * np.pi * k * f0 * tb_n) for k in range(2, 7))
        yb = (sub * 0.72 + bw("low", 650.0, mid, 2) * 0.40) * eb * vel
        put(bass_bus, pan2(yb, 0.0), tb(b) + step * 0.5 * BEAT)
bass_bus = bw("high", 32.0, bass_bus, 2)
bass_bus = bw("low", 900.0, bass_bus, 2)

# Deep cinematic hits (warm, smooth onset, 0 >4kHz clicks)
drums_bus = np.zeros((N, 2))
def deep_kick(vel=1.0):
    n_k = int(round(0.45 * SR))
    tk = np.arange(n_k) / SR
    f_inst = 46.0 + 90.0 * np.exp(-tk / 0.028)
    ph = 2 * np.pi * np.cumsum(f_inst) / SR
    env = np.minimum(1.0, tk / 0.008) * np.exp(-tk / 0.17)
    return bw("low", 1400.0, np.sin(ph) * env * vel * 0.88, 2)

def soft_cinematic_snare(vel=0.72):
    n_s = int(round(0.32 * SR))
    ts = np.arange(n_s) / SR
    s_rng = np.random.default_rng(R["seed"] + 777)
    body = np.sin(2 * np.pi * (165.0 + 40.0 * np.exp(-ts / 0.025)) * ts) * np.exp(-ts / 0.080)
    nz = bw("low", 1850.0, bw("high", 320.0, s_rng.standard_normal(n_s), 2), 2) * np.exp(-ts / 0.115)
    env = np.minimum(1.0, ts / 0.014)
    return bw("low", 2100.0, (body * 0.55 + nz * 0.45) * env * vel * 0.62, 2)

for b in list(range(4, 18)) + list(range(22, 26)):
    intense = (12 <= b < 18) or (22 <= b < 26)
    put(drums_bus, pan2(deep_kick(1.0 if intense else 0.85), 0.0), tb(b) + 0.0 * BEAT)
    put(drums_bus, pan2(deep_kick(0.86 if intense else 0.72), 0.0), tb(b) + 2.0 * BEAT)
    if intense:
        put(drums_bus, pan2(deep_kick(0.60), 0.0), tb(b) + 3.5 * BEAT)
    put(drums_bus, pan2(soft_cinematic_snare(0.72 if intense else 0.52), 0.05), tb(b) + 1.0 * BEAT)
    put(drums_bus, pan2(soft_cinematic_snare(0.76 if intense else 0.56), -0.05), tb(b) + 3.0 * BEAT)

drums_bus = soft_reverb(drums_bus, rt60=1.35, wet=0.14, lp_hz=2100.0, hp_hz=220.0, seed_off=44)

# Split-voice orchestral strings & brass with continuous expression automation
orch_bus = np.zeros((N, 2))
for b in range(4, 28, 2):
    if 18 <= b < 22:
        continue
    ch = chord_at(b)
    dur = 2 * BAR + 0.6
    n_o = int(round(dur * SR))
    to = np.arange(n_o) / SR
    env_o = np.minimum(1.0, to / 0.55) * np.minimum(1.0, np.maximum(0.0, (dur - to) / 0.55))
    expr = 0.55 + 0.45 * np.sin(np.pi * np.clip(to / (2 * BAR), 0.0, 1.0))
    f_lo = hz(ch["bass"])
    s_lo = bandlimited_saw(f_lo, to, max_hz=1200.0, rolloff=1.0) * env_o * expr
    put(orch_bus, pan2(bw("low", 950.0, s_lo * 0.22, 2), -0.20), tb(b))
    chorus_boost = 1.0 if ((12 <= b < 18) or (22 <= b < 26)) else 0.55
    for ui, m in enumerate(ch["mid"] + ch["hi"][:2]):
        fu = hz(m)
        s_hi = bandlimited_saw(fu, to, max_hz=9500.0, rolloff=0.88) * env_o * expr * chorus_boost
        pan = -0.68 + 1.36 * (ui / 3.0)
        lp_u = 7200.0 if chorus_boost > 0.8 else 3600.0
        put(orch_bus, pan2(bw("low", lp_u, s_hi * 0.16, 2), pan), tb(b))

orch_bus = bw("high", 140.0, orch_bus, 2)
orch_bus = soft_reverb(orch_bus, rt60=2.6, wet=0.36, lp_hz=8800.0, seed_off=55)

# Low hybrid braam swell into chorus1 (bar 12) and climax (bar 22)
braam_bus = np.zeros((N, 2))
for target_b in [12, 22]:
    ch = chord_at(target_b)
    dur_br = 2.0 * BAR
    n_br = int(round(dur_br * SR))
    tbr = np.arange(n_br) / SR
    f_br = hz(ch["root"])
    ebr = np.minimum(1.0, tbr / 0.22) * np.exp(-tbr / 1.8)
    s_br = sum((1.0 / (k ** 0.82)) * np.sin(2 * np.pi * k * f_br * tbr) for k in range(1, 11))
    s_br = np.tanh(s_br * 1.3) * ebr * 0.40
    put(braam_bus, pan2(bw("low", 1400.0, bw("high", 45.0, s_br, 2), 2), 0.0), tb(target_b))
braam_bus = soft_reverb(braam_bus, rt60=2.4, wet=0.28, lp_hz=2600.0, seed_off=66)

# Driving violin chord-tone ostinato
ost_bus = np.zeros((N, 2))
for b in list(range(12, 18)) + list(range(22, 26)):
    ch = chord_at(b)
    notes = ch["hi"]
    for step in range(8):
        m = notes[step % len(notes)]
        dur = 0.42 * BEAT
        n_v = int(round((dur + 0.08) * SR))
        tv = np.arange(n_v) / SR
        fv = hz(m)
        ev = np.minimum(1.0, tv / 0.022) * np.exp(-tv / 0.23)
        yv = bandlimited_saw(fv, tv, max_hz=6500.0, rolloff=1.0) * ev * (0.32 if step % 2 == 0 else 0.22)
        pan = -0.52 if (step % 2 == 0) else 0.52
        put(ost_bus, pan2(bw("low", 4800.0, yv, 2), pan), tb(b) + step * 0.5 * BEAT)
ost_bus = bw("high", 240.0, ost_bus, 2)
ost_bus = soft_reverb(ost_bus, rt60=2.0, wet=0.30, lp_hz=6800.0, seed_off=77)

# Breathing choir (1.5 bars on, 0.5 bar explicit breathing pause)
choir_bus = np.zeros((N, 2))
on_bars, off_bars = R["arrangement"]["choirBreathBars"]
for b in range(12, 26, 2):
    ch = chord_at(b)
    soft_bd = (18 <= b < 22)
    dur_c = on_bars * BAR
    n_c = int(round((dur_c + 0.35) * SR))
    tc = np.arange(n_c) / SR
    ec = np.minimum(1.0, tc / 0.45) * np.minimum(1.0, np.maximum(0.0, (dur_c + 0.25 - tc) / 0.45))
    raw_c = np.zeros(n_c)
    for m in ch["mid"] + ch["hi"][:2]:
        raw_c += bandlimited_saw(hz(m), tc, max_hz=10000.0, rolloff=0.78)
    v_form = [(620, 0.90), (1120, 0.78), (2650, 0.65), (5200, 0.48)] if ((b // 2) % 2 == 0) else [(480, 0.90), (920, 0.78), (2550, 0.62), (5000, 0.45)]
    yc = formant_vowel(raw_c * ec, v_form, bw_hz=185.0) * (0.16 if soft_bd else 0.24)
    put(choir_bus, np.stack([yc * 0.95, np.roll(yc, int(0.014 * SR)) * 0.95], 1), tb(b))
choir_bus = bw("high", 220.0, choir_bus, 2)
choir_bus = bw("low", 9200.0, choir_bus, 2)
choir_bus = soft_reverb(choir_bus, rt60=2.8, wet=0.42, lp_hz=9200.0, seed_off=88)

# Warm mid-register sequenced synth / gentle arp ear candy
arp_bus = np.zeros((N, 2))
for b in list(range(12, 18)) + list(range(22, 26)):
    ch = chord_at(b)
    notes = ch["mid"] + [ch["hi"][0]]
    for step in range(8):
        m = notes[step % len(notes)] + (12 if step == 7 else 0)
        if m > 72:
            m -= 12
        dur = 0.36 * BEAT
        n_a = int(round((dur + 0.12) * SR))
        ta = np.arange(n_a) / SR
        fa = hz(m)
        ea = np.minimum(1.0, ta / 0.018) * np.exp(-ta / 0.21)
        ya = sum((1.0 / (k ** 1.15)) * np.sin(2 * np.pi * k * fa * ta) for k in range(1, 7)) * ea * 0.30
        put(arp_bus, pan2(bw("low", 3800.0, ya, 2), 0.56 if step % 2 == 0 else -0.56), tb(b) + step * 0.5 * BEAT)
arp_bus = soft_reverb(arp_bus, rt60=1.9, wet=0.30, lp_hz=5200.0, seed_off=99)

# Solo cello breakdown (bars 18-22) — heavily compressed (6:1) + cavernous reverb (3.2 s)
cello_raw = np.zeros((N, 2))
cello_melody = [
    (0.0, 2.5, 50, 0.85), (2.5, 1.5, 53, 0.80),
    (4.0, 2.5, 57, 0.88), (6.5, 1.5, 55, 0.82),
    (8.0, 2.5, 53, 0.84), (10.5, 1.5, 52, 0.80),
    (12.0, 2.5, 57, 0.90), (14.5, 1.5, 55, 0.84),
]
for bt, dur_b, m, vel in cello_melody:
    dur = dur_b * BEAT + 0.25
    n_ce = int(round(dur * SR))
    tce = np.arange(n_ce) / SR
    fce = hz(m)
    ece = np.minimum(1.0, tce / 0.14) * np.minimum(1.0, np.maximum(0.0, (dur - tce) / 0.22))
    yce = bandlimited_saw(fce, tce, max_hz=4200.0, rolloff=0.92) * ece * vel * 0.38
    yce = bw("low", 3200.0, bw("high", 110.0, yce, 2), 2)
    put(cello_raw, pan2(yce, -0.10), tb(18) + bt * BEAT)

cello_comp, cello_gr = stereo_comp(cello_raw, thresh_db=-24.0, ratio=R["arrangement"]["celloCompRatio"], atk_ms=8.0, rel_ms=140.0)
info["cello_comp_gr_db"] = round(cello_gr, 2)
cello_bus = soft_reverb(cello_comp, rt60=R["arrangement"]["celloReverbRt60"], wet=0.48, lp_hz=5800.0, hp_hz=160.0, seed_off=111)

# ==============================================================================
# SKILL 2: pJ_mM8s3Cyo — Multiband High-Band Dynamic Air Enhancer
#   Zero-phase split so low/mid bands are strictly untouched (0.00 dB diff <300 Hz),
#   while high band (>3.2 kHz) receives stereo-linked 4:1 upward air lift in parallel (14% wet).
# ==============================================================================
AE = R["airEnhancer"]

def multiband_air_upward(x, split_hz=3200.0, drive=0.95, wet=0.14, sc_hp_hz=3400.0):
    hi = bw0("high", split_hz, x, 4)
    lo_mid = x - hi
    # Sidechain HPF + high-tilt detector (stereo linked)
    sc = bw("high", sc_hp_hz, x, 2)
    sc_tilt = biquad_shelf(sc, 5000.0, 4.5, high=True)
    det = np.max(np.abs(sc_tilt), axis=1)
    env = np.maximum(sm(det, 6.0), sm(det, 90.0))
    env_db = 20.0 * np.log10(env + 1e-9)
    # Fixed 4:1 upward compression below -10 dBFS, active above -76 dBFS floor
    thresh_hi = -10.0
    floor_db = -76.0
    active = np.clip((env_db - floor_db) / 14.0, 0.0, 1.0)
    below = np.maximum(0.0, thresh_hi - np.maximum(env_db, floor_db))
    boost_db = np.minimum(26.0, below * (1.0 - 1.0 / 4.0) * drive) * active
    hi_up = hi * (10.0 ** (boost_db / 20.0))[:, None]
    # Gentle upper-air tilt inside wet parallel path so 6-12 kHz stays open and silky
    hi_up = biquad_shelf(hi_up, 6200.0, 6.0, high=True)
    y = lo_mid + hi * (1.0 - wet) + hi_up * wet
    return y, float(np.mean(boost_db[active > 0.5])) if np.any(active > 0.5) else 0.0

def multiband_downward_expand(x, split_hz=3600.0, thresh_db=-30.0, ratio=1.8, wet=0.35):
    hi = bw0("high", split_hz, x, 4)
    lo_mid = x - hi
    det = np.max(np.abs(hi), axis=1)
    env = np.maximum(sm(det, 4.0), sm(det, 75.0))
    env_db = 20.0 * np.log10(env + 1e-9)
    below = np.maximum(0.0, thresh_db - env_db)
    atten_db = np.minimum(12.0, below * (1.0 - 1.0 / max(ratio, 1.0)))
    spike = np.maximum(0.0, env_db - (-18.0)) * 0.45
    hi_exp = hi * (10.0 ** (-(atten_db + spike) / 20.0))[:, None]
    return lo_mid + hi * (1.0 - wet) + hi_exp * wet

L = R["levels"]
air_target_in = pad_bus * L["combPad"] + orch_bus * L["orchestra"] + choir_bus * L["choir"]
air_target_out, mean_air_boost_db = multiband_air_upward(
    air_target_in,
    split_hz=AE["splitHz"],
    drive=AE["driveAmount"],
    wet=AE["parallelWet"],
    sc_hp_hz=AE["scHpHz"],
)
lo_diff_db = round(db(bw("low", AE["lowBypassHz"], air_target_out - air_target_in, 4)) - db(bw("low", AE["lowBypassHz"], air_target_in, 4)), 2)
hi_lift_db = round(db(bw("high", AE["splitHz"], air_target_out, 4)) - db(bw("high", AE["splitHz"], air_target_in, 4)), 2)
info["air_lo_lt300_diff_db"] = lo_diff_db
info["air_hi_gt4600_lift_db"] = hi_lift_db
info["air_mean_upward_boost_db"] = round(mean_air_boost_db, 2)

bright_in = piano_bus * L["piano"] + pluck_bus * L["pluck"] + arp_bus * L["seqArp"]
bright_out = multiband_downward_expand(
    bright_in,
    split_hz=3600.0,
    thresh_db=AE["expandThreshDb"],
    ratio=AE["expandRatio"],
    wet=AE["expandWet"],
)
info["expand_hi_delta_db"] = round(db(bw("high", 3600.0, bright_out, 4)) - db(bw("high", 3600.0, bright_in, 4)), 2)

# ==============================================================================
# MASTER SUM, MONO LOWS < 120 Hz, SAFETY LIMITER & LUFS TARGETING
# ==============================================================================
mix = (
    air_target_out
    + bright_out
    + bass_bus * L["pulsingBass"]
    + drums_bus * L["drums"]
    + ost_bus * L["ostinato"]
    + cello_bus * L["soloCello"]
    + braam_bus * L["braam"]
)

Mm = R["master"]
Mn, Sd = ms(mix)
Sd = bw("high", Mm["monoLowHz"], Sd, 4)
mix = from_ms(Mn, Sd)

mix -= mix.mean(0)
fo_start = int(tb(NB - 0.5) * SR)
fo_end = int((T - 0.15) * SR)
fo_n = max(1, fo_end - fo_start)
mix[fo_start:fo_end] *= (0.5 * (1.0 + np.cos(np.pi * np.linspace(0.0, 1.0, fo_n))))[:, None]
mix[fo_end:] = 0.0
mix[:int(0.002 * SR)] = 0.0

meter = pyln.Meter(SR)
cur_lufs = float(meter.integrated_loudness(mix))
mix *= 10.0 ** ((Mm["targetLufs"] - cur_lufs) / 20.0)

ceil = 10.0 ** (Mm["ceilingDb"] / 20.0)
gr_max = 0.0
for _ in range(4):
    cur_lufs = float(meter.integrated_loudness(mix))
    gain = 10.0 ** ((Mm["targetLufs"] - cur_lufs) / 20.0)
    mix *= gain
    pk = np.max(np.abs(mix), axis=1)
    env = np.maximum(pk, sm(pk, 8.0))
    gg = np.where(env > ceil, ceil / (env + 1e-12), 1.0)
    gg = np.minimum(gg, 1.0 - sm(1.0 - gg, 25.0))
    gr_max = max(gr_max, float(-20 * np.log10(max(float(gg.min()), 1e-9))))
    mix *= gg[:, None]
    if abs(float(meter.integrated_loudness(mix)) - Mm["targetLufs"]) < 0.15:
        break

mix -= mix.mean(0)
mix[fo_end:] = 0.0
mix[:int(0.002 * SR)] = 0.0
sf.write(OUT, mix.astype(np.float32), SR, subtype="PCM_24")

res = metrics.compute(mix, {"limiter_gr_db": gr_max}, R.get("category", "pad"), False, tb(NB), start_body_s=0.0, f_low=hz(38), bar_s=BAR)
res["lengthSec"] = round(T, 2)
res["lufs"] = round(float(meter.integrated_loudness(mix)), 2)
res["drumsInSec"] = round(tb(R["drumsIn"]), 2)

Mn_f, Sd_f = ms(mix)
info["side_lt120_db"] = round(db(bw("low", 120.0, Sd_f, 4)) - db(bw("low", 120.0, Mn_f, 4)), 2)

e3 = sm(np.abs(bw("high", 4000, Mn_f, 4)), 3)
e200 = sm(np.abs(bw("high", 4000, Mn_f, 4)), 200)
clk = np.where(e3[int(0.5 * SR):] > 2.5 * (e200[int(0.5 * SR):] + 1e-6))[0]
clicks = sorted(set(round((i + int(0.5 * SR)) / SR, 1) for i in clk))

def cent(x):
    f_, tt_, Z = sg.stft(x.mean(1), SR, nperseg=4800)
    P_ = np.abs(Z) ** 2
    c_ = (P_ * f_[:, None]).sum(0) / (P_.sum() + 1e-12)
    return float(np.median(c_))

blocks = [s["b"] for s in R["sections"]]
sec = lambda b0, b1: mix[int(tb(b0) * SR):int(min(tb(b1), T) * SR)]
cents = [round(cent(sec(a, b)), 1) for a, b in blocks]
lufs_s = [round(float(meter.integrated_loudness(sec(a, b))), 1) for a, b in blocks]
peaks_s = [round(float(20 * np.log10(np.max(np.abs(sec(a, b))) + 1e-12)), 1) for a, b in blocks]
info["section_peaks_dbfs"] = peaks_s

res["checks"] = {
    "click_scan_n": len(clicks),
    "click_scan_times_s": clicks[:20],
    "section_lufs": lufs_s,
    "section_centroid_hz": cents,
    "info": info,
}

open(OUT + ".stats.json", "w").write(json.dumps(res, indent=2) + "\n")
print(json.dumps(res))
