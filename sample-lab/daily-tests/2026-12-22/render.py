#!/usr/bin/env python3
"""Render 2026-12-22 — Quiet Sheen (sFckKx8rsCs + -nExQ2gNkTk + bXd6Fys0raw)."""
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
BEATS = R["beats"]
NB = R["bars"]
BEAT = 60.0 / BPM
BAR = BEAT * BEATS
T = NB * BAR + R["tailSec"]
N = int(round(T * SR))
t = np.arange(N) / SR
tb = lambda b: b * BAR
hz = lambda m: 440.0 * (2.0 ** ((m - 69.0) / 12.0))

rng = np.random.default_rng(20261222)
info = {}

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
    if kind == "highshelf":
        b = np.array([A*((A+1)+(A-1)*cw+sq), -2*A*((A-1)+(A+1)*cw), A*((A+1)+(A-1)*cw-sq)])
        a = np.array([(A+1)-(A-1)*cw+sq, 2*((A-1)-(A+1)*cw), (A+1)-(A-1)*cw-sq])
    else:
        b = np.array([A*((A+1)-(A-1)*cw+sq), 2*A*((A-1)-(A+1)*cw), A*((A+1)-(A-1)*cw-sq)])
        a = np.array([(A+1)+(A-1)*cw+sq, -2*((A-1)+(A+1)*cw), (A+1)+(A-1)*cw-sq])
    return lfilter(b / a[0], a / a[0], x, axis=0)

def band_energy_db(x, f1, f2):
    mono = x.mean(1) if x.ndim > 1 else x
    X = np.abs(np.fft.rfft(mono)) ** 2
    f = np.fft.rfftfreq(len(mono), 1.0 / SR)
    m = (f >= f1) & (f < f2)
    return float(10.0 * np.log10(X[m].sum() / (X.sum() + 1e-12) + 1e-12))

def band_rms_db(x, f1, f2):
    mono = x.mean(1) if x.ndim > 1 else x
    y = bw("band", [f1, f2], mono, 3)
    return db(y)

def fdn_verb(x, rt60, seed, damp=6500.0):
    """Deterministic stereo FFT-convolution reverb with smooth onset (click-free)."""
    r = np.random.default_rng(seed)
    n_len = len(x)
    out = np.zeros((n_len, 2))
    ir_len = min(int((rt60 * 1.4 + 0.2) * SR), SR * 5)
    tt = np.arange(ir_len) / SR
    env = np.exp(-6.907755 * tt / max(rt60, 0.05))
    onset = np.minimum(tt / 0.014, 1.0) ** 2
    ir = r.standard_normal((ir_len, 2)) * (env * onset)[:, None]
    ir = bw("low", damp, bw("high", 90.0, ir, 2), 2)
    ir /= (np.sqrt(np.mean(ir ** 2)) * np.sqrt(ir_len) + 1e-9)
    for ch in range(2):
        out[:, ch] = sg.fftconvolve(x[:, ch], ir[:, ch], mode="full")[:n_len]
    return out

def ping_pong(x, delay_s, fb=0.38, damp=5500.0):
    """Stereo ping-pong delay."""
    d = int(round(delay_s * SR))
    out = np.zeros_like(x)
    inp = x.copy()
    cur = inp.copy()
    for tap in range(1, 7):
        g = fb ** tap
        if g < 0.01:
            break
        shifted = np.zeros_like(x)
        off = tap * d
        if off < len(x):
            if tap % 2 == 1:
                shifted[off:, 0] = cur[:-off, 1] * g
                shifted[off:, 1] = cur[:-off, 0] * g * 0.65
            else:
                shifted[off:, 0] = cur[:-off, 0] * g * 0.65
                shifted[off:, 1] = cur[:-off, 1] * g
            out += bw("low", damp, shifted, 1)
    return out

def chorus_st(x, rate_hz=0.28, depth_ms=4.0):
    """Deterministic smooth stereo chorus (no pitch wobble on fundamental, subtle stereo width)."""
    n = len(x)
    tt = np.arange(n) / SR
    base = 0.012 * SR
    dep = (depth_ms / 1000.0) * SR
    idx = np.arange(n, dtype=np.float64)
    iL = np.clip(idx - (base + dep * np.sin(2 * np.pi * rate_hz * tt)), 0, n - 1)
    iR = np.clip(idx - (base + dep * np.sin(2 * np.pi * rate_hz * tt + np.pi * 0.65)), 0, n - 1)
    wL = np.interp(iL, idx, x[:, 0])
    wR = np.interp(iR, idx, x[:, 1])
    return 0.72 * x + 0.28 * np.stack([wL, wR], 1)

def var_lpf_4pole(x, cut_hz, blk=1024):
    """Time-varying 4-pole (24 dB/oct) cascaded one-pole LPF."""
    out = np.zeros_like(x)
    ch = 2 if x.ndim > 1 else 1
    st = np.zeros((4, ch)) if ch == 2 else np.zeros(4)
    for i in range(0, len(x), blk):
        j = min(i + blk, len(x))
        fc = float(np.clip(cut_hz[i], 40.0, SR * 0.42))
        a = np.exp(-2.0 * np.pi * fc / SR)
        b0 = 1.0 - a
        seg = x[i:j]
        for p in range(4):
            seg, zf = lfilter([b0], [1.0, -a], seg, axis=0, zi=st[p:p+1] * a if ch == 2 else np.array([st[p] * a]))
            st[p] = zf[0] / max(a, 1e-9)
        out[i:j] = seg
    return out

def chord_at_bar(bar_idx):
    chords = R["chords8"]
    return chords[(bar_idx // 2) % len(chords)]

# ==============================================================================
# SKILL 1 (sFckKx8rsCs): THREE-LAYER 8-BAR AMBIENT LOOP
# Layer 1: Wavetable Pad (4-pole LPF, ~3 s slow attack, 0.1 Hz unipolar LFO,
#          5-voice unison, chorus -> ping-pong delay -> reverb)
# ==============================================================================
PP = R["pad"]
pad_raw = np.zeros((N, 2))
# 5 unison voices symmetrically detuned around 0 cents (fixed pitches, zero LFO pitch wobble)
detunes = np.linspace(-PP["detuneCents"], PP["detuneCents"], PP["unisonVoices"])
pans = np.linspace(-0.92, 0.92, PP["unisonVoices"])

for b_start in range(0, NB, 2):
    ch = chord_at_bar(b_start)
    dur_s = 2 * BAR + PP["releaseSec"]
    n_seg = int(round(dur_s * SR))
    ts = np.arange(n_seg) / SR
    # Slowed fade-in curve (~3 s attack) + smooth release
    att = (0.38 + 0.62 * (np.clip(ts / PP["attackSec"], 0.0, 1.0) ** 1.50)) if b_start == 0 else (np.clip(ts / PP["attackSec"], 0.0, 1.0) ** 1.65)
    rel = np.clip((dur_s - ts) / PP["releaseSec"], 0.0, 1.0) ** 1.4
    env = att * rel
    # Wavetable morph factor (gentle harmonic crossfade between warm triangle-like & soft saw-like frame)
    morph = 0.5 + 0.5 * np.sin(2 * np.pi * 0.06 * ts + b_start * 0.4)
    seg_st = np.zeros((n_seg, 2))
    for note in ch["notes"]:
        f0 = hz(note)
        for v_idx, (dc, pv) in enumerate(zip(detunes, pans)):
            fv = f0 * (2.0 ** (dc / 1200.0))
            ph = 2 * np.pi * fv * ts + (note * 0.73 + v_idx * 1.19)
            # Frame A: warm odd-weighted wavetable; Frame B: rich harmonic wavetable
            wA = sum((0.75 ** (k - 1)) * np.sin(k * ph) for k in range(1, 9))
            wB = sum((1.0 / (k ** 0.82)) * np.sin(k * ph) for k in range(1, 19))
            osc = ((1.0 - morph) * wA + morph * wB) / (len(ch["notes"]) * PP["unisonVoices"])
            seg_st += pan2(osc, pv)
    # Reduced sub-oscillator level (step 2)
    f_sub = hz(ch["root"])
    sub_osc = PP["subLevel"] * np.sin(2 * np.pi * f_sub * ts) * 0.25
    seg_st += np.stack([sub_osc, sub_osc], 1)
    seg_st *= env[:, None]
    put(pad_raw, seg_st, tb(b_start), 1.0)

# Step 3: 0.1 Hz classic LFO in unipolar mode [0..1] modulating 4-pole LPF cutoff
lfo_uni = 0.5 * (1.0 - np.cos(2 * np.pi * PP["lpfLfoHz"] * t))
pad_cut = PP["lpfBaseHz"] + PP["lpfLfoDepthHz"] * lfo_uni
pad_filt = var_lpf_4pole(pad_raw, pad_cut)
pad_filt = bw("high", 135.0, pad_filt, 2)
# Chain: chorus -> ping-pong delay -> reverb
pad_ch = chorus_st(pad_filt, PP["chorusRateHz"], PP["chorusDepthMs"])
pad_dl = pad_ch + PP["delayMix"] * ping_pong(pad_ch, 0.75 * BEAT, fb=0.38, damp=8500.0)
pad_st = pad_dl + PP["verbMix"] * fdn_verb(pad_dl, PP["verbRt60"], 101, damp=11500.0)
pad_st = nm(pad_st) * R["levels"]["pad"]

# ==============================================================================
# SKILL 1 Layer 2: Octave-down Saw Drone Bass (+ Skill 3: 1-note intro/outro bass
# & isolated sub-bass outside mid-bass group)
# ==============================================================================
DB = R["droneBass"]
midbass_mono = np.zeros(N)
sub_mono = np.zeros(N)

def synth_saw_drone_note(midi_note, dur_s, lpf_base, lpf_bloom, feg_att):
    n_s = int(round(dur_s * SR))
    ts = np.arange(n_s) / SR
    # Pitched down 1 octave (step 4)
    f0 = hz(midi_note)
    # Band-limited sawtooth with slight shape tweak (odd/even blend)
    max_h = min(18, int((SR * 0.40) / max(f0, 20.0)))
    osc = np.zeros(n_s)
    for k in range(1, max_h + 1):
        amp = (1.0 / k) * (1.08 if k % 2 == 1 else 0.90)  # slight shape tweak
        osc += amp * np.sin(2 * np.pi * k * f0 * ts + k * 0.15)
    osc = np.tanh(osc * 0.95)
    # FEG slow attack bloom
    feg = np.clip(ts / max(feg_att, 0.05), 0.0, 1.0) ** 1.2
    cut = lpf_base + lpf_bloom * feg
    y = var_lpf_4pole(osc, cut)
    # Smooth amp envelope (18 ms anti-click attack, 90 ms release)
    env = np.clip(ts / 0.018, 0.0, 1.0) * np.clip((dur_s - ts) / 0.09, 0.0, 1.0)
    return y * env

def synth_clean_sub_note(midi_note, dur_s):
    n_s = int(round(dur_s * SR))
    ts = np.arange(n_s) / SR
    f0 = hz(midi_note)
    y = np.sin(2 * np.pi * f0 * ts) + 0.10 * np.sin(4 * np.pi * f0 * ts)
    env = np.clip(ts / 0.022, 0.0, 1.0) * np.clip((dur_s - ts) / 0.09, 0.0, 1.0)
    return y * env

# Subtractive arrangement (Skill 3):
# - Bars 0-4 (Intro): NO bass (pad only)
# - Bars 4-8 (Groove A): 1-note repeating A1 intro bass (Step 5), gradually filtered in
# - Bars 8-12 (Breakdown): NO bass
# - Bars 12-16 (Drop 1) & Bars 16-22 (Main Drop): full chord-following drone bass + isolated sub
# - Bars 22-24 (Outro part 1): simplified 1-note A1 outro pedal fading out
# - Bars 24-26 (Outro part 2): NO bass
for b in range(4, 8):
    frac = (b - 4) / 3.0
    cut_b = DB["introFilterStartHz"] + frac * (DB["introFilterEndHz"] - DB["introFilterStartHz"])
    # Repeating 1-note A1 (midi 45 -> 33 octave down) pulsing gently every 2 beats
    for half in range(2):
        note_y = synth_saw_drone_note(33, 2 * BEAT, cut_b * 0.65, cut_b * 0.55, 0.35)
        put(midbass_mono, note_y, tb(b) + half * 2 * BEAT, 0.78)
        sub_y = synth_clean_sub_note(33, 2 * BEAT)
        put(sub_mono, sub_y, tb(b) + half * 2 * BEAT, 0.85)

for b in list(range(12, 16)) + list(range(16, 22)):
    ch = chord_at_bar(b)
    if b % 2 == 0:
        dur = 2 * BAR
        note_y = synth_saw_drone_note(ch["bass"], dur, DB["lpfBaseHz"], DB["lpfBloomHz"], DB["fegAttackSec"])
        put(midbass_mono, note_y, tb(b), 1.0)
        sub_y = synth_clean_sub_note(ch["bass"], dur)
        put(sub_mono, sub_y, tb(b), 1.0)

# Outro bars 22-24: quiet 1-note A1 pedal
put(midbass_mono, synth_saw_drone_note(33, 2 * BAR, 190.0, 140.0, 0.90), tb(22), 0.55)
put(sub_mono, synth_clean_sub_note(33, 2 * BAR), tb(22), 0.55)

# Step 4 EQ boosting low end on drone bass + Skill 3 isolation (mid-bass HP'd at 85 Hz so isolated sub owns <85 Hz cleanly)
midbass_eq = biquad_shelf(midbass_mono, "lowshelf", DB["lowEqHz"], 0.707, DB["lowEqDb"])
midbass_iso = bw("high", 85.0, midbass_eq, 2)
midbass_iso = bw("low", 1800.0, midbass_iso, 2)
sub_iso = bw("low", 105.0, bw("high", 28.0, sub_mono, 2), 3)

# Skill 2 Step 5: Two-band low warmth on mid-bass (85-240 Hz, very light tape drive, zero fuzz)
EX = R["exciter"]
low_band = bw("band", EX["lowBandHz"], midbass_iso, 2)
low_sat = np.tanh(low_band * EX["lowDrive"]) / EX["lowDrive"]
midbass_warm = midbass_iso + EX["lowWet"] * (low_sat - low_band)

drone_st = np.stack([midbass_warm, midbass_warm], 1)
drone_st = nm(drone_st) * R["levels"]["droneBass"]
sub_st = np.stack([sub_iso, sub_iso], 1)
sub_st = nm(sub_st) * R["levels"]["sub"]

# ==============================================================================
# SKILL 1 Layer 3: 2-Octave Quarter-Note Pluck Arpeggiator
# Steady deterministic chord-tone pattern (no random pitch jitter per user taste)
# with metrically varied gate lengths, FEG attack bloom, ping-pong -> hall reverb
# ==============================================================================
PL = R["pluck"]
pluck_dry = np.zeros((N, 2))
# Steady 8-step 2-octave ascending/arching chord-tone index pattern
arp_idx = [0, 2, 4, 5, 7, 5, 4, 2]
gate_pattern = [0.62, 0.48, 0.74, 0.52, 0.80, 0.55, 0.68, 0.50]

def synth_pluck_note(midi_note, gate_s):
    dur_s = gate_s + 0.35
    n_s = int(round(dur_s * SR))
    ts = np.arange(n_s) / SR
    f0 = hz(midi_note)
    max_h = min(14, int((SR * 0.38) / max(f0, 80.0)))
    osc = np.zeros(n_s)
    for k in range(1, max_h + 1):
        amp = (1.0 / (k ** 0.88)) * (1.06 if k % 2 == 1 else 0.94)
        osc += amp * np.sin(2 * np.pi * k * f0 * ts)
    # Short amp attack (8 ms anti-click), punchy decay, short sustain
    att = np.clip(ts / (PL["ampAttackMs"] / 1000.0), 0.0, 1.0)
    dec = np.exp(-ts / max(gate_s * 0.65, 0.14))
    rel = np.clip((dur_s - ts) / 0.12, 0.0, 1.0)
    amp_env = att * (0.20 + 0.80 * dec) * rel
    # Raised FEG attack (38 ms) for gentle per-note filter movement
    feg_att = np.clip(ts / (PL["fegAttackMs"] / 1000.0), 0.0, 1.0)
    feg_dec = np.exp(-ts / max(gate_s * 0.85, 0.18))
    cut = PL["lpfBaseHz"] + (PL["lpfPeakHz"] - PL["lpfBaseHz"]) * feg_att * feg_dec
    y = var_lpf_4pole(osc, cut, blk=256) * amp_env
    return bw("low", 3400.0, bw("high", 210.0, y, 2), 3)

# Pluck active in: Breakdown (bars 8-12), Main Drop (bars 16-22), sparse Outro (bars 22-25)
pluck_bars = list(range(8, 12)) + list(range(16, 22)) + list(range(22, 25))
for b in pluck_bars:
    ch = chord_at_bar(b)
    # Build 2-octave chord tone pool (10 notes)
    pool = ch["notes"] + [n + 12 for n in ch["notes"]]
    for beat_i in range(4):
        step = ((b % 2) * 4 + beat_i) % 8
        # Sparse outro: only beats 0 and 2
        if b >= 22 and beat_i in (1, 3):
            continue
        midi_n = pool[arp_idx[step]]
        g_s = gate_pattern[step] * BEAT
        yn = synth_pluck_note(midi_n, g_s)
        pan_pos = -0.35 if (step % 2 == 0) else 0.35
        gain = 0.65 if b >= 22 else (0.85 if b < 12 else 1.0)
        put(pluck_dry, pan2(yn, pan_pos), tb(b) + beat_i * BEAT, gain)

# Step 6: ping-pong delay -> extended hall reverb with elevated high-band factor
pluck_dl = pluck_dry + PL["delayMix"] * ping_pong(pluck_dry, 0.75 * BEAT, fb=0.40, damp=9800.0)
pluck_st = pluck_dl + PL["verbMix"] * fdn_verb(pluck_dl, PL["verbRt60"], 202, damp=PL["verbHighDampHz"])
pluck_st = nm(pluck_st) * R["levels"]["pluck"]

# ==============================================================================
# STEADY MELODIC LEAD (Skill 3 Step 4: staggered lead re-entry in breakdown
# bars 10-12 -> Drop 1 bars 12-16 -> Full Main Drop bars 16-22)
# Fixed pitches, warm vocal-like synth, zero wobble
# ==============================================================================
lead_dry = np.zeros((N, 2))

def synth_lead_note(midi_note, dur_s, vel=1.0):
    n_s = int(round((dur_s + 0.35) * SR))
    ts = np.arange(n_s) / SR
    f0 = hz(midi_note)
    osc = (
        1.00 * np.sin(2 * np.pi * f0 * ts)
        + 0.46 * np.sin(4 * np.pi * f0 * ts)
        + 0.24 * np.sin(6 * np.pi * f0 * ts)
        + 0.11 * np.sin(8 * np.pi * f0 * ts)
        + 0.05 * np.sin(10 * np.pi * f0 * ts)
    )
    att = np.clip(ts / 0.065, 0.0, 1.0) ** 1.3
    rel = np.clip((dur_s + 0.35 - ts) / 0.35, 0.0, 1.0) ** 1.3
    y = bw("low", 4600.0, bw("high", 240.0, osc, 2), 2) * att * rel * vel
    return pan2(y, 0.08)

# 8-bar steady A-minor melody motif (beat_offset, midi, dur_beats, vel)
lead_motif_4bar = [
    (0.0,  76, 3.0, 0.92),  # E5
    (3.0,  74, 1.0, 0.80),  # D5
    (4.0,  72, 3.5, 0.95),  # C5
    (8.0,  71, 2.0, 0.88),  # B4
    (10.0, 72, 2.0, 0.90),  # C5
    (12.0, 76, 3.5, 0.95),  # E5
]
# Staggered intro of lead at bar 10-12 (last 2 bars of breakdown, alone with pad+pluck)
for boff, mn, dbts, vel in [(0.0, 71, 2.0, 0.72), (2.0, 72, 2.0, 0.78), (4.0, 74, 3.5, 0.84)]:
    put(lead_dry, synth_lead_note(mn, dbts * BEAT, vel), tb(10) + boff * BEAT, 1.0)

# Drop 1 (bars 12-16) and Main Drop (bars 16-22)
for start_b in [12, 16]:
    for boff, mn, dbts, vel in lead_motif_4bar:
        put(lead_dry, synth_lead_note(mn, dbts * BEAT, vel), tb(start_b) + boff * BEAT, 1.0)
# Final resolving 2-bar phrase in Main Drop bars 20-22
for boff, mn, dbts, vel in [(0.0, 79, 2.5, 0.95), (2.5, 76, 1.5, 0.85), (4.0, 72, 3.5, 0.90)]:
    put(lead_dry, synth_lead_note(mn, dbts * BEAT, vel), tb(20) + boff * BEAT, 1.0)

lead_st = lead_dry + 0.28 * ping_pong(lead_dry, 0.75 * BEAT, fb=0.34, damp=7500.0) + 0.34 * fdn_verb(lead_dry, 2.6, 303, damp=8000.0)
lead_st = nm(lead_st) * R["levels"]["lead"]

# ==============================================================================
# SKILL 2 (-nExQ2gNkTk): HIGH-FREQUENCY HARMONIC EXCITER ON SYNTH GROUP
# Step 1: Spectrum baseline (4-8 kHz, 6-12 kHz)
# Step 2: HP cutoff at 5 kHz (above 4-8 kHz target)
# Step 3: Wet-only harmonic audit comparing Tape vs Tube/Triode
# Step 4: Conservative blend on synth bus (pad + pluck + lead)
# ==============================================================================
synth_pre = pad_st + pluck_st + lead_st
pre_4_8 = band_rms_db(synth_pre, 4000.0, 8000.0)
pre_6_12 = band_rms_db(synth_pre, 6000.0, 12000.0)

# Isolate >5 kHz high band (leaves mids and lows untouched)
hf_in = bw("high", EX["cutoffHz"], synth_pre, 4)
# Normalize input scale for predictable saturation
hf_scale = np.max(np.abs(hf_in)) + 1e-9
hf_n = hf_in / hf_scale

# Wet-only audit: Tape (odd-order tanh) vs Tube/Triode (asymmetric even+odd)
wet_tape = (np.tanh(hf_n * EX["drive"]) - 0.35 * hf_n) * hf_scale * 3.0
wet_tape = bw("low", EX["lpGuardHz"], bw("high", EX["cutoffHz"], wet_tape, 2), 3)

tube_raw = np.tanh((hf_n + 0.55 * (hf_n ** 2) + 0.35 * (hf_n ** 3)) * EX["drive"])
wet_tube = (tube_raw - 0.35 * hf_n) * hf_scale * 3.0
wet_tube = bw("low", EX["lpGuardHz"], bw("high", EX["cutoffHz"], wet_tube, 2), 3)

# Remove DC from asymmetric tube saturation
wet_tube -= wet_tube.mean(0)

info["exciter_audit"] = {
    "cutoff_hz": EX["cutoffHz"],
    "pre_4_8k_db": round(pre_4_8, 2),
    "pre_6_12k_db": round(pre_6_12, 2),
    "wet_tape_rms_db": round(db(wet_tape), 2),
    "wet_tube_rms_db": round(db(wet_tube), 2),
    "selected_mode": EX["mode"],
}

wet_chosen = wet_tube if EX["mode"] == "tube" else wet_tape
# Gentle automation: conservative blend normally, slightly brighter in Main Drop (bars 16-22)
ex_env = np.full(N, EX["wetSynth"])
m_climax = (t >= tb(16)) & (t < tb(22))
ex_env[m_climax] = EX["wetClimax"]
ex_env = sm(ex_env, 350.0)
synth_post = synth_pre + wet_chosen * ex_env[:, None]

post_4_8 = band_rms_db(synth_post, 4000.0, 8000.0)
post_6_12 = band_rms_db(synth_post, 6000.0, 12000.0)
info["exciter_audit"]["post_4_8k_db"] = round(post_4_8, 2)
info["exciter_audit"]["post_6_12k_db"] = round(post_6_12, 2)
info["exciter_audit"]["lift_6_12k_db"] = round(post_6_12 - pre_6_12, 2)

# ==============================================================================
# SKILL 3 (bXd6Fys0raw): ISOLATED KICK + NON-KICK DRUMS GROUP
# Drums enter at bar 4 (12.80 s) — pad only before!
# Micro-tension: drop kick on last 2 beats of bar 15.5 and bar 21.5
# Zero hi-hats or rapid clicking textures!
# ==============================================================================
def synth_kick():
    n_k = int(round(0.42 * SR))
    ts = np.arange(n_k) / SR
    # Smooth pitch sweep 115 Hz -> 48 Hz (A1=55 Hz neighborhood, clean round punch)
    f_inst = 48.0 + 67.0 * np.exp(-ts / 0.032)
    ph = 2 * np.pi * np.cumsum(f_inst) / SR
    body = np.sin(ph) * np.exp(-ts / 0.145)
    # Soft low-mid punch click-free thump
    thump = bw("low", 700.0, np.sin(2 * np.pi * 150.0 * ts) * np.exp(-ts / 0.022), 2) * 0.20
    att = np.clip(ts / 0.008, 0.0, 1.0)
    k = (body + thump) * att
    k = np.tanh(k * 1.10)
    k = bw("low", 1400.0, bw("high", 30.0, k, 2), 3)
    return np.stack([k, k], 1)

def synth_warm_snare():
    n_s = int(round(0.32 * SR))
    ts = np.arange(n_s) / SR
    # Warm pitched body (210 -> 155 Hz) + LP-smoothed stereo brush noise (no >3.2 kHz click)
    f_inst = 155.0 + 55.0 * np.exp(-ts / 0.025)
    body = np.sin(2 * np.pi * np.cumsum(f_inst) / SR) * np.exp(-ts / 0.075)
    noise_l = rng.standard_normal(n_s)
    noise_r = rng.standard_normal(n_s)
    n_st = np.stack([noise_l, noise_r], 1)
    n_st = bw("low", 1850.0, bw("high", 400.0, n_st, 2), 4) * np.exp(-ts / 0.105)[:, None]
    att = np.clip(ts / 0.018, 0.0, 1.0)[:, None]
    sn = (np.stack([body, body], 1) * 0.58 + n_st * 0.42) * att
    return bw("high", 140.0, sn, 2)

def synth_soft_tom(freq_hz=110.0, pan_pos=-0.28):
    n_t = int(round(0.28 * SR))
    ts = np.arange(n_t) / SR
    f_inst = freq_hz + 35.0 * np.exp(-ts / 0.025)
    y = np.sin(2 * np.pi * np.cumsum(f_inst) / SR) * np.exp(-ts / 0.095) * np.clip(ts / 0.005, 0.0, 1.0)
    y = bw("low", 1400.0, bw("high", 130.0, y, 2), 2)
    return pan2(y, pan_pos)

KICK = nm(synth_kick())
SNARE = nm(synth_warm_snare())
TOM_L = nm(synth_soft_tom(110.0, -0.32))
TOM_R = nm(synth_soft_tom(146.8,  0.32))

kick_st = np.zeros((N, 2))
drums_grp = np.zeros((N, 2))

# Active drum bars: Groove A (4-8), Drop 1 (12-16), Main Drop (16-22)
for b in list(range(4, 8)) + list(range(12, 16)) + list(range(16, 22)):
    # Micro-tension (Step 6): drop kick on last 2 beats of bar 15 and bar 21
    drop_kick_late = b in (15, 21)
    # Kick on beats 0 and 2 (plus syncopated 3.5 in Main Drop, unless dropped)
    put(kick_st, KICK, tb(b) + 0.0 * BEAT, 1.0)
    if not drop_kick_late:
        put(kick_st, KICK, tb(b) + 2.0 * BEAT, 0.96)
        if b >= 16 and b % 2 == 1:
            put(kick_st, KICK, tb(b) + 3.5 * BEAT, 0.72)
    # Non-kick drums group: warm snare on beats 1 and 3, soft low-mid tom pulse in Main Drop
    sn_gain = 0.78 if b < 12 else (0.92 if b < 16 else 1.0)
    put(drums_grp, SNARE, tb(b) + 1.0 * BEAT, sn_gain)
    put(drums_grp, SNARE, tb(b) + 3.0 * BEAT, sn_gain * 0.94)
    if b >= 16:
        put(drums_grp, TOM_L, tb(b) + 1.5 * BEAT, 0.34)
        put(drums_grp, TOM_R, tb(b) + 3.5 * BEAT, 0.30)

# Drum group bus processing (isolated from kick!): gentle glue + subtle room reverb
drums_grp = np.tanh(drums_grp * 1.18) / 1.18
drums_grp = drums_grp + 0.16 * fdn_verb(drums_grp, 1.4, 404, damp=3800.0)
drums_grp = bw("high", 130.0, drums_grp, 2)

kick_st = nm(kick_st) * R["levels"]["kick"]
drums_grp = nm(drums_grp) * R["levels"]["drumsGroup"]

# ==============================================================================
# MIX, MASTER & SCORE
# ==============================================================================
mix = synth_post + drone_st + sub_st + kick_st + drums_grp
Mm = R["master"]
mix = mix + Mm["verbMix"] * fdn_verb(mix, Mm["verbRt"], 901, damp=10500.0)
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

mix -= mix.mean(0)
mix[-int(0.3 * SR):] = 0
mix[:int(0.002 * SR)] = 0
sf.write(OUT, mix.astype(np.float32), SR, subtype="PCM_24")

res = metrics.compute(mix, {"limiter_gr_db": gr_max}, R.get("category", "pad"), False, tb(NB), start_body_s=0.0, f_low=hz(28), bar_s=BAR)
res["lengthSec"] = round(T, 2)
res["lufs"] = round(meter.integrated_loudness(mix), 2)
res["drumsInSec"] = round(tb(R["drumsIn"]), 2)

# Side energy < 120 Hz diagnostic
Mn_f, Sd_f = ms(mix)
side_lo = db(bw("low", 120.0, Sd_f, 4)) - db(bw("low", 120.0, Mn_f, 4))
info["side_lt120_db"] = round(side_lo, 2)

# Click scan (>4 kHz transient spike detector)
e3 = sm(np.abs(bw("high", 4000, Mn_f, 4)), 3); e200 = sm(np.abs(bw("high", 4000, Mn_f, 4)), 200)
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
lufs_s = [round(meter.integrated_loudness(sec(a, b)), 1) for a, b in blocks]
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
