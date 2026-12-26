#!/usr/bin/env python3
"""Render 2026-12-26 — Crossfade Vault (9nIAWeC5oc4 + DFhFDrlYTng + nDBXNe8JKgI)."""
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

# --- DSP Helpers ---
def bw(k, f, x, o=2):
    f = np.clip(f, 10.0, SR * 0.45)
    return sg.sosfilt(sg.butter(o, f, k, fs=SR, output="sos"), x, axis=0)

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
    return (x[:, 0] + x[:, 1]) * 0.5, (x[:, 0] - x[:, 1]) * 0.5

def from_ms(m, s):
    return np.stack([m + s, m - s], 1)

def biquad_peak(x, fc, gain_db, Q=1.4):
    A = 10.0 ** (gain_db / 40.0)
    w0 = 2.0 * np.pi * fc / SR
    alpha = np.sin(w0) / (2.0 * Q)
    b0 = 1.0 + alpha * A
    b1 = -2.0 * np.cos(w0)
    b2 = 1.0 - alpha * A
    a0 = 1.0 + alpha / A
    a1 = -2.0 * np.cos(w0)
    a2 = 1.0 - alpha / A
    return lfilter([b0/a0, b1/a0, b2/a0], [1.0, a1/a0, a2/a0], x, axis=0)

def biquad_shelf(x, fc, gain_db, high=True, S=0.75):
    A = 10.0 ** (gain_db / 40.0)
    w0 = 2.0 * np.pi * fc / SR
    alpha = np.sin(w0) / 2.0 * np.sqrt((A + 1.0 / A) * (1.0 / S - 1.0) + 2.0)
    cw = np.cos(w0)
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

def soft_reverb(x, rt60=2.2, wet=0.28, lp_hz=8500.0, hp_hz=150.0, seed_off=10):
    n_ir = int(min(rt60 * 1.4, 4.5) * SR)
    r = np.random.default_rng(R["seed"] + seed_off)
    ti = np.arange(n_ir) / SR
    env = np.exp(-6.91 * ti / max(rt60, 0.15)) * np.minimum(1.0, ti / 0.015)
    irL = r.standard_normal(n_ir) * env
    irR = r.standard_normal(n_ir) * env
    irL = bw("low", lp_hz, bw("high", hp_hz, irL, 2), 2)
    irR = bw("low", lp_hz, bw("high", hp_hz, irR, 2), 2)
    norm = np.sqrt(np.sum(irL ** 2) + 1e-12)
    irL /= norm
    irR /= norm
    yL = sg.fftconvolve(x[:, 0], irL, mode="full")[:len(x)]
    yR = sg.fftconvolve(x[:, 1], irR, mode="full")[:len(x)]
    return x * (1.0 - wet) + np.stack([yL, yR], 1) * wet

def bandlimited_saw(f0, tv, max_hz=9500.0, rolloff=0.82):
    y = np.zeros_like(tv)
    k = 1
    while k * f0 < max_hz and k <= 32:
        y += (1.0 / (k ** rolloff)) * np.sin(2.0 * np.pi * k * f0 * tv)
        k += 1
    return y * 0.45

# --- Chord progression: C minor (Cm9 - Abmaj7 - Fm9 - G7sus4) ---
CHORDS = [
    {"name": "Cm9",    "root": 36, "bass": 48, "mid": [55, 58, 62, 63], "hi": [67, 70, 74]},
    {"name": "Abmaj7", "root": 32, "bass": 44, "mid": [55, 56, 60, 63], "hi": [67, 68, 72]},
    {"name": "Fm9",    "root": 41, "bass": 53, "mid": [55, 56, 60, 63], "hi": [67, 68, 72]},
    {"name": "G7sus4", "root": 43, "bass": 55, "mid": [55, 60, 62, 65], "hi": [67, 72, 74]},
]
def chord_at(bar):
    return CHORDS[(bar // 2) % len(CHORDS)]

# ==============================================================================
# SKILL 1: Cross-fed Dual-Delay Ambient Looper (cinematic-synth-9nIAWeC5oc4)
# ==============================================================================
LP = R["looper"]

# Live warm harmonic source fed into Delay 1 through the input gate (rich upper-mid sheen)
live_src = np.zeros((N, 2))
for b in range(0, NB, 2):
    ch = chord_at(b)
    dur = 2.0 * BAR + 0.5
    ns = int(round(dur * SR))
    ts = np.arange(ns) / SR
    env = np.minimum(1.0, ts / 0.45) * np.minimum(1.0, np.maximum(0.0, (dur - ts) / 0.55))
    notes = ch["mid"] + [ch["hi"][0]]
    for vi, m in enumerate(notes):
        f0 = hz(m)
        sig = (
            bandlimited_saw(f0 * (2 ** (-6.0 / 1200.0)), ts, max_hz=9200.0, rolloff=0.78) * 0.5
            + bandlimited_saw(f0 * (2 ** (+6.0 / 1200.0)), ts, max_hz=9200.0, rolloff=0.78) * 0.5
        ) * env * 0.22
        pan = -0.68 + 1.36 * (vi / max(1, len(notes) - 1))
        put(live_src, pan2(bw("low", 8800.0, sig, 2), pan), tb(b))
live_src = bw("high", 170.0, live_src, 2)

# Gate envelope (1 during capture bars, 0 when frozen)
gate = np.zeros(N)
for g0, g1 in LP["gateBars"]:
    i0, i1 = int(tb(g0) * SR), min(N, int(tb(g1) * SR))
    gate[i0:i1] = 1.0
gate = sm(gate, 65.0)

# Crossfader automation xf(t) in [0, 1]
xf_pts_bars = [0, 2, 4, 8, 10, 12, 15, 18, 20, 22, 25, 28, 32]
xf_pts_vals = [0.05, 0.18, 0.42, 0.85, 0.90, 0.24, 0.80, 0.50, 0.50, 0.90, 0.22, 0.78, 0.10]
xf = np.interp(t / BAR, xf_pts_bars, xf_pts_vals)
xf = np.clip(sm(xf, 80.0), 0.0, 1.0)

# Block-exact cross-fed dual-delay looper (delaySec = 2.4 s = 115200 = 900 * 128)
BLK = 128
delay_samps = max(BLK, (int(round(LP["delaySec"] * SR)) // BLK) * BLK)
d1_buf = np.zeros((delay_samps, 2))
d2_buf = np.zeros((delay_samps, 2))
d1_out_full = np.zeros((N, 2))
d2_out_full = np.zeros((N, 2))

d1_lp_hz = LP["d1LpMinHz"] + (LP["d1LpMaxHz"] - LP["d1LpMinHz"]) * (0.5 + 0.5 * np.sin(2.0 * np.pi * t / (6.0 * BAR)))
zi_d1 = np.zeros((1, 2))
zi_h2 = np.zeros((1, 2))
zi_l2 = np.zeros((1, 2))
ah = np.exp(-2.0 * np.pi * LP["d2TexBandHz"][0] / SR)
al = np.exp(-2.0 * np.pi * LP["d2TexBandHz"][1] / SR)

ptr = 0
for start in range(0, N, BLK):
    end = min(start + BLK, N)
    ln = end - start
    if ptr + ln <= delay_samps:
        y1 = d1_buf[ptr:ptr+ln].copy()
        y2 = d2_buf[ptr:ptr+ln].copy()
    else:
        k1 = delay_samps - ptr
        y1 = np.vstack([d1_buf[ptr:], d1_buf[:ln-k1]])
        y2 = np.vstack([d2_buf[ptr:], d2_buf[:ln-k1]])

    # Complementary FX 1 (after Delay 1): sweeping Auto-filter LP
    a1 = np.exp(-2.0 * np.pi * float(d1_lp_hz[start]) / SR)
    y1_fx, zi_d1 = lfilter([1.0 - a1], [1.0, -a1], y1, axis=0, zi=zi_d1)

    # Complementary FX 2 (after Delay 2): Treble-adding texture / harmonic sheen (2.4-9.2 kHz)
    lp_sub, zi_h2 = lfilter([1.0 - ah], [1.0, -ah], y2, axis=0, zi=zi_h2)
    hi_part = y2 - lp_sub
    hi_band, zi_l2 = lfilter([1.0 - al], [1.0, -al], hi_part, axis=0, zi=zi_l2)
    tex = np.tanh(hi_band * LP["d2TexDrive"])
    y2_fx = y2 * 0.82 + tex * LP["d2TexMix"]

    d1_out_full[start:end] = y1_fx
    d2_out_full[start:end] = y2_fx

    xf_b = float(xf[start])
    fb1 = LP["inactiveFb"] + (LP["activeFb"] - LP["inactiveFb"]) * (1.0 - xf_b)
    fb2 = LP["inactiveFb"] + (LP["activeFb"] - LP["inactiveFb"]) * xf_b
    g_b = gate[start:end, None]

    in1 = np.tanh(live_src[start:end] * g_b * 0.88 + y1_fx * fb1 + y2_fx * (0.42 * (1.0 - xf_b)))
    in2 = np.tanh(y1_fx * (0.50 * xf_b + 0.16) + y2_fx * fb2)

    if ptr + ln <= delay_samps:
        d1_buf[ptr:ptr+ln] = in1
        d2_buf[ptr:ptr+ln] = in2
    else:
        k1 = delay_samps - ptr
        d1_buf[ptr:] = in1[:k1]
        d1_buf[:ln-k1] = in1[k1:]
        d2_buf[ptr:] = in2[:k1]
        d2_buf[:ln-k1] = in2[k1:]
    ptr = (ptr + ln) % delay_samps

cp1 = np.cos(xf * np.pi * 0.5)[:, None]
cp2 = np.sin(xf * np.pi * 0.5)[:, None]
looper_dry = d1_out_full * cp1 + d2_out_full * cp2 + live_src * gate[:, None] * 0.48
looper_bus = soft_reverb(looper_dry, rt60=LP["reverbRt60"], wet=LP["reverbSendWet"], lp_hz=9600.0, hp_hz=170.0, seed_off=11)
looper_bus = biquad_shelf(looper_bus, 3200.0, 2.0, high=True)
looper_bus = bw("low", 10200.0, bw("high", 150.0, looper_bus, 2), 2)
info["looper_d1_rms_db"] = round(db(d1_out_full), 1)
info["looper_d2_rms_db"] = round(db(d2_out_full), 1)

# Warm airy harmonic pad bed underneath looper (fills 1-8 kHz smoothly)
pad_bed = np.zeros((N, 2))
for b in range(0, NB, 2):
    ch = chord_at(b)
    dur = 2.0 * BAR + 0.6
    npd = int(round(dur * SR))
    tpd = np.arange(npd) / SR
    epd = np.minimum(1.0, tpd / 0.65) * np.minimum(1.0, np.maximum(0.0, (dur - tpd) / 0.75))
    notes = ch["mid"] + ch["hi"][:2]
    for vi, m in enumerate(notes):
        sig = bandlimited_saw(hz(m), tpd, max_hz=9500.0, rolloff=0.78) * epd * 0.16
        pan = -0.72 + 1.44 * (vi / max(1, len(notes) - 1))
        put(pad_bed, pan2(bw("low", 8800.0, sig, 2), pan), tb(b))
pad_bed = soft_reverb(bw("high", 160.0, pad_bed, 2), rt60=2.7, wet=0.40, lp_hz=9500.0, seed_off=19)
pad_bed = biquad_shelf(pad_bed, 3000.0, 1.5, high=True)

# ==============================================================================
# SKILL 2: Reference-Matched FM Snare (cinematic-synth-DFhFDrlYTng)
# ==============================================================================
SN = R["fmSnare"]

def synth_fm_snare(vel=0.85, seed_off=0):
    dur_s = 0.55
    ns = int(round(dur_s * SR))
    ts = np.arange(ns) / SR
    srng = np.random.default_rng(R["seed"] + 3000 + seed_off)

    # Layer 1: Fundamental (~198 Hz, fuller sine, pitch decay snap, ~300 ms decay) + 15% small-room verb
    f_fund = SN["fundHz"] + SN["fundPitchStartOffsetHz"] * np.exp(-ts / (SN["fundPitchDecayMs"] / 1000.0))
    ph_fund = 2.0 * np.pi * np.cumsum(f_fund) / SR
    env_fund = np.minimum(1.0, ts / 0.005) * np.exp(-ts / (SN["fundDecayMs"] / 1000.0))
    lay_fund = (np.sin(ph_fund) + 0.16 * np.sin(2.0 * ph_fund)) * env_fund * 0.72
    lay_fund_st = soft_reverb(pan2(lay_fund, 0.0), rt60=0.45, wet=SN["fundRoomWet"], lp_hz=2200.0, hp_hz=120.0, seed_off=41 + seed_off)

    # Layer 2: Inharmonic Partials (295, 451, 722, 1340, 2090 Hz), alternating amps, unlinked decays, light cross-FM + fb
    lay_part = np.zeros(ns)
    prev_op = np.zeros(ns)
    for idx, (fp, ap, dp_ms) in enumerate(zip(SN["partialsHz"], SN["partialsAmp"], SN["partialsDecayMs"])):
        p_ratio = 1.0 + (0.08 + 0.02 * idx) * np.exp(-ts / (0.015 + 0.003 * idx))
        ph_p = 2.0 * np.pi * np.cumsum(fp * p_ratio) / SR
        mod = SN["partialsFmIndex"] * prev_op + SN["partialsFb"] * np.sin(ph_p)
        env_p = np.minimum(1.0, ts / 0.006) * np.exp(-ts / (dp_ms / 1000.0))
        op = np.sin(ph_p + mod) * env_p * ap
        lay_part += op * 0.24
        prev_op = op
    lay_part_st = soft_reverb(pan2(lay_part, 0.05), rt60=0.68, wet=SN["partialsRoomWet"], lp_hz=2600.0, hp_hz=200.0, seed_off=51 + seed_off)

    # Layer 3: Short FM Transient (high inharmonic ratio 3.73, short decay, smooth 5 ms onset, LP < 3.4 kHz)
    f_tr = SN["transientCarrierHz"]
    env_tr = np.minimum(1.0, ts / 0.005) * np.exp(-ts / (SN["transientDecayMs"] / 1000.0))
    mod_tr = np.sin(2.0 * np.pi * (f_tr * SN["transientRatio"]) * ts) * 1.2 * np.exp(-ts / 0.008)
    lay_tr = bw("low", 3200.0, np.sin(2.0 * np.pi * f_tr * ts + mod_tr) * env_tr, 3) * 0.28
    lay_tr_st = pan2(lay_tr, 0.0)

    # Layer 4: Noise Body ("clappy" middle, band-pass filter + quick decay)
    nz1 = srng.standard_normal(ns)
    env_n1 = np.minimum(1.0, ts / 0.008) * np.exp(-ts / (SN["noiseBodyDecayMs"] / 1000.0))
    lay_n1 = bwbp(SN["noiseBodyBpHz"][0], SN["noiseBodyBpHz"][1], nz1, 2) * env_n1 * 0.54
    lay_n1_st = pan2(lay_n1, -0.05)

    # Layer 5: Snare Buzz (high-pass noise, zero resonance, smooth 12 ms onset & LP 3.9 kHz so zero >4kHz click)
    nz2 = srng.standard_normal(ns)
    env_n2 = np.minimum(1.0, ts / 0.012) * np.exp(-ts / (SN["noiseBuzzDecayMs"] / 1000.0))
    lay_n2 = bw("low", SN["noiseBuzzLpHz"], bw("high", SN["noiseBuzzHpHz"], nz2, 2), 3) * env_n2 * 0.34
    lay_n2_st = soft_reverb(pan2(lay_n2, 0.04), rt60=0.52, wet=SN["buzzRoomWet"], lp_hz=3600.0, hp_hz=400.0, seed_off=61 + seed_off)

    # Snare bus blend + Step 9 Polish
    bus = lay_fund_st + lay_part_st + lay_tr_st + lay_n1_st + lay_n2_st
    bus = np.tanh(bus * SN["busDrive"]) / SN["busDrive"]
    det = np.max(np.abs(bus), axis=1)
    c_env = np.maximum(sm(det, 8.0), sm(det, 85.0))
    thr = 0.22
    gr = np.where(c_env > thr, (thr + (c_env - thr) / 3.5) / (c_env + 1e-9), 1.0)
    bus *= gr[:, None] * 1.15
    bus = bw("high", SN["busHpHz"], bus, 2)
    bus = biquad_peak(bus, SN["busBoostHz"], SN["busBoostDb"], Q=1.5)
    bus = biquad_shelf(bus, 2600.0, 1.5, high=True)
    bus = soft_reverb(bus, rt60=0.58, wet=SN["busStudioVerbWet"], lp_hz=3500.0, hp_hz=180.0, seed_off=71 + seed_off)
    # Keep >4 kHz strictly smooth so snare never trips the >4 kHz click detector
    bus = bw("low", 3600.0, bus, 4)
    return bus * vel * 0.72

snare_hi = synth_fm_snare(vel=0.92, seed_off=1)
snare_md = synth_fm_snare(vel=0.72, seed_off=2)
snare_gh = synth_fm_snare(vel=0.42, seed_off=3)

snare_bus = np.zeros((N, 2))
for b in list(range(4, 18)) + list(range(22, 28)):
    intense = (12 <= b < 18) or (22 <= b < 28)
    s_hit = snare_hi if intense else snare_md
    put(snare_bus, s_hit, tb(b) + 1.0 * BEAT)
    put(snare_bus, s_hit, tb(b) + 3.0 * BEAT)
    if intense and b % 2 == 1:
        put(snare_bus, snare_gh, tb(b) + 3.5 * BEAT)
info["fm_snare_peak_db"] = round(float(20 * np.log10(np.max(np.abs(snare_bus)) + 1e-12)), 1)

# Deep warm cinematic kick (enters at Bar 4 = 9.6 s)
kick_bus = np.zeros((N, 2))
def deep_kick(vel=1.0):
    nk = int(round(0.45 * SR))
    tk = np.arange(nk) / SR
    f_inst = 45.0 + 88.0 * np.exp(-tk / 0.028)
    ph = 2.0 * np.pi * np.cumsum(f_inst) / SR
    env = np.minimum(1.0, tk / 0.008) * np.exp(-tk / 0.16)
    return bw("low", 1100.0, np.sin(ph) * env * vel * 0.88, 2)

for b in list(range(4, 18)) + list(range(22, 28)):
    intense = (12 <= b < 18) or (22 <= b < 28)
    put(kick_bus, pan2(deep_kick(1.0 if intense else 0.85), 0.0), tb(b) + 0.0 * BEAT)
    put(kick_bus, pan2(deep_kick(0.84 if intense else 0.72), 0.0), tb(b) + 2.0 * BEAT)
    if intense:
        put(kick_bus, pan2(deep_kick(0.56), 0.0), tb(b) + 2.5 * BEAT)

# Pulsing warm analog bass (mono, enters at Bar 4 = 9.6 s)
bass_bus = np.zeros((N, 2))
for b in list(range(4, 18)) + list(range(22, 28)):
    ch = chord_at(b)
    f0 = hz(ch["root"])
    for step in range(8):
        dur = 0.46 * BEAT
        nb = int(round((dur + 0.08) * SR))
        tbn = np.arange(nb) / SR
        vel = 0.90 if step in (0, 4) else (0.72 if step in (2, 6) else 0.56)
        eb = np.minimum(1.0, tbn / 0.014) * np.exp(-tbn / 0.24)
        sub = np.sin(2.0 * np.pi * f0 * tbn)
        mid = sum((1.0 / k) * np.sin(2.0 * np.pi * k * f0 * tbn) for k in range(2, 7))
        yb = (sub * 0.70 + bw("low", 720.0, mid, 2) * 0.42) * eb * vel
        put(bass_bus, pan2(yb, 0.0), tb(b) + step * 0.5 * BEAT)
bass_bus = bw("low", 900.0, bw("high", 32.0, bass_bus, 2), 2)

# Warm mid-register Rhodes/electric-piano steady melody (C4-G4, no shrillness, no pitch wobble)
melody_8bar = [
    (0.0, 2.0, 60, 0.76), (2.0, 1.0, 63, 0.74), (3.0, 1.0, 67, 0.80),
    (4.0, 2.5, 65, 0.76), (6.5, 1.5, 63, 0.70),
    (8.0, 2.0, 62, 0.74), (10.0, 1.0, 63, 0.76), (11.0, 1.0, 67, 0.78),
    (12.0, 3.0, 63, 0.74), (15.0, 1.0, 60, 0.68),
    (16.0, 2.0, 65, 0.78), (18.0, 1.5, 67, 0.80), (19.5, 0.5, 68, 0.74),
    (20.0, 2.5, 67, 0.76), (22.5, 1.5, 63, 0.70),
    (24.0, 2.0, 62, 0.76), (26.0, 1.0, 65, 0.74), (27.0, 1.0, 63, 0.72),
    (28.0, 3.0, 60, 0.76),
]

def rhodes_note(midi, dur_s, vel=0.75):
    nn = int(round((dur_s + 0.55) * SR))
    tn = np.arange(nn) / SR
    f0 = hz(midi)
    env = np.minimum(1.0, tn / 0.018) * np.exp(-tn / max(0.35, dur_s * 0.95))
    tine = np.sin(2.0 * np.pi * f0 * 3.0 * tn) * np.exp(-tn / 0.11) * 0.16
    body = (
        np.sin(2.0 * np.pi * f0 * tn) * 0.68
        + np.sin(2.0 * np.pi * 2.0 * f0 * tn) * 0.26 * np.exp(-tn / 0.48)
        + np.sin(2.0 * np.pi * 4.0 * f0 * tn) * 0.10 * np.exp(-tn / 0.22)
        + np.sin(2.0 * np.pi * 5.0 * f0 * tn) * 0.05 * np.exp(-tn / 0.16)
    )
    y = (body + tine) * env * vel * 0.54
    return bw("low", 4600.0, y, 2)

melody_bus = np.zeros((N, 2))
for start_b, end_b in [(4, 10), (12, 18), (22, 28)]:
    for bt, dur_b, m, vel in melody_8bar:
        t_ev = tb(start_b) + bt * BEAT
        if t_ev < tb(end_b):
            y_m = rhodes_note(m, dur_b * BEAT, vel=vel)
            put(melody_bus, pan2(y_m, 0.24), t_ev)
melody_bus = soft_reverb(bw("high", 180.0, melody_bus, 2), rt60=2.3, wet=0.32, lp_hz=6800.0, seed_off=83)

# ==============================================================================
# SKILL 3: Reverb-Freeze Overdub Size-Sweep Riser (cinematic-synth-nDBXNe8JKgI)
# ==============================================================================
FR = R["freezeRiser"]
riser_bus = np.zeros((N, 2))

def build_freeze_size_riser(src_seg, size_start=1.0, size_end=0.36, fb=0.94):
    L = len(src_seg)
    taps_ms_L = [29.3, 37.1, 43.7, 53.9]
    taps_ms_R = [31.7, 41.3, 47.9, 59.3]
    max_d = int(0.075 * SR)
    bufL = [np.zeros(max_d) for _ in range(4)]
    bufR = [np.zeros(max_d) for _ in range(4)]
    w_idx = 0

    u = np.linspace(0.0, 1.0, L)
    size_curve = size_start * ((size_end / size_start) ** (u ** 1.15))

    out = np.zeros((L, 2))
    ov_env = np.minimum(1.0, u / 0.12) * np.maximum(0.0, 1.0 - np.maximum(0.0, (u - 0.86) / 0.14))
    src_in = src_seg * ov_env[:, None]

    B = 64
    for s0 in range(0, L, B):
        s1 = min(s0 + B, L)
        bn = s1 - s0
        idx_w = (w_idx + np.arange(bn)) % max_d
        sz = size_curve[s0:s1]

        accL = np.zeros(bn)
        accR = np.zeros(bn)
        for ti in range(4):
            dL = (taps_ms_L[ti] * 0.001 * SR) * sz
            dR = (taps_ms_R[ti] * 0.001 * SR) * sz
            rL = (w_idx + np.arange(bn) - dL) % max_d
            rR = (w_idx + np.arange(bn) - dR) % max_d
            i0L = np.floor(rL).astype(np.int64)
            fL = rL - i0L
            i1L = (i0L + 1) % max_d
            valL = bufL[ti][i0L] * (1.0 - fL) + bufL[ti][i1L] * fL

            i0R = np.floor(rR).astype(np.int64)
            fR = rR - i0R
            i1R = (i0R + 1) % max_d
            valR = bufR[ti][i0R] * (1.0 - fR) + bufR[ti][i1R] * fR

            bufL[ti][idx_w] = np.tanh(valL * fb + src_in[s0:s1, 0] * 0.55)
            bufR[ti][idx_w] = np.tanh(valR * fb + src_in[s0:s1, 1] * 0.55)
            accL += valL * 0.25
            accR += valR * 0.25

        out[s0:s1, 0] = accL
        out[s0:s1, 1] = accR
        w_idx = (w_idx + bn) % max_d

    # Post-reverb automated filter sweep (vectorized per block with lfilter state)
    lp_f = FR["postFilterStartHz"] * ((FR["postFilterEndHz"] / FR["postFilterStartHz"]) ** u)
    zi_r = np.zeros((1, 2))
    shaped = np.empty_like(out)
    for s0 in range(0, L, B):
        s1 = min(s0 + B, L)
        a = np.exp(-2.0 * np.pi * float(lp_f[s0]) / SR)
        shaped[s0:s1], zi_r = lfilter([1.0 - a], [1.0, -a], out[s0:s1], axis=0, zi=zi_r)

    swell = (0.20 + 0.80 * (u ** 1.35)) * np.minimum(1.0, u / 0.08) * np.minimum(1.0, (1.0 - u) / 0.03)
    shaped = bw("high", 200.0, shaped, 2) * swell[:, None]
    return shaped

riser_peaks = []
for ev in FR["events"]:
    i0 = int(tb(ev["startBar"]) * SR)
    i1 = int(tb(ev["endBar"]) * SR)
    src_seg = looper_bus[i0:i1].copy() + pad_bed[i0:i1] * 0.5
    sn_inj = snare_md * 0.65
    L_inj = min(len(sn_inj), len(src_seg))
    src_seg[:L_inj] += sn_inj[:L_inj]
    r_wav = build_freeze_size_riser(src_seg, size_start=ev["sizeStart"], size_end=ev["sizeEnd"], fb=FR["overdubFeedback"])
    riser_bus[i0:i1] += r_wav * ev["gain"]
    riser_peaks.append(round(db(r_wav * ev["gain"]), 1))
info["riser_rms_db"] = riser_peaks

# ==============================================================================
# MASTER SUM, MONO LOWS < 120 Hz, SAFETY LIMITER & LUFS TARGETING
# ==============================================================================
L = R["levels"]
mix = (
    looper_bus * L["looper"]
    + pad_bed * L["padBed"]
    + melody_bus * L["melody"]
    + bass_bus * L["bass"]
    + kick_bus * L["kick"]
    + snare_bus * L["fmSnare"]
    + riser_bus * L["riser"]
)

Mm = R["master"]
Mn, Sd = ms(mix)
Sd = bw("high", Mm["monoLowHz"], Sd, 4)
mix = from_ms(Mn, Sd)

mix -= mix.mean(0)
fo_start = int(tb(NB - 0.8) * SR)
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

res = metrics.compute(mix, {"limiter_gr_db": gr_max}, R.get("category", "pad"), False, tb(NB), start_body_s=0.0, f_low=hz(36), bar_s=BAR)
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
