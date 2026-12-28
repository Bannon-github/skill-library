#!/usr/bin/env python3
"""Render 2026-12-28 — Animated Loop Blueprint (C9XS3gjkhVU + UwkOSag2-z0 + uUOXzvOa7po)."""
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
HERE = os.path.dirname(os.path.abspath(OUT))

BPM = R["bpm"]; BEATS = R["beats"]; NB = R["bars"]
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
    i = int(round(s * SR)); j = 0
    if i < 0:
        j = -i; i = 0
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
    irL = bw("low", lp_hz, bw("high", hp_hz, r.standard_normal(n_ir) * env, 2), 2)
    irR = bw("low", lp_hz, bw("high", hp_hz, r.standard_normal(n_ir) * env, 2), 2)
    irL /= np.sqrt(np.sum(irL ** 2) + 1e-12); irR /= np.sqrt(np.sum(irR ** 2) + 1e-12)
    yL = sg.fftconvolve(x[:, 0], irL, mode="full")[:len(x)]
    yR = sg.fftconvolve(x[:, 1], irR, mode="full")[:len(x)]
    return x * (1.0 - wet) + np.stack([yL, yR], 1) * wet

def sweep_lp(x, fc_curve, o_blocks=256, order_kind="lp"):
    out = np.empty_like(x)
    zi = np.zeros((1,) + x.shape[1:])
    for s0 in range(0, len(x), o_blocks):
        s1 = min(s0 + o_blocks, len(x))
        a = np.exp(-2.0 * np.pi * float(fc_curve[s0]) / SR)
        if order_kind == "lp":
            out[s0:s1], zi = lfilter([1.0 - a], [1.0, -a], x[s0:s1], axis=0, zi=zi)
        else:  # one-pole HP = x - LP
            lp, zi = lfilter([1.0 - a], [1.0, -a], x[s0:s1], axis=0, zi=zi)
            out[s0:s1] = x[s0:s1] - lp
    return out

def sweep_hp2(x, fc_curve):
    return sweep_lp(sweep_lp(x, fc_curve, order_kind="hp"), fc_curve, order_kind="hp")

# --- Chord progression: A minor (Am9 - Fmaj7 - Cmaj7 - Em7), 2 bars each ---
CHORDS = [
    {"name": "Am9",   "root": 33, "mid": [57, 60, 64, 71], "hi": [69, 72, 76]},
    {"name": "Fmaj7", "root": 29, "mid": [57, 60, 65, 69], "hi": [69, 72, 77]},
    {"name": "Cmaj7", "root": 36, "mid": [55, 59, 64, 67], "hi": [67, 71, 76]},
    {"name": "Em7",   "root": 28, "mid": [55, 59, 62, 67], "hi": [67, 71, 74]},
]
def chord_at(bar):
    return CHORDS[(int(bar) // 2) % len(CHORDS)]

WP = R["wtpad"]; LO = R["loop"]; BP = R["blueprint"]

# ==============================================================================
# SKILL 1 (source): Animated wavetable pad (cinematic-synth-C9XS3gjkhVU)
# ==============================================================================
# Wavetable frames: 0 = warm sine/triangle-ish, 1 = soft triangle+saw, 2 = rounded saw, 3 = brighter saw
FRAMES = [
    [(1, 1.0), (2, 0.18), (3, 0.08), (4, 0.02)],
    [(1, 1.0), (2, 0.30), (3, 0.22), (4, 0.10), (5, 0.06), (6, 0.03)],
    [(k, 1.0 / k ** 1.05) for k in range(1, 17)],
    [(k, 1.0 / k ** 0.85) for k in range(1, 25)],
]
def wt_osc(f0, tv, pos, max_hz):
    """pos array in [0,1]; morph across 4 frames via linear interpolation of harmonic amplitudes."""
    y = np.zeros_like(tv)
    p = np.clip(pos, 0.0, 1.0) * (len(FRAMES) - 1)
    kmax = int(min(32, max_hz / f0))
    for k in range(1, kmax + 1):
        amps = np.array([dict(fr).get(k, 0.0) for fr in FRAMES])
        i0 = np.minimum(p.astype(int), len(FRAMES) - 2)
        fr = p - i0
        a = amps[i0] * (1 - fr) + amps[i0 + 1] * fr
        y += a * np.sin(2.0 * np.pi * k * f0 * tv)
    return y * 0.45

def lfo_pos_curve(tt, t_note_on):
    # step 1: tempo-synced LFO, retrigger OFF -> phase from absolute timeline, continuous across notes
    lf = np.sin(2 * np.pi * tt / (WP["lfoBars"] * BAR))
    # step 2: LFO attack -> modulation depth swells in while the note is held
    att = 1.0 - np.exp(-np.maximum(0.0, tt - t_note_on) / WP["lfoAttackSec"])
    return lf, att

def hp_env_curve(tt, t_on, t_off):
    # step 4: HP cutoff starts at peak, ~1.5 s slope down to set cutoff (sustain raised so it doesn't dip too far)
    # step 5: long release -> filter sweeps back up on note release
    down = WP["hpSetHz"] + (WP["hpPeakHz"] - WP["hpSetHz"]) * np.exp(-np.maximum(0.0, tt - t_on) / (WP["hpSlopeSec"] / 2.3))
    rel = np.clip((tt - t_off) / WP["hpReleaseSec"], 0.0, 1.0)
    return down + (WP["hpPeakHz"] - down) * rel * 0.6

def render_animated_pad(total_s, attack_s):
    ns = int(round(total_s * SR))
    tt = np.arange(ns) / SR
    o1 = np.zeros((ns, 2)); o2 = np.zeros((ns, 2))
    b = 0
    while tb(b) < total_s:
        ch = chord_at(b)
        t_on = tb(b)
        dur = 2.0 * BAR + 1.0
        nseg = int(round(dur * SR))
        ts = np.arange(nseg) / SR
        tabs = ts + t_on
        env = np.minimum(1.0, ts / 0.06) * np.minimum(1.0, np.maximum(0.0, (dur - ts) / 1.0))
        lf, att = lfo_pos_curve(tabs, t_on)
        pos1 = WP["posCenter"] + WP["posDepth"] * lf * att
        pos2 = WP["posCenter"] + 0.08 + WP["posDepth"] * 0.8 * lf * att
        # step 3: oscillators panned apart; same LFO inverted on pans
        pan1 = -WP["panBase"] + WP["panDepth"] * lf * att
        pan2_ = WP["panBase"] - WP["panDepth"] * lf * att
        notes = ch["mid"] + [ch["hi"][0]]
        seg1 = np.zeros((nseg, 2)); seg2 = np.zeros((nseg, 2))
        for m in notes:
            f0 = hz(m)
            s1 = wt_osc(f0 * 2 ** (-5.0 / 1200.0), ts, pos1, WP["sawMaxHz"])
            s2 = wt_osc(f0 * 2 ** (5.0 / 1200.0), ts, pos2, WP["sawMaxHz"])
            sub = 0.30 * np.sin(2 * np.pi * f0 * 0.5 * ts)
            seg1 += np.stack([(s1 + sub) * env * 0.12] * 2, 1)
            seg2 += np.stack([s2 * env * 0.12] * 2, 1)
        # apply time-varying pan per segment
        g1L = np.cos((pan1 + 1) * np.pi / 4) * np.sqrt(2); g1R = np.sin((pan1 + 1) * np.pi / 4) * np.sqrt(2)
        g2L = np.cos((pan2_ + 1) * np.pi / 4) * np.sqrt(2); g2R = np.sin((pan2_ + 1) * np.pi / 4) * np.sqrt(2)
        seg1 = np.stack([seg1[:, 0] * g1L, seg1[:, 1] * g1R], 1)
        seg2 = np.stack([seg2[:, 0] * g2L, seg2[:, 1] * g2R], 1)
        # steps 4-5: HP filter envelope per note (frequency target)
        fc = hp_env_curve(tabs, t_on, t_on + 2.0 * BAR)
        seg1 = sweep_hp2(seg1, fc); seg2 = sweep_hp2(seg2, fc)
        put(o1, seg1, t_on); put(o2, seg2, t_on)
        b += 2
    pad = o1 + o2
    # step 6: noise-type unison air, faded in by an envelope (sustain high -> fades in)
    nr = np.random.default_rng(R["seed"] + 77)
    nzL = bwbp(WP["noiseBandHz"][0], WP["noiseBandHz"][1], nr.standard_normal(ns), 2)
    nzR = bwbp(WP["noiseBandHz"][0], WP["noiseBandHz"][1], nr.standard_normal(ns), 2)
    nenv = np.zeros(ns)
    b = 0
    while tb(b) < total_s:
        i0 = int(tb(b) * SR); i1 = min(ns, int((tb(b) + 2 * BAR + 1.0) * SR))
        tn = (np.arange(i1 - i0) / SR)
        nenv[i0:i1] = np.maximum(nenv[i0:i1], (1.0 - np.exp(-tn / WP["noiseFadeSec"])) * np.minimum(1.0, ((2 * BAR + 1.0) - tn) / 1.0))
        b += 2
    amp = np.sqrt(sm(pad.mean(1) ** 2, 200.0))
    amp /= (np.percentile(amp, 90) + 1e-12)
    noise = np.stack([nzL, nzR], 1) * (nenv * np.clip(amp, 0, 1.5) * WP["noiseUnisonLevel"])[:, None]
    pad = pad + noise
    # overall attack ramp of the source pad (kept aside for step 7 of the loop skill)
    pad *= np.minimum(1.0, tt / max(attack_s, 0.01))[:, None] ** 1.5
    return pad

# ==============================================================================
# SKILL 2: Bar-length pad loop with overlapped restored start (cinematic-synth-UwkOSag2-z0)
# ==============================================================================
LOOP_N = int(round(LO["bars"] * BAR * SR))
OV_N = int(round(LO["overlapMs"] / 1000.0 * SR))
ATT_N = int(round(LO["attackBars"] * BAR * SR))
stretch = 1.0 + LO["renderExtraBars"] / LO["bars"]
# source: attack (2 bars) + stable middle rendered slightly long so it can be stretched to exactly 8 bars + overlap material
src_mid_n = int(round((LOOP_N + OV_N) * stretch))
src_total_s = (ATT_N + src_mid_n + int(2.0 * SR)) / SR
pad_src = render_animated_pad(src_total_s, LO["sourceAttackSec"])
sf.write(os.path.join(HERE, "pad_source.wav"), pad_src.astype(np.float32), SR, subtype="PCM_24")
attack_part = pad_src[:ATT_N].copy()
mid = pad_src[ATT_N:ATT_N + src_mid_n].copy()
# step 2: stretch region to exact bar length (8 bars + overlap), resample
target_n = LOOP_N + OV_N + 1000
mid_st = np.stack([sg.resample(mid[:, c], target_n) for c in range(2)], 1)
info["loop_stretch_ratio"] = round(stretch, 4)
# step 2/3: cut at zero crossings (start rising, end falling) — nudge region start to rising ZC, end to falling ZC
mono_m = mid_st.mean(1)
def rising_zc(x, i, rng_=3000):
    for k in range(rng_):
        for c in (i + k, i - k):
            if 1 <= c < len(x) - 1 and x[c - 1] <= 0 < x[c]:
                return c
    return i
def falling_zc(x, i, rng_=3000):
    for k in range(rng_):
        for c in (i + k, i - k):
            if 1 <= c < len(x) - 1 and x[c - 1] >= 0 > x[c]:
                return c
    return i
s0 = rising_zc(mono_m, 0 + 1, rng_=400)
info['loop_start_trim_samples'] = int(s0)
# step 4: trim start by OV; removed beginning is the crossfade material; restore it overlapping the end
removed = mid_st[s0:s0 + OV_N]
body_start = s0 + OV_N
e_target = body_start + LOOP_N
e_end = falling_zc(mono_m, min(e_target, len(mono_m) - 2))
# continuation past the loop end (the ending that overlaps the restored start)
tail_needed = OV_N
cont = mid_st[body_start + LOOP_N - OV_N: body_start + LOOP_N]
body = mid_st[body_start: body_start + LOOP_N].copy()
# make loop exactly LOOP_N: last OV samples = equal-power crossfade of ending continuation with removed start
xf = np.linspace(0.0, 1.0, OV_N)
fo = np.cos(xf * np.pi / 2)[:, None]; fi = np.sin(xf * np.pi / 2)[:, None]
loop = body.copy()
loop[LOOP_N - OV_N:] = body[LOOP_N - OV_N:] * fo + removed * fi
info["loop_len_bars"] = round(LOOP_N / SR / BAR, 3)
info["loop_start_rising_zc"] = bool(mono_m[s0 - 1] <= 0 < mono_m[s0])
lm = loop.mean(1)
# step 3: waveform direction at loop start / end
info["loop_start_slope"] = round(float(lm[1] - lm[0]), 6)
info["loop_end_slope"] = round(float(lm[-1] - lm[-2]), 6)
# step 5/6: consolidated seam check — wrap step vs typical step, and level continuity
dbl = np.concatenate([loop, loop], 0).mean(1)
steps = np.abs(np.diff(dbl))
seam = float(abs(dbl[LOOP_N] - dbl[LOOP_N - 1]))
ref = float(np.percentile(steps, 99.9))
w50 = int(0.05 * SR)
info["loop_wrap_step"] = round(seam, 6)
info["loop_ref_step_p999"] = round(ref, 6)
info["loop_wrap_ok"] = bool(seam <= max(0.002, 1.5 * ref))
info["loop_wrap_level_diff_db"] = round(abs(db(dbl[LOOP_N - w50:LOOP_N]) - db(dbl[LOOP_N:LOOP_N + w50])), 2)
sf.write(os.path.join(HERE, "pad_loop_consolidated.wav"), loop.astype(np.float32), SR, subtype="PCM_24")

# tile the loop across the track
pad_tiled = np.zeros((N, 2))
pos = 0
while pos < N:
    L = min(LOOP_N, N - pos)
    pad_tiled[pos:pos + L] += loop[:L]
    pos += LOOP_N
# step 7: original attack in front, long fade into the loop body
af = int(round(LO["attackFadeSec"] * SR))
atk = np.zeros((N, 2))
La = min(ATT_N, N)
atk[:La] = attack_part[:La]
w = np.ones(N)
w[:af] = np.sin(np.linspace(0, np.pi / 2, af)) ** 2   # fade in (was overwritten by the fade-out -> jump at 1.33 s)
w[ATT_N:] = 0.0
if ATT_N > af:
    w[ATT_N - af:ATT_N] *= np.cos(np.linspace(0, np.pi / 2, af)) ** 2
atk *= w[:, None]
# tiled loop fades in under the attack over the same long fade window
wl = np.ones(N)
wl[:ATT_N - af] = 0.0
wl[ATT_N - af:ATT_N] = np.sin(np.linspace(0, np.pi / 2, af)) ** 2
pad_looped = atk + pad_tiled * wl[:, None]

# step 8: hide repetition — unsynced chorus + noise texture moved by a slow unsynced LFO
def chorus(x, rate, base_ms, depth_ms, wet, phase=0.0):
    n = len(x); idx = np.arange(n)
    out = np.zeros_like(x)
    for c in range(2):
        d = (base_ms + depth_ms * np.sin(2 * np.pi * rate * idx / SR + phase + c * np.pi / 2)) / 1000.0 * SR
        out[:, c] = np.interp(idx - d, idx, x[:, c])
    return x * (1 - wet) + out * wet
pad_ch = chorus(pad_looped, LO["chorusRateHz"], LO["chorusBaseMs"], LO["chorusDepthMs"], LO["chorusWet"])
nr2 = np.random.default_rng(R["seed"] + 91)
tex = np.stack([bwbp(1800.0, 6000.0, nr2.standard_normal(N), 2), bwbp(1800.0, 6000.0, nr2.standard_normal(N), 2)], 1)
tex_lfo = 0.5 + 0.5 * np.sin(2 * np.pi * LO["noiseTexRateHz"] * t + 1.0)
pad_amp = np.sqrt(sm(pad_ch.mean(1) ** 2, 300.0)); pad_amp /= (np.percentile(pad_amp, 90) + 1e-12)
pad_ch = pad_ch + tex * (tex_lfo * LO["noiseTexLevel"] * np.clip(pad_amp, 0, 1.5))[:, None]
# step 9: little delay + reverb smear, gentle compression, EQ dip around 250 Hz
d_n = int(round(LO["delayBeats"] * BEAT * SR))
dl = np.zeros_like(pad_ch)
fb = LO["delayFb"]
buf = np.zeros_like(pad_ch)
sig = pad_ch.copy()
for rep in range(1, 5):
    shifted = np.zeros_like(pad_ch)
    if rep * d_n < N:
        shifted[rep * d_n:] = sig[:N - rep * d_n][:, ::-1] if rep % 2 else sig[:N - rep * d_n]
    dl += shifted * fb ** (rep - 1)
dl = bw("low", 5000.0, bw("high", 300.0, dl, 2), 2)
pad_fx = pad_ch + dl * LO["delayWet"]
pad_fx = soft_reverb(pad_fx, rt60=LO["reverbRt60"], wet=LO["reverbWet"], lp_hz=6500.0, hp_hz=160.0, seed_off=23)
# gentle compressor (2:1 above -24 dBFS, smoothed)
lvl = 20 * np.log10(np.sqrt(sm(pad_fx.mean(1) ** 2, 30.0)) + 1e-9)
over = np.maximum(0.0, lvl - (-24.0))
gred = over * (1.0 - 1.0 / LO["compRatio"])
pad_fx = pad_fx * (10 ** (-sm(gred, 80.0) / 20.0))[:, None]
info["loop_comp_max_gr_db"] = round(float(gred.max()), 2)
# EQ dip 200-300 Hz (peaking, Q ~1.2)
bq, aq = sg.iirpeak(LO["eqDipHz"], 1.2, fs=SR)
peak_part = sg.lfilter(bq, aq, pad_fx, axis=0)
pad_fx = pad_fx + peak_part * (10 ** (LO["eqDipDb"] / 20.0) - 1.0)
pad_bus = pad_fx

# ==============================================================================
# SKILL 3: Ambient track blueprint (cinematic-synth-uUOXzvOa7po)
# ==============================================================================
RM = R["dummyRoleMap"]
def gate_from_map(ranges, fade_in_s=1.5, fade_out_s=2.0):
    g = np.zeros(N)
    for b0, b1 in ranges:
        i0, i1 = int(tb(b0) * SR), min(N, int(tb(b1) * SR))
        seg = np.ones(i1 - i0)
        fi_n = min(len(seg), int(fade_in_s * SR)); fo_n = min(len(seg), int(fade_out_s * SR))
        seg[:fi_n] *= np.sin(np.linspace(0, np.pi / 2, fi_n)) ** 2
        seg[-fo_n:] *= np.cos(np.linspace(0, np.pi / 2, fo_n)) ** 2
        g[i0:i1] = np.maximum(g[i0:i1], seg)
    return g

# step 3: soundscape — long slow notes in key, floaty and dark-ish
sound = np.zeros((N, 2))
b = 0
while b < NB:
    ch = chord_at(b)
    dur = 4.0 * BAR + 2.0
    ns_ = int(dur * SR); ts = np.arange(ns_) / SR
    env = np.minimum(1.0, ts / 2.0) * np.minimum(1.0, np.maximum(0.0, (dur - ts) / 2.0))
    for vi, m in enumerate([ch["root"] + 12, ch["root"] + 19]):
        f0 = hz(m)
        y = np.sin(2 * np.pi * f0 * ts) + 0.25 * np.sin(2 * np.pi * 2 * f0 * ts) + 0.08 * np.sin(2 * np.pi * 3 * f0 * ts)
        put(sound, pan2(y * env * 0.18, -0.4 + 0.8 * vi), tb(b))
    b += 4
sound = bw("low", BP["soundscapeLpHz"], sound, 4)  # dark-ish (source ~215 Hz; raised to keep body, see notes)
sound *= gate_from_map(RM["soundscape"], 0.6, 3.0)[:, None]   # fade in with the pad so the intro does not start dark then brighten

# step 5: bass — one-bar idea stretched: each root lasts 2 bars (slow time), 24 dB LP, light narrow unison, octave down,
# free-running slow LFO (8 bars) on cutoff at low depth, long attack/release, 2 voices
bass = np.zeros((N, 2))
for b in range(0, NB, 2):
    ch = chord_at(b)
    dur = 2.0 * BAR + BP["bassReleaseSec"]
    ns_ = int(dur * SR); ts = np.arange(ns_) / SR
    env = np.minimum(1.0, ts / BP["bassAttackSec"]) * np.minimum(1.0, np.maximum(0.0, (dur - ts) / BP["bassReleaseSec"]))
    f0 = hz(ch["root"])  # already low octave (A1..E1)
    y = np.zeros(ns_)
    for v in range(BP["bassVoices"]):
        det = (v - (BP["bassVoices"] - 1) / 2) * BP["bassUnisonCents"]
        fv = f0 * 2 ** (det / 1200.0)
        y += sum((1.0 / k ** 1.1) * np.sin(2 * np.pi * k * fv * ts) for k in range(1, 13) if k * fv < 6000)
    y = y / BP["bassVoices"] + 0.8 * np.sin(2 * np.pi * f0 * ts)
    put(bass, pan2(y * env * 0.22, 0.0), tb(b))
bass_lfo = np.sin(2 * np.pi * t / (BP["bassLfoBars"] * BAR) + 0.4)  # free-running (not reset per note)
bass = sweep_lp(bass, BP["bassLpHz"] * 2 ** (BP["bassLfoDepthOct"] * bass_lfo), order_kind="lp")
bass = sweep_lp(bass, BP["bassLpHz"] * 2 ** (BP["bassLfoDepthOct"] * bass_lfo), order_kind="lp")
bass = bw("low", BP["bassLpHz"] * 1.6, bass, 2)
bass = bw("high", 28.0, bass, 2)
bass *= gate_from_map(RM["bass"], 2.0, 3.0)[:, None]
_bm, _bs = ms(bass); bass = from_ms(_bm, np.zeros_like(_bs))

# step 8: sequence — simple eighth-note pattern, slow 4-bar LFO movement, restrained
def seq_note(midi, vel):
    nn = int(0.45 * SR); tn = np.arange(nn) / SR
    f0 = hz(midi)
    env = np.minimum(1.0, tn / 0.012) * np.exp(-tn / 0.16)
    y = np.sin(2 * np.pi * f0 * tn) * 0.8 + np.sin(2 * np.pi * 2 * f0 * tn) * 0.18 + np.sin(2 * np.pi * 3 * f0 * tn) * 0.06
    return y * env * vel * 0.35
seq = np.zeros((N, 2))
pat = [0, 2, 1, 3, 2, 1, 3, 2]
for b in range(NB):
    ch = chord_at(b)
    tones = ch["mid"]
    for s8 in range(8):
        m = tones[pat[(s8 + b) % 8]]
        put(seq, pan2(seq_note(m, 0.85 if s8 % 2 == 0 else 0.65), -0.3 if s8 % 2 == 0 else 0.3), tb(b) + s8 * 0.5 * BEAT)
seq_lfo = np.sin(2 * np.pi * t / (BP["seqLfoBars"] * BAR))
seq = sweep_lp(seq, 1800.0 * 2 ** (0.5 * seq_lfo))
seq_g = gate_from_map(RM["sequence"], 2.0, 2.5)
# sequence softens (not vanishes) — return near end already quieter via level
seq *= seq_g[:, None]

# step 6: sparse lead, off-grid floating phrases from the root, warm mid register (A3..E5? keep <= C5)
def lead_note(midi, dur_s, vel=0.75):
    nn = int(round((dur_s + 0.9) * SR)); tn = np.arange(nn) / SR
    f0 = hz(midi)
    env = np.minimum(1.0, tn / 0.12) * np.minimum(1.0, np.maximum(0.0, (dur_s + 0.9 - tn) / 0.9)) * np.exp(-tn / (dur_s * 1.6 + 0.5))
    y = (np.sin(2 * np.pi * f0 * tn) * 0.75 + np.sin(2 * np.pi * 2 * f0 * tn) * 0.20 * np.exp(-tn / 0.8)
         + np.sin(2 * np.pi * 3 * f0 * tn) * 0.07 + 0.25 * np.sin(2 * np.pi * f0 * 0.5 * tn))
    return bw("low", 3800.0, y * env * vel * 0.5, 2)
# (start_beat, dur_beats, midi) — deliberately off-grid offsets
phrase_A = [(0.37, 2.6, 57), (3.21, 1.7, 60), (5.13, 2.9, 64), (8.62, 2.2, 62), (11.4, 3.4, 60),
            (15.27, 2.0, 59), (17.55, 1.8, 60), (19.8, 3.0, 64), (23.3, 2.4, 62), (26.1, 4.0, 57)]
phrase_B = [(0.52, 3.0, 60), (4.1, 2.2, 64), (6.83, 2.6, 65), (10.2, 3.2, 64), (14.05, 2.0, 62),
            (16.6, 2.5, 60), (19.45, 3.6, 59), (23.7, 3.0, 57)]
lead = np.zeros((N, 2))
for start_b, phr in [(12, phrase_A), (18, phrase_B)]:
    for bt, du, m, in phr:
        put(lead, pan2(lead_note(m, du * BEAT), 0.12), tb(start_b) + bt * BEAT)
lead *= gate_from_map([[12, 24]], 1.0, 2.5)[:, None]   # step 7: lead leaves first (gone by bar 24)

# step 9: ear candy — sparse, slow, limited range (<= B4 = 71), steady pitch
def candy_note(midi, vel=0.6):
    nn = int(3.2 * SR); tn = np.arange(nn) / SR
    f0 = hz(midi)
    env = np.minimum(1.0, tn / 0.4) * np.exp(-tn / 1.1)
    y = np.sin(2 * np.pi * f0 * tn) + 0.12 * np.sin(2 * np.pi * 2 * f0 * tn) + 0.2 * np.sin(2 * np.pi * 3.01 * f0 * tn) * np.exp(-tn / 0.3)
    return y * env * vel * 0.3
candy = np.zeros((N, 2))
for (bb, m, p) in [(14.3, 69, -0.5), (19.6, 71, 0.5), (22.4, 67, -0.35), (29.2, 69, 0.4)]:
    put(candy, pan2(candy_note(min(m, 71)), p), tb(bb))

# Drums (Matt's taste: enter bar 4; not part of the ambient blueprint) — warm kick + soft snare, no hats
def deep_kick(vel=1.0):
    nk = int(round(0.45 * SR)); tk = np.arange(nk) / SR
    f_inst = 45.0 + 88.0 * np.exp(-tk / 0.028)
    ph = 2.0 * np.pi * np.cumsum(f_inst) / SR
    env = np.minimum(1.0, tk / 0.008) * np.exp(-tk / 0.16)
    return bw("low", 1100.0, np.sin(ph) * env * vel * 0.88, 2)

def soft_snare(vel=1.0, seed_off=0):
    ns_ = int(round(0.32 * SR)); ts = np.arange(ns_) / SR
    sr_ = np.random.default_rng(R["seed"] + 500 + seed_off)
    tone = np.sin(2 * np.pi * 185.0 * ts) * np.exp(-ts / 0.09) * np.minimum(1.0, ts / 0.004) * 0.6
    nz = bwbp(900.0, 3200.0, sr_.standard_normal(ns_), 2) * np.exp(-ts / 0.075) * np.minimum(1.0, ts / 0.006) * 0.55
    y = bw("low", 3400.0, tone + nz, 3) * vel * 0.6
    return pan2(y, 0.0)

kick_bus = np.zeros((N, 2)); snare_bus = np.zeros((N, 2))
drum_bars = [b for b0, b1 in RM["drums"] for b in range(b0, b1)]
for b in drum_bars:
    intense = 18 <= b < 24
    outro = b >= 26
    put(kick_bus, pan2(deep_kick(1.0 if intense else 0.84), 0.0), tb(b))
    put(kick_bus, pan2(deep_kick(0.80 if intense else 0.68), 0.0), tb(b) + 2.0 * BEAT)
    if intense:
        put(kick_bus, pan2(deep_kick(0.55), 0.0), tb(b) + 2.5 * BEAT)
    if not outro:
        put(snare_bus, soft_snare(0.9 if intense else 0.72, 1), tb(b) + 1.0 * BEAT)
        put(snare_bus, soft_snare(0.9 if intense else 0.72, 2), tb(b) + 3.0 * BEAT)
# sidechain-ish duck of bass under kick (keeps low end clear)
kick_env = np.sqrt(sm(kick_bus.mean(1) ** 2, 40.0)); kick_env /= (kick_env.max() + 1e-12)
bass *= (1.0 - 0.35 * kick_env)[:, None]

# step 10: glue — the same shared reverb on every layer
SR_RT = BP["sharedReverbRt60"]; SR_W = BP["sharedReverbWet"]
def glue(x, wet=SR_W, off=40):
    return soft_reverb(x, rt60=SR_RT, wet=wet, lp_hz=6000.0, hp_hz=180.0, seed_off=off)
pad_bus = glue(pad_bus, SR_W * 0.8, 41)
sound = glue(sound, SR_W, 41)
bass = glue(bass, 0.10, 41)
seq = glue(seq, SR_W, 41)
lead = glue(lead, SR_W + 0.08, 41)
candy = glue(candy, SR_W + 0.15, 41)
snare_bus = glue(snare_bus, 0.18, 41)

Lv = R["levels"]
mix = (pad_bus * Lv["padLoop"] + sound * Lv["soundscape"] + bass * Lv["bass"]
       + kick_bus * Lv["kick"] + snare_bus * Lv["snare"] + seq * Lv["sequence"]
       + lead * Lv["lead"] + candy * Lv["earCandy"])
for nm, bb in [("pad", pad_bus), ("sound", sound), ("bass", bass), ("kick", kick_bus), ("snare", snare_bus), ("seq", seq), ("lead", lead), ("candy", candy)]:
    info["lvl_" + nm] = round(db(bb), 1)

# ==============================================================================
# MASTER
# ==============================================================================
Mm = R["master"]
Mn, Sd = ms(mix)
Sd = bw("high", Mm["monoSideBelowHz"], Sd, 4)
mix = from_ms(Mn, Sd)
mix -= mix.mean(0)
fo_start = int(tb(NB - 0.8) * SR)
fo_end = int((T - 0.15) * SR)
fo_n = max(1, fo_end - fo_start)
mix[fo_start:fo_end] *= (0.5 * (1.0 + np.cos(np.pi * np.linspace(0.0, 1.0, fo_n))))[:, None]
mix[fo_end:] = 0.0
mix[:int(0.002 * SR)] = 0.0

meter = pyln.Meter(SR)
ceil = 10.0 ** (Mm["ceilingDb"] / 20.0)
gr_max = 0.0
for _ in range(4):
    cur_lufs = float(meter.integrated_loudness(mix))
    mix *= 10.0 ** ((Mm["targetLufs"] - cur_lufs) / 20.0)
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

res = metrics.compute(mix, {"limiter_gr_db": gr_max}, R.get("category", "pad"), False, tb(NB), start_body_s=0.0, f_low=hz(33), bar_s=BAR)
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
    return float(np.median((P_ * f_[:, None]).sum(0) / (P_.sum() + 1e-12)))
blocks = [s["b"] for s in R["sections"]]
sec = lambda b0, b1: mix[int(tb(b0) * SR):int(min(tb(b1), T) * SR)]
info["section_peaks_dbfs"] = [round(float(20 * np.log10(np.max(np.abs(sec(a, b))) + 1e-12)), 1) for a, b in blocks]
res["checks"] = {
    "click_scan_n": len(clicks),
    "click_scan_times_s": clicks[:20],
    "section_lufs": [round(float(meter.integrated_loudness(sec(a, b))), 1) for a, b in blocks],
    "section_centroid_hz": [round(cent(sec(a, b)), 1) for a, b in blocks],
    "info": info,
}
open(OUT + ".stats.json", "w").write(json.dumps(res, indent=2) + "\n")
print(json.dumps(res))
