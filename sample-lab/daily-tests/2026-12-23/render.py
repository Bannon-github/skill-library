#!/usr/bin/env python3
"""Render 2026-12-23 — Crossed Grain (9Ba2boGeznQ + Ft1S-dD2Z04 + QDtuk85EgSY)."""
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

def sm(x, ms):
    a = np.exp(-1.0 / (ms / 1000.0 * SR))
    return lfilter([1 - a], [1, -a], x, axis=0)

def ms(x):
    return 0.5 * (x[:, 0] + x[:, 1]), 0.5 * (x[:, 0] - x[:, 1])

def from_ms(m, s):
    return np.stack([m + s, m - s], 1)

def biquad_shelf(x, f0, gdb, high=True):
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

def tv_lpf(x, f_arr, order=2):
    """Smooth time-varying LPF via crossfaded bank (zero zipper noise, deterministic)."""
    edges = np.geomspace(max(80.0, float(np.min(f_arr)) * 0.85), min(14000.0, float(np.max(f_arr)) * 1.15), 14)
    banks = [bw("low", fc, x, order) for fc in edges]
    log_e = np.log(edges)
    log_f = np.clip(np.log(np.clip(f_arr, edges[0], edges[-1])), log_e[0], log_e[-1] - 1e-9)
    pos = np.interp(log_f, log_e, np.arange(len(edges)))
    idx = np.clip(np.floor(pos).astype(int), 0, len(edges) - 2)
    frac = pos - idx
    out = np.zeros_like(x)
    for k in range(len(edges) - 1):
        m = (idx == k)
        if np.any(m):
            if x.ndim == 2:
                w = frac[m, None]
                out[m] = banks[k][m] * (1.0 - w) + banks[k + 1][m] * w
            else:
                w = frac[m]
                out[m] = banks[k][m] * (1.0 - w) + banks[k + 1][m] * w
    return out

def hall_verb(x, rt60=2.8, hpf=280.0, lpf=4800.0, seed=101):
    """Deterministic stereo hall reverb via multi-tap velvet + damped Schroeder FDN."""
    r = np.random.default_rng(seed)
    L = int(rt60 * SR)
    ir = np.zeros((L, 2))
    tt = np.arange(L) / SR
    env = np.exp(-6.91 * tt / rt60) * (1.0 - np.exp(-tt / 0.018))
    ir[:, 0] = r.standard_normal(L) * env
    ir[:, 1] = r.standard_normal(L) * env
    ir = bw("high", hpf, ir, 2)
    ir = bw("low", lpf, ir, 2)
    ir /= (np.sqrt(np.mean(ir ** 2)) * np.sqrt(L) + 1e-9)
    y = np.zeros_like(x)
    for ch in range(2):
        c = sg.fftconvolve(x[:, ch], ir[:, ch], mode="full")[:len(x)]
        y[:, ch] = c
    return y

def stereo_chorus(x, mix=0.14, rate=0.32, depth_ms=3.2):
    """Subtle stereo chorus using modulated fractional delay."""
    n = len(x)
    tt = np.arange(n) / SR
    out = np.zeros_like(x)
    for ch, ph in [(0, 0.0), (1, np.pi * 0.65)]:
        d = (8.0 + depth_ms * np.sin(2 * np.pi * rate * tt + ph)) * 0.001 * SR
        idx = np.clip(np.arange(n) - d, 0, n - 1)
        i0 = np.floor(idx).astype(int)
        i1 = np.minimum(i0 + 1, n - 1)
        fr = idx - i0
        wet = x[i0, ch] * (1 - fr) + x[i1, ch] * fr
        out[:, ch] = x[:, ch] * (1 - mix) + wet * mix
    return out

def bandlim_saw(f, n_samples, phase0=0.0, max_harm=28):
    """Zero-phase band-limited sawtooth (no aliasing, exact phase=0)."""
    tt = np.arange(n_samples) / SR
    y = np.zeros(n_samples)
    nh = min(max_harm, int((SR * 0.42) / max(f, 20.0)))
    for k in range(1, nh + 1):
        y += ((-1.0) ** (k + 1)) * np.sin(2 * np.pi * k * f * tt + phase0) / k
    return y * (2.0 / np.pi)

def bandlim_sq(f, n_samples, phase0=0.0, max_harm=24):
    tt = np.arange(n_samples) / SR
    y = np.zeros(n_samples)
    nh = min(max_harm, int((SR * 0.42) / max(f, 20.0)))
    for k in range(1, nh + 1, 2):
        y += np.sin(2 * np.pi * k * f * tt + phase0) / k
    return y * (4.0 / np.pi)

def chord_at_bar(b):
    m = b % 8
    for c in R["chords"]:
        if c["bars"][0] <= m < c["bars"][1]:
            return c
    return R["chords"][0]

# ============================================================
# 1) CHORD PAD (8-bar master loop, Page 1 LPF sweep open)
# ============================================================
arr = R["arrangement"]
pad = np.zeros((N, 2))
for b in range(0, NB, 2):
    c = chord_at_bar(b)
    dur = 2 * BAR + 0.35
    ns = int(round(dur * SR))
    tt = np.arange(ns) / SR
    env = np.minimum(tt / 0.45, 1.0) * np.minimum(np.maximum((dur - tt) / 0.55, 0.0), 1.0)
    env = 0.5 - 0.5 * np.cos(np.pi * env)
    ch_buf = np.zeros((ns, 2))
    for ni, midi in enumerate(c["notes"]):
        f0 = hz(midi)
        # 3-voice warm fixed-detune pad (no pitch wobble)
        for det, pan_off, g in [(-6.0, -0.55, 0.34), (0.0, 0.0, 0.44), (6.0, 0.55, 0.34), (1200.0, 0.32, 0.14)]:
            f = f0 * (2.0 ** (det / 1200.0))
            sig = 0.68 * bandlim_saw(f, ns, max_harm=34) + 0.32 * np.sin(2 * np.pi * f * tt)
            ch_buf += pan2(sig * env * g, pan_off * (0.6 + 0.1 * (ni % 2)))
    put(pad, ch_buf * 0.22, tb(b))

pad = bw("high", 130.0, pad, 2)
# Automated EQ LPF sweep across Page 1 (bars 0-8) and gentle contour across song
pad_cf = np.full(N, arr["padLpfEndHz"])
m_p1 = t < tb(12)
pad_cf[m_p1] = np.geomspace(arr["padLpfStartHz"], arr["padLpfEndHz"], int(np.sum(m_p1)))
m_br = (t >= tb(16)) & (t < tb(20))
pad_cf[m_br] = np.geomspace(2600.0, 4200.0, int(np.sum(m_br)))
m_out = t >= tb(28)
pad_cf[m_out] = np.geomspace(5400.0, 1400.0, int(np.sum(m_out)))
pad = tv_lpf(pad, pad_cf, order=2)
pad_verb = hall_verb(pad, rt60=3.1, hpf=260.0, lpf=8800.0, seed=11)
pad = pad * 0.72 + pad_verb * 0.46
pad *= arr["padGain"]

# ============================================================
# 2) SKILL 3: VOCAL-FORMANT LEAD + OCTAVE/FORMANT DOUBLE
#    + DOTTED-RHYTHM TENSION ARP + GRANULAR VOCAL DRONE
# ============================================================
def vocal_formant_note(f0, dur, formant_scale=1.0, bright=1.0):
    ns = int(round(dur * SR))
    tt = np.arange(ns) / SR
    src = 0.75 * bandlim_saw(f0, ns, max_harm=22) + 0.25 * bandlim_sq(f0, ns, max_harm=16)
    # 3 vocal formants ("ah/oo" cinematic vowel)
    f1, f2, f3 = 520.0 * formant_scale, 1180.0 * formant_scale, 2550.0 * formant_scale
    v = (
        bwbp(f1 * 0.80, f1 * 1.25, src, 2) * 1.00
        + bwbp(f2 * 0.82, f2 * 1.22, src, 2) * 0.65 * bright
        + bwbp(f3 * 0.84, f3 * 1.18, src, 2) * 0.32 * bright
    )
    att = min(0.065, dur * 0.25)
    rel = min(0.18, dur * 0.35)
    env = np.minimum(tt / att, 1.0) * np.minimum(np.maximum((dur - tt) / rel, 0.0), 1.0)
    env = np.sin(0.5 * np.pi * env) ** 1.4
    return v * env

# Steady 8-bar melodic motif in C minor (fixed pitches, no wobble)
# (bar_in_8, beat_offset, dur_beats, midi)
motif = [
    (0, 0.0, 2.5, 67), (0, 3.0, 1.0, 63), (1, 0.0, 3.0, 62),
    (2, 0.0, 2.5, 63), (2, 3.0, 1.0, 67), (3, 0.0, 3.0, 60),
    (4, 0.0, 2.5, 70), (4, 3.0, 1.0, 67), (5, 0.0, 3.0, 63),
    (6, 0.0, 2.5, 65), (6, 3.0, 1.0, 62), (7, 0.0, 3.0, 60),
]

lead_base = np.zeros((N, 2))
lead_oct = np.zeros((N, 2))
for cycle_start in [4, 12, 20]:
    for b_off, bt, dbts, midi in motif:
        bar_idx = cycle_start + b_off
        if bar_idx >= 28:
            continue
        # Quiet during granular bridge (bars 16-20) so bridge breathes
        if 16 <= bar_idx < 20:
            continue
        s0 = tb(bar_idx) + bt * BEAT
        dur = dbts * BEAT
        is_page1 = bar_idx < 12
        # Page 1b: lower expression, highs rolled off
        n_low = vocal_formant_note(hz(midi), dur, formant_scale=1.0, bright=0.65 if is_page1 else 1.0)
        if is_page1:
            n_low = bw("low", 2100.0, n_low, 2)
        put(lead_base, pan2(n_low, -0.14), s0, 0.85 if is_page1 else 1.0)
        # Page 2 (12-16) & Peak (20-28): duplicate +12 st + formant shifted up
        if bar_idx >= 12:
            n_hi = vocal_formant_note(hz(midi + 12), dur, formant_scale=arr["leadOctFormantShift"], bright=0.95)
            n_hi = bw("low", 6800.0, n_hi, 2)
            put(lead_oct, pan2(n_hi, 0.22), s0, 1.0)

lead_mix = lead_base * arr["leadLowGain"] + lead_oct * arr["leadOctGain"]
lead_mix = lead_mix * 0.72 + hall_verb(lead_mix, rt60=2.6, hpf=340.0, lpf=7200.0, seed=19) * 0.45

# Dotted-rhythm tension arpeggio (bars 16-28, automated in gradually across 16-20)
arp_buf = np.zeros((N, 2))
step_sec = 0.75 * BEAT  # dotted 8th
t_cur = tb(16)
step_i = 0
while t_cur < tb(28):
    b_now = int(t_cur // BAR)
    c = chord_at_bar(b_now)
    # Deterministic hopping upper chord tone pattern (no randomness, steady melody)
    tones = [c["notes"][0] + 12, c["notes"][2] + 12, c["notes"][1] + 12, c["notes"][4] + 12]
    midi = tones[step_i % len(tones)]
    dur = step_sec * 0.88
    ns = int(round(dur * SR))
    tt = np.arange(ns) / SR
    f0 = hz(midi)
    # Plucked guitar-like harmonic blend with smooth 14 ms attack (zero >4 kHz clicks)
    plk = (
        0.55 * np.sin(2 * np.pi * f0 * tt)
        + 0.28 * np.sin(2 * np.pi * 2 * f0 * tt) * np.exp(-tt / 0.14)
        + 0.14 * np.sin(2 * np.pi * 3 * f0 * tt) * np.exp(-tt / 0.08)
        + 0.06 * np.sin(2 * np.pi * 4 * f0 * tt) * np.exp(-tt / 0.05)
    )
    env = np.minimum(tt / 0.014, 1.0) * np.exp(-tt / 0.20) * np.minimum(np.maximum((dur - tt) / 0.02, 0.0), 1.0)
    # Gradual fade-in over bridge (bars 16-20)
    fade = np.clip((t_cur - tb(16)) / (4 * BAR), 0.18, 1.0) if t_cur < tb(20) else 0.75
    pan_p = -0.38 if (step_i % 2 == 0) else 0.38
    put(arp_buf, pan2(plk * env * fade, pan_p), t_cur)
    t_cur += step_sec
    step_i += 1

arp_buf = bw("high", 260.0, arp_buf, 2)
arp_buf = bw("low", arr["dottedArpLpfHz"], arp_buf, 2)
arp_buf = arp_buf * 0.70 + hall_verb(arp_buf, rt60=2.4, hpf=350.0, lpf=4200.0, seed=23) * 0.42
arp_buf *= arr["dottedArpGain"]

# Root-note granular vocal drone (bars 16-20 bridge + soft outro decay 28-32)
# Synthesize a 3.5 s C3+G3 vocal source, then slice overlapping Hanning grains
src_len = int(3.5 * SR)
src_tt = np.arange(src_len) / SR
v_src = (
    vocal_formant_note(hz(48), 3.5, formant_scale=0.95, bright=0.9) * 0.75
    + vocal_formant_note(hz(55), 3.5, formant_scale=1.08, bright=0.8) * 0.45
)
grain_n = int(round(arr["droneGrainMs"] * 0.001 * SR))
hop_n = int(round(arr["droneHopMs"] * 0.001 * SR))
win = np.hanning(grain_n)
drone = np.zeros((N, 2))
g_rng = np.random.default_rng(R["seed"] + 77)
for seg_b0, seg_b1, seg_g in [(16, 20.5, 1.0), (28, 31.6, 0.55)]:
    i_start = int(tb(seg_b0) * SR)
    i_end = int(tb(seg_b1) * SR)
    pos = i_start
    while pos + grain_n < min(i_end, N):
        # Pick deterministic interior read position in vocal source (avoid edges)
        r0 = int(g_rng.integers(int(0.3 * SR), src_len - grain_n - int(0.3 * SR)))
        gr = v_src[r0:r0 + grain_n] * win
        pan_g = float(g_rng.uniform(-0.55, 0.55))
        drone[pos:pos + grain_n] += pan2(gr, pan_g) * seg_g * 0.32
        pos += hop_n

# Smooth segment envelopes + LPF sweep open across bars 16-20
d_env = np.zeros(N)
m_d1 = (t >= tb(16)) & (t < tb(20.5))
d_env[m_d1] = np.minimum((t[m_d1] - tb(16)) / 1.4, 1.0) * np.minimum(np.maximum((tb(20.5) - t[m_d1]) / 1.2, 0.0), 1.0)
m_d2 = (t >= tb(28)) & (t < tb(31.8))
d_env[m_d2] = np.minimum((t[m_d2] - tb(28)) / 1.2, 1.0) * np.minimum(np.maximum((tb(31.8) - t[m_d2]) / 2.2, 0.0), 1.0)
drone *= d_env[:, None]
drone_cf = np.full(N, 900.0)
drone_cf[m_d1] = np.geomspace(arr["droneLpfStartHz"], arr["droneLpfEndHz"], int(np.sum(m_d1)))
drone_cf[m_d2] = np.geomspace(1400.0, 320.0, int(np.sum(m_d2)))
drone = tv_lpf(drone, drone_cf, order=2)
drone = bw("high", 150.0, drone, 2)
drone = drone * 0.7 + hall_verb(drone, rt60=3.2, hpf=240.0, lpf=4400.0, seed=31) * 0.45
drone *= arr["droneGain"]

# ============================================================
# 3) SKILL 1 (9Ba2boGeznQ): ATTACK-OFFSET PLUCK BASS
#    + DUAL-OSCILLATOR CROSSOVER SPECTRAL-SMEAR WIDE BASS
# ============================================================
bp = R["bass"]["pluck"]
bc = R["bass"]["crossover"]

# 3a) Attack-offset 24 dB/oct pluck bass (bars 4-12 and rhythmic accents in peak 20-28)
pluck_bass = np.zeros((N, 2))
for b in range(4, 28):
    if 12 <= b < 20:
        continue  # crossover bass takes 12-16; bridge 16-20 has no bass
    c = chord_at_bar(b)
    root_midi = c["root"]  # C2=36, Ab1=32, Eb2=39, G1=31
    # Syncopated bass hits (beat 0, beat 1.5, beat 2.5, beat 3.5)
    hits = [(0.0, 1.2), (1.5, 0.85), (2.5, 0.85), (3.5, 0.45)]
    for bt, dbts in hits:
        s0 = tb(b) + bt * BEAT
        dur = dbts * BEAT
        ns = int(round(dur * SR))
        tt = np.arange(ns) / SR
        f1 = hz(root_midi)
        # Osc 1: mono phase-0 saw + square blend
        osc1 = 0.72 * bandlim_saw(f1, ns, phase0=0.0, max_harm=18) + 0.28 * bandlim_sq(f1, ns, phase0=0.0, max_harm=14)
        # Osc 2: +12 st, 5 unison voices, ~10% detune, phase 0, subtle width
        f2 = hz(root_midi + 12)
        osc2_st = np.zeros((ns, 2))
        dets = np.linspace(-bp["osc2DetuneCents"], bp["osc2DetuneCents"], bp["osc2Unison"])
        pans = np.linspace(-0.55, 0.55, bp["osc2Unison"])
        for dv, pv in zip(dets, pans):
            fv = f2 * (2.0 ** (dv / 1200.0))
            osc2_st += pan2(bandlim_saw(fv, ns, phase0=0.0, max_harm=14), pv) / bp["osc2Unison"]
        sig = np.stack([osc1, osc1], 1) + osc2_st * bp["osc2Level"]
        # Steep Env 2 to 24 dB/oct LPF with attack offset (14 ms) so kick clears naturally!
        att_s = bp["attackOffsetMs"] * 0.001
        rel_s = bp["releaseMs"] * 0.001
        env_amp = np.minimum(tt / att_s, 1.0) * np.minimum(np.maximum((dur - tt) / rel_s, 0.0), 1.0)
        # Filter env rises over attackOffsetMs then decays steeply
        fenv = np.where(tt < att_s, tt / att_s, np.exp(-((tt - att_s) / bp["envDecaySec"]) ** (1.0 / 1.0)) ** bp["envCurve"])
        cf = bp["cutoffBaseHz"] + (bp["cutoffPeakHz"] - bp["cutoffBaseHz"]) * fenv
        sig_f = tv_lpf(sig, cf, order=bp["lpfOrder"]) * env_amp[:, None]
        g_sec = 1.0 if b < 12 else 0.55  # accent under crossover bass in peak
        put(pluck_bass, sig_f, s0, g_sec)

pluck_bass = bw("low", 2400.0, np.tanh(pluck_bass * 1.15), 4) * bp["gain"]

# 3b) Dual-oscillator crossover spectral-smear wide bass (bars 12-16 & peak 20-28)
xover_lo = np.zeros(N)
xover_hi = np.zeros((N, 2))
# Independent smooth deterministic random modulators for spectral smear (no pitch wobble!)
def smooth_rand_mod(rate_hz, seed_off):
    r = np.random.default_rng(R["seed"] + seed_off)
    n_pts = max(8, int(T * rate_hz) + 4)
    pts = r.uniform(-1.0, 1.0, n_pts)
    return np.interp(np.linspace(0, n_pts - 1, N), np.arange(n_pts), pts)

smear1 = smooth_rand_mod(bc["smearRate1Hz"], 201) * bc["smearDepth1"]
smear2 = smooth_rand_mod(bc["smearRate2Hz"], 202) * bc["smearDepth2"]

for b in list(range(12, 16, 2)) + list(range(20, 28, 2)):
    c = chord_at_bar(b)
    dur = 2 * BAR
    ns = int(round(dur * SR))
    tt = np.arange(ns) / SR
    i0 = int(round(tb(b) * SR))
    s1_seg = smear1[i0:i0 + ns]
    s2_seg = smear2[i0:i0 + ns]
    env = np.minimum(tt / 0.025, 1.0) * np.minimum(np.maximum((dur - tt) / 0.06, 0.0), 1.0)
    # Osc 1 (-12 st multi-saw, mono phase 0) with spectral smear (harmonic phase/tilt morph, fixed fundamental!)
    f1 = hz(c["root"])
    o1 = np.zeros(ns)
    for k in range(1, 10):
        # Fundamental k=1 stays rock-solid; upper harmonics smear smoothly via s1_seg
        ph = 0.0 if k == 1 else s1_seg * 1.4 * np.log1p(k)
        o1 += ((-1.0) ** (k + 1)) * np.sin(2 * np.pi * k * f1 * tt + ph) / k
    o1 *= (2.0 / np.pi) * env
    put(xover_lo, o1, tb(b))
    # Osc 2 (0 st, 10 unison voices, 9% detune, stereo) with independent spectral smear s2_seg
    f2 = hz(c["root"] + 12)
    o2 = np.zeros((ns, 2))
    dets = np.linspace(-bc["osc2DetuneCents"], bc["osc2DetuneCents"], bc["osc2Unison"])
    pans = np.linspace(-0.85, 0.85, bc["osc2Unison"])
    for vi, (dv, pv) in enumerate(zip(dets, pans)):
        fv = f2 * (2.0 ** (dv / 1200.0))
        v = np.zeros(ns)
        for k in range(1, 12):
            ph = s2_seg * (1.2 + 0.25 * (vi % 3)) * np.log1p(k)
            v += ((-1.0) ** (k + 1)) * np.sin(2 * np.pi * k * fv * tt + ph) / k
        o2 += pan2(v * (2.0 / np.pi), pv) / bc["osc2Unison"]
    put(xover_hi, o2 * env[:, None] * bc["osc2Level"], tb(b))

# Clean LPF/HPF crossover at 240 Hz
xover_lo_f = bw("low", bc["xoverHz"], xover_lo, 4)
xover_hi_f = bw("high", bc["xoverHz"], xover_hi, 4)
# FX chain on upper crossover band (chorus + HPF reverb) so sub stays mono & unmuddied
xover_hi_fx = stereo_chorus(xover_hi_f, mix=bc["chorusMix"])
xover_hi_fx = xover_hi_fx + hall_verb(xover_hi_fx, rt60=1.8, hpf=bc["reverbHpfHz"], lpf=3400.0, seed=41) * bc["reverbMix"]
xover_bus = np.stack([xover_lo_f, xover_lo_f], 1) + xover_hi_fx
# Soft-clip distortion + single-band compression + post-FX LPF sweep
xover_bus = np.tanh(xover_bus * bc["softClipDrive"]) / np.tanh(bc["softClipDrive"])
xb_env = sm(np.sqrt(np.mean(xover_bus ** 2, axis=1) + 1e-12), 18)
xb_g = np.minimum(1.0, (0.18 / (xb_env + 1e-9)) ** 0.55)
xover_bus *= xb_g[:, None]
post_cf = np.full(N, bc["postLpfMaxHz"])
m_p2 = (t >= tb(12)) & (t < tb(16))
post_cf[m_p2] = np.geomspace(bc["postLpfMinHz"], 1850.0, int(np.sum(m_p2)))
m_pk = (t >= tb(20)) & (t < tb(28))
post_cf[m_pk] = np.geomspace(1500.0, bc["postLpfMaxHz"], int(np.sum(m_pk)))
xover_bus = bw("low", 2600.0, tv_lpf(xover_bus, post_cf, order=2), 4) * bc["gain"]

# Measure crossover bass diagnostic
xb_m, xb_s = ms(xover_bus)
info["xover_bass_sub_side_db"] = round(db(bw("low", 120.0, xb_s, 4)) - db(bw("low", 120.0, xb_m, 4)), 2)
info["xover_bass_hi_side_db"] = round(db(bw("high", 240.0, xb_s, 4)) - db(bw("high", 240.0, xb_m, 4)), 2)

# ============================================================
# 4) SHORT KICK + SKILL 2 (Ft1S-dD2Z04): FOUR-LAYER SNARE
# ============================================================
K = R["kick"]
kn = int(round(K["lenSec"] * SR))
kt = np.arange(kn) / SR
kf = K["fEndHz"] + (K["fStartHz"] - K["fEndHz"]) * np.exp(-kt / 0.028)
k_wave = np.sin(2 * np.pi * np.cumsum(kf) / SR) * np.minimum(kt / 0.0025, 1.0) * np.exp(-kt / 0.085)
k_wave = bw("low", 1600.0, np.tanh(k_wave * 1.35), 4) * K["gain"]

# Build the 4 snare layers once (deterministic)
S = R["snare"]
srng = np.random.default_rng(R["seed"] + 303)
sn_len = int(round(0.32 * SR))
st = np.arange(sn_len) / SR

# Layer 1: Transient Attack (short punchy transient, HPF low cut, built-in tail trimmed)
l1_n = int(round(S["l1LenMs"] * 0.001 * SR))
l1_t = np.arange(l1_n) / SR
l1_raw = (
    srng.standard_normal(l1_n) * np.exp(-l1_t / 0.008) * 0.65
    + np.sin(2 * np.pi * 1250.0 * l1_t) * np.exp(-l1_t / 0.006) * 0.45
)
l1_raw *= np.minimum(l1_t / 0.0022, 1.0) * np.minimum(np.maximum((l1_t[-1] - l1_t) / 0.006, 0.0), 1.0)
l1_raw = bw("high", S["l1TransientHpfHz"], l1_raw, 2)
l1_raw = bw("low", S["l1TransientLpfHz"], l1_raw, 4)
l1_buf = np.zeros(sn_len)
l1_buf[:l1_n] = l1_raw * S["l1Gain"]

# Layer 2: Low-End Body (LPF highs rolled off, delayed by l2DelayMs, polarity-checked vs L1)
l2_raw = (
    np.sin(2 * np.pi * S["l2BodyFreqHz"] * st) * np.exp(-st / 0.068)
    + 0.35 * np.sin(2 * np.pi * (S["l2BodyFreqHz"] * 1.52) * st) * np.exp(-st / 0.042)
) * np.minimum(st / 0.002, 1.0)
l2_raw = bw("low", S["l2BodyLpfHz"], l2_raw, 2)
d_samp = int(round(S["l2DelayMs"] * 0.001 * SR))
l2_buf = np.zeros(sn_len)
l2_buf[d_samp:] = l2_raw[:sn_len - d_samp] * S["l2Gain"]
# Polarity check (+1 vs -1) against Layer 1 to minimize phase cancellation!
rms_pos = np.sqrt(np.mean((l1_buf + l2_buf) ** 2))
rms_neg = np.sqrt(np.mean((l1_buf - l2_buf) ** 2))
pol = 1.0 if rms_pos >= rms_neg else -1.0
l2_buf *= pol
info["snare_l2_polarity"] = int(pol)
info["snare_l2_rms_pos_vs_neg_db"] = round(float(20 * np.log10((rms_pos + 1e-12) / (rms_neg + 1e-12))), 3)

# Layer 3: Tail (longer snare tail, initial attack trimmed + short crossfade, HPF lows out)
l3_n = int(round(S["l3TailLenMs"] * 0.001 * SR))
l3_t = np.arange(l3_n) / SR
l3_raw = srng.standard_normal(l3_n) * np.exp(-l3_t / 0.082)
l3_raw = bw("high", S["l3TailHpfHz"], l3_raw, 2)
l3_raw = bw("low", S["l3TailLpfHz"], l3_raw, 4)
trim_n = int(round(S["l3TailTrimMs"] * 0.001 * SR))
xf_n = int(round(S["l3TailXfadeMs"] * 0.001 * SR))
l3_trimmed = l3_raw[trim_n:].copy()
l3_trimmed[:xf_n] *= np.linspace(0.0, 1.0, xf_n)
l3_buf = np.zeros(sn_len)
L3 = min(len(l3_trimmed), sn_len - trim_n)
l3_buf[trim_n:trim_n + L3] = l3_trimmed[:L3] * S["l3Gain"]

# Layer 4: Pre-Shift (short pre-shift breath right before main hit, fast fade-out crossfade)
l4_n = int(round(S["l4PreShiftMs"] * 0.001 * SR))
l4_t = np.arange(l4_n) / SR
l4_raw = srng.standard_normal(l4_n) * (l4_t / l4_t[-1]) ** 1.6
l4_raw = bwbp(650.0, 2900.0, l4_raw, 2)
fo_n = int(round(S["l4PreFadeOutMs"] * 0.001 * SR))
l4_raw[-fo_n:] *= np.linspace(1.0, 0.0, fo_n)
l4_raw *= S["l4Gain"]

# Combine L1+L2+L3 hit and place drums (NO hi-hats/claps — honors Skill 3 Step 5 + Matt's rule!)
snare_hit = l1_buf + l2_buf + l3_buf
kick_bus = np.zeros((N, 2))
snare_bus = np.zeros((N, 2))

for b in range(4, 28):
    if 16 <= b < 20:
        continue  # stripped granular/arp bridge
    # Kick on beats 0 and 2.5 (4-bar groove) + beat 2 on peak
    k_beats = [0.0, 2.5] if b < 20 else [0.0, 1.5, 2.5]
    for kb in k_beats:
        put(kick_bus, np.stack([k_wave, k_wave], 1), tb(b) + kb * BEAT)
    # 4-layer snare on beats 1 and 3 (beats 2 and 4 in 1-indexed music terms)
    for sb in [1.0, 3.0]:
        s_time = tb(b) + sb * BEAT
        put(snare_bus, np.stack([snare_hit, snare_hit], 1), s_time)
        # Layer 4 pre-shift immediately before main snare hit
        put(snare_bus, np.stack([l4_raw, l4_raw], 1), s_time - S["l4PreShiftMs"] * 0.001)

# Snare bus processing (Step 6):
# 1) Dynamic EQ taming ~170 Hz low-mid buildup
sn_170 = bwbp(135.0, 215.0, snare_bus, 2)
sn_170_env = sm(np.sqrt(np.mean(sn_170 ** 2, axis=1) + 1e-12), 12)
thr170 = 0.045
dyn_cut = np.where(sn_170_env > thr170, np.clip((sn_170_env - thr170) / 0.12, 0.0, 1.0), 0.0)
cut_lin = 10.0 ** ((S["busDynEqMaxCutDb"] * dyn_cut) / 20.0)
snare_eq = (snare_bus - sn_170) + sn_170 * cut_lin[:, None]
info["snare_dyn170_max_cut_db"] = round(float(S["busDynEqMaxCutDb"] * np.max(dyn_cut)), 2)

# 2) Parallel compression (heavily compressed wet blended with dry)
sn_env = sm(np.sqrt(np.mean(snare_eq ** 2, axis=1) + 1e-12), 6)
sn_comp_g = np.minimum(1.0, (0.05 / (sn_env + 1e-9)) ** (1.0 - 1.0 / S["busParallelRatio"]))
sn_wet = np.tanh(snare_eq * sn_comp_g[:, None] * 2.2)
snare_proc = snare_eq * (1.0 - S["busParallelMix"]) + sn_wet * S["busParallelMix"]

# 3) Modest reverb send
sn_verb = hall_verb(snare_proc, rt60=1.6, hpf=380.0, lpf=3800.0, seed=53)
snare_bus = bw("low", 2800.0, snare_proc + sn_verb * S["busReverbSend"], 4) * S["gain"]

# ============================================================
# 5) MIX + MASTER (mono < 120 Hz, air shelf, -17 LUFS, TP <= -2.5)
# ============================================================
mix = pad + lead_mix + arp_buf + drone + pluck_bass + xover_bus + kick_bus + snare_bus

# Gentle global high-shelf for clear air without hiss above 12 kHz
Mm = R["master"]
mix = biquad_shelf(mix, Mm["airShelfHz"], Mm["airShelfDb"], high=True)
mix = bw("low", 11800.0, mix, 2)  # keep >12 kHz hiss clean

# Mono lows under 120 Hz
Mn, Sd = ms(mix)
Sd = bw("high", Mm["monoBelowHz"], Sd, 4)
mix = from_ms(Mn, Sd)

# Clean fade-in (25 ms) and clean fade-out tail (2.2 s to silence)
fi = int(0.025 * SR)
mix[:fi] *= np.linspace(0.0, 1.0, fi)[:, None]
fo_start = int(tb(NB - 0.5) * SR)
fo_end = N - int(0.35 * SR)
fo_n = max(1, fo_end - fo_start)
mix[fo_start:fo_end] *= (0.5 * (1.0 + np.cos(np.pi * np.linspace(0.0, 1.0, fo_n))))[:, None]
mix[fo_end:] = 0.0

# Iterative loudness normalization + soft lookahead limiter
meter = pyln.Meter(SR)
ceil_lin = 10.0 ** (Mm["ceilingDb"] / 20.0)
gr_max = 0.0
la = int(0.004 * SR)
for _ in range(6):
    cur = meter.integrated_loudness(mix)
    mix *= 10.0 ** ((Mm["targetLufs"] - cur) / 20.0)
    pk = np.max(np.abs(mix), axis=1)
    gg = np.where(pk > ceil_lin, ceil_lin / (pk + 1e-12), 1.0)
    gg = np.minimum(sg.filtfilt(np.ones(la) / la, [1], gg), 1.0)
    gr_max = max(gr_max, float(-20 * np.log10(max(float(gg.min()), 1e-9))))
    mix *= gg[:, None]
    if abs(meter.integrated_loudness(mix) - Mm["targetLufs"]) < 0.2:
        break

mix -= mix.mean(0)
fo_n2 = max(1, fo_end - fo_start)
mix[fo_start:fo_end] *= (0.5 * (1.0 + np.cos(np.pi * np.linspace(0.0, 1.0, fo_n2))))[:, None]
mix[fo_end:] = 0.0
mix[:int(0.002 * SR)] = 0.0
sf.write(OUT, mix.astype(np.float32), SR, subtype="PCM_24")

res = metrics.compute(mix, {"limiter_gr_db": gr_max}, R.get("category", "pad"), False, tb(NB), start_body_s=0.0, f_low=hz(31), bar_s=BAR)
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
    c_ = (P_ * f_[:, None]).sum(0) / (P_.sum(0) + 1e-12)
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
