#!/usr/bin/env python3
"""Morning inspiration 2026-12-22 - Stringtide (EDM inspiration)."""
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
R = json.load(open(sys.argv[1])); OUT = sys.argv[2]
BPM = R["bpm"]; NB = R["bars"]; BEAT = 60.0 / BPM; BAR = BEAT * 4
T = NB * BAR + R["tailSec"]; N = int(round(T * SR)); t = np.arange(N) / SR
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
    a = np.exp(-1.0 / (ms / 1000.0 * SR)); return lfilter([1 - a], [1, -a], x, axis=0)
def ms(x): return 0.5 * (x[:, 0] + x[:, 1]), 0.5 * (x[:, 0] - x[:, 1])
def from_ms(m, s): return np.stack([m + s, m - s], 1)
def biquad(x, f0, q, gdb, kind="peak"):
    A = 10.0 ** (gdb / 40.0); w0 = 2*np.pi*f0/SR; cw = np.cos(w0); al = np.sin(w0)/(2*q); sq = 2*np.sqrt(A)*al
    if kind == "peak":
        b = [1+al*A, -2*cw, 1-al*A]; a = [1+al/A, -2*cw, 1-al/A]
    elif kind == "highshelf":
        b = [A*((A+1)+(A-1)*cw+sq), -2*A*((A-1)+(A+1)*cw), A*((A+1)+(A-1)*cw-sq)]
        a = [(A+1)-(A-1)*cw+sq, 2*((A-1)-(A+1)*cw), (A+1)-(A-1)*cw-sq]
    else:
        b = [A*((A+1)-(A-1)*cw+sq), 2*A*((A-1)-(A+1)*cw), A*((A+1)-(A-1)*cw-sq)]
        a = [(A+1)+(A-1)*cw+sq, -2*((A-1)+(A+1)*cw), (A+1)+(A-1)*cw-sq]
    b = np.array(b); a = np.array(a)
    return lfilter(b / a[0], a / a[0], x, axis=0)
def fdn_verb(x, rt60, seed, damp=8000.0, hp=180.0):
    r = np.random.default_rng(seed); n_len = len(x)
    ir_len = min(int((rt60 * 1.4 + 0.2) * SR), SR * 5); tt = np.arange(ir_len) / SR
    env = np.exp(-6.907755 * tt / max(rt60, 0.05)); onset = np.minimum(tt / 0.014, 1.0) ** 2
    ir = r.standard_normal((ir_len, 2)) * (env * onset)[:, None]
    ir = bw("low", damp, bw("high", hp, ir, 2), 2)
    ir /= (np.sqrt(np.mean(ir ** 2)) * np.sqrt(ir_len) + 1e-9)
    return np.stack([sg.fftconvolve(x[:, ch], ir[:, ch], mode="full")[:n_len] for ch in range(2)], 1)
def ping_pong(x, delay_s, fb=0.36, damp=7000.0):
    d = int(round(delay_s * SR)); out = np.zeros_like(x)
    for tap in range(1, 7):
        g = fb ** tap; off = tap * d
        if g < 0.01 or off >= len(x): break
        sh = np.zeros_like(x)
        if tap % 2 == 1:
            sh[off:, 0] = x[:-off, 1] * g; sh[off:, 1] = x[:-off, 0] * g * 0.65
        else:
            sh[off:, 0] = x[:-off, 0] * g * 0.65; sh[off:, 1] = x[:-off, 1] * g
        out += bw("low", damp, sh, 1)
    return out

chord_at = lambda b: R["chords8"][(b // 2) % 4]

def saw(ph, nh=40):
    return sum(np.sin(k * ph) / k for k in range(1, nh + 1)) * (2 / np.pi)
def tri(ph):
    return sum(((-1) ** k) * np.sin((2*k+1) * ph) / (2*k+1) ** 2 for k in range(6)) * (8 / np.pi**2)

def env_ar(n_seg, att, rel, curve=1.5):
    ts = np.arange(n_seg) / SR
    return (np.clip(ts / att, 0, 1) ** curve) * (np.clip((n_seg / SR - ts) / rel, 0, 1) ** 1.3)


# ================= NATURAL STRINGS (FluidR3_GM SoundFont via FluidSynth) =================
from sfmidi import render_sf
HERE = os.path.dirname(os.path.abspath(__file__))
SFD = os.path.join(HERE, "sf"); os.makedirs(SFD, exist_ok=True)
LAT = 0.0035
def sfr(events, program, name, channel=0):
    return render_sf(events, BPM, program, T, os.path.join(SFD, name + ".wav"), channel=channel)
def shift_early(x, s=LAT):
    k = int(round(s * SR)); return np.vstack([x[k:], np.zeros((k, 2))])

CH = R["chordsBar"]
def chord_bar(b):
    return CH[b % 4]

# ---- String ensemble bed (GM 48 Strings) + cello low line (GM 42), legato 1-bar chords ----
ev_ens = []; ev_low = []
for b in range(NB):
    c = chord_bar(b)
    d = 4.15 if b < NB - 1 else 5.5
    vel = 78 if b < 5 else (72 if 29 <= b < 33 else 88)
    for n in c["strings"]:
        ev_ens.append((b * 4, d, n, vel))
    ev_low.append((b * 4, d, c["cello"], vel - 6))
ens = shift_early(sfr(ev_ens, 48, "ensemble"))
slow = shift_early(sfr(ev_low, 42, "cello_low"))
strings = ens + 0.55 * slow
strings = bw("high", 140.0, strings, 2)
exc = np.tanh(R["exciter"]["drive"] * nm(bw("high", R["exciter"]["hpHz"], strings, 3)))
exc *= np.sqrt(np.mean(strings ** 2)) / (np.sqrt(np.mean(exc ** 2)) + 1e-12)
strings = strings + exc * 10 ** (R["exciter"]["relDb"] / 20)
strings = biquad(strings, 7000.0, 0.71, 5.0, "highshelf")
strings = biquad(strings, 3000.0, 0.8, 2.0, "peak")
strings = strings + 0.34 * fdn_verb(strings, 2.8, 11, damp=12000.0, hp=250.0)
strings = nm(strings) * R["levels"]["strings"]

# ---- Pizzicato ostinato (GM 45): fixed 8th-note pattern on chord tones ----
ev_pz = []
PIZZ_PAT = [0, 1, 2, 1, 0, 2, 1, 2]
pizz_bars = list(range(5, 13)) + list(range(21, 29)) + list(range(33, 43))
for b in pizz_bars:
    c = chord_bar(b); tones = c["pizz"]
    for k in range(8):
        n = tones[PIZZ_PAT[k] % len(tones)]
        ev_pz.append((b * 4 + k * 0.5, 0.4, n, 92 if k % 2 == 0 else 76))
pizz = shift_early(sfr(ev_pz, 45, "pizz"))
pizz = bw("high", 220.0, pizz, 2)
pizz = pizz + 0.22 * ping_pong(pizz, 0.75 * BEAT, fb=0.30, damp=8000.0) + 0.22 * fdn_verb(pizz, 2.0, 17, damp=11000.0, hp=300.0)
pizz = nm(pizz) * R["levels"]["pizz"]

# ---- Violin lead (GM 40): original singing melody, bowed ----
MEL_A = [
 (0, 0.0, 75, 1.5), (0, 1.5, 78, 0.5), (0, 2.0, 80, 2.0),
 (1, 0.0, 78, 1.0), (1, 1.0, 77, 1.0), (1, 2.0, 73, 2.0),
 (2, 0.0, 76, 1.5), (2, 1.5, 75, 0.5), (2, 2.0, 71, 2.0),
 (3, 0.0, 75, 2.0), (3, 2.0, 78, 1.0), (3, 3.0, 80, 1.0),
 (4, 0.0, 82, 1.5), (4, 1.5, 80, 0.5), (4, 2.0, 78, 2.0),
 (5, 0.0, 80, 1.0), (5, 1.0, 78, 1.0), (5, 2.0, 75, 2.0),
 (6, 0.0, 76, 1.0), (6, 1.0, 78, 1.0), (6, 2.0, 80, 1.0), (6, 3.0, 83, 1.0),
 (7, 0.0, 82, 2.0), (7, 2.0, 80, 2.0)]
MEL_B = [
 (0, 0.0, 87, 1.5), (0, 1.5, 85, 0.5), (0, 2.0, 83, 1.0), (0, 3.0, 82, 1.0),
 (1, 0.0, 80, 2.0), (1, 2.0, 82, 1.0), (1, 3.0, 83, 1.0),
 (2, 0.0, 85, 1.5), (2, 1.5, 83, 0.5), (2, 2.0, 80, 2.0),
 (3, 0.0, 78, 1.0), (3, 1.0, 80, 1.0), (3, 2.0, 83, 2.0),
 (4, 0.0, 87, 1.0), (4, 1.0, 88, 1.0), (4, 2.0, 87, 2.0),
 (5, 0.0, 85, 1.5), (5, 1.5, 83, 0.5), (5, 2.0, 82, 2.0),
 (6, 0.0, 83, 1.0), (6, 1.0, 82, 0.5), (6, 1.5, 80, 0.5), (6, 2.0, 78, 2.0),
 (7, 0.0, 80, 2.0), (7, 2.0, 75, 2.0)]
ev_v = []
for blk, mel, vel in ((13, MEL_A, 92), (21, MEL_B, 104), (29, MEL_B, 100), (35, MEL_A, 96), (43, MEL_A[16:], 84)):
    for (bo, bt, m, ln) in mel:
        b = blk + bo
        if b >= NB: continue
        ev_v.append((b * 4 + bt, ln * 0.98, m, vel))
viol = shift_early(sfr(ev_v, 40, "violin"))
viol = bw("high", 300.0, viol, 2)
viol = biquad(viol, 3500.0, 0.9, 1.5, "peak")
viol = biquad(viol, 10000.0, 0.71, 2.5, "highshelf")
viol = viol + 0.26 * ping_pong(viol, 0.75 * BEAT, fb=0.36, damp=7500.0) + 0.36 * fdn_verb(viol, 3.2, 41, damp=12000.0, hp=300.0)
viol = nm(viol) * R["levels"]["violin"]

# ---- Viola/violin sparse complement on 7th / 9th / 3rd; unison + 3rd layer in later drops ----
TOP = {
 0: [(0.5, 78), (2.5, 83)],
 1: [(0.5, 76), (2.5, 82)],
 2: [(0.5, 75), (2.5, 78)],
 3: [(0.5, 82), (2.5, 78)],
}
SCALE = [68, 70, 71, 73, 75, 76, 78, 80, 82, 83, 85, 87, 88, 90]
def third_below(m):
    i = SCALE.index(m); return SCALE[i - 2]
ev_a = []; ev_a2 = []
for b in list(range(5, 13)) + list(range(17, 21)) + list(range(21, 43)) + [43, 44]:
    ci = b % 4
    for (bt, m) in TOP[ci]:
        ev_a.append((b * 4 + bt, 0.9, m, 84))
        if 29 <= b < 43:
            ev_a2.append((b * 4 + bt, 0.9, m, 70))
            if bt == 2.5:
                ev_a2.append((b * 4 + bt, 0.9, third_below(m), 64))
viola = shift_early(sfr(ev_a, 41, "viola"))
if ev_a2:
    viola = viola + 0.7 * shift_early(sfr(ev_a2, 40, "viola2"))
viola = bw("high", 350.0, viola, 3)
viola = viola + 0.24 * ping_pong(viola, 0.75 * BEAT, fb=0.34, damp=8000.0) + 0.40 * fdn_verb(viola, 3.6, 71, damp=13000.0, hp=400.0)
viola = biquad(viola, 9500.0, 0.71, 4.0, "highshelf")
viola = nm(viola) * R["levels"]["viola"]

# ---- Bass: contrabass offbeat stabs + warm sine sub ----
ev_b = []
for b in list(range(5, 13)) + list(range(21, 43)):
    c = chord_bar(b)
    root = c["bass"]
    for k, (bt, ln) in enumerate(((0.5, 0.45), (1.5, 0.45), (2.0, 0.45), (2.5, 0.45), (3.5, 0.45))):
        n = root + (12 if k == 2 else 0)
        if b % 4 == 3 and k == 4: n = root + 7
        ev_b.append((b * 4 + bt, ln, n, 104))
basssf = shift_early(sfr(ev_b, 43, "contrabass"))
basssf = bw("low", 1800.0, bw("high", 35.0, basssf, 2), 2)
sub = np.zeros(N)
for (s, ln, n, v) in ev_b:
    nn = n
    while nn > 45: nn -= 12
    while nn < 33: nn += 12
    L = ln * BEAT; dur = L + 0.08; ns = int(dur * SR); ts = np.arange(ns) / SR
    y = np.sin(2*np.pi*hz(nn)*ts) * np.clip(ts / 0.008, 0, 1) * np.where(ts < L, 1.0, np.exp(-(ts - L) / 0.025))
    put(sub, y, s * BEAT - LAT, 1.0)
bass = nm(basssf.mean(1)) * 0.55 + nm(sub) * 0.9
bass = np.tanh(1.2 * bass)
bass_st = nm(np.stack([bass, bass], 1)) * R["levels"]["bass"]

# ---- Drums: GM acoustic kit, four-on-floor house groove, no hats ----
def hit(n, name):
    x = sfr([(0, 0.5, n, 112)], 0, name, channel=9)
    e = np.abs(x).max(1); on = int(np.argmax(e > 0.01 * e.max()))
    x = x[on:]
    return x[:int(1.2 * SR)]
KICK = nm(hit(36, "kick")); SNARE = nm(hit(38, "snare")); TOM_L = nm(hit(45, "tomL")); TOM_R = nm(hit(41, "tomR"))
KICK = bw("low", 3500.0, KICK, 4)
kf = np.clip(np.arange(len(KICK)) / (0.003 * SR), 0, 1); KICK = KICK * kf[:, None]
SNARE = bw("low", 3800.0, bw("high", 160.0, SNARE, 2), 4)
sf_ = np.clip(np.arange(len(SNARE)) / (0.004 * SR), 0, 1); SNARE = SNARE * sf_[:, None]
TOM_L = bw("low", 4000.0, TOM_L, 2); TOM_R = bw("low", 4000.0, TOM_R, 2)
TOM_L = pan2(bw("low", 3000.0, TOM_L.mean(1), 2), -0.3); TOM_R = pan2(bw("low", 3000.0, TOM_R.mean(1), 2), 0.3)
kick = np.zeros((N, 2)); dr = np.zeros((N, 2)); kick_times = []
drum_bars = list(range(5, 13)) + list(range(21, 43))
for b in drum_bars:
    for k in range(4):
        if b in (12, 42) and k >= 2: continue
        put(kick, KICK, tb(b) + k * BEAT, 1.0); kick_times.append(tb(b) + k * BEAT)
    if b == 5:
        put(dr, SNARE, tb(b) + 3 * BEAT, 0.8); continue
    put(dr, SNARE, tb(b) + 1 * BEAT, 0.9); put(dr, SNARE, tb(b) + 3 * BEAT, 0.9)
    if b >= 9 and b not in (12, 42):
        put(dr, TOM_L, tb(b) + 2.5 * BEAT, 0.35)
for b in (19, 20):
    for k in range(4):
        put(dr, TOM_L if k % 2 == 0 else TOM_R, tb(b) + k * BEAT, 0.3 + 0.12 * (b - 19))
duck = np.ones(N)
for kt in kick_times:
    i = int(kt * SR); n = int(0.30 * SR); ts = np.arange(n) / SR
    g = 1.0 - 0.35 * np.exp(-ts / 0.10) * np.clip(ts / 0.004, 0, 1)
    j = min(N, i + n); duck[i:j] = np.minimum(duck[i:j], g[:j - i])
dr = dr + 0.16 * fdn_verb(dr, 1.4, 61, damp=9000.0)
kick = nm(kick) * R["levels"]["kick"]; dr = nm(dr) * R["levels"]["snare"]

# ---- Reverse-reverb swell of the violin into the drop ----
sw = np.zeros((N, 2))
i0 = int(tb(19) * SR); i1 = int(tb(21) * SR)
src = viol[int(tb(21) * SR):int(tb(23) * SR)]
rv = fdn_verb(src, 2.5, 81, damp=11000.0, hp=400.0)[::-1]
rv = rv[-min(len(rv), i1 - i0):]
rv = rv * (np.linspace(0.15, 1.0, len(rv))[:, None] ** 1.5)
sw[i1 - len(rv):i1] += rv * R["levels"]["swell"] / (np.max(np.abs(rv)) + 1e-9)

# ---------------- MIX ----------------
musical = (strings + pizz) * duck[:, None] + bass_st * (0.4 + 0.6 * duck[:, None])
mix = musical + viol + viola + kick + dr + sw
Mm = R["master"]
mix = mix + Mm["verbMix"] * fdn_verb(mix, Mm["verbRt"], 901, damp=12000.0)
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
    if abs(meter.integrated_loudness(mix) - Mm["targetLufs"]) < 0.25: break
mix -= mix.mean(0); mix[-int(0.05 * SR):] = 0; mix[:int(0.002 * SR)] = 0
sf.write(OUT, mix.astype(np.float32), SR, subtype="PCM_24")

res = metrics.compute(mix, {"limiter_gr_db": gr_max}, R.get("category", "pad"), False, tb(NB), start_body_s=0.0, f_low=hz(38), bar_s=BAR)
res["lengthSec"] = round(T, 2); res["lufs"] = round(meter.integrated_loudness(mix), 2)
res["drumsInSec"] = round(tb(R["drumsIn"]), 2)
Mn_f, Sd_f = ms(mix)
info["side_lt120_db"] = round(db(bw("low", 120.0, Sd_f, 4)) - db(bw("low", 120.0, Mn_f, 4)), 2)
e3 = sm(np.abs(bw("high", 4000, Mn_f, 4)), 3); e200 = sm(np.abs(bw("high", 4000, Mn_f, 4)), 200)
clk = np.where(e3[int(0.5 * SR):] > 2.5 * (e200[int(0.5 * SR):] + 1e-6))[0]
clicks = sorted(set(round((i + int(0.5 * SR)) / SR, 1) for i in clk))
def cent(x):
    f_, tt_, Z = sg.stft(x.mean(1), SR, nperseg=4800); P_ = np.abs(Z) ** 2
    return float(np.median((P_ * f_[:, None]).sum(0) / (P_.sum(0) + 1e-12)))
blocks = [s["b"] for s in R["sections"]]
sx = lambda b0, b1: mix[int(tb(b0) * SR):int(min(tb(b1), T) * SR)]
info["section_peaks_dbfs"] = [round(float(20 * np.log10(np.max(np.abs(sx(a, b))) + 1e-12)), 1) for a, b in blocks]
res["checks"] = {"click_scan_n": len(clicks), "click_scan_times_s": clicks[:20],
  "section_lufs": [round(meter.integrated_loudness(sx(a, b)), 1) for a, b in blocks],
  "section_centroid_hz": [round(cent(sx(a, b)), 1) for a, b in blocks], "info": info}
open(OUT + ".stats.json", "w").write(json.dumps(res, indent=2) + "\n")
print(json.dumps(res))
