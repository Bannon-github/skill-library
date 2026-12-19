#!/usr/bin/env python3
"""Daily 3-skill test 2026-12-19 — Phase Anchor (F# minor, 92 BPM, 28 bars).
Skills:
  1. cinematic-synth-nglKhCUJiJY — Locked-phase sine snare (F#2), 1/32 pitch transient, 1/8 white-noise spike, resample inspect
  2. cinematic-synth-TbqMvaZ905Y — 8-stage all-pass phaser (4 notches), center freq, spread, L/R offset, slow LFO, feedback, dry/wet
  3. cinematic-synth-kxmRjfMTw7A — Transition FX from track material (reverse swell, noise riser, reverb hit, noise splash)
usage: render.py recipe.json out.wav
"""
import sys, os, json, numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy import signal as sg
from scipy.signal import lfilter
from numba import njit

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

def pingpong(x, dt_l_s, dt_r_s, fb=0.42, hp_hz=280.0, lp_hz=4500.0):
    """Clean stereo ping-pong delay with low/high filtering in feedback."""
    n = len(x)
    dl = max(1, int(round(dt_l_s * SR)))
    dr = max(1, int(round(dt_r_s * SR)))
    out = np.zeros((n, 2))
    src = bw("low", lp_hz, bw("high", hp_hz, x, 2), 2)
    cur_l = src[:, 0].copy()
    cur_r = src[:, 1].copy()
    g = 1.0
    for k in range(1, 10):
        g *= fb
        if g < 0.005: break
        # tap L delayed by k*dl / alternating ping-pong
        if k % 2 == 1:
            if dl < n: out[dl:, 0] += cur_l[:-dl] * g
            if dr < n: out[dr:, 1] += cur_r[:-dr] * g
            cur_l = np.roll(cur_l, dl); cur_l[:dl] = 0
            cur_r = np.roll(cur_r, dr); cur_r[:dr] = 0
        else:
            if dr < n: out[dr:, 1] += cur_l[:-dr] * g
            if dl < n: out[dl:, 0] += cur_r[:-dl] * g
            cur_l, cur_r = cur_r, cur_l
    return bw("low", lp_hz, bw("high", hp_hz, out, 2), 2)

@njit(cache=True)
def allpass_phaser_channel(x, center_hz, spread, lfo_rate_hz, lfo_gain_oct, stages, fb, sr):
    """Time-varying first-order all-pass cascade phaser (numba/block-vectorized for speed)."""
    # Process in 128-sample blocks (~2.67 ms) so 8-stage allpass with feedback runs fast & click-free
    n = len(x)
    blk = 128
    out = np.zeros(n)
    # Stage log-frequency offsets centered around 0
    offsets = np.linspace(-0.5, 0.5, stages) * np.log2(spread) * 2.0
    z_x = np.zeros(stages)
    z_y = np.zeros(stages)
    fb_last = 0.0
    for i0 in range(0, n, blk):
        i1 = min(i0 + blk, n)
        tm = (i0 + 0.5 * (i1 - i0)) / sr
        lfo = np.sin(2.0 * np.pi * lfo_rate_hz * tm)
        freqs = np.clip(center_hz * (2.0 ** (lfo * lfo_gain_oct + offsets)), 80.0, 0.42 * sr)
        t_val = np.tan(np.pi * freqs / sr)
        a_coef = (t_val - 1.0) / (t_val + 1.0)
        # Run sample-exact loop per block (only feedback needs sample feedback; stages cascade)
        xb = x[i0:i1]
        yb = np.empty(i1 - i0)
        for j in range(i1 - i0):
            s = xb[j] + fb * fb_last
            for st in range(stages):
                a = a_coef[st]
                y = a * s + z_x[st] - a * z_y[st]
                z_x[st] = s
                z_y[st] = y
                s = y
            fb_last = np.tanh(s)
            yb[j] = s
        out[i0:i1] = yb
    return out

rng = np.random.default_rng(R["seed"])
HARM = R["harm"]; V = R["voicing"]; ROOT = R["roots"]; LV = R["levels"]
counts = {}

# ==============================================================================
# 1. SKILL 2 (TbqMvaZ905Y): SUSTAINED PAD + 8-STAGE ALL-PASS PHASER
# ==============================================================================
P = R["phaser"]
pad_raw = np.zeros((N, 2))
for a, b, ch in HARM:
    t0, t1 = tb(a), tb(b)
    dur = (t1 - t0) + 0.55
    n = int(dur * SR)
    tt = np.arange(n) / SR
    env = (np.sin(np.minimum(tt / 0.40, 1.0) * np.pi / 2) ** 2) * np.clip((dur - tt) / 0.55, 0, 1)
    ch_buf = np.zeros((n, 2))
    for k, m in enumerate(V[ch]):
        f = hz(m)
        # Fixed pitch (no wobble!), rich saw+sine harmonic stack so phaser notches are clearly audible
        ph = (rng.random() + np.arange(n) * f / SR) % 1.0
        sig = 0.65 * saw(ph, f) + 0.35 * np.sin(2 * np.pi * ph)
        pan_pos = -0.78 + 0.39 * k
        ch_buf += pan2(sig, pan_pos) * (0.20 * env[:, None])
    put(pad_raw, ch_buf, t0)

pad_clean = bw("low", P["padLpHz"], bw("high", P["padHpHz"], pad_raw, 2), 2)
# Apply 8-stage phaser with L/R center frequency offset
fc_L = P["centerHz"] * (2.0 ** (-0.5 * P["lrOffsetOct"]))
fc_R = P["centerHz"] * (2.0 ** (+0.5 * P["lrOffsetOct"]))
ph_L = allpass_phaser_channel(pad_clean[:, 0], fc_L, P["spread"], P["lfoRateHz"], P["lfoGainOct"], P["stages"], P["feedback"], SR)
ph_R = allpass_phaser_channel(pad_clean[:, 1], fc_R, P["spread"], P["lfoRateHz"], P["lfoGainOct"], P["stages"], P["feedback"], SR)
pad_wet = np.stack([ph_L, ph_R], 1)
pad_phased = (1.0 - P["dryWet"]) * pad_clean + P["dryWet"] * pad_wet
# Subtle room/hall tail on pad for cinematic depth
pad_verb = verb(pad_phased, 2.8, 202, damp=7200.0, size=1.9, diff=0.82)
pad_st = nm(pad_phased + 0.35 * pad_verb) * LV["pad"]
# Gentle energy swell on drop (bars 16-24)
drop_env = np.ones(N)
i16, i24 = int(tb(16) * SR), int(tb(24) * SR)
drop_env[i16:i24] = 1.12
pad_st *= sm(drop_env, 120)[:, None]

pm, ps = ms(pad_st)
counts["pad_phaser_stages"] = P["stages"]
counts["pad_phaser_notches"] = P["stages"] // 2
counts["pad_side_mid_db"] = round(db(ps) - db(pm), 1)

# ==============================================================================
# 2. SKILL 1 (nglKhCUJiJY): SYNTHESIZED SNARE (LOCKED PHASE, 1/32 PITCH, 1/8 NOISE)
# ==============================================================================
SN = R["snare"]
f0_sn = hz(SN["fundamentalMidi"])  # F#2 = 92.50 Hz
body_dur = SN["bodyRateBeats"] * BEAT
pitch_dur = SN["pitchRateBeats"] * BEAT
noise_dur = SN["noiseRateBeats"] * BEAT
ns = int(round(max(body_dur, noise_dur) * SR))
ts = np.arange(ns) / SR

# LFO 1 (Envelope mode, 1/4 rate, smoothing OFF): snare-body decay peaking at 100%
u_body = np.clip(ts / body_dur, 0, 1)
env_body = ((1.0 - u_body) ** SN["bodyCurve"]) * np.sin(np.minimum(ts / 0.0025, 1.0) * np.pi / 2) ** 2

# LFO 2 (Envelope mode, 1/32 rate, smoothing OFF): ~68% pitch mod depth, steep early drop
u_pitch = np.clip(ts / pitch_dur, 0, 1)
pitch_oct = SN["pitchModDepth"] * SN["pitchMaxOct"] * ((1.0 - u_pitch) ** SN["pitchCurve"])
f_sn = f0_sn * (2.0 ** pitch_oct)
# Locked phase = 0.0 (0% phase randomization)
ph_sn = 2.0 * np.pi * np.cumsum(f_sn) / SR
sn_body = np.sin(ph_sn) * env_body

# LFO 3 (Envelope mode, 1/8 rate, smoothing OFF): white-noise sharp initial spike + tail
u_noise = np.clip(ts / noise_dur, 0, 1)
spike = np.exp(-u_noise / SN["noiseSpikeFrac"])
tail = 0.35 * ((1.0 - u_noise) ** 1.7)
env_noise = np.clip(spike + tail, 0, 1) * np.sin(np.minimum(ts / 0.009, 1.0) * np.pi / 2) ** 2
raw_noise = rng.standard_normal(ns)
sn_noise = bw("low", SN["noiseLpHz"], bw("high", SN["noiseHpHz"], raw_noise, 3), 4) * env_noise

sn_hit = nm(SN["bodyMix"] * nm(sn_body) + SN["noiseMix"] * nm(sn_noise))
sn_hit = np.tanh(SN["satDrive"] * sn_hit) / np.tanh(SN["satDrive"])
sn_hit = fade(bw("low", SN["postLpHz"], sn_hit, 4), 18)

# Resample/inspect step (Step 6): save isolated snare one-shot + inspect waveform stats
sf.write("snare-oneshot.wav", sn_hit.astype(np.float32), SR, subtype="PCM_24")
counts["snare_f0_hz"] = round(f0_sn, 2)
counts["snare_peak_db"] = round(20 * np.log10(np.max(np.abs(sn_hit)) + 1e-12), 2)
counts["snare_crest_db"] = round(20 * np.log10((np.max(np.abs(sn_hit)) + 1e-12) / (np.sqrt(np.mean(sn_hit ** 2)) + 1e-12)), 2)
counts["snare_phase_lock"] = 1.0  # identical locked phase across every hit

# Kick (F#1, warm, click-free)
D = R["drums"]
nk = int(0.55 * SR); tk = np.arange(nk) / SR
fk = D["kickHz"] * 2.0 ** (D["kickPitchOct"] * np.exp(-tk / D["kickPitchTau"]))
kk = np.sin(2 * np.pi * np.cumsum(fk) / SR) * np.exp(-tk / 0.16) * (np.sin(np.minimum(tk / 0.005, 1.0) * np.pi / 2) ** 2)
kk = np.tanh(1.45 * kk) / np.tanh(1.45)
kk = fade(bw("low", 2400, kk, 4), 20)

kick_buf = np.zeros(N); snare_buf = np.zeros(N)
n_snare_hits = 0
for bar in range(NB):
    if any(a <= bar < b for a, b in D["kickBars"]):
        for bt in (0, 2): put(kick_buf, kk, tb(bar) + bt * BEAT)
        if bar % 4 == 3: put(kick_buf, kk * 0.65, tb(bar) + 3.5 * BEAT)
    if any(a <= bar < b for a, b in SN["snareBars"]):
        for bt in (1, 3):
            put(snare_buf, sn_hit, tb(bar) + bt * BEAT)
            n_snare_hits += 1
counts["snare_hits"] = n_snare_hits

snare_room = verb(pan2(bw("high", 280, snare_buf, 2), 0), 1.6, 404, damp=4800.0, size=1.35, diff=0.75)
snare_st = pan2(snare_buf, 0) + 0.30 * nm(snare_room) * np.max(np.abs(snare_buf))
drums_st = bw("low", D["drumLp"], pan2(nm(kick_buf) * LV["kick"], 0) + nm(snare_st) * LV["snare"], 6)

# ==============================================================================
# 3. WARM MONO SUB + MID BASS (bars 4-28, subtle duck in break 12-16)
# ==============================================================================
bass_buf = np.zeros(N)
for a, b, ch in HARM:
    if a < 4: continue  # intro bars 0-4 is pad only!
    m = ROOT[ch] - (12 if ROOT[ch] >= 42 else 0)  # F#1=30 (46.25 Hz), D2=38, A1=33, E2=40
    f = hz(m)
    dur = tb(b) - tb(a)
    n = int(dur * SR); tt = np.arange(n) / SR
    ph = (np.arange(n) * f / SR) % 1.0
    sig = 0.72 * np.sin(2 * np.pi * ph) + 0.28 * saw(ph, f)
    env = (np.sin(np.minimum(tt / 0.08, 1.0) * np.pi / 2) ** 2) * np.clip((dur - tt) / 0.15, 0, 1)
    g = 0.55 if 12 <= a < 16 else (1.0 if a < 24 else 0.70)
    put(bass_buf, bw("low", 420, sig * env, 4) * g, tb(a))
bass_st = pan2(nm(bass_buf) * LV["bass"], 0)

# ==============================================================================
# 4. SKILL 3 (kxmRjfMTw7A): TRANSITION FX FROM TRACK MATERIAL
# ==============================================================================
TR = R["transitions"]

# 4a. Reverse Swell from in-track pad slice -> reverse -> 12 s 100% wet reverb -> reverse again
#     -> low cut, ping-pong echo (lows cut), overdrive with tone automated upward
sw_dur = tb(TR["revSwellEndBar"]) - tb(TR["revSwellStartBar"])
nsw = int(round(sw_dur * SR))
tsw = np.arange(nsw) / SR
# Extract end slice of in-track pad around bar 11-12 (0.85 s slice)
sl_i0 = int(tb(11.2) * SR)
sl_len = int(0.85 * SR)
pad_slice = pad_raw[sl_i0:sl_i0 + sl_len].copy()
pad_slice *= (np.sin(np.linspace(0, np.pi, sl_len)) ** 2)[:, None]
# Reverse slice -> place at start of buffer -> 12 s 100% wet reverb (high cut off)
rev_in = np.zeros((nsw, 2))
rev_in[:min(sl_len, nsw)] = pad_slice[::-1][:min(sl_len, nsw)]
rev_wet = verb(rev_in, TR["revSwellRt"], 601, damp=18000.0, size=2.4, diff=0.88, pre=0.01)
# Reverse wet tail again to create reverse swell!
rev_sw = rev_wet[::-1].copy()
rev_sw = bw("high", TR["revSwellHpHz"], rev_sw, 3)
# Overdrive with tone automated upward as it swells
prog_sw = tsw / max(sw_dur, 1e-6)
rev_sw = np.tanh(TR["revSwellDrive"] * nm(rev_sw) * (0.4 + 0.8 * prog_sw[:, None]))
tone_curve = TR["revSwellToneStartHz"] * (TR["revSwellToneEndHz"] / TR["revSwellToneStartHz"]) ** (prog_sw ** 1.1)
rev_sw = np.stack([dsp.svf(C(rev_sw[:, 0]), C(tone_curve), 0.75, 0, SR),
                   dsp.svf(C(rev_sw[:, 1]), C(tone_curve), 0.75, 0, SR)], 1)
rev_sw *= (np.clip(tsw / 0.35, 0, 1) ** 2)[:, None] * (np.clip((sw_dur - tsw) / 0.04, 0, 1) ** 2)[:, None]
# Ping-pong echo (lows cut) + little reverb so it tails off smoothly past bar 16
sw_ext = np.zeros((nsw + int(2.0 * SR), 2))
sw_ext[:nsw] = rev_sw
sw_echo = pingpong(sw_ext, 0.5 * BEAT, 0.75 * BEAT, fb=0.38, hp_hz=320.0, lp_hz=4000.0)
sw_tail = verb(sw_ext, 2.5, 602, damp=5500.0)
rev_swell_buf = np.zeros((N, 2))
put(rev_swell_buf, nm(sw_ext + 0.35 * sw_echo + 0.25 * sw_tail) * LV["revSwell"], tb(TR["revSwellStartBar"]))

# 4b. Noise Riser (bars 13.0 -> 16.0): low-cut noise, filter cutoff sweeping up with curved resonance bump, gain swell, reverb
nr_dur = tb(TR["noiseRiserEndBar"]) - tb(TR["noiseRiserStartBar"])
nnr = int(round(nr_dur * SR))
tnr = np.arange(nnr) / SR
prog_nr = tnr / max(nr_dur, 1e-6)
nr_src = bw("high", TR["noiseRiserHpHz"], rng.standard_normal((nnr, 2)), 4)
cut_nr = TR["noiseRiserCutStartHz"] * (TR["noiseRiserCutEndHz"] / TR["noiseRiserCutStartHz"]) ** (prog_nr ** 1.35)
# Smooth curved resonance bump near the end (approx via weighted sum of two SVF passes)
q_lo_L = dsp.svf(C(nr_src[:, 0]), C(cut_nr), TR["noiseRiserQStart"], 0, SR)
q_lo_R = dsp.svf(C(nr_src[:, 1]), C(cut_nr), TR["noiseRiserQStart"], 0, SR)
q_hi_L = dsp.svf(C(nr_src[:, 0]), C(cut_nr), TR["noiseRiserQEnd"], 0, SR)
q_hi_R = dsp.svf(C(nr_src[:, 1]), C(cut_nr), TR["noiseRiserQEnd"], 0, SR)
res_w = (prog_nr ** 3.0)[:, None]
nr_f = (1.0 - res_w) * np.stack([q_lo_L, q_lo_R], 1) + res_w * np.stack([q_hi_L, q_hi_R], 1)
nr_f *= ((0.08 + 0.92 * (prog_nr ** 1.6)) * (np.clip(tnr / 0.3, 0, 1) ** 2) * (np.clip((nr_dur - tnr) / 0.04, 0, 1) ** 2))[:, None]
nr_ext = np.zeros((nnr + int(1.8 * SR), 2))
nr_ext[:nnr] = nr_f
nr_ext += 0.30 * verb(nr_ext, 2.8, 603, damp=5000.0)
noise_riser_buf = np.zeros((N, 2))
put(noise_riser_buf, nm(nr_ext) * LV["noiseRiser"], tb(TR["noiseRiserStartBar"]))

# 4c. Reverb Hit (single track snare into ~10.5 s low-cut reverb + 3-vs-4 step stereo delay + subtle overdrive)
rh_len = int(9.0 * SR)
rh_in = np.zeros((rh_len, 2))
rh_in[:ns] = pan2(sn_hit, 0)
rh_del = pingpong(rh_in, 0.75 * BEAT, 1.0 * BEAT, fb=0.35, hp_hz=TR["reverbHitHpHz"], lp_hz=4200.0)
rh_wet = verb(bw("high", TR["reverbHitHpHz"], rh_in + 0.45 * rh_del, 3), TR["reverbHitRt"], 604, damp=5200.0, size=2.2, diff=0.85)
rh_hit = np.tanh(TR["reverbHitDrive"] * nm(0.25 * rh_in + rh_wet))
rh_hit = fade(bw("low", 4500, bw("high", 220, rh_hit, 2), 2), 300)
reverb_hit_buf = np.zeros((N, 2))
for bpos in TR["reverbHitBars"]:
    put(reverb_hit_buf, nm(rh_hit) * LV["reverbHit"], tb(bpos))

# 4d. Noise Splash on drop (bar 16.0): noise -> resonant filter down -> 48 dB low-cut -> ping-pong delay (quarter vs triplet) + reverb -> width narrow->wide
nsp = int(round(TR["splashDurSec"] * SR))
tsp = np.arange(nsp) / SR
prog_sp = tsp / max(TR["splashDurSec"], 1e-6)
sp_raw = rng.standard_normal((nsp, 2))
sp_env = (np.sin(np.minimum(tsp / 0.025, 1.0) * np.pi / 2) ** 2) * np.exp(-tsp / 0.95) * np.clip((TR["splashDurSec"] - tsp) / 0.25, 0, 1)
sp_cut = TR["splashCutStartHz"] * (TR["splashCutEndHz"] / TR["splashCutStartHz"]) ** (prog_sp ** 0.85)
sp_f = np.stack([dsp.svf(C(sp_raw[:, 0]), C(sp_cut), TR["splashQ"], 0, SR),
                 dsp.svf(C(sp_raw[:, 1]), C(sp_cut), TR["splashQ"], 0, SR)], 1) * sp_env[:, None]
# 48 dB/oct (order 8) low-cut
sp_f = bw("high", 360.0, sp_f, 8)
sp_del = pingpong(sp_f, BEAT, (2.0 / 3.0) * BEAT, fb=0.40, hp_hz=360.0, lp_hz=4000.0)
sp_mix = sp_f + 0.45 * sp_del + 0.35 * verb(sp_f, 3.2, 605, damp=5000.0)
# Width automated from narrow (0.15) to wide (1.35)
sm_m, sm_s = ms(sp_mix)
w_sp = TR["splashWidthStart"] + (TR["splashWidthEnd"] - TR["splashWidthStart"]) * (prog_sp ** 0.9)
sp_wide = from_ms(sm_m, sm_s * w_sp)
splash_buf = np.zeros((N, 2))
put(splash_buf, nm(sp_wide) * LV["splash"], tb(TR["splashBar"]))

# ==============================================================================
# 5. STEADY FIXED-PITCH MELODIC LEAD ON DROP (bars 16-24, F# natural minor)
# ==============================================================================
lead_buf = np.zeros((N, 2))
melody = [
    (16.0, 69, 1.5), (16.5, 66, 1.0), (17.0, 68, 1.5), (17.5, 69, 1.5),  # A4 F#4 G#4 A4
    (18.0, 73, 1.5), (18.5, 71, 1.0), (19.0, 69, 2.0),                    # C#5 B4 A4
    (20.0, 73, 1.5), (20.5, 71, 1.0), (21.0, 69, 1.5), (21.5, 68, 1.5),  # C#5 B4 A4 G#4
    (22.0, 69, 1.5), (22.5, 68, 1.0), (23.0, 66, 2.5),                    # A4 G#4 F#4
]
for bpos, midi, dur_beats in melody:
    n = int(dur_beats * BEAT * SR); tt = np.arange(n) / SR
    f = hz(midi)
    ph = (np.arange(n) * f / SR) % 1.0
    sig = 0.50 * saw(ph, f) + 0.50 * np.sin(2 * np.pi * ph)
    env = (np.sin(np.minimum(tt / 0.03, 1.0) * np.pi / 2) ** 2) * np.exp(-tt / max(dur_beats * BEAT * 0.72, 0.25)) * np.clip((n / SR - tt) / 0.04, 0, 1)
    sig = bw("low", 3200, bw("high", 260, sig * env, 2), 2)
    put(lead_buf, pan2(sig, 0.10), tb(bpos))
lead_wet = verb(lead_buf, 3.0, 505, damp=5800.0, size=1.7, diff=0.8)
lead_st = nm(0.65 * nm(lead_buf) + 0.50 * nm(lead_wet)) * LV["lead"]

# ==============================================================================
# 6. MIX, MASTER & SCORE
# ==============================================================================
stems = {
    "pad": pad_st,
    "bass": bass_st,
    "drums": drums_st,
    "revSwell": rev_swell_buf,
    "noiseRiser": noise_riser_buf,
    "reverbHit": reverb_hit_buf,
    "splash": splash_buf,
    "lead": lead_st,
}
mix = sum(stems.values())
Mm = R["master"]
mix = mix + Mm["verbMix"] * verb(mix, Mm["verbRt"], 901, damp=5800.0)
mix = eqa(mix, "highshelf", Mm["airHz"], 0.707, Mm["airDb"])
mix = eqa(mix, "lowshelf", Mm["lowHz"], 0.707, Mm["lowDb"])
mix = peq(mix, *Mm["presence"])
mix = np.tanh(Mm["drive"] * nm(mix)) / np.tanh(Mm["drive"])

# Clean sub-22 Hz DC/rumble & mono lows under 120 Hz (Side HP at 135 Hz)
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
