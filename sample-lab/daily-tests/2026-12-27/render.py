#!/usr/bin/env python3
"""Render 2026-12-27 — Phaser Pre-Rise (peChlwCphgM + vvE2rZK130A + Ac7KGO6FXYU)."""
import json, os, sys
import numpy as np
import scipy.signal as sg
from scipy.signal import lfilter
import soundfile as sf
import pyloudnorm as pyln
from numba import njit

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

# --- DSP Helpers (from 2026-12-26 template) ---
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

def soft_reverb(x, rt60=2.2, wet=0.28, lp_hz=8500.0, hp_hz=150.0, seed_off=10):
    n_ir = int(min(rt60 * 1.4, 9.0) * SR)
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

def sweep_lp(x, fc_curve, o_blocks=256):
    """Time-varying one-pole LP, block-updated (smoothed coefficients)."""
    out = np.empty_like(x)
    zi = np.zeros((1,) + x.shape[1:])
    for s0 in range(0, len(x), o_blocks):
        s1 = min(s0 + o_blocks, len(x))
        a = np.exp(-2.0 * np.pi * float(fc_curve[s0]) / SR)
        out[s0:s1], zi = lfilter([1.0 - a], [1.0, -a], x[s0:s1], axis=0, zi=zi)
    return out

# --- Multi-stage phaser (cascade of first-order allpasses with feedback) ---
@njit(cache=True)
def _phaser_mono(x, fc, fb, wet, stages):
    n = len(x)
    y = np.zeros(n)
    xs = np.zeros(stages)   # x[n-1] per stage
    ys = np.zeros(stages)   # y[n-1] per stage
    last = 0.0
    for i in range(n):
        g = np.tan(np.pi * fc[i] / SR)
        a = (g - 1.0) / (g + 1.0)
        v = x[i] + fb[i] * last
        for s in range(stages):
            o = a * v + xs[s] - a * ys[s]
            xs[s] = v
            ys[s] = o
            v = o
        last = v
        y[i] = (1.0 - wet[i]) * x[i] + wet[i] * 0.5 * (x[i] + v)
    return y

def phaser(xst, fc_mid, depth_oct, lfo, fb, wet, stages, stereo_off_deg=90.0):
    """xst stereo. lfo in [-1,1] per sample; R channel LFO offset for spread."""
    n = len(xst)
    if np.isscalar(fb):
        fb = np.full(n, fb)
    if np.isscalar(wet):
        wet = np.full(n, wet)
    # build offset LFO by shifting in time (smooth, no jumps)
    out = np.zeros_like(xst)
    for ch in range(2):
        lf = lfo if ch == 0 else np.roll(lfo, 0)  # replaced below for R
        if ch == 1:
            lf = lfo_R
        fc = fc_mid * (2.0 ** (depth_oct * lf))
        fc = np.clip(fc, 60.0, 9000.0)
        out[:, ch] = _phaser_mono(np.ascontiguousarray(xst[:, ch]), fc, np.ascontiguousarray(fb, dtype=np.float64),
                                  np.ascontiguousarray(wet, dtype=np.float64), stages)
    return out

# --- Chord progression: D minor (Dm9 - Bbmaj7 - Gm9 - Asus4) , 2 bars each ---
CHORDS = [
    {"name": "Dm9",    "root": 38, "mid": [57, 60, 64, 65], "hi": [69, 72, 76]},
    {"name": "Bbmaj7", "root": 34, "mid": [57, 58, 62, 65], "hi": [69, 70, 74]},
    {"name": "Gm9",    "root": 31, "mid": [55, 58, 62, 65], "hi": [67, 70, 74]},
    {"name": "Asus4",  "root": 33, "mid": [57, 62, 64, 69], "hi": [69, 74, 76]},
]
def chord_at(bar):
    return CHORDS[(int(bar) // 2) % len(CHORDS)]

PH = R["phaser"]

# ==============================================================================
# SKILL 2 (source first): Seamless ambience loop (cinematic-synth-vvE2rZK130A)
# Build the dry harmonically rich pad ambience, print it (all processing baked),
# then loop-edit: quiet zero-crossing split, micro edge fades, half swap,
# equal-power interior crossfade, back-to-back verification.
# ==============================================================================
LO = R["loop"]
LOOP_N = int(round(LO["bars"] * BAR * SR))
XF_N = int(round(LO["xfadeMs"] / 1000.0 * SR))
AMB_N = LOOP_N + XF_N  # extra tail material used for the interior overlap

def render_pad_ambience(ns, bar_offset_s=0.0):
    buf = np.zeros((ns, 2))
    tt = np.arange(ns) / SR
    # continuous chords: 2 bars each, crossfaded by overlapping releases
    total_bars = ns / SR / BAR + 2
    b = 0
    while tb(b) < ns / SR:
        ch = chord_at(b)
        dur = 2.0 * BAR + 0.9
        nseg = int(round(dur * SR))
        ts = np.arange(nseg) / SR
        env = np.minimum(1.0, ts / 0.7) * np.minimum(1.0, np.maximum(0.0, (dur - ts) / 0.9))
        notes = ch["mid"] + ch["hi"][:2]
        for vi, m in enumerate(notes):
            f0 = hz(m)
            sig = (bandlimited_saw(f0 * 2 ** (-7.0 / 1200.0), ts, max_hz=15000.0, rolloff=0.95)
                   + bandlimited_saw(f0 * 2 ** (7.0 / 1200.0), ts, max_hz=15000.0, rolloff=0.95)) * 0.5
            sig = sig + 0.35 * np.sin(2 * np.pi * f0 * 0.5 * ts)  # warm octave-down body
            sig = sig * env * 0.16
            pan = -0.7 + 1.4 * (vi / max(1, len(notes) - 1))
            put(buf, pan2(sig, pan), tb(b))
        b += 2
    buf = bw("low", 11000.0, bw("high", 150.0, buf, 2), 2)
    return buf

amb_raw = render_pad_ambience(AMB_N + int(0.5 * SR))[:AMB_N]
# print processing (step 1: bounce with plugins printed) — gentle printed room
amb_printed = soft_reverb(amb_raw, rt60=2.4, wet=0.30, lp_hz=6000.0, hp_hz=160.0, seed_off=21)
sf.write(os.path.join(os.path.dirname(os.path.abspath(OUT)), "ambience_printed.wav"), amb_printed.astype(np.float32), SR, subtype="PCM_24")
amb = sf.read(os.path.join(os.path.dirname(os.path.abspath(OUT)), "ambience_printed.wav"))[0][:AMB_N]

mono_amb = amb.mean(1)
# step 2: quietest spot near the middle, away from chord changes (chord onsets every 2 bars), on a zero crossing
mid = LOOP_N // 2
win = int(LO["searchWindowSec"] * SR)
rms_env = np.sqrt(sm(mono_amb ** 2, 60.0))
# avoid chord-change neighbourhoods: chord changes at even bars
cand = np.arange(mid - win, mid + win)
ok = []
for c in cand:
    barpos = c / SR / BAR
    d = abs(barpos - 2 * round(barpos / 2)) * BAR
    if d > 0.6:
        ok.append(c)
ok = np.array(ok)
split = int(ok[np.argmin(rms_env[ok])])
# nearest rising zero crossing
zc = split
for k in range(0, 4000):
    for c in (split + k, split - k):
        if 1 <= c < len(mono_amb) - 1 and mono_amb[c - 1] <= 0 < mono_amb[c]:
            zc = c
            break
    else:
        continue
    break
split = zc
A = amb[:split].copy()
Bh = amb[split:LOOP_N].copy()
extra = amb[LOOP_N:LOOP_N + XF_N].copy()   # continuation past original end (for overlap)
# step 4: swap halves -> B then A ; interior junction = original end -> original start
# step 5: overlap interior junction: B continues into 'extra' (original continuation) while A fades in
xf = np.linspace(0.0, 1.0, XF_N)
fo = np.cos(xf * np.pi / 2)[:, None]
fi = np.sin(xf * np.pi / 2)[:, None]
loop = np.concatenate([Bh, extra * fo + A[:XF_N] * fi, A[XF_N:]], axis=0)
assert len(loop) == LOOP_N, (len(loop), LOOP_N)
# step 3: micro edge fades on outer edges
MF = int(round(LO["microFadeMs"] / 1000.0 * SR))
ramp = np.linspace(0.0, 1.0, MF)[:, None]
loop_edges = loop.copy()  # outer micro fades applied at the track's own start/end only (master fades); tile joins use an equal-power overlap
# step 6: back-to-back verification — wrap seam step vs typical step
dbl = np.concatenate([loop_edges, loop_edges], axis=0)
dm = dbl.mean(1)
steps = np.abs(np.diff(dm))
seam_step = float(abs(dm[LOOP_N] - dm[LOOP_N - 1]))
ref_step = float(np.percentile(steps, 99.9))
interior_seam = float(np.max(np.abs(np.diff(loop_edges[len(Bh) - 2:len(Bh) + XF_N + 2].mean(1)))))
info["loop_split_s"] = round(split / SR, 3)
info["loop_len_s"] = round(LOOP_N / SR, 3)
info["loop_wrap_step"] = round(seam_step, 6)
info["loop_ref_step_p999"] = round(ref_step, 6)
info["loop_wrap_ok"] = bool(seam_step <= max(0.002, 1.5 * ref_step))
# level continuity across wrap: RMS 50 ms before vs after
w50 = int(0.05 * SR)
info["loop_wrap_level_diff_db"] = round(abs(db(dbl[LOOP_N - w50:LOOP_N]) - db(dbl[LOOP_N:LOOP_N + w50])), 2)
info["loop_interior_max_step"] = round(interior_seam, 6)

# tile the seamless loop across the whole track with equal-power overlaps (XO) at the joins
XO = int(0.030 * SR)
pad_loop = np.zeros((N + LOOP_N, 2))
pos = 0
k_tile = 0
xo = np.linspace(0.0, 1.0, XO)
while pos < N:
    seg = loop_edges.copy()
    if k_tile > 0:
        seg[:XO] *= np.sin(xo * np.pi / 2)[:, None]
        # fade out tail of previous tile
        pad_loop[pos:pos + XO] *= np.cos(xo * np.pi / 2)[:, None]
    seg[-XO:] *= np.cos(xo * np.pi / 2)[:, None]
    pad_loop[pos:pos + LOOP_N] += seg
    pos += LOOP_N - XO
    k_tile += 1
pad_loop = pad_loop[:N]

# ==============================================================================
# SKILL 1: Phaser sound design (cinematic-synth-peChlwCphgM)
# ==============================================================================
# Step 1/2: pad — slow rate matched to chord changes (2 bars), then 6 stacked stages, low-mid centre
rate_pad = 1.0 / (PH["padRateBars"] * BAR)
lfo = np.sin(2 * np.pi * rate_pad * t)
lfo_R = np.sin(2 * np.pi * rate_pad * t + np.deg2rad(PH["padStereoOffsetDeg"]))
pad_ph = phaser(pad_loop, PH["padCenterHz"], PH["padDepthOct"], lfo, PH["padFeedback"], PH["padWet"], PH["padStages"])
# audition check: notch motion -> compare spectral flux dry vs phased
def flux(x):
    f_, _, Z = sg.stft(x.mean(1), SR, nperseg=4096, noverlap=2048)
    P = np.abs(Z)
    P = P / (P.sum(0, keepdims=True) + 1e-12)
    return float(np.mean(np.sum(np.abs(np.diff(P, axis=1)), axis=0)))
info["pad_flux_dry"] = round(flux(pad_loop), 5)
info["pad_flux_phased"] = round(flux(pad_ph), 5)
pad_bus = soft_reverb(pad_ph, rt60=2.6, wet=0.28, lp_hz=6500.0, hp_hz=160.0, seed_off=23)

# Heavily reverbed pluck (step 6) + 16th-note feedback stepper (step 5)
def pluck_note(midi, dur_s, vel):
    nn = int(round((dur_s + 0.3) * SR))
    tn = np.arange(nn) / SR
    f0 = hz(midi)
    env = np.minimum(1.0, tn / 0.006) * np.exp(-tn / 0.32)
    y = (np.sin(2 * np.pi * f0 * tn) * 0.7 + np.sin(2 * np.pi * 2 * f0 * tn) * 0.22 * np.exp(-tn / 0.2)
         + np.sin(2 * np.pi * 3 * f0 * tn) * 0.12 * np.exp(-tn / 0.12) + np.sin(2 * np.pi * 4 * f0 * tn) * 0.06 * np.exp(-tn / 0.08))
    return bw("low", 4200.0, y * env * vel * 0.5, 2)

pluck_bus = np.zeros((N, 2))
for b in list(range(4, 10)) + list(range(12, 20)) + list(range(22, 28)):
    ch = chord_at(b)
    tones = [ch["mid"][1], ch["mid"][3], ch["hi"][0], ch["mid"][2]]
    for s8 in range(8):
        m = tones[(s8 + b) % len(tones)]
        m = min(m, 72)
        put(pluck_bus, pan2(pluck_note(m, 0.5 * BEAT, 0.8 if s8 % 2 == 0 else 0.6), -0.35 if s8 % 2 == 0 else 0.35), tb(b) + s8 * 0.5 * BEAT)
pluck_rev = soft_reverb(pluck_bus, rt60=PH["pluckReverbRt60"], wet=PH["pluckReverbWet"], lp_hz=6000.0, hp_hz=180.0, seed_off=27)
# 16th-note stepper -> feedback (smoothed steps, 12 ms slew, to avoid zipper)
steps = np.array(PH["pluckFeedbackSteps"], dtype=float)
step_idx = (np.floor(t / (BEAT / 4.0)).astype(int)) % len(steps)
fb_curve = PH["pluckFeedbackBase"] + PH["pluckFeedbackStepDepth"] * steps[step_idx]
fb_curve = sm(fb_curve, 12.0)
lfo_p = np.sin(2 * np.pi * t / (PH["pluckRateBars"] * BAR))
lfo_R = np.sin(2 * np.pi * t / (PH["pluckRateBars"] * BAR) + np.pi / 2)
pluck_ph = phaser(pluck_rev, PH["pluckCenterHz"], PH["pluckDepthOct"], lfo_p, fb_curve, PH["pluckWet"], PH["pluckStages"])
pluck_ph = bw("low", 6500.0, pluck_ph, 2)

# Warm mid-register Rhodes melody (steady pitch, C4..A4 region -> D4..A4)
def rhodes_note(midi, dur_s, vel=0.75):
    nn = int(round((dur_s + 0.55) * SR))
    tn = np.arange(nn) / SR
    f0 = hz(midi)
    env = np.minimum(1.0, tn / 0.018) * np.exp(-tn / max(0.35, dur_s * 0.95))
    tine = np.sin(2.0 * np.pi * f0 * 3.0 * tn) * np.exp(-tn / 0.11) * 0.16
    body = (np.sin(2.0 * np.pi * f0 * tn) * 0.68
            + np.sin(2.0 * np.pi * 2.0 * f0 * tn) * 0.26 * np.exp(-tn / 0.48)
            + np.sin(2.0 * np.pi * 4.0 * f0 * tn) * 0.10 * np.exp(-tn / 0.22))
    return bw("low", 4200.0, (body + tine) * env * vel * 0.54, 2)

melody_8bar = [
    (0.0, 2.0, 65, 0.76), (2.0, 1.0, 69, 0.74), (3.0, 1.0, 67, 0.78),
    (4.0, 2.5, 65, 0.76), (6.5, 1.5, 62, 0.70),
    (8.0, 2.0, 64, 0.74), (10.0, 1.0, 65, 0.76), (11.0, 1.0, 69, 0.78),
    (12.0, 3.0, 67, 0.74), (15.0, 1.0, 65, 0.68),
    (16.0, 2.0, 62, 0.76), (18.0, 1.5, 65, 0.78), (19.5, 0.5, 67, 0.72),
    (20.0, 2.5, 69, 0.76), (22.5, 1.5, 67, 0.70),
    (24.0, 2.0, 65, 0.76), (26.0, 1.0, 64, 0.74), (27.0, 1.0, 62, 0.72),
    (28.0, 3.0, 62, 0.74),
]
melody_bus = np.zeros((N, 2))
for start_b, end_b in [(4, 10), (12, 20), (22, 28)]:
    for bt, dur_b, m, vel in melody_8bar:
        t_ev = tb(start_b) + bt * BEAT
        if t_ev < tb(end_b) - 0.01:
            put(melody_bus, pan2(rhodes_note(m, dur_b * BEAT, vel=vel), 0.2), t_ev)
melody_bus = soft_reverb(bw("high", 180.0, melody_bus, 2), rt60=2.2, wet=0.30, lp_hz=6000.0, seed_off=83)

# Bass: step 3 pre-shaper phaser routing + step 4 envelope -> dry/wet (base 0%)
bass_dry = np.zeros((N, 2))
bass_env = np.zeros(N)
bass_bars = list(range(4, 10)) + list(range(12, 20)) + list(range(22, 28))
for b in bass_bars:
    ch = chord_at(b)
    f0 = hz(ch["root"])
    for step in range(8):
        dur = 0.46 * BEAT
        nb = int(round((dur + 0.08) * SR))
        tbn = np.arange(nb) / SR
        vel = 0.90 if step in (0, 4) else (0.72 if step in (2, 6) else 0.56)
        eb = np.minimum(1.0, tbn / 0.012) * np.exp(-tbn / 0.24)
        sub = np.sin(2.0 * np.pi * f0 * tbn)
        midh = sum((1.0 / k) * np.sin(2.0 * np.pi * k * f0 * tbn) for k in range(2, 9))
        yb = (sub * 0.70 + bw("low", 1400.0, midh, 2) * 0.45) * eb * vel
        put(bass_dry, pan2(yb, 0.0), tb(b) + step * 0.5 * BEAT)
        i0 = int(round((tb(b) + step * 0.5 * BEAT) * SR))
        envn = np.exp(-np.arange(nb) / (PH["bassEnvDecayMs"] / 1000.0 * SR)) * np.minimum(1.0, np.arange(nb) / (0.004 * SR))
        j1 = min(N, i0 + nb)
        bass_env[i0:j1] = np.maximum(bass_env[i0:j1], envn[:j1 - i0])
bass_dry = bw("low", 1600.0, bw("high", 30.0, bass_dry, 2), 2)
lfo_b = np.sin(2 * np.pi * t / (PH["bassRateBars"] * BAR))
lfo_R = lfo_b  # bass stays mono
bass_wet_curve = PH["bassEnvWetPeak"] * bass_env   # base dry/wet 0%, envelope opens wet per note
bass_ph = phaser(bass_dry, PH["bassCenterHz"], PH["bassDepthOct"], lfo_b, PH["bassFeedback"], bass_wet_curve, PH["bassStages"])
bass_shaped = np.tanh(bass_ph * PH["bassDrive"]) / np.tanh(PH["bassDrive"])   # shaper AFTER phaser (pre-shaper routing)
bass_bus = bw("low", 1800.0, bass_shaped, 2)
_bm, _bs = ms(bass_bus); bass_bus = from_ms(_bm, np.zeros_like(_bs))
info["bass_env_mean_wet"] = round(float(np.mean(bass_wet_curve[int(tb(4) * SR):int(tb(10) * SR)])), 3)

# Drums: deep warm kick + soft LP snare (no hats -> no clicking texture). Enter bar 4.
def deep_kick(vel=1.0):
    nk = int(round(0.45 * SR))
    tk = np.arange(nk) / SR
    f_inst = 45.0 + 88.0 * np.exp(-tk / 0.028)
    ph = 2.0 * np.pi * np.cumsum(f_inst) / SR
    env = np.minimum(1.0, tk / 0.008) * np.exp(-tk / 0.16)
    return bw("low", 1100.0, np.sin(ph) * env * vel * 0.88, 2)

def soft_snare(vel=1.0, seed_off=0):
    ns = int(round(0.32 * SR))
    ts = np.arange(ns) / SR
    sr_ = np.random.default_rng(R["seed"] + 500 + seed_off)
    tone = np.sin(2 * np.pi * 185.0 * ts) * np.exp(-ts / 0.09) * np.minimum(1.0, ts / 0.004) * 0.6
    nz = bwbp(900.0, 3200.0, sr_.standard_normal(ns), 2) * np.exp(-ts / 0.075) * np.minimum(1.0, ts / 0.006) * 0.55
    y = bw("low", 3400.0, tone + nz, 3) * vel * 0.6
    return pan2(y, 0.0)

kick_bus = np.zeros((N, 2))
snare_bus = np.zeros((N, 2))
drum_bars = list(range(4, 10)) + list(range(12, 20)) + list(range(22, 28))
for b in drum_bars:
    intense = b >= 12
    put(kick_bus, pan2(deep_kick(1.0 if intense else 0.86), 0.0), tb(b))
    put(kick_bus, pan2(deep_kick(0.82 if intense else 0.72), 0.0), tb(b) + 2.0 * BEAT)
    if intense:
        put(kick_bus, pan2(deep_kick(0.55), 0.0), tb(b) + 2.5 * BEAT)
    put(snare_bus, soft_snare(0.9 if intense else 0.75, 1), tb(b) + 1.0 * BEAT)
    put(snare_bus, soft_snare(0.9 if intense else 0.75, 2), tb(b) + 3.0 * BEAT)
drum_bus = kick_bus + snare_bus

# ==============================================================================
# SKILL 3: Pre-rise announcing the next block (cinematic-synth-Ac7KGO6FXYU)
# ==============================================================================
PR = R["prerise"]
prerise_bus = np.zeros((N, 2))
pr_stats = []
for bi, brk in enumerate(PR["breaks"]):
    b0, b1, nb0 = brk["startBar"], brk["endBar"], brk["nextStartBar"]
    i0, i1 = int(tb(b0) * SR), int(tb(b1) * SR)
    Lseg = i1 - i0
    g_boost = 10 ** (brk["gainDb"] / 20.0)
    # steps 2-3: bounce upcoming full drum groove (soloed, no crash/impact at start, normalize off)
    nxt = np.zeros((int(round(2 * BAR * SR)) + SR // 2, 2))
    for bb in range(nb0, nb0 + 2):
        for off, fn in [(0.0, lambda: pan2(deep_kick(1.0), 0.0)), (2.0, lambda: pan2(deep_kick(0.82), 0.0)), (2.5, lambda: pan2(deep_kick(0.55), 0.0))]:
            put(nxt, fn(), tb(bb - nb0) + off * BEAT)
        put(nxt, soft_snare(0.9, 3), tb(bb - nb0) + 1.0 * BEAT)
        put(nxt, soft_snare(0.9, 4), tb(bb - nb0) + 3.0 * BEAT)
    groove = nxt[:Lseg]
    u = np.linspace(0.0, 1.0, Lseg)
    lp_curve = brk["drumLpStartHz"] * (brk["drumLpEndHz"] / brk["drumLpStartHz"]) ** (u ** 1.2)
    groove_f = sweep_lp(groove, lp_curve)
    groove_f = groove_f * (0.25 + 0.75 * u ** 1.3)[:, None] * g_boost
    # step 6: sustained bass shot (amp/filter fully open) across the 2-bar gap, faded in
    ch_next = chord_at(nb0)
    ts = np.arange(Lseg) / SR
    fb0 = hz(ch_next["root"])
    sus = np.sin(2 * np.pi * fb0 * ts) * 0.7 + sum((1.0 / k) * np.sin(2 * np.pi * k * fb0 * ts) for k in range(2, 7)) * 0.25
    sus = bw("low", 700.0, sus, 2) * (u ** 1.6) * 0.5
    bass_shot = pan2(sus, 0.0)
    # steps 7-8: duplicated pad, modulation bypassed, long decay, 100% wet large reverb, extra width; loudest point at gap end
    shot_n = int(round(PR["padShotBars"] * BAR * SR))
    src = np.zeros((shot_n, 2))
    chn = chord_at(nb0)
    tshot = np.arange(shot_n) / SR
    env_shot = np.minimum(1.0, tshot / 1.2) * np.exp(-np.maximum(0.0, tshot - 2.0) / 6.0)
    for vi, m in enumerate(chn["mid"] + chn["hi"][:1]):
        f0 = hz(m)
        sig = bandlimited_saw(f0, tshot, max_hz=5000.0, rolloff=1.0) * env_shot * 0.15
        put(src, pan2(bw("low", 3200.0, sig, 2), -0.8 + 1.6 * vi / 4.0), 0.0)
    wet_shot = soft_reverb(src, rt60=PR["padShotRt60"], wet=PR["padShotWet"], lp_hz=5000.0, hp_hz=180.0, seed_off=31 + bi)
    m_, s_ = ms(wet_shot)
    wet_shot = from_ms(m_, s_ * 1.35)
    # take the rising portion of the shot and align its loudest point with the end of the gap
    env_r = np.sqrt(sm(wet_shot.mean(1) ** 2, 150.0))
    pk_i = int(np.argmax(env_r))
    start_i = max(0, pk_i - Lseg)
    pad_shot = wet_shot[start_i:pk_i]
    if len(pad_shot) < Lseg:
        pad_shot = np.vstack([np.zeros((Lseg - len(pad_shot), 2)), pad_shot])
    pad_shot = pad_shot / (np.max(np.abs(pad_shot)) + 1e-9) * np.max(np.abs(groove)) * 0.9
    fade = np.linspace(0.0, 1.0, Lseg) ** 1.8
    pad_shot = pad_shot * fade[:, None] * g_boost
    seg = groove_f * 0.9 + bass_shot + pad_shot
    # step 5: soften the cut at the end of the pre-rise with a short reverb
    seg_ext = np.zeros((Lseg + int(PR["endReverbRt60"] * 1.5 * SR), 2))
    seg_ext[:Lseg] = seg
    seg_rev = soft_reverb(seg_ext, rt60=PR["endReverbRt60"], wet=PR["endReverbWet"], lp_hz=5000.0, hp_hz=60.0, seed_off=37 + bi)
    put(prerise_bus, seg_rev, tb(b0))
    q = Lseg // 4
    pr_stats.append([round(db(seg_rev[k * q:(k + 1) * q]), 1) for k in range(4)])
info["prerise_quarter_rms_db"] = pr_stats

# breaks: drop kick/snare (already absent by drum_bars), thin bass out; pad continues
# ==============================================================================
# MASTER SUM, MONO LOWS < 120 Hz, SAFETY LIMITER & LUFS TARGETING
# ==============================================================================
Lv = R["levels"]
mix = (
    pad_bus * Lv["padLoop"]
    + pluck_ph * Lv["pluck"]
    + melody_bus * Lv["melody"]
    + bass_bus * Lv["bass"]
    + drum_bus * 1.0 * np.array([Lv["kick"], Lv["kick"]])[None, :] * 0 + kick_bus * Lv["kick"] + snare_bus * Lv["snare"]
    + prerise_bus * Lv["prerise"]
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
