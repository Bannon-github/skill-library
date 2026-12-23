#!/usr/bin/env python3
"""Morning inspiration 2026-12-23 — Clear Horizon (F major, 96 BPM)."""
import json, os, sys
import numpy as np
import scipy.signal as sg
from scipy.signal import lfilter
import soundfile as sf
import pyloudnorm as pyln

LAB = os.environ.get("LAB", "/workspace/skill-library/sample-lab")
sys.path.insert(0, LAB + "/engine")
import metrics, dsp

SR = 48000
R = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
BPM = R["bpm"]
NB = R["bars"]
BEAT = 60.0 / BPM
BAR = BEAT * 4
T = NB * BAR + R["tailSec"]
N = int(round(T * SR))
t = np.arange(N) / SR
tb = lambda b: b * BAR
hz = lambda m: 440.0 * (2.0 ** ((m - 69.0) / 12.0))
rng = np.random.default_rng(20261223)
info = {}

def bw(k, f, x, o=2):
    f = np.clip(f, 10.0, SR * 0.45)
    return sg.sosfilt(sg.butter(o, f, k, fs=SR, output="sos"), x, axis=0)

def pan2(x, p):
    return np.stack([x * np.cos((p + 1) * np.pi / 4), x * np.sin((p + 1) * np.pi / 4)], 1) * np.sqrt(2)

def put(buf, y, s, g=1.0):
    i = int(round(s * SR)); j = 0
    if i < 0:
        j = -i; i = 0
    L = min(len(y) - j, len(buf) - i)
    if L > 0:
        buf[i:i+L] += y[j:j+L] * g

nm = lambda x: x / (np.max(np.abs(x)) + 1e-9)
db = lambda x: float(20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12))

def sm(x, ms):
    a = np.exp(-1.0 / (ms / 1000.0 * SR))
    return lfilter([1 - a], [1, -a], x, axis=0)

def ms(x):
    return 0.5 * (x[:, 0] + x[:, 1]), 0.5 * (x[:, 0] - x[:, 1])

def from_ms(m, s):
    return np.stack([m + s, m - s], 1)

def biquad(x, f0, q, gdb, kind="peak"):
    A = 10.0 ** (gdb / 40.0)
    w0 = 2 * np.pi * f0 / SR
    cw = np.cos(w0); al = np.sin(w0) / (2 * q); sq = 2 * np.sqrt(A) * al
    if kind == "peak":
        b = [1 + al * A, -2 * cw, 1 - al * A]
        a = [1 + al / A, -2 * cw, 1 - al / A]
    elif kind == "highshelf":
        b = [A * ((A + 1) + (A - 1) * cw + sq), -2 * A * ((A - 1) + (A + 1) * cw), A * ((A + 1) + (A - 1) * cw - sq)]
        a = [(A + 1) - (A - 1) * cw + sq, 2 * ((A - 1) - (A + 1) * cw), (A + 1) - (A - 1) * cw - sq]
    else:
        b = [A * ((A + 1) - (A - 1) * cw + sq), 2 * A * ((A - 1) - (A + 1) * cw), A * ((A + 1) - (A - 1) * cw - sq)]
        a = [(A + 1) + (A - 1) * cw + sq, -2 * ((A - 1) + (A + 1) * cw), (A + 1) + (A - 1) * cw - sq]
    b = np.array(b); a = np.array(a)
    return lfilter(b / a[0], a / a[0], x, axis=0)

def fdn_verb(x, rt60, seed, damp=9500.0, hp=220.0):
    r = np.random.default_rng(seed)
    n_len = len(x)
    ir_len = min(int((rt60 * 1.45 + 0.2) * SR), SR * 5)
    tt = np.arange(ir_len) / SR
    env = np.exp(-6.907755 * tt / max(rt60, 0.05))
    onset = np.minimum(tt / 0.018, 1.0) ** 2
    ir = r.standard_normal((ir_len, 2)) * (env * onset)[:, None]
    ir = bw("low", damp, bw("high", hp, ir, 2), 2)
    ir /= (np.sqrt(np.mean(ir ** 2)) * np.sqrt(ir_len) + 1e-9)
    return np.stack([sg.fftconvolve(x[:, ch], ir[:, ch], mode="full")[:n_len] for ch in range(2)], 1)

def ping_pong(x, delay_s, fb=0.38, damp=6800.0):
    d = int(round(delay_s * SR))
    out = np.zeros_like(x)
    for tap in range(1, 7):
        g = fb ** tap; off = tap * d
        if g < 0.01 or off >= len(x):
            break
        sh = np.zeros_like(x)
        if tap % 2 == 1:
            sh[off:, 0] = x[:-off, 1] * g
            sh[off:, 1] = x[:-off, 0] * g * 0.65
        else:
            sh[off:, 0] = x[:-off, 0] * g * 0.65
            sh[off:, 1] = x[:-off, 1] * g
        out += bw("low", damp, sh, 1)
    return out

CHORD_SEQ = [
    0, 1,             # Intro (0-3): Fmaj9 -> Cadd9/E
    0, 1, 2, 3,       # Groove A (4-11)
    0, 1,             # Lift (12-15)
    2, 3,             # Breakdown (16-19)
    0, 1, 2, 3,       # Chorus A (20-27)
    0, 1,             # Chorus Peak (28-31)
    3, 0              # Outro (32-35): Bbmaj9 -> Fmaj9 home resolution
]
chord_at = lambda b: R["chords8"][CHORD_SEQ[min(b // 2, len(CHORD_SEQ) - 1)]]

def saw(ph, nh=18):
    out = np.zeros_like(ph)
    for k in range(1, nh + 1):
        out += np.sin(k * ph) / k
    return out * (2.0 / np.pi)

def tri(ph):
    out = np.zeros_like(ph)
    for k in range(5):
        m = 2 * k + 1
        out += ((-1) ** k) * np.sin(m * ph) / (m * m)
    return out * (8.0 / (np.pi ** 2))

def env_ar(n_seg, att, rel, curve=1.4):
    ts = np.arange(n_seg) / SR
    return (np.clip(ts / att, 0, 1) ** curve) * (np.clip((n_seg / SR - ts) / rel, 0, 1) ** 1.3)

# ---------------- 1. OPEN-VOICED PAD (harmony-chords-voicing-and-slow-motion) ----------------
pad = np.zeros((N, 2))
shimmer_src = np.zeros((N, 2))
PDET = [-10, -5, 0, 5, 10]
PPAN = [-0.82, -0.40, 0.0, 0.40, 0.82]

# Cache rendered chord pads by (chord_idx, is_last) so we only render 5 chord buffers instead of 18!
chord_cache = {}
def render_chord_pad(ch_idx, is_last):
    key = (ch_idx, is_last)
    if key in chord_cache:
        return chord_cache[key]
    ch = R["chords8"][ch_idx]
    dur = (2 * BAR + R["tailSec"] - 0.1) if is_last else (2 * BAR + 1.4)
    n_seg = int(dur * SR)
    ts = np.arange(n_seg) / SR
    seg = np.zeros((n_seg, 2))
    sh_seg = np.zeros((n_seg, 2))
    for idx, note in enumerate(ch["notes"]):
        f0 = hz(note)
        cut = float(np.clip(5.4 * f0, 4400.0, 9000.0))
        for dc, pv in zip(PDET, PPAN):
            fv = f0 * 2 ** (dc / 1200.0)
            ph = 2 * np.pi * fv * ts + (note * 0.67 + dc * 0.41)
            osc = 0.60 * saw(ph, 18) + 0.40 * tri(ph)
            osc = bw("low", cut, osc, 2)
            seg += pan2(osc, pv) / (len(ch["notes"]) * 5)
        if idx >= 1:
            f_oct = hz(note + 12)
            ph_o = 2 * np.pi * f_oct * ts + note * 1.13
            sh_osc = 0.65 * tri(ph_o) + 0.35 * np.sin(ph_o)
            sh_seg += pan2(sh_osc, (-0.55 + 0.36 * (idx - 1))) / 4.0
    chord_cache[key] = (seg, sh_seg, n_seg)
    return chord_cache[key]

for b0 in range(0, NB, 2):
    ch_idx = CHORD_SEQ[min(b0 // 2, len(CHORD_SEQ) - 1)]
    is_last = (b0 == NB - 2)
    seg, sh_seg, n_seg = render_chord_pad(ch_idx, is_last)
    att = 0.85 if b0 > 0 else 0.45
    rel = 2.2 if is_last else 1.4
    env = env_ar(n_seg, att, rel, 1.1 if b0 == 0 else 1.3)
    sec_gain = 0.88 if b0 < 4 else (1.06 if 16 <= b0 < 20 else (1.12 if 20 <= b0 < 32 else 0.94))
    put(pad, seg * (env * sec_gain)[:, None], tb(b0), 1.0)
    put(shimmer_src, sh_seg * (env * sec_gain)[:, None], tb(b0), 1.0)

pad = bw("high", 160.0, pad, 2)
exc = np.tanh(1.8 * nm(bw("high", 2800.0, pad, 3)))
exc *= np.sqrt(np.mean(pad ** 2)) / (np.sqrt(np.mean(exc ** 2)) + 1e-12)
pad = pad + exc * 0.22
penv = sm(np.abs(pad.mean(1)), 140)
airn = np.stack([rng.standard_normal(N), rng.standard_normal(N)], 1)
airn = bw("low", 14000.0, bw("high", 7500.0, airn, 3), 2)
airn = airn / (np.sqrt(np.mean(airn ** 2)) + 1e-12) * (penv / (penv.max() + 1e-12))[:, None]
airn *= np.sqrt(np.mean(pad ** 2)) * 0.055
pad = pad + airn
pad = pad + 0.36 * fdn_verb(pad, 3.0, 17, damp=12500.0, hp=220.0)
pad = nm(pad) * R["levels"]["pad"]

# ---------------- 2. SHIMMER REVERB LAYER (reverb-delay-space-and-shimmer) ----------------
shimmer = fdn_verb(shimmer_src, 3.8, 29, damp=13000.0, hp=340.0)
shimmer = bw("high", 340.0, shimmer, 2)
sh_env = np.full(N, 0.72)
for b in range(16, 20):
    sh_env[int(tb(b) * SR):int(tb(b + 1) * SR)] = 1.18
for b in range(20, 32):
    sh_env[int(tb(b) * SR):int(tb(b + 1) * SR)] = 1.00
sh_env = sm(sh_env, 300)
shimmer = nm(shimmer) * sh_env[:, None] * R["levels"]["shimmer"]

# ---------------- 3. KARPLUS-STRONG PLUCKS (physical-modeling-plucks-strings-resonators) ----------------
ks_cache = {}
def ks_pluck(midi, dur, brightness=0.66, damp=0.9964, variant=0):
    key = (midi, round(dur, 2), variant)
    if key in ks_cache:
        return ks_cache[key]
    r = np.random.default_rng(10000 + midi * 17 + variant)
    f0 = hz(midi)
    P_exact = SR / f0
    P = int(np.floor(P_exact))
    frac = P_exact - P
    n_out = int(dur * SR)
    exc_len = P + 4
    exc = r.standard_normal(exc_len)
    exc = bw("low", min(3200.0, f0 * 5.5), bw("high", 180.0, exc, 1), 2)
    win = np.maximum(0.0, np.sin(np.pi * np.arange(exc_len) / max(exc_len - 1, 1))) ** 1.5
    exc = exc * win
    exc /= (np.max(np.abs(exc)) + 1e-9)

    buf = np.zeros(n_out + P + 4, dtype=np.float64)
    buf[:exc_len] = exc
    b0 = brightness; b1 = 1.0 - brightness
    idx = exc_len
    while idx < n_out + P + 2:
        step = min(P - 2, n_out + P + 2 - idx)
        if step <= 0:
            break
        src1 = buf[idx - P : idx - P + step]
        src2 = buf[idx - P - 1 : idx - P - 1 + step]
        delayed = (1.0 - frac) * src1 + frac * src2
        delayed_prev = (1.0 - frac) * buf[idx - P - 1 : idx - P - 1 + step] + frac * buf[idx - P - 2 : idx - P - 2 + step]
        buf[idx : idx + step] = damp * (b0 * delayed + b1 * delayed_prev)
        idx += step

    y = buf[exc_len : exc_len + n_out]
    ts = np.arange(n_out) / SR
    att = np.clip(ts / 0.026, 0, 1) ** 1.6
    rel = np.clip((dur - ts) / 0.08, 0, 1)
    y = bw("low", 3600.0, bw("high", 190.0, y, 2), 2)
    out = nm(y * att * rel)
    ks_cache[key] = out
    return out

pluck = np.zeros((N, 2))
p_seed = 0
for b in range(4, 36):
    ch = chord_at(b)
    arp = ch["arp"]
    in_breakdown = (16 <= b < 20)
    in_outro = (b >= 32)
    steps = [0, 2, 4, 6] if (in_breakdown or in_outro) else list(range(8))
    for k in steps:
        if b == 35 and k >= 4:
            continue
        midi = arp[k]
        if 20 <= b < 32 and k in (3, 7):
            midi += 12
        dur = 1.65 if (in_breakdown or in_outro) else 1.05
        y = ks_pluck(midi, dur, brightness=0.66, damp=0.9964, variant=p_seed % 3)
        p_seed += 1
        pan_pos = -0.52 + 0.15 * (k % 8)
        vel = 0.78 if in_breakdown else (0.72 if in_outro else (1.0 if k % 2 == 0 else 0.76))
        put(pluck, pan2(y, pan_pos), tb(b) + k * 0.5 * BEAT, vel)

pluck = pluck + 0.34 * ping_pong(pluck, 0.75 * BEAT, fb=0.40, damp=6000.0)
pluck = pluck + 0.24 * fdn_verb(pluck, 2.8, 43, damp=10000.0, hp=260.0)
pluck = nm(pluck) * R["levels"]["pluck"]

# ---------------- 4. SINGING FIXED-PITCH LEAD MELODY ----------------
def synth_lead(midi, dur):
    n = int((dur + 0.35) * SR)
    ts = np.arange(n) / SR
    f0 = hz(midi)
    ph = 2 * np.pi * f0 * ts
    y = (
        1.00 * np.sin(ph)
        + 0.40 * np.sin(2 * ph + 0.2)
        + 0.20 * np.sin(3 * ph + 0.4)
        + 0.10 * np.sin(4 * ph)
        + 0.05 * np.sin(5 * ph)
    )
    att = np.clip(ts / 0.038, 0, 1) ** 1.5
    dec = 0.65 + 0.35 * np.exp(-ts / 0.45)
    rel = np.clip((dur + 0.35 - ts) / 0.32, 0, 1) ** 1.5
    y = bw("low", 6800.0, bw("high", 260.0, y * att * dec * rel, 2), 2)
    return nm(y)

lead = np.zeros((N, 2))
mel_events = [
    (12, 0.0, 69, 1.5, 0.85), (12, 1.5, 72, 0.5, 0.82), (12, 2.0, 74, 1.5, 0.90), (12, 3.5, 72, 0.5, 0.82),
    (13, 0.0, 69, 2.0, 0.88), (13, 2.0, 67, 2.0, 0.84),
    (14, 0.0, 72, 1.5, 0.90), (14, 1.5, 74, 0.5, 0.86), (14, 2.0, 76, 1.5, 0.94), (14, 3.5, 79, 0.5, 0.92),
    (15, 0.0, 76, 2.5, 0.94), (15, 2.5, 74, 1.5, 0.88),

    (20, 0.0, 77, 1.5, 0.96), (20, 1.5, 76, 0.5, 0.88), (20, 2.0, 72, 1.5, 0.92), (20, 3.5, 74, 0.5, 0.86),
    (21, 0.0, 76, 2.0, 0.94), (21, 2.0, 72, 1.5, 0.88), (21, 3.5, 74, 0.5, 0.86),
    (22, 0.0, 79, 1.5, 1.00), (22, 1.5, 76, 0.5, 0.90), (22, 2.0, 74, 2.0, 0.92),
    (23, 0.0, 72, 2.0, 0.88), (23, 2.0, 74, 1.0, 0.88), (23, 3.0, 76, 1.0, 0.92),
    (24, 0.0, 81, 1.5, 1.00), (24, 1.5, 79, 0.5, 0.92), (24, 2.0, 77, 1.5, 0.96), (24, 3.5, 76, 0.5, 0.88),
    (25, 0.0, 74, 2.0, 0.92), (25, 2.0, 72, 2.0, 0.88),
    (26, 0.0, 74, 1.5, 0.92), (26, 1.5, 77, 0.5, 0.92), (26, 2.0, 79, 1.5, 0.96), (26, 3.5, 77, 0.5, 0.90),
    (27, 0.0, 76, 2.0, 0.94), (27, 2.0, 79, 2.0, 0.98),

    (28, 0.0, 81, 1.5, 1.00), (28, 1.5, 84, 0.5, 0.96), (28, 2.0, 81, 1.5, 0.96), (28, 3.5, 79, 0.5, 0.90),
    (29, 0.0, 77, 2.0, 0.95), (29, 2.0, 76, 2.0, 0.92),
    (30, 0.0, 79, 1.5, 0.96), (30, 1.5, 76, 0.5, 0.88), (30, 2.0, 74, 2.0, 0.90),
    (31, 0.0, 72, 2.0, 0.88), (31, 2.0, 74, 1.0, 0.86), (31, 3.0, 76, 1.0, 0.88),

    (32, 0.0, 74, 2.0, 0.78), (32, 2.0, 72, 2.0, 0.74),
    (34, 0.0, 77, 3.0, 0.72),
]

for b, bt, midi, d_bt, vel in mel_events:
    y = synth_lead(midi, d_bt * BEAT)
    put(lead, pan2(y, 0.08), tb(b) + bt * BEAT, vel)

lead = lead + 0.30 * ping_pong(lead, 0.75 * BEAT, fb=0.35, damp=6200.0)
lead = lead + 0.32 * fdn_verb(lead, 3.0, 59, damp=10500.0, hp=260.0)
lead = nm(lead) * R["levels"]["lead"]

# ---------------- 5. WARM ORGANIC BASS ----------------
def synth_bass(midi, dur):
    n = int(dur * SR)
    ts = np.arange(n) / SR
    f0 = hz(midi)
    sub = np.sin(2 * np.pi * f0 * ts)
    top = bw("low", 720.0, saw(2 * np.pi * f0 * ts, 12), 2) * 0.42
    att = np.clip(ts / 0.010, 0, 1)
    dec = 0.55 + 0.45 * np.exp(-ts / 0.30)
    rel = np.clip((dur - ts) / 0.03, 0, 1)
    return (sub + top) * att * dec * rel

bass = np.zeros(N)
for b in list(range(4, 16)) + list(range(20, 34)):
    ch = chord_at(b)
    if b >= 32:
        put(bass, synth_bass(ch["bass"] + (12 if ch["bass"] < 36 else 0), 3.8 * BEAT), tb(b), 0.72)
        continue
    pat = [(0.0, 0, 1.4, 1.0), (1.5, 12, 0.48, 0.78), (2.0, 0, 1.4, 0.96), (3.5, 12, 0.48, 0.80)]
    for bt, oct_add, d_bt, vel in pat:
        m = ch["bass"] + oct_add
        if m < 36:
            m += 12
        put(bass, synth_bass(m, d_bt * BEAT), tb(b) + bt * BEAT, vel)

bass = bw("high", 32.0, bass, 2)
bass_st = nm(np.stack([bass, bass], 1)) * R["levels"]["bass"]

# ---------------- 6. WARM CLICK-FREE DRUMS & PER-ELEMENT SIDECHAIN ----------------
def synth_kick():
    n = int(0.42 * SR); ts = np.arange(n) / SR
    f = 48.0 + 72.0 * np.exp(-ts / 0.032)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-ts / 0.17)
    thump = bw("band", [700.0, 2100.0], np.sin(2 * np.pi * 160 * ts) * np.exp(-ts / 0.020), 2) * 0.20
    k = (body + thump) * np.clip(ts / 0.007, 0, 1)
    k = np.tanh(k * 1.1)
    k = bw("low", 2500.0, bw("high", 30.0, k, 2), 3)
    return np.stack([k, k], 1)

def synth_snare():
    n = int(0.36 * SR); ts = np.arange(n) / SR
    f = 185.0 + 55.0 * np.exp(-ts / 0.026)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-ts / 0.085)
    nz = np.stack([rng.standard_normal(n), rng.standard_normal(n)], 1)
    nz = bw("low", 3000.0, bw("high", 600.0, nz, 2), 2) * np.exp(-ts / 0.115)[:, None]
    att = np.clip(ts / 0.028, 0, 1)[:, None]
    s = (np.stack([body, body], 1) * 0.60 + nz * 0.42) * att
    return bw("low", 3400.0, bw("high", 150.0, s, 2), 2)

def synth_tom(f0, p):
    n = int(0.34 * SR); ts = np.arange(n) / SR
    f = f0 + 28.0 * np.exp(-ts / 0.032)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-ts / 0.11) * np.clip(ts / 0.008, 0, 1)
    return pan2(bw("low", 1600.0, y, 2), p)

KICK = nm(synth_kick())
SNARE = nm(synth_snare())
TOM_L = nm(synth_tom(130.8, -0.32))
TOM_M = nm(synth_tom(174.6, 0.28))

kick = np.zeros((N, 2)); dr = np.zeros((N, 2))
kick_times = []
for b in list(range(4, 16)) + list(range(20, 32)):
    k_beats = [0.0, 1.5, 2.0] if b % 2 == 0 else [0.0, 1.5, 2.0, 3.5]
    if b in (15, 31):
        k_beats = [0.0, 1.5]
    for kb in k_beats:
        put(kick, KICK, tb(b) + kb * BEAT, 1.0 if kb in (0.0, 2.0) else 0.86)
        kick_times.append(tb(b) + kb * BEAT)
    put(dr, SNARE, tb(b) + 1.0 * BEAT, 0.94)
    if b not in (15, 31):
        put(dr, SNARE, tb(b) + 3.0 * BEAT, 0.94)
    if b in (7, 11, 23, 27):
        put(dr, TOM_M, tb(b) + 3.25 * BEAT, 0.56)
        put(dr, TOM_L, tb(b) + 3.75 * BEAT, 0.62)

SC = R["sidechain"]
duck_bass = np.ones(N)
duck_mid = np.ones(N)
for kt in kick_times:
    i = int(kt * SR)
    nb_sc = int(0.45 * SR); ts_b = np.arange(nb_sc) / SR
    gb = 1.0 - SC["bassDepth"] * np.exp(-ts_b / SC["bassRelSec"]) * np.clip(ts_b / 0.004, 0, 1)
    jb = min(N, i + nb_sc); duck_bass[i:jb] = np.minimum(duck_bass[i:jb], gb[:jb - i])
    nm_sc = int(0.24 * SR); ts_m = np.arange(nm_sc) / SR
    gm = 1.0 - SC["midDepth"] * np.exp(-ts_m / SC["midRelSec"]) * np.clip(ts_m / 0.004, 0, 1)
    jm = min(N, i + nm_sc); duck_mid[i:jm] = np.minimum(duck_mid[i:jm], gm[:jm - i])

dr = dr + 0.18 * fdn_verb(dr, 1.5, 67, damp=7200.0)
kick = nm(kick) * R["levels"]["kick"]
dr = nm(dr) * R["levels"]["snare"]

# ---------------- 7. SMOOTH BAND-LIMITED AIR SWELL ----------------
sw = np.zeros((N, 2))
s0, s1 = tb(18), tb(20)
i0 = int(s0 * SR); n_sw = int(s1 * SR) - i0; ts_sw = np.arange(n_sw) / SR
nz = np.stack([rng.standard_normal(n_sw), rng.standard_normal(n_sw)], 1)
nz = bw("band", [900.0, 5200.0], nz, 2)
e_sw = (ts_sw / ts_sw[-1]) ** 2.2 * np.clip((ts_sw[-1] - ts_sw) / 0.05, 0, 1)
sw[i0:i0+n_sw] = nm(nz) * e_sw[:, None] * R["levels"]["swell"]

for name, arr in [("pad", pad), ("shimmer", shimmer), ("pluck", pluck), ("lead", lead), ("bass_st", bass_st), ("kick", kick), ("dr", dr), ("sw", sw)]:
    if not np.isfinite(arr).all():
        print(f"NON-FINITE STEM: {name}", file=sys.stderr)
        sys.exit(1)

# ---------------- 8. MIX & MASTER ----------------
musical = (pad + shimmer + pluck) * duck_mid[:, None] + bass_st * duck_bass[:, None]
mix = musical + lead + kick + dr + sw

Mm = R["master"]
mix = mix + Mm["verbMix"] * fdn_verb(mix, Mm["verbRt"], 907, damp=11500.0, hp=240.0)
mix = biquad(mix, Mm["airHz"], 0.707, Mm["airDb"], "highshelf")
mix = biquad(mix, Mm["lowHz"], 0.707, Mm["lowDb"], "lowshelf")
mix = biquad(mix, *Mm["presence"])
mix = np.tanh(Mm["drive"] * nm(mix)) / np.tanh(Mm["drive"])
mix = sg.sosfiltfilt(sg.butter(2, 22, "high", fs=SR, output="sos"), mix, axis=0)
Mn, Sd = ms(mix)
Sd = sg.sosfiltfilt(sg.butter(4, Mm["sideHp"], "high", fs=SR, output="sos"), Sd)
mix = from_ms(Mn, Sd)
mix *= (np.clip(t / Mm["fadeInSec"], 0, 1) ** 2)[:, None]
mix *= (np.clip((T - 0.3 - t) / Mm["fadeOutSec"], 0, 1) ** 2)[:, None]
mix -= mix.mean(0)

if not np.isfinite(mix).all():
    print("NON-FINITE PRE-LIMITER MIX", file=sys.stderr)
    sys.exit(1)

meter = pyln.Meter(SR); gr_max = 0.0
for _ in range(6):
    cur_lufs = meter.integrated_loudness(mix)
    mix *= 10 ** ((Mm["targetLufs"] - cur_lufs) / 20)
    tp = np.maximum(dsp.true_peak_env(mix[:, 0]), dsp.true_peak_env(mix[:, 1]))
    ceil = 10 ** (Mm["tpCeil"] / 20); la = int(0.005 * SR)
    g0_ = np.minimum(1, ceil / np.maximum(tp, 1e-9))
    gg = np.minimum.reduce([np.roll(g0_, k) for k in range(-la, la + 1, 24)])
    gg = np.minimum(sg.filtfilt(np.ones(la) / la, [1], gg), 1)
    gr_max = max(gr_max, -20 * np.log10(max(float(gg.min()), 1e-9)))
    mix *= gg[:, None]
    if abs(meter.integrated_loudness(mix) - Mm["targetLufs"]) < 0.25:
        break

mix -= mix.mean(0)
mix[-int(0.05 * SR):] = 0
mix[:int(0.002 * SR)] = 0
sf.write(OUT, mix.astype(np.float32), SR, subtype="PCM_24")

res = metrics.compute(mix, {"limiter_gr_db": gr_max}, R.get("category", "pad"), False, tb(NB), start_body_s=0.0, f_low=hz(36), bar_s=BAR)
res["lengthSec"] = round(T, 2)
res["lufs"] = round(meter.integrated_loudness(mix), 2)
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
    return float(np.median((P_ * f_[:, None]).sum(0) / (P_.sum(0) + 1e-12)))

blocks = [s["b"] for s in R["sections"]]
sx = lambda b0, b1: mix[int(tb(b0) * SR):int(min(tb(b1), T) * SR)]
info["section_peaks_dbfs"] = [round(float(20 * np.log10(np.max(np.abs(sx(a, b))) + 1e-12)), 1) for a, b in blocks]
res["checks"] = {
    "click_scan_n": len(clicks),
    "click_scan_times_s": clicks[:20],
    "section_lufs": [round(meter.integrated_loudness(sx(a, b)), 1) for a, b in blocks],
    "section_centroid_hz": [round(cent(sx(a, b)), 1) for a, b in blocks],
    "info": info
}
open(OUT + ".stats.json", "w").write(json.dumps(res, indent=2) + "\n")
print(json.dumps(res))
