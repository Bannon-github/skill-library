#!/usr/bin/env python3
"""Render 2026-12-21 — Fifth Swell (DG8mZi4mlUM + UCIIQJSGw3w + 2a6eIEKy0BM)."""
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

rng = np.random.default_rng(20261221)
counts = {}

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
        y = sg.fftconvolve(x[:, ch], ir[:, ch], mode="full")[:n_len]
        out[:, ch] = y
    return out

# ==============================================================================
# 1. WARM STEREO PAD (bars 0-28, fixed pitches, lush stereo bed)
# ==============================================================================
pad_st = np.zeros((N, 2))
for ci, ch in enumerate(R["chords"]):
    b0, b1 = ch["b"]
    s0 = tb(b0); dur = tb(b1 - b0) + 1.2
    ln = int(dur * SR); tt = np.arange(ln) / SR
    # Smooth envelope with 0.6 s swell and 1.1 s release
    atk_pad = 0.06 if ci == 0 else 0.55
    env = np.minimum(tt / atk_pad, 1.0) ** 1.5 * np.minimum(np.maximum((dur - tt) / 1.1, 0.0), 1.0) ** 1.5
    vL = np.zeros(ln); vR = np.zeros(ln)
    for ni, midi in enumerate(ch["notes"]):
        f0 = hz(midi)
        # Fixed-pitch warm additive pad (zero pitch wobble!) with gentle stereo spread
        ph = 2.0 * np.pi * f0 * tt + (ni * 0.73 + ci * 0.41)
        sig = (
            1.00 * np.sin(ph)
            + 0.42 * np.sin(2 * ph + 0.2)
            + 0.22 * np.sin(3 * ph + 0.5)
            + 0.12 * np.sin(4 * ph + 0.9)
            + 0.08 * np.sin(5 * ph)
            + 0.05 * np.sin(6 * ph + 0.4)
            + 0.03 * np.sin(7 * ph + 1.1)
            + 0.02 * np.sin(8 * ph + 0.3)
        )
        # Slow harmonic amplitude breathing (no pitch drift!)
        breath = 0.85 + 0.15 * np.sin(2 * np.pi * (0.14 + 0.03 * ni) * tt + ni)
        sig *= breath
        p = -0.88 + 1.76 * (ni / max(len(ch["notes"]) - 1, 1))
        st = pan2(sig, p)
        vL += st[:, 0]; vR += st[:, 1]
    ch_st = np.stack([vL, vR], 1) * env[:, None]
    # Gentle tonal brightness curve per section
    cut = 6500.0 if b0 < 4 else (7500.0 if b0 < 12 else (8800.0 if b0 < 20 else (9800.0 if b0 < 24 else 6000.0)))
    ch_st = bw("low", cut, ch_st, 2)
    ch_st = bw("high", 130.0, ch_st, 2)
    put(pad_st, ch_st, s0)

pad_st = nm(pad_st) * R["levels"]["pad"]
pad_st = pad_st + 0.45 * fdn_verb(pad_st, 3.0, 101, damp=9200.0)
# Smooth sustained stereo air sheen (2.8-9.5 kHz) following pad envelope — gives open cinematic top end without clicks
air_raw = np.stack([rng.standard_normal(N), rng.standard_normal(N)], 1)
air_bed = bw("band", [2800.0, 9500.0], air_raw, 3)
pad_env_sm = sm(np.abs(pad_st.mean(1)), 350.0)
pad_env_sm = pad_env_sm / (np.max(pad_env_sm) + 1e-9)
pad_st = pad_st + nm(air_bed) * (0.072 * pad_env_sm[:, None])

# ==============================================================================
# 2. SKILL 1 (DG8mZi4mlUM): PUNCHY SYNTH BASS
#    Shared percussive envelope -> amp, 1-pole resonant LP, and osc-2 (+7 st) PD
# ==============================================================================
BS = R["bassSkill"]

def phase_distort_saw(phase_01, pd_amt):
    """CZ-style phase distortion turning sine (pd=0) into bright sawtooth (pd=1)."""
    # Map phase p in [0,1) through piecewise linear knee at w = 0.5*(1 - 0.92*pd)
    pd = np.clip(pd_amt, 0.0, 1.0)
    w = 0.5 * (1.0 - 0.92 * pd)
    warped = np.where(phase_01 < w, 0.5 * phase_01 / np.maximum(w, 1e-4), 0.5 + 0.5 * (phase_01 - w) / np.maximum(1.0 - w, 1e-4))
    return -np.cos(2.0 * np.pi * warped)

def one_pole_res_lp(x, cut_hz_arr, res):
    """Time-varying gentle 1-pole (6 dB/oct) low-pass with subtle resonant peak."""
    # Block-wise 1-pole filter (1 ms blocks) + resonant peaking at cutoff for fast exactness
    n = len(x)
    blk = 192  # 4 ms
    y = np.zeros(n)
    st1 = 0.0; st2 = 0.0
    # 1-pole LP + soft resonant feedback peak (moderate res ~0.38)
    for i in range(0, n, blk):
        j = min(i + blk, n)
        fc = float(np.clip(cut_hz_arr[i], 40.0, SR * 0.42))
        g = 1.0 - np.exp(-2.0 * np.pi * fc / SR)
        # Apply 1-pole recursively over small block in Python? Faster: use lfilter with zi!
        b = [g]; a = [1.0, -(1.0 - g)]
        seg, zf = lfilter(b, a, x[i:j], zi=[st1])
        st1 = float(zf[0])
        # Subtle resonant bump from bandpass = seg - second_pole
        seg2, zf2 = lfilter(b, a, seg, zi=[st2])
        st2 = float(zf2[0])
        bp = seg - seg2
        y[i:j] = seg + (res * 1.45) * bp
    return y

def synth_punchy_bass_note(midi, dur_s, vel=1.0):
    """Synthesize one note following DG8mZi4mlUM steps 1-8."""
    ln = int(round((dur_s + BS["envReleaseSec"]) * SR))
    tt = np.arange(ln) / SR
    f1 = hz(midi)
    f2 = f1 * (2.0 ** (BS["osc2Semi"] / 12.0))  # Step 5: +7 semitones (perfect fifth)

    # Step 6: ONE shared percussive envelope (attack 0 [1.5 ms anti-click], decay 36, sustain 0, release 30)
    atk_s = BS["envAttackMs"] / 1000.0
    atk = np.minimum(tt / max(atk_s, 1e-4), 1.0)
    dec = np.exp(-tt / BS["envDecaySec"])
    # Release taper after note-off
    rel = np.where(tt > dur_s, np.exp(-(tt - dur_s) / BS["envReleaseSec"]), 1.0)
    env1 = atk * dec * rel

    # Step 2: Osc 1 phase distortion = 100% (sine -> bright saw)
    ph1 = (f1 * tt) % 1.0
    osc1 = phase_distort_saw(ph1, BS["osc1Pd"])
    # Step 3: Stacked/fractal saw thickening at 0.08 (fixed pitch, coherent harmonics)
    osc1_frac = phase_distort_saw((2.0 * f1 * tt + 0.17) % 1.0, 0.85)
    osc1 = (1.0 - BS["osc1Fractal"]) * osc1 + BS["osc1Fractal"] * osc1_frac

    # Step 5 & 8: Osc 2 (+7 st), base PD 61/128, modulated by shared env1 (+60/128), level ~0.35
    ph2 = (f2 * tt) % 1.0
    pd2_t = np.clip(BS["osc2PdBase"] + BS["osc2PdMod"] * env1, 0.0, 1.0)
    osc2 = phase_distort_saw(ph2, pd2_t)

    # Mix osc 1 + osc 2 into Step 4 gentle 1-pole resonant LP filter (with filter gain up)
    pre = (osc1 + BS["osc2Level"] * osc2) * BS["filterGain"]
    pre = np.tanh(pre)  # gentle filter input saturation

    # Step 7: Shared env1 -> filter cutoff (closed at rest, strong mod, moderate resonance ~49/128)
    cut_t = BS["filterCutBaseHz"] + BS["filterCutEnvHz"] * (env1 ** 1.1)
    filt = one_pole_res_lp(pre, cut_t, BS["filterRes"])

    # Step 6: Shared env1 -> amp
    out = bw("low", 3600.0, filt * env1 * vel, 2)
    # Smooth end fade to zero
    fade_n = min(int(0.015 * SR), ln)
    out[-fade_n:] *= np.linspace(1.0, 0.0, fade_n)
    return out

bass_mono = np.zeros(N)
bass_notes_n = 0
# Bass enters at bar 4 (11.43 s) and plays through bar 24
# Syncopated punchy cinematic bassline (roots + occasional fifth/octave, fixed pitches)
bass_pattern = [
    (0.0, 0.50, 0, 1.00),
    (0.75, 0.45, 0, 0.82),
    (1.50, 0.50, 0, 0.90),
    (2.50, 0.45, 0, 0.88),
    (3.25, 0.45, 7, 0.76),  # fifth bounce
]
for ch in R["chords"]:
    b0, b1 = ch["b"]
    if b0 < 4 or b0 >= 24:
        continue
    root = ch["root"]
    for bar in range(b0, b1):
        for beat_off, dur_beats, semi_off, vel in bass_pattern:
            # Slight variation on 2nd bar of each chord
            if bar % 2 == 1 and beat_off == 3.25:
                semi_off = 12 if b0 >= 12 else 0
            note = synth_punchy_bass_note(root + semi_off, dur_beats * BEAT, vel)
            put(bass_mono, note, tb(bar) + beat_off * BEAT)
            bass_notes_n += 1

bass_mono = bw("high", 32.0, bass_mono, 2)
bass_mono = nm(bass_mono) * R["levels"]["bass"]
bass_st = np.stack([bass_mono, bass_mono], 1)  # Pure mono bass (<120 Hz centered!)
counts["bass_notes"] = bass_notes_n

# ==============================================================================
# 3. SKILL 2 (UCIIQJSGw3w): LAYERED DRUMS (MISSING PIECE + PHASE CHECK + RESAMPLE)
# ==============================================================================
DS = R["drumSkill"]

# --- KICK STACK ---
k_len = int(0.42 * SR); kt = np.arange(k_len) / SR
# Main kick: dull warm sub-body (E1 = 41.2 Hz)
k_freq = DS["kickRootHz"] + 68.0 * np.exp(-kt / 0.042)
k_body = np.sin(2.0 * np.pi * np.cumsum(k_freq) / SR) * np.exp(-kt / 0.14)
k_body *= np.minimum(kt / 0.002, 1.0)
k_body = bw("low", DS["kickBodyLpHz"], k_body, 2)
k_body = nm(k_body)

# Step 5 Phase Check Diagnostic: simulate stacking a 2nd body-heavy kick (slightly phase-shifted/detuned)
k_body2 = np.sin(2.0 * np.pi * np.cumsum((DS["kickRootHz"] + 3.0) + 55.0 * np.exp(-kt / 0.055)) / SR + 2.2) * np.exp(-kt / 0.15)
k_body2 = bw("low", 250.0, nm(k_body2), 2)
bad_stack_low = bw("low", 120.0, k_body + 0.85 * k_body2, 2)
# Measure low-end RMS loss (phase cancellation)
bad_low_db = db(bad_stack_low) - db(bw("low", 120.0, k_body, 2))

# Step 2 (Missing piece 1 — Kick transient): punchy upper-mid attack slice (22 ms, faded cut edge)
tr_n = int((DS["kickTransMs"] / 1000.0) * SR); trt = np.arange(tr_n) / SR
tr_f = 95.0 + 260.0 * np.exp(-trt / 0.007)
k_trans = np.sin(2.0 * np.pi * np.cumsum(tr_f) / SR) * np.exp(-trt / 0.011)
k_trans += 0.35 * bw("band", [350.0, 2200.0], rng.standard_normal(tr_n), 2) * np.exp(-trt / 0.008)
k_trans *= np.minimum(trt / 0.004, 1.0) * np.minimum((trt[-1] - trt) / 0.006, 1.0)
k_trans = bw("low", DS["kickTransLpHz"], nm(k_trans), 2)
k_trans_full = np.zeros(k_len); k_trans_full[:tr_n] = k_trans

# Step 4 (Missing piece 2 — Kick texture): stompy wide dirty layer, HP'd at 240 Hz, shortened, front faded
tex_n = int(0.18 * SR); text = np.arange(tex_n) / SR
k_tex_raw = np.stack([rng.standard_normal(tex_n), rng.standard_normal(tex_n)], 1)
k_tex = bw("band", [DS["kickTexHpHz"], 2400.0], k_tex_raw, 3)
k_tex = np.tanh(2.2 * nm(k_tex))  # dirty stompy texture
tex_env = np.minimum(text / (DS["kickTexFadeInMs"] / 1000.0), 1.0) ** 1.5 * np.exp(-text / 0.055)
tex_env *= np.minimum((text[-1] - text) / 0.025, 1.0)
k_tex = nm(k_tex * tex_env[:, None])
k_tex_full = np.zeros((k_len, 2)); k_tex_full[:tex_n] = k_tex

# Verify phase-clean stack after HP-ing texture at 240 Hz
kick_stack = np.stack([k_body + 0.36 * k_trans_full, k_body + 0.36 * k_trans_full], 1) + DS["kickTexLevel"] * k_tex_full
good_low_db = db(bw("low", 120.0, kick_stack.mean(1), 2)) - db(bw("low", 120.0, k_body, 2))
counts["kick_phase_check_db"] = {"unfiltered_2body_delta": round(bad_low_db, 2), "hp_texture_delta": round(good_low_db, 2)}

# Step 3 (Light glue saturation) & Step 13 (Resample to single custom hit)
kick_resampled = np.tanh(DS["kickGlueDrive"] * nm(kick_stack)) / np.tanh(DS["kickGlueDrive"])
# Keep lows <120 Hz mono on the resampled kick
km, ks = ms(kick_resampled)
ks = bw("high", 180.0, ks, 3)
kick_resampled = nm(from_ms(km, ks))
kick_resampled[-int(0.02 * SR):] *= np.linspace(1.0, 0.0, int(0.02 * SR))[:, None]

# --- SNARE STACK ---
s_len = int(0.45 * SR); st_t = np.arange(s_len) / SR
# Main snare: body-only warm shell (E3 = 164.8 Hz + 235 Hz), HP'd at 135 Hz
sn_body = (
    0.75 * np.sin(2.0 * np.pi * (164.8 + 45.0 * np.exp(-st_t / 0.015)) * st_t)
    + 0.45 * np.sin(2.0 * np.pi * 242.0 * st_t)
) * np.exp(-st_t / 0.075) * np.minimum(st_t / 0.002, 1.0)
sn_body = bw("high", DS["snareHpHz"], nm(sn_body), 2)

# Step 8 (Missing piece 1 — Snare noise tail): high-passed noise tail (1.4-6.2 kHz)
sn_tail_raw = np.stack([rng.standard_normal(s_len), rng.standard_normal(s_len)], 1)
sn_tail = bw("band", [DS["snareTailHpHz"], DS["snareTailLpHz"]], sn_tail_raw, 2)
sn_tail *= (np.minimum(st_t / 0.014, 1.0) * np.exp(-st_t / 0.14))[:, None]
sn_tail = nm(sn_tail)

# Step 9 (Missing piece 2 — Snare width via tightened bright stereo clap)
cl_n = int(0.14 * SR); clt = np.arange(cl_n) / SR
clap_st = np.zeros((s_len, 2))
for ci, (off_ms, pan_v) in enumerate([(0.0, -0.45), (6.5, 0.50), (13.0, -0.15)]):
    burst = bw("band", [950.0, 3400.0], rng.standard_normal(cl_n), 2) * np.exp(-clt / 0.032) * np.minimum(clt / 0.010, 1.0)
    put(clap_st, pan2(nm(burst), pan_v), off_ms / 1000.0, 0.65 if ci < 2 else 1.0)
clap_st = nm(clap_st)

# Step 11 (Missing piece 4 — Character foley): woody/metallic scrape tucked 12 ms back, HP 650 Hz, +2 dB @ 8.5 kHz
fo_n = int(0.12 * SR); fot = np.arange(fo_n) / SR
foley_raw = bw("band", [DS["foleyHpHz"], 5500.0], rng.standard_normal(fo_n), 2)
foley_raw = biquad_peq(foley_raw, 1850.0, 3.5, 4.0)  # woody resonance
foley_raw = biquad_shelf(foley_raw, "highshelf", 8500.0, 0.707, DS["foleyAirDb"])
foley_env = np.minimum(fot / 0.014, 1.0) * np.exp(-fot / 0.045) * np.minimum((fot[-1] - fot) / 0.02, 1.0)
foley_st = np.zeros((s_len, 2))
put(foley_st, pan2(nm(foley_raw * foley_env), 0.25), DS["foleyDelayMs"] / 1000.0)

# Step 12 & 13: Combine & resample snare stack to one custom hit
snare_resampled = (
    np.stack([sn_body, sn_body], 1) * 0.65
    + sn_tail * 0.42
    + clap_st * DS["clapLevel"]
    + foley_st * DS["foleyLevel"]
)
snare_resampled = bw("low", 2900.0, nm(snare_resampled), 3)
snare_resampled[-int(0.03 * SR):] *= np.linspace(1.0, 0.0, int(0.03 * SR))[:, None]

# Step 10 (Pre-snare whip): bounced snare texture reversed & placed 38 ms ahead of main snare
whip_n = int((DS["preSnareLeadMs"] / 1000.0 + 0.015) * SR)
whip_src = snare_resampled[:whip_n].copy()[::-1]
whip_t = np.arange(whip_n) / SR
whip_env = (np.minimum(whip_t / 0.018, 1.0) ** 1.5) * np.minimum((whip_t[-1] - whip_t) / 0.012, 1.0)
presnare_whip = bw("band", [600.0, 2800.0], nm(whip_src * whip_env[:, None]), 3)

# Arrange layered drums (bars 4-24; kick+snare+subtle low-tom ghost pulses, NO hi-hats/clicks!)
drums_st = np.zeros((N, 2))
drum_hits = {"kick": 0, "snare": 0, "tom": 0}

# Warm soft-attack low tom for occasional fill/pulse (zero clicking)
tom_n = int(0.32 * SR); tomt = np.arange(tom_n) / SR
tom_hit = np.sin(2.0 * np.pi * np.cumsum(82.4 + 35.0 * np.exp(-tomt / 0.03)) / SR) * np.exp(-tomt / 0.11)
tom_hit *= np.minimum(tomt / 0.010, 1.0)  # 10 ms soft attack
tom_hit = bw("low", 900.0, nm(tom_hit), 2)

for bar in range(4, 24):
    b_start = tb(bar)
    # Kick on 1, 2.5 (syncopated), and 3.5 in climax/lift
    kicks = [0.0, 2.5] if bar < 12 else [0.0, 1.75, 2.5]
    for kb in kicks:
        put(drums_st, kick_resampled, b_start + kb * BEAT, 1.0 if kb == 0.0 else 0.85)
        drum_hits["kick"] += 1
    # Snare + pre-snare whip on beats 2 and 4 (bars 4-24)
    for sb in [1.0, 3.0]:
        s_pos = b_start + sb * BEAT
        put(drums_st, presnare_whip, s_pos - DS["preSnareLeadMs"] / 1000.0, DS["preSnareLevel"])
        put(drums_st, snare_resampled, s_pos, 0.78 if bar < 12 else 0.86)
        drum_hits["snare"] += 1
    # Warm low-tom turnaround on every 4th bar (beat 3.5)
    if bar % 4 == 3:
        put(drums_st, pan2(tom_hit, -0.25), b_start + 3.5 * BEAT, 0.42)
        drum_hits["tom"] += 1

drums_st = nm(drums_st) * R["levels"]["drums"]
# Subtle dark room reverb on snare/drum highs only (HP 250 Hz, LP 3.2 kHz)
drum_room = fdn_verb(bw("high", 250.0, drums_st, 2), 1.1, 202, damp=2800.0)
drums_st = drums_st + 0.16 * drum_room
counts["drum_hits"] = drum_hits

# ==============================================================================
# 4. STEADY MELODIC LEAD (bars 12-24 + sparse outro) & UPPER GLASS BELL (bars 20-28)
#    Fixed pitches, clean lyrical phrases, zero pitch wobble!
# ==============================================================================
def synth_lead_note(midi, dur_s, vel=1.0):
    ln = int(round((dur_s + 0.45) * SR)); tt = np.arange(ln) / SR
    f0 = hz(midi)
    # Warm flute/brass-like steady synth tone (zero vibrato wobble)
    ph = 2.0 * np.pi * f0 * tt
    sig = 1.0 * np.sin(ph) + 0.45 * np.sin(2 * ph) + 0.20 * np.sin(3 * ph) + 0.08 * np.sin(4 * ph)
    atk = np.minimum(tt / 0.045, 1.0) ** 1.5
    rel = np.where(tt > dur_s, np.exp(-(tt - dur_s) / 0.16), 1.0)
    env = atk * (0.75 + 0.25 * np.exp(-tt / 0.35)) * rel
    out = bw("low", 5400.0, sig * env * vel, 2)
    out[-int(0.02 * SR):] *= np.linspace(1.0, 0.0, int(0.02 * SR))
    return out

def synth_bell_note(midi, dur_s, vel=1.0):
    ln = int(round((dur_s + 0.8) * SR)); tt = np.arange(ln) / SR
    f0 = hz(midi)
    ph = 2.0 * np.pi * f0 * tt
    sig = (
        1.0 * np.sin(ph) * np.exp(-tt / 0.55)
        + 0.35 * np.sin(2 * ph) * np.exp(-tt / 0.30)
        + 0.12 * np.sin(3 * ph) * np.exp(-tt / 0.18)
    )
    atk = np.minimum(tt / 0.028, 1.0) ** 1.5  # soft 28 ms attack (zero click)
    out = bw("low", 5200.0, sig * atk * vel, 2)
    out[-int(0.03 * SR):] *= np.linspace(1.0, 0.0, int(0.03 * SR))
    return out

# 8-bar lyrical melody in E minor (fixed pitches)
# (bar_offset_in_8, beat_off, dur_beats, midi, vel)
lead_phrase = [
    (0, 0.0, 1.5, 71, 0.95),  # B4 (first note previewed at bar 11->12!)
    (0, 1.5, 1.0, 74, 0.85),  # D5
    (0, 2.5, 1.5, 76, 0.95),  # E5
    (1, 0.0, 2.0, 74, 0.88),  # D5
    (1, 2.0, 2.0, 71, 0.80),  # B4
    (2, 0.0, 1.5, 72, 0.92),  # C5
    (2, 1.5, 1.0, 71, 0.85),  # B4
    (2, 2.5, 1.5, 67, 0.90),  # G4
    (3, 0.0, 3.0, 69, 0.85),  # A4
    (4, 0.0, 1.5, 71, 0.95),  # B4
    (4, 1.5, 1.0, 74, 0.90),  # D5
    (4, 2.5, 1.5, 79, 1.00),  # G5
    (5, 0.0, 2.0, 78, 0.92),  # F#5
    (5, 2.0, 2.0, 76, 0.88),  # E5
    (6, 0.0, 1.5, 74, 0.92),  # D5
    (6, 1.5, 1.5, 71, 0.86),  # B4
    (7, 0.0, 3.5, 69, 0.82),  # A4
]

lead_st = np.zeros((N, 2))
# Bars 12-20 (full 8-bar phrase) + Bars 20-24 (first 4 bars repeated with climax energy)
for start_bar, max_b in [(12, 8), (20, 4)]:
    for bo, beat_o, dur_b, midi, vel in lead_phrase:
        if bo >= max_b:
            continue
        n_sig = synth_lead_note(midi, dur_b * BEAT, vel)
        put(lead_st, pan2(n_sig, 0.15 if start_bar == 12 else -0.15), tb(start_bar + bo) + beat_o * BEAT)

# Sparse resolving lead notes in outro (bars 24-28)
for bar_a, beat_o, dur_b, midi, vel in [(24, 0.0, 2.5, 74, 0.72), (25, 0.0, 2.5, 71, 0.65), (26, 0.0, 4.0, 76, 0.60)]:
    put(lead_st, pan2(synth_lead_note(midi, dur_b * BEAT, vel), 0.10), tb(bar_a) + beat_o * BEAT)

lead_st = nm(lead_st) * R["levels"]["lead"]
lead_st = lead_st + 0.35 * fdn_verb(lead_st, 2.5, 303, damp=4500.0)

# Upper glass bell arpeggio (bars 20-24 climax + soft bar 24-26 outro)
bell_st = np.zeros((N, 2))
bell_notes = [
    (20, 0.0, 76, -0.35), (20, 1.0, 79, 0.35), (20, 2.0, 83, -0.20), (20, 3.0, 79, 0.25),
    (21, 0.0, 76, -0.35), (21, 1.5, 74, 0.30), (21, 2.5, 71, -0.25),
    (22, 0.0, 76, -0.35), (22, 1.0, 79, 0.35), (22, 2.0, 84, -0.20), (22, 3.0, 79, 0.25),
    (23, 0.0, 76, -0.30), (23, 2.0, 71, 0.25),
    (24, 0.0, 79, -0.25), (26, 0.0, 76, 0.20),
]
for bar_a, beat_o, midi, pan_v in bell_notes:
    put(bell_st, pan2(synth_bell_note(midi, 0.85, 0.90), pan_v), tb(bar_a) + beat_o * BEAT)
bell_st = nm(bell_st) * R["levels"]["bell"]
bell_st = bell_st + 0.42 * fdn_verb(bell_st, 2.8, 404, damp=5200.0)

# ==============================================================================
# 5. SKILL 3 (2a6eIEKy0BM): REVERSE-REVERBED FIRST-NOTE PREVIEW TRANSITIONS
#    Solo incoming part's first note -> ~90% wet reverb -> trim -> reverse -> boost ~+7 dB
# ==============================================================================
PS = R["previewSkill"]

def make_preview_swell(first_note_st, dur_s, seed):
    """Execute 2a6eIEKy0BM steps 1-6: solo first note, 90% wet verb, capture tail, reverse, boost +7 dB."""
    # Pad note with silence so reverb tail has room to ring out
    cap_n = int(round((dur_s + 0.5) * SR))
    buf = np.zeros((cap_n, 2))
    L = min(len(first_note_st), cap_n)
    buf[:L] = first_note_st[:L]
    # Step 3: Reverb at ~90% wet (preserving ~10% dry transient)
    wet_sig = fdn_verb(buf, PS["rt60"], seed, damp=PS["dampHz"])
    rec = (1.0 - PS["wet"]) * buf + PS["wet"] * wet_sig
    # Step 5: Trim to dur_s and reverse
    trim_n = int(round(dur_s * SR))
    rev = rec[:trim_n][::-1].copy()
    # Smooth cosine edge fades (35 ms) so zero clicks
    fn = min(int((PS["fadeMs"] / 1000.0) * SR), trim_n // 3)
    fade_in = 0.5 * (1.0 - np.cos(np.linspace(0, np.pi, fn)))
    fade_out = 0.5 * (1.0 + np.cos(np.linspace(0, np.pi, fn)))
    rev[:fn] *= fade_in[:, None]
    rev[-fn:] *= fade_out[:, None]
    # Step 6: Boost ~+7 dB (with soft clip guard against clipping)
    gain = 10.0 ** (PS["boostDb"] / 20.0)
    rev = np.tanh(nm(rev) * (0.45 * gain))
    return bw("high", 140.0, rev, 2)

preview_st = np.zeros((N, 2))
previews_made = []

# Transition 1 (Bar 3.5 -> 4.0): First punchy bass note (E1, midi 40) previewing groove entry at 11.43 s
fn1 = synth_punchy_bass_note(40, 0.50 * BEAT, 1.0)
sw1 = make_preview_swell(np.stack([fn1, fn1], 1), 2.0 * BEAT, 501)
put(preview_st, sw1, tb(3.5), 0.72)
previews_made.append({"targetBar": 4, "source": "bass_E1", "durBeats": 2.0})

# Transition 2 (Bar 11.0 -> 12.0): First lead melody note (B4, midi 71) previewing Lift B
fn2 = pan2(synth_lead_note(71, 1.5 * BEAT, 0.95), 0.15)
sw2 = make_preview_swell(fn2, 4.0 * BEAT, 502)
put(preview_st, sw2, tb(11.0), 0.95)
previews_made.append({"targetBar": 12, "source": "lead_B4", "durBeats": 4.0})

# Transition 3 (Bar 19.0 -> 20.0): First upper bell note (E5, midi 76) previewing Climax C
fn3 = pan2(synth_bell_note(76, 0.85, 0.95), -0.35)
sw3 = make_preview_swell(fn3, 4.0 * BEAT, 503)
put(preview_st, sw3, tb(19.0), 1.00)
previews_made.append({"targetBar": 20, "source": "bell_E5", "durBeats": 4.0})

# Transition 4 (Bar 23.0 -> 24.0): First outro resolving lead note (D5, midi 74) previewing Outro
fn4 = pan2(synth_lead_note(74, 2.0 * BEAT, 0.80), 0.10)
sw4 = make_preview_swell(fn4, 4.0 * BEAT, 504)
put(preview_st, sw4, tb(23.0), 0.78)
previews_made.append({"targetBar": 24, "source": "outro_D5", "durBeats": 4.0})

preview_st = nm(preview_st) * R["levels"]["preview"]
counts["previews"] = previews_made

# ==============================================================================
# 6. MIX, MASTER & SCORE
# ==============================================================================
mix = pad_st + bass_st + drums_st + lead_st + bell_st + preview_st
Mm = R["master"]
mix = mix + Mm["verbMix"] * fdn_verb(mix, Mm["verbRt"], 901, damp=9000.0)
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
