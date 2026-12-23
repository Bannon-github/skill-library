#!/usr/bin/env python3
"""Morning inspiration 2026-12-22 - Sunrise Lift."""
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

# ---------------- PAD (brightness-and-air-at-the-source) ----------------
pad = np.zeros((N, 2))
PDET = [-12, -6, 0, 6, 12]; PPAN = [-0.85, -0.42, 0, 0.42, 0.85]
for b0 in range(0, NB, 2):
    ch = chord_at(b0)
    dur = 2 * BAR + 1.2; n_seg = int(dur * SR); ts = np.arange(n_seg) / SR
    env = env_ar(n_seg, 0.7, 1.2, 1.3)
    if b0 == 0: env = env_ar(n_seg, 1.0, 1.2, 1.0) * (0.7 + 0.3 * np.clip(ts / 1.0, 0, 1))
    seg = np.zeros((n_seg, 2))
    for note in ch["notes"]:
        f0 = hz(note)
        cut = float(np.clip(5.5 * f0, 4200, 9000))
        for dc, pv in zip(PDET, PPAN):
            fv = f0 * 2 ** (dc / 1200)
            ph = 2*np.pi*fv*ts + (note * 0.71 + dc * 0.37)
            osc = 0.62 * saw(ph, 30) + 0.38 * tri(ph)
            osc = bw("low", cut, osc, 2)
            seg += pan2(osc, pv) / (len(ch["notes"]) * 5)
        fo = hz(note + 12)
        octv = tri(2*np.pi*fo*ts + note) * 10 ** (R["octaveLayer"]["relDb"] / 20) * 1.6
        seg += np.stack([octv, octv], 1) / len(ch["notes"])
    seg *= env[:, None]
    put(pad, seg, tb(b0), 1.0)
pad = bw("high", 150.0, pad, 2)
exc = np.tanh(R["exciter"]["drive"] * nm(bw("high", R["exciter"]["hpHz"], pad, 3)))
exc *= np.sqrt(np.mean(pad ** 2)) / (np.sqrt(np.mean(exc ** 2)) + 1e-12)
pad = pad + exc * 10 ** (R["exciter"]["relDb"] / 20)
penv = sm(np.abs(pad.mean(1)), 120)
airn = np.stack([rng.standard_normal(N), rng.standard_normal(N)], 1)
airn = bw("high", R["air"]["hpHz"], airn, 3); airn = bw("low", 14000.0, airn, 2)
airn = airn / (np.sqrt(np.mean(airn ** 2)) + 1e-12) * (penv / (penv.max() + 1e-12))[:, None]
airn *= np.sqrt(np.mean(pad ** 2)) * 10 ** (R["air"]["relDb"] / 20)
pad = pad + airn
pad = pad + 0.38 * fdn_verb(pad, 3.0, 11, damp=12000.0, hp=220.0)
pad = nm(pad) * R["levels"]["pad"]

# ---------------- SUPERSAW CHORDS (odd 7-voice unison) ----------------
SS = R["supersaw"]
ssaw = np.zeros((N, 2))
sdet = np.linspace(-SS["detuneCents"], SS["detuneCents"], SS["voices"])
span = np.linspace(-SS["width"], SS["width"], SS["voices"])
ss_bars = list(range(4, 12)) + list(range(20, 32))
for b0 in range(0, NB, 2):
    ch = chord_at(b0)
    dur = 2 * BAR + SS["releaseSec"] + 0.4; n_seg = int(dur * SR); ts = np.arange(n_seg) / SR
    hold = 2 * BAR
    env = np.clip(ts / 0.06, 0, 1) * np.where(ts < hold, 1.0, np.exp(-(ts - hold) / 0.22)) * np.clip((dur - ts) / 0.05, 0, 1)
    if b0 == 0: env *= 0.7 + 0.3 * np.clip(ts / 1.2, 0, 1)
    if b0 == 4: env *= np.clip(ts / 0.5, 0, 1) ** 1.2
    seg = np.zeros((n_seg, 2))
    for note in ch["notes"]:
        f0 = hz(note)
        for dc, pv in zip(sdet, span):
            fv = f0 * 2 ** (dc / 1200)
            ph = 2*np.pi*fv*ts + ((note * 1.31 + dc * 0.91) % 6.28)
            seg += pan2(saw(ph, 36), pv) / (len(ch["notes"]) * SS["voices"])
    seg = bw("low", SS["lpfHz"], seg, 2)
    seg *= env[:, None]
    put(ssaw, seg, tb(b0), 1.0)
ssaw = bw("high", SS["hpHz"], ssaw, 2)
ssaw = ssaw + SS["delayMix"] * ping_pong(ssaw, 0.75 * BEAT) + SS["verbMix"] * fdn_verb(ssaw, SS["verbRt60"], 23, damp=12000.0)
ssg = np.ones(N); ssg[:int(tb(4)*SR)] = 0.62; ssg[int(tb(4)*SR):int(tb(4)*SR)+int(0.3*SR)] = np.linspace(0.62, 1.0, int(0.3*SR)); ssg[int(tb(12)*SR):int(tb(20)*SR)] = 0.85
ssaw = nm(ssaw) * R["levels"]["supersaw"] * ssg[:, None]

# ---------------- BELL ARPEGGIO ----------------
bell = np.zeros((N, 2))
def synth_bell(m, dur):
    n_seg = int(dur * SR); ts = np.arange(n_seg) / SR; f0 = hz(m)
    y = (np.sin(2*np.pi*f0*ts) * np.exp(-ts / 0.55)
         + 0.32 * np.sin(2*np.pi*2*f0*ts) * np.exp(-ts / 0.30)
         + 0.14 * np.sin(2*np.pi*3.0*f0*ts) * np.exp(-ts / 0.16)
         + 0.06 * np.sin(2*np.pi*4.2*f0*ts) * np.exp(-ts / 0.06))
    y *= np.clip(ts / 0.006, 0, 1) * np.clip((dur - ts) / 0.08, 0, 1)
    return y
ARP = [0, 2, 3, 1, 2, 3, 1, 2]
bell_bars = list(range(4, 12)) + list(range(12, 20)) + list(range(20, 32)) + list(range(32, 35))
for b in bell_bars:
    ch = chord_at(b)
    for k in range(8):
        idx = ARP[k]; m = ch["notes"][idx] + (12 if k >= 5 else 0)
        g = 0.85 if k % 2 == 0 else 0.68
        y = synth_bell(m, 1.3)
        put(bell, pan2(y, 0.25 * (-1) ** k), tb(b) + k * 0.5 * BEAT, g)
bell = bell + 0.30 * ping_pong(bell, 0.75 * BEAT, fb=0.34) + 0.34 * fdn_verb(bell, 2.4, 31, damp=13000.0)
bell = nm(bell) * R["levels"]["bell"]

# ---------------- LEAD MELODY ----------------
lead = np.zeros((N, 2))
MEL = [
 (0, 0.0, 78, 1.5), (0, 1.5, 76, 0.5), (0, 2.0, 74, 2.0),
 (1, 0.0, 69, 1.0), (1, 1.0, 74, 1.0), (1, 2.0, 78, 2.0),
 (2, 0.0, 76, 1.5), (2, 1.5, 73, 0.5), (2, 2.0, 76, 2.0),
 (3, 0.0, 73, 1.0), (3, 1.0, 69, 1.0), (3, 2.0, 73, 2.0),
 (4, 0.0, 74, 1.0), (4, 1.0, 78, 1.0), (4, 2.0, 83, 2.0),
 (5, 0.0, 81, 1.5), (5, 1.5, 78, 0.5), (5, 2.0, 74, 2.0),
 (6, 0.0, 79, 1.0), (6, 1.0, 78, 1.0), (6, 2.0, 74, 1.0), (6, 3.0, 71, 1.0),
 (7, 0.0, 69, 2.0), (7, 2.0, 74, 2.0)]
def synth_lead(m, beats):
    L = beats * BEAT; dur = L + 0.35; n_seg = int(dur * SR); ts = np.arange(n_seg) / SR
    f0 = hz(m)
    y = np.zeros(n_seg)
    for dc, w in ((-5, 0.5), (0, 1.0), (5, 0.5)):
        ph = 2*np.pi*f0*2**(dc/1200)*ts
        y += w * (0.7 * saw(ph, 28) + 0.3 * tri(ph))
    y = bw("low", float(np.clip(7.0 * f0, 5000, 11000)), y, 2)
    env = np.clip(ts / 0.018, 0, 1) * np.where(ts < L, 0.75 + 0.25 * np.exp(-(ts) / 0.6), 0.75 * np.exp(-(ts - L) / 0.09))
    env *= np.clip((dur - ts) / 0.04, 0, 1)
    return y * env
for blk in (12, 24):
    for (bo, bt, m, ln) in MEL:
        b = blk + bo
        if blk == 12 and b < 14: continue
        put(lead, np.stack([synth_lead(m, ln)] * 2, 1), tb(b) + bt * BEAT, 1.0)
for (bo, bt, m, ln) in MEL[16:]:
    put(lead, np.stack([synth_lead(m, ln)] * 2, 1) * 0.8, tb(32 + bo - 6) + bt * BEAT, 1.0)
lead = lead + 0.26 * ping_pong(lead, 0.75 * BEAT) + 0.28 * fdn_verb(lead, 2.2, 41, damp=12000.0)
lead = nm(lead) * R["levels"]["lead"]

# ---------------- PLUCK ----------------
plk = np.zeros((N, 2))
def synth_pluck(m, dur):
    n_seg = int(dur * SR); ts = np.arange(n_seg) / SR
    y = sum(saw(2*np.pi*hz(m)*2**(dc/1200)*ts, 20) for dc in (-6, 6)) / 2
    y = bw("low", 3400.0, y, 2) * np.clip(ts / 0.025, 0, 1) * np.exp(-ts / 0.16) * np.clip((dur - ts) / 0.03, 0, 1)
    return y
for b in list(range(6, 12)) + list(range(20, 32)):
    ch = chord_at(b)
    for k in range(4):
        for j, note in enumerate(ch["notes"][:3]):
            put(plk, pan2(synth_pluck(note + 12, 0.5), (-0.4, 0.0, 0.4)[j]), tb(b) + (k + 0.5) * BEAT, 0.7)
plk = plk + 0.22 * fdn_verb(plk, 1.6, 51, damp=9000.0)
plk = nm(plk) * R["levels"]["pluck"]

# ---------------- BASS ----------------
bass = np.zeros(N)
def synth_bass(m, dur):
    n_seg = int(dur * SR); ts = np.arange(n_seg) / SR; f0 = hz(m)
    sub = np.sin(2*np.pi*f0*ts)
    top = bw("low", 900.0, saw(2*np.pi*f0*ts, 16), 2) * 0.45
    y = (sub + top) * np.clip(ts / 0.008, 0, 1) * np.exp(-ts / 0.22) * np.clip((dur - ts) / 0.02, 0, 1)
    return y
for b in list(range(4, 12)) + list(range(20, 32)) + [32, 33]:
    ch = chord_at(b)
    for k in range(8):
        m = ch["bass"] + (12 if k % 2 == 1 else 0)
        put(bass, synth_bass(m, 0.48 * BEAT), tb(b) + k * 0.5 * BEAT, 1.0 if k % 2 == 0 else 0.8)
bass = bw("high", 30.0, bass, 2)
bass_st = nm(np.stack([bass, bass], 1)) * R["levels"]["bass"]

# ---------------- DRUMS ----------------
def synth_kick():
    n = int(0.40 * SR); ts = np.arange(n) / SR
    f = 50.0 + 75.0 * np.exp(-ts / 0.030)
    body = np.sin(2*np.pi*np.cumsum(f)/SR) * np.exp(-ts / 0.16)
    thump = bw("band", [900.0, 2600.0], np.sin(2*np.pi*180*ts) * np.exp(-ts / 0.018), 2) * 0.22
    k = (body + thump) * np.clip(ts / 0.006, 0, 1)
    k = np.tanh(k * 1.1); k = bw("low", 3000.0, bw("high", 30.0, k, 2), 3)
    return np.stack([k, k], 1)
def synth_snare():
    n = int(0.34 * SR); ts = np.arange(n) / SR
    f = 185.0 + 60.0 * np.exp(-ts / 0.025)
    body = np.sin(2*np.pi*np.cumsum(f)/SR) * np.exp(-ts / 0.08)
    nz = np.stack([rng.standard_normal(n), rng.standard_normal(n)], 1)
    nz = bw("low", 4200.0, bw("high", 700.0, nz, 2), 2) * np.exp(-ts / 0.11)[:, None]
    att = np.clip(ts / 0.020, 0, 1)[:, None]
    s = (np.stack([body, body], 1) * 0.55 + nz * 0.5) * att
    return bw("low", 6000.0, bw("high", 150.0, s, 2), 2)
def synth_tom(f0, p):
    n = int(0.3 * SR); ts = np.arange(n) / SR
    f = f0 + 30.0 * np.exp(-ts / 0.03)
    y = np.sin(2*np.pi*np.cumsum(f)/SR) * np.exp(-ts / 0.10) * np.clip(ts / 0.006, 0, 1)
    return pan2(bw("low", 1800.0, y, 2), p)
KICK = nm(synth_kick()); SNARE = nm(synth_snare()); TOM_L = nm(synth_tom(147.0, -0.3)); TOM_R = nm(synth_tom(196.0, 0.3))
kick = np.zeros((N, 2)); dr = np.zeros((N, 2))
kick_times = []
for b in list(range(4, 12)) + list(range(20, 32)):
    for k in range(4):
        if b in (11, 31) and k >= 2: continue
        put(kick, KICK, tb(b) + k * BEAT, 1.0); kick_times.append(tb(b) + k * BEAT)
    put(dr, SNARE, tb(b) + 1 * BEAT, 0.95); put(dr, SNARE, tb(b) + 3 * BEAT, 0.95)
    if b >= 8:
        put(dr, TOM_L, tb(b) + 2.5 * BEAT, 0.55)
        if b % 2 == 1: put(dr, TOM_R, tb(b) + 3.75 * BEAT, 0.45)
duck = np.ones(N)
for kt in kick_times:
    i = int(kt * SR); n = int(0.34 * SR); ts = np.arange(n) / SR
    g = 1.0 - 0.38 * np.exp(-ts / 0.11) * np.clip(ts / 0.004, 0, 1)
    j = min(N, i + n); duck[i:j] = np.minimum(duck[i:j], g[:j - i])
dr = dr + 0.18 * fdn_verb(dr, 1.5, 61, damp=8000.0)
kick = nm(kick) * R["levels"]["kick"]; dr = nm(dr) * R["levels"]["snare"]

# ---------------- NOISE SWELL into drop ----------------
sw = np.zeros((N, 2))
s0, s1 = tb(18), tb(20); i0 = int(s0 * SR); n = int(s1 * SR) - i0; ts = np.arange(n) / SR
nz = np.stack([rng.standard_normal(n), rng.standard_normal(n)], 1)
nz = bw("band", [1000.0, 6000.0], nz, 2)
e = (ts / ts[-1]) ** 2.2; e *= np.clip((ts[-1] - ts) / 0.03, 0, 1)
sw[i0:i0+n] = nz * e[:, None] * R["levels"]["noiseSwell"]

# ---------------- MIX ----------------
musical = (pad + ssaw + plk) * duck[:, None] + bass_st * (0.35 + 0.65 * duck[:, None])
mix = musical + bell + lead + kick + dr + sw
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
