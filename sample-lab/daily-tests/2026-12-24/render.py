#!/usr/bin/env python3
"""Render 2026-12-24 — Warm Anchor (i5beLtKguRE + HyzuC0Ym9j8 + CrYj3TMIj3Q)."""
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
    a = np.exp(-1.0 / (ms_val / 1000.0 * SR))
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

def soft_reverb(x, rt60=2.2, wet=0.22, lp_hz=5500.0):
    """Fast deterministic FFT-convolved stereo reverb (no pitch wobble)."""
    ir_len = int(min(rt60 * 1.15, 3.0) * SR)
    tr = np.arange(ir_len) / SR
    decay = np.exp(-6.9078 * tr / max(rt60, 0.2))
    env = np.minimum(1.0, tr / 0.018) * decay
    r_rng = np.random.default_rng(R["seed"] + int(rt60 * 1000) + int(lp_hz))
    ir_l = bw("low", lp_hz, bw("high", 160.0, r_rng.standard_normal(ir_len) * env, 2), 2)
    ir_r = bw("low", lp_hz, bw("high", 160.0, r_rng.standard_normal(ir_len) * env, 2), 2)
    ir_l /= (np.sqrt(np.sum(ir_l ** 2)) + 1e-12)
    ir_r /= (np.sqrt(np.sum(ir_r ** 2)) + 1e-12)
    n = len(x)
    wl = sg.fftconvolve(x[:, 0], ir_l, mode="full")[:n]
    wr = sg.fftconvolve(x[:, 1], ir_r, mode="full")[:n]
    return x * (1.0 - wet) + np.stack([wl, wr], 1) * wet

# ==============================================================================
# SKILL 2 (HyzuC0Ym9j8): Analog Warmth (odd + even harmonics, LP ~8-10k, high-shelf restore)
# ==============================================================================
W = R["warmth"]

def warmth_stage(x, drive=None, bias=None, lp_hz=None, shelf_hz=None, shelf_db=0.0, mix=1.0):
    d = W["drive"] if drive is None else drive
    b = W["bias"] if bias is None else bias
    lp = W["lpHz"] if lp_hz is None else lp_hz
    sh = W["shelfHz"] if shelf_hz is None else shelf_hz
    t0 = np.tanh(d * b)
    slope = d * (1.0 - t0 * t0)
    sat = (np.tanh(d * (x + b)) - t0) / max(slope, 1e-6)
    sat = bw("high", 22.0, sat, 1)
    sat = bw("low", lp, sat, 2)
    if abs(shelf_db) > 1e-3:
        sat = biquad_shelf(sat, sh, shelf_db, high=True)
    return x * (1.0 - mix) + sat * mix

# Audit Skill 2 on 100 Hz sine
t_aud = np.arange(SR) / SR
sine100 = 0.35 * np.sin(2 * np.pi * 100.0 * t_aud)
warm100 = warmth_stage(sine100, shelf_db=0.0, mix=1.0)
X_in = np.abs(np.fft.rfft(sine100 * np.hanning(SR)))
X_out = np.abs(np.fft.rfft(warm100 * np.hanning(SR)))
h_in = 20 * np.log10(X_in[100] + 1e-12)
h1 = 20 * np.log10(X_out[100] + 1e-12)
h2 = 20 * np.log10(X_out[200] + 1e-12) - h1
h3 = 20 * np.log10(X_out[300] + 1e-12) - h1
h4 = 20 * np.log10(X_out[400] + 1e-12) - h1
info["warmth_audit"] = {
    "H1_delta_db": round(float(h1 - h_in), 2),
    "H2_even_rel_db": round(float(h2), 1),
    "H3_odd_rel_db": round(float(h3), 1),
    "H4_even_rel_db": round(float(h4), 1),
}

# ==============================================================================
# SKILL 1 (i5beLtKguRE): Classic FM House Bass (Lately Bass)
# ==============================================================================
FB = R["fmBass"]

def fm_lately_note(midi, dur_s, vel=0.8, fb_override=None):
    n = int(round((dur_s + 0.16) * SR))
    tn = np.arange(n) / SR
    f0 = hz(midi)
    vel_scale = FB["velMinScale"] + (FB["velMaxScale"] - FB["velMinScale"]) * np.clip(vel, 0.0, 1.0)
    fb = FB["op2Feedback"] if fb_override is None else fb_override

    atk = np.minimum(1.0, tn / 0.008)  # 8 ms smooth attack, zero click
    rel_start = dur_s
    rel = np.where(tn < rel_start, 1.0, np.exp(-(tn - rel_start) / 0.035))

    f4 = f0 * FB["op4Ratio"] * (2.0 ** (FB["op4DetuneCents"] / 1200.0))
    ph4 = 2 * np.pi * f4 * tn + (np.pi if FB["op4PhaseInvert"] else 0.0)
    half_sine = np.maximum(0.0, np.sin(ph4)) - (1.0 / np.pi)
    env4 = atk * np.exp(-tn / FB["op4DecaySec"]) * rel
    op4 = half_sine * env4 * (FB["op4Index"] * vel_scale)

    f3 = f0 * FB["op3Ratio"]
    ph3 = 2 * np.pi * f3 * tn + (np.pi if FB["op3PhaseInvert"] else 0.0) + op4
    env3 = atk * np.exp(-tn / FB["op3DecaySec"]) * rel
    op3 = np.sin(ph3) * env3 * (FB["op3Index"] * vel_scale)

    f2 = f0 * FB["op2Ratio"]
    env2 = atk * (FB["op2Sustain"] + (1.0 - FB["op2Sustain"]) * np.exp(-tn / FB["op2DecaySec"])) * rel
    base2 = 2 * np.pi * f2 * tn + op3
    fb_env = fb * env2
    s2 = np.sin(base2)
    s2 = np.sin(base2 + fb_env * s2)
    s2 = np.sin(base2 + fb_env * s2)
    op2 = s2 * env2 * (FB["op2Index"] * vel_scale)

    f1 = f0 * FB["op1Ratio"]
    env1 = atk * (0.28 + 0.72 * np.exp(-tn / max(dur_s * 0.85, 0.18))) * rel
    fade_n = min(int(0.014 * SR), n)
    env1[-fade_n:] *= np.linspace(1.0, 0.0, fade_n)
    y = np.sin(2 * np.pi * f1 * tn + op2) * env1
    return y

n_lo = fm_lately_note(50, 0.4, vel=0.25)
n_hi = fm_lately_note(50, 0.4, vel=0.95)
n_nofb = fm_lately_note(50, 0.4, vel=0.95, fb_override=0.0)
def spec_cent(y):
    P = np.abs(np.fft.rfft(y))**2
    f = np.fft.rfftfreq(len(y), 1/SR)
    return float((P * f).sum() / (P.sum() + 1e-12))
info["fm_bass_check"] = {
    "centroid_vel025_hz": round(spec_cent(n_lo), 1),
    "centroid_vel095_hz": round(spec_cent(n_hi), 1),
    "centroid_nofb_hz": round(spec_cent(n_nofb), 1),
}

# ==============================================================================
# DRUM GENERATORS (Tuned D1 kick, warm LP'd snare — zero hats/clicking textures)
# ==============================================================================
def make_kick():
    dur = 0.42
    n = int(dur * SR)
    tn = np.arange(n) / SR
    f_inst = 36.71 + 102.0 * np.exp(-tn / 0.022)
    ph = 2 * np.pi * np.cumsum(f_inst) / SR
    amp = np.minimum(1.0, tn / 0.004) * np.exp(-tn / 0.15)
    body = np.sin(ph) * amp
    punch = bw("low", 1400.0, np.sin(2 * np.pi * 175.0 * tn) * np.exp(-tn / 0.012), 2) * 0.22
    k = bw("low", 2200.0, bw("high", 28.0, body + punch, 2), 3)
    k[-int(0.015*SR):] *= np.linspace(1.0, 0.0, int(0.015*SR))
    return np.stack([k, k], 1)

def make_snare():
    dur = 0.32
    n = int(dur * SR)
    tn = np.arange(n) / SR
    f_b = 148.0 + 40.0 * np.exp(-tn / 0.018)
    body = np.sin(2 * np.pi * np.cumsum(f_b) / SR) * np.minimum(1.0, tn / 0.006) * np.exp(-tn / 0.070)
    nz = np.stack([rng.standard_normal(n), rng.standard_normal(n)], 1)
    nz = bwbp(320.0, 2500.0, nz, 3)
    nz_env = np.minimum(1.0, tn / 0.010) * np.exp(-tn / 0.105)
    sn = np.stack([body, body], 1) * 0.80 + nz * nz_env[:, None] * 0.62
    sn = np.tanh(sn * 1.15) / 1.15  # gentle crest control
    sn[-int(0.015*SR):] *= np.linspace(1.0, 0.0, int(0.015*SR))[:, None]
    return sn

kick_s = make_kick()
snare_s = make_snare()

# ==============================================================================
# 1) WARM ANALOG PAD (wide stereo mids, rich harmonic content + Skill 2 warmth & high-shelf air)
# ==============================================================================
chords = R["chords"]
def chord_at(bar):
    return chords[(bar // 2) % len(chords)]

pad_bus = np.zeros((N, 2))
for b in range(0, NB, 2):
    ch = chord_at(b)
    dur = 2 * BAR + 0.55
    n = int(round(dur * SR))
    tn = np.arange(n) / SR
    env = np.minimum(1.0, tn / 0.50) * np.minimum(1.0, np.maximum(0.0, (dur - tn) / 0.65))
    voice_l = np.zeros(n)
    voice_r = np.zeros(n)
    for idx, m in enumerate(ch["notes"]):
        f = hz(m)
        fl = f * (2.0 ** (-5.5 / 1200.0))
        fr = f * (2.0 ** (+5.5 / 1200.0))
        ph0 = 0.7 * idx
        # Richer warm harmonic series (up to 10th harmonic) so pad carries smooth analog air
        wl = sum((1.0 / (k ** 1.15)) * np.sin(2*np.pi*k*fl*tn + ph0) for k in range(1, 11))
        wr = sum((1.0 / (k ** 1.15)) * np.sin(2*np.pi*k*fr*tn + ph0 + 0.55) for k in range(1, 11))
        pan = -0.82 + 1.64 * (idx / max(len(ch["notes"]) - 1, 1))
        voice_l += wl * np.cos((pan + 1) * np.pi / 4)
        voice_r += wr * np.sin((pan + 1) * np.pi / 4)
    # Soft silky air bed (continuous stereo pink-filtered breath 2.5k-7.5k, zero clicks)
    air_l = bwbp(2200.0, 8200.0, rng.standard_normal(n), 2) * 0.11
    air_r = bwbp(2200.0, 8200.0, rng.standard_normal(n), 2) * 0.11
    v = np.stack([voice_l / len(ch["notes"]) + air_l, voice_r / len(ch["notes"]) + air_r], 1) * env[:, None]
    put(pad_bus, v, tb(b))

pad_dark = bw("low", 1800.0, pad_bus, 2)
pad_open = bw("low", 7200.0, pad_bus, 2)
bar_pos = t / BAR
open_env = np.interp(bar_pos, [0, 3.8, 4.2, 12, 16, 20, 26, 29.5, 32], [0.35, 0.65, 0.72, 0.85, 0.68, 1.0, 0.90, 0.25, 0.15])
pad_bus = pad_dark * (1.0 - open_env[:, None]) + pad_open * open_env[:, None]
pad_bus = bw("high", 210.0, pad_bus, 2)
# Skill 2: Analog Warmth + High-Shelf Restore on Pad
pad_bus = warmth_stage(pad_bus * 1.4, shelf_db=W["shelfDbPad"], mix=W["padMix"]) / 1.4
pad_bus = soft_reverb(pad_bus, rt60=2.4, wet=0.30, lp_hz=6800.0)

# ==============================================================================
# 2) KICK & SNARE BUSSES (drums enter at bar 4 = 10.91 s)
# ==============================================================================
kick_bus = np.zeros((N, 2))
snare_bus = np.zeros((N, 2))
for b in range(R["drumsIn"], NB - 2):
    if b in (16, 17):
        put(snare_bus, snare_s, tb(b) + 2.0 * BEAT, 0.65)
        continue
    for bt in [0.0, 1.0, 2.0, 3.0]:
        put(kick_bus, kick_s, tb(b) + bt * BEAT, 1.0)
    put(snare_bus, snare_s, tb(b) + 1.0 * BEAT, 1.0)
    put(snare_bus, snare_s, tb(b) + 3.0 * BEAT, 1.0)

# Apply Skill 2 warmth to snare, then smooth 2.7 kHz LP post-warmth so zero >4 kHz click spikes
snare_bus = warmth_stage(snare_bus * 1.25, shelf_db=W["shelfDbDrums"], mix=W["drumMix"]) / 1.25
snare_bus = bw("low", 2650.0, snare_bus, 3)
snare_bus = soft_reverb(snare_bus, rt60=1.2, wet=0.16, lp_hz=2600.0)

# ==============================================================================
# 3) LATELY BASS BUS (Skill 1)
# ==============================================================================
bass_mono = np.zeros(N)
bass_pat_a = [
    (0.0, 0.75, 0, 0.90),
    (1.0, 0.50, 0, 0.45),
    (1.75, 0.75, 7, 0.78),
    (2.5, 0.50, 5, 0.55),
    (3.0, 0.75, 0, 0.85),
]
bass_pat_peak = [
    (0.0, 0.75, 0, 0.98),
    (0.75, 0.50, 12, 0.72),
    (1.5, 0.50, 7, 0.82),
    (2.0, 0.75, 0, 0.95),
    (2.75, 0.50, 5, 0.65),
    (3.25, 0.65, 3, 0.80),
]
for b in range(R["drumsIn"], NB):
    ch = chord_at(b)
    root = ch["root"] + 12
    if b in (16, 17):
        put(bass_mono, fm_lately_note(root, 1.8 * BEAT, vel=0.35), tb(b))
        put(bass_mono, fm_lately_note(root, 1.8 * BEAT, vel=0.30), tb(b) + 2.0 * BEAT)
    elif b >= NB - 2:
        if b == NB - 2:
            put(bass_mono, fm_lately_note(root, 3.5 * BEAT, vel=0.35), tb(b))
    else:
        pat = bass_pat_peak if 20 <= b < 26 else bass_pat_a
        for bt, dur_b, semi, vel in pat:
            note_m = root + semi
            if note_m > 55:
                note_m -= 12
            put(bass_mono, fm_lately_note(note_m, dur_b * BEAT, vel=vel), tb(b) + bt * BEAT)

bass_sub = bw("low", FB["subCrossoverHz"], bass_mono, 4)
bass_mid = bw("high", FB["subCrossoverHz"], bass_mono, 4)
bass_mid = warmth_stage(bass_mid * 1.5, shelf_db=0.0, mix=W["bassMidMix"]) / 1.5
bass_mid = bw("low", FB["lpHz"], bass_mid, 3)  # post-warmth LP prevents >4 kHz transient clicks
bass_bus = np.stack([bass_sub + bass_mid, bass_sub + bass_mid], 1)

# ==============================================================================
# SKILL 3 (CrYj3TMIj3Q): Three-Mode Master Meter Calibration (Peak, EBU R128 ML, VU)
# ==============================================================================
MC = R["meterCal"]

# Mode 1: Peak Standard — anchor kick at -6.0 dBFS
kick_pk = float(np.max(np.abs(kick_bus)) + 1e-12)
g_kick = (10.0 ** (MC["kickPeakDbfs"] / 20.0)) / kick_pk
kick_bus *= g_kick
kick_pk_after = float(20 * np.log10(np.max(np.abs(kick_bus)) + 1e-12))

# Mode 2: EBU R128 Momentary Loudness (400 ms K-weighted)
i0_g, i1_g = int(tb(4) * SR), int(tb(12) * SR)
def k_weight(x):
    y = biquad_shelf(x, 1681.0, 4.0, high=True)
    return bw("high", 38.0, y, 2)

def max_momentary_lufs(x_seg):
    kw = k_weight(x_seg)
    p = np.sum(kw ** 2, axis=1)
    win = int(0.400 * SR)
    cs = np.concatenate([[0.0], np.cumsum(p)])
    m = (cs[win:] - cs[:-win]) / win
    return float(-0.691 + 10.0 * np.log10(np.max(m) + 1e-12))

kick_ml = max_momentary_lufs(kick_bus[i0_g:i1_g])
snare_ml_raw = max_momentary_lufs(snare_bus[i0_g:i1_g])
g_snare_match = 10.0 ** ((kick_ml - snare_ml_raw) / 20.0)
g_snare_final = g_snare_match * (10.0 ** (MC["snareMlOffsetDb"] / 20.0))
snare_bus *= g_snare_final
snare_ml_after = max_momentary_lufs(snare_bus[i0_g:i1_g])

# Mode 3: VU Standard (300 ms ballistic) — kick = -3 VU, kick+bass = 0 VU
def max_vu_db(x_seg):
    mono = 0.5 * (x_seg[:, 0] + x_seg[:, 1])
    a = np.exp(-1.0 / (0.300 * SR))
    env = np.sqrt(lfilter([1 - a], [1, -a], mono ** 2) + 1e-12)
    return float(20 * np.log10(np.max(env) + 1e-12))

kick_vu_raw = max_vu_db(kick_bus[i0_g:i1_g])
vu_pregain_db = MC["kickVuTarget"] - kick_vu_raw

lo_g, hi_g = 0.05, 4.0
k_seg = kick_bus[i0_g:i1_g]
b_seg = bass_bus[i0_g:i1_g]
for _ in range(28):
    mid_g = 0.5 * (lo_g + hi_g)
    vu = max_vu_db(k_seg + mid_g * b_seg) + vu_pregain_db
    if vu < MC["kickPlusBassVuTarget"]:
        lo_g = mid_g
    else:
        hi_g = mid_g
g_bass_match = 0.5 * (lo_g + hi_g)
vu_matched = max_vu_db(k_seg + g_bass_match * b_seg) + vu_pregain_db
g_bass_final = g_bass_match * (10.0 ** (MC["bassEarTrimDb"] / 20.0))
bass_bus *= g_bass_final
vu_after_trim = max_vu_db(kick_bus[i0_g:i1_g] + bass_bus[i0_g:i1_g]) + vu_pregain_db

info["meter_cal"] = {
    "kick_peak_dbfs": round(kick_pk_after, 2),
    "kick_ml_lufs": round(kick_ml, 2),
    "snare_ml_after_lufs": round(snare_ml_after, 2),
    "snare_ear_trim_db": MC["snareMlOffsetDb"],
    "kick_vu_cal": round(kick_vu_raw + vu_pregain_db, 2),
    "kick_plus_bass_vu_matched": round(vu_matched, 2),
    "kick_plus_bass_vu_final": round(vu_after_trim, 2),
}

# Rhythm bus summed cleanly with soft glue (keeps calibrated ratios intact while controlling peaks)
rhythm_bus = (kick_bus + snare_bus + bass_bus) * MC["rhythmBusGain"]

# ==============================================================================
# WARM MID-REGISTER LEAD, STEADY ARP & CELLO COUNTERLINE
# ==============================================================================
def warm_ep_note(midi, dur_s, vel=0.75):
    n = int(round((dur_s + 0.55) * SR))
    tn = np.arange(n) / SR
    f = hz(midi)
    atk = np.minimum(1.0, tn / 0.015)
    rel = np.where(tn < dur_s, np.exp(-tn / 1.4), np.exp(-dur_s / 1.4) * np.exp(-(tn - dur_s) / 0.18))
    tine = 0.22 * vel * np.sin(2 * np.pi * (2.0 * f) * tn) * np.exp(-tn / 0.10)
    body = 0.76 * np.sin(2 * np.pi * f * tn + tine) + 0.18 * np.sin(2 * np.pi * (2.0 * f) * tn) * np.exp(-tn / 0.45) + 0.06 * np.sin(2 * np.pi * (3.0 * f) * tn) * np.exp(-tn / 0.25)
    y = body * atk * rel
    y[-int(0.02*SR):] *= np.linspace(1.0, 0.0, int(0.02*SR))
    return y

lead_bus = np.zeros((N, 2))
melody_8bar = [
    (0.0, 1.5, 69, 0.78), (1.5, 1.0, 67, 0.70), (2.5, 1.5, 65, 0.75),
    (4.0, 1.5, 64, 0.72), (5.5, 2.0, 62, 0.80),
    (8.0, 1.5, 65, 0.75), (9.5, 1.0, 67, 0.72), (10.5, 1.5, 69, 0.82),
    (12.0, 3.0, 65, 0.74),
    (16.0, 1.5, 69, 0.80), (17.5, 1.0, 67, 0.72), (18.5, 1.5, 65, 0.75),
    (20.0, 1.5, 60, 0.68), (21.5, 2.0, 62, 0.76),
    (24.0, 1.5, 64, 0.74), (25.5, 1.5, 67, 0.78), (27.0, 1.0, 64, 0.70),
    (28.0, 3.0, 62, 0.76),
]

for start_bar, max_bar in [(12, 16), (20, 26)]:
    for bt, dur_b, m, vel in melody_8bar:
        t_ev = tb(start_bar) + bt * BEAT
        if t_ev < tb(max_bar):
            y = warm_ep_note(m, dur_b * BEAT, vel=vel)
            put(lead_bus, pan2(y, 0.25), t_ev)

lead_bus = bw("high", 200.0, lead_bus, 2)
lead_bus = bw("low", 3600.0, lead_bus, 2)
lead_bus = soft_reverb(lead_bus, rt60=2.2, wet=0.30, lp_hz=4500.0)

arp_bus = np.zeros((N, 2))
for b in range(16, 26):
    ch = chord_at(b)
    notes = ch["notes"][1:4]
    for step in range(8):
        m = notes[step % len(notes)] + (12 if step in (3, 7) else 0)
        if m > 69: m -= 12
        y = warm_ep_note(m, 0.35 * BEAT, vel=0.52)
        pan = -0.58 if (step % 2 == 0) else 0.58
        put(arp_bus, pan2(y, pan), tb(b) + step * 0.5 * BEAT)
arp_bus = bw("high", 240.0, arp_bus, 2)
arp_bus = bw("low", 3200.0, arp_bus, 2)
arp_bus = soft_reverb(arp_bus, rt60=1.8, wet=0.30, lp_hz=4200.0)

cello_bus = np.zeros((N, 2))
for b in range(20, 26, 2):
    ch = chord_at(b)
    m = ch["notes"][1]
    dur = 2 * BAR + 0.25
    n = int(round(dur * SR))
    tn = np.arange(n) / SR
    f = hz(m)
    env = np.minimum(1.0, tn / 0.35) * np.minimum(1.0, np.maximum(0.0, (dur - tn) / 0.45))
    sig = sum((1.0 / k) * np.sin(2 * np.pi * k * f * tn) for k in range(1, 7))
    sig = bw("low", 1250.0, sig * env, 2)
    put(cello_bus, pan2(sig * 0.45, -0.35), tb(b))
cello_bus = bw("high", 150.0, cello_bus, 2)
cello_bus = soft_reverb(cello_bus, rt60=2.0, wet=0.26, lp_hz=3500.0)

# ==============================================================================
# MASTER SUM, MONO LOWS < 120 Hz, SAFETY LIMITER & LUFS TARGETING
# ==============================================================================
L = R["levels"]
mix = (
    rhythm_bus
    + pad_bus * L["pad"]
    + lead_bus * L["lead"]
    + arp_bus * L["arp"]
    + cello_bus * L["cello"]
)

# Gentle master bus soft-clip only on extreme peaks before limiter so M14 stays <= 2.5 dB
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


# Normalize to target LUFS first, then apply gentle transparent safety limiter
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

# Click scan (>4 kHz transient spike detector)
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
