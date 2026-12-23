#!/usr/bin/env python3
"""Morning inspiration 2026-12-22 - Skyline Bloom."""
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

# ---------------- SUPERSAW CHORDS (sustained, bright) ----------------
SS = R["supersaw"]
ssaw = np.zeros((N, 2))
sdet = np.linspace(-SS["detuneCents"], SS["detuneCents"], SS["voices"])
span = np.linspace(-SS["width"], SS["width"], SS["voices"])
for b0 in range(0, NB, 2):
    ch = chord_at(b0)
    dur = 2 * BAR + SS["releaseSec"] + 0.4; n_seg = int(dur * SR); ts = np.arange(n_seg) / SR
    hold = 2 * BAR
    env = np.clip(ts / 0.08, 0, 1) * np.where(ts < hold, 1.0, np.exp(-(ts - hold) / 0.25)) * np.clip((dur - ts) / 0.05, 0, 1)
    if b0 == 0: env *= 0.75 + 0.25 * np.clip(ts / 1.2, 0, 1)
    seg = np.zeros((n_seg, 2))
    for note in ch["notes"]:
        f0 = hz(note + 12) if note < 60 else hz(note)
        for dc, pv in zip(sdet, span):
            fv = f0 * 2 ** (dc / 1200)
            ph = 2*np.pi*fv*ts + ((note * 1.31 + dc * 0.91) % 6.28)
            seg += pan2(saw(ph, 36), pv) / (len(ch["notes"]) * SS["voices"])
    seg = bw("low", SS["lpfHz"], seg, 2)
    seg *= env[:, None]
    put(ssaw, seg, tb(b0), 1.0)
ssaw = bw("high", SS["hpHz"], ssaw, 2)
ssaw = ssaw + SS["delayMix"] * ping_pong(ssaw, 0.75 * BEAT) + SS["verbMix"] * fdn_verb(ssaw, SS["verbRt60"], 23, damp=12000.0)
ssg = np.ones(N)
ssg[int(tb(13)*SR):int(tb(17)*SR)] = 0.8
ssg[int(tb(39)*SR):] = 0.8
ssaw = nm(ssaw) * R["levels"]["supersaw"] * ssg[:, None]

# ---------------- TOP LEAD: sparse complement (7th/2nd/3rd) on bright plucky dual-octave saw ----------------
# skill: sparse-chord-complement-top-lead-with-unison-and-third-harmonies
# skill: plucky-dual-octave-saw-top-lead-with-high-pass-long-reverb-and-air-shelf
lead = np.zeros((N, 2)); lead2 = np.zeros((N, 2))
PL = R["pluckyLead"]
def synth_plucky_lead(m, beats):
    L = beats * BEAT; dur = L + PL["releaseSec"] + 0.1; n_seg = int(dur * SR); ts = np.arange(n_seg) / SR
    f0 = hz(m)
    a = saw(2*np.pi*f0*ts + np.pi, 48)          # Osc A oct 0, phase 180
    b = saw(2*np.pi*2*f0*ts, 24)                # Osc B oct +1, phase 0
    y = 0.62 * a + 0.38 * b
    y = bw("low", PL["lpfHz"], y, 1)             # MG low 12
    y = bw("low", PL["lpf2Hz"], y, 1)            # gentle secondary LP
    dec = np.exp(-ts / PL["decaySec"])
    sus = 10 ** (PL["sustainDb"] / 20)
    env = np.maximum(dec, sus)
    env = np.where(ts < L, env, env[min(int(L * SR), n_seg - 1)] * np.exp(-(ts - L) / (PL["releaseSec"] / 4.0)))
    env *= np.clip(ts / PL["attackSec"], 0, 1) * np.clip((dur - ts) / 0.03, 0, 1)
    return y * env
# events: (bar offset in 8-bar loop, beat, midi, length beats)
TOP = [
 (0, 0.5, 88, 0.5), (0, 3.0, 91, 0.5), (1, 1.5, 93, 0.5), (1, 3.0, 88, 0.25),
 (2, 0.5, 82, 0.5), (2, 3.0, 86, 0.5), (3, 1.5, 88, 0.5),
 (4, 0.5, 84, 0.5), (4, 3.0, 88, 0.5), (5, 1.5, 89, 0.5), (5, 3.0, 84, 0.25),
 (6, 0.5, 93, 0.5), (6, 3.0, 84, 0.5), (7, 1.5, 86, 0.5)]
ACCENT = {(0, 3.0), (2, 3.0), (4, 3.0), (6, 3.0)}
# Lead 2 harmony a diatonic 3rd below the accent note (F major)
THIRD_BELOW = {91: 88, 86: 82, 88: 84, 84: 81}
def place_top(buf, blk, gain=1.0, second=False):
    for (bo, bt, m, ln) in TOP:
        b = blk + bo
        y = synth_plucky_lead(m, ln)
        if second:
            if (bo, bt) in ACCENT:
                put(buf, pan2(synth_plucky_lead(THIRD_BELOW[m], ln), 0.35), tb(b) + bt * BEAT, 0.8 * gain)
                put(buf, pan2(y, -0.3), tb(b) + bt * BEAT, 0.7 * gain)
            else:
                put(buf, np.stack([y, y], 1), tb(b) + bt * BEAT, 0.75 * gain)
        else:
            put(buf, np.stack([y, y], 1), tb(b) + bt * BEAT, gain)
for blk, g in ((5, 0.8), (13, 1.0), (21, 1.0), (29, 1.0), (37, 0.8)):
    place_top(lead, blk, g)
for blk in (21, 29):
    place_top(lead2, blk, 1.0, second=True)
def lead_chain(x, shelf_db, shelf_hz):
    dry = bw("high", PL["hpHz"], x, 4)                       # steep HPF ~359 Hz pre-reverb
    rv = fdn_verb(bw("high", PL["verbHpHz"], dry, 3), PL["verbRt60"], 71, damp=14000.0, hp=300.0)
    rv = rv * np.sqrt(np.mean(dry ** 2)) / (np.sqrt(np.mean(rv ** 2)) + 1e-12)
    out = dry + PL["verbMix"] * 2.2 * rv
    return biquad(out, shelf_hz, 0.71, shelf_db, "highshelf")
lead = lead_chain(lead, 4.6, 9400.0)
lead2 = lead_chain(lead2, 6.0, 11000.0)
lead = nm(lead + lead2 * R["levels"]["lead2rel"]) * R["levels"]["lead"]

# ---------------- BASS LEAD: from the 6th, descending to the root, octave jumps at turnarounds ----------------
# skill: bass-lead-descending-from-sixth-octave-jumps-and-chromatic-glide (glide notes skipped: steady pitch rule)
bass = np.zeros(N)
def synth_basslead(m, beats):
    L = beats * BEAT; dur = min(L + 0.12, L * 1.3); n_seg = int(dur * SR); ts = np.arange(n_seg) / SR
    f0 = hz(m)
    y = saw(2*np.pi*f0*ts, 30) + 0.6 * np.sin(2*np.pi*f0*ts)
    cut = 500.0 + 1500.0 * np.exp(-ts / 0.12)
    # time-varying LP via 3 fixed bands crossfade approximation: filter at 3 cutoffs and blend by envelope
    y1 = bw("low", 2000.0, y, 2); y2 = bw("low", 1100.0, y, 2); y3 = bw("low", 600.0, y, 2)
    w = np.exp(-ts / 0.12)
    y = w * y1 + (1 - w) * (0.55 * y2 + 0.45 * y3)
    y = np.tanh(1.3 * y)
    env = np.clip(ts / 0.006, 0, 1) * np.where(ts < L, 1.0, np.exp(-(ts - L) / 0.03)) * np.clip((dur - ts) / 0.01, 0, 1)
    return y * env
# 4-bar phrases; (bar offset, beat, midi, length beats). F major: D D C Bb | A A G | F ... ; jumps up 1-2 octaves
BL = [
 (0, 0.0, 50, 0.5), (0, 0.5, 38, 1.5), (0, 2.0, 50, 0.5), (0, 2.5, 38, 1.0), (0, 3.5, 48, 0.5),
 (1, 0.0, 48, 0.5), (1, 0.5, 36, 1.5), (1, 2.0, 48, 0.5), (1, 2.5, 36, 1.0), (1, 3.5, 46, 0.5),
 (2, 0.0, 46, 0.5), (2, 0.5, 34, 1.5), (2, 2.0, 45, 0.5), (2, 2.5, 33, 1.0), (2, 3.5, 45, 0.5),
 (3, 0.0, 53, 0.25), (3, 0.5, 41, 1.5), (3, 2.0, 53, 0.25), (3, 2.5, 41, 1.25), (3, 3.75, 62, 0.25)]
for p0 in list(range(5, 13, 4)) + list(range(21, 37, 4)):
    for (bo, bt, m, ln) in BL:
        b = p0 + bo
        if b >= 37: continue
        put(bass, synth_basslead(m, ln), tb(b) + bt * BEAT, 1.0)
# outro: simple root pulses
for b in (37, 38):
    ch = chord_at(b)
    for k in range(4):
        put(bass, synth_basslead(ch["bass"], 0.5), tb(b) + k * BEAT + 0.5 * BEAT, 0.8)
bass = bw("high", 28.0, bass, 2)
bass_st = nm(np.stack([bass, bass], 1)) * R["levels"]["bass"]

# ---------------- DRUMS (four on the floor, warm snare/clap on 2 & 4, soft toms; no hats) ----------------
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
KICK = nm(synth_kick()); SNARE = nm(synth_snare()); TOM_L = nm(synth_tom(175.0, -0.3)); TOM_R = nm(synth_tom(233.0, 0.3))
kick = np.zeros((N, 2)); dr = np.zeros((N, 2))
kick_times = []
drum_bars = list(range(5, 13)) + list(range(21, 37))
for b in drum_bars:
    for k in range(4):
        if b in (12, 36) and k >= 2: continue
        put(kick, KICK, tb(b) + k * BEAT, 1.0); kick_times.append(tb(b) + k * BEAT)
    if b == 5:
        put(dr, SNARE, tb(b) + 3 * BEAT, 0.8); continue
    put(dr, SNARE, tb(b) + 1 * BEAT, 0.95); put(dr, SNARE, tb(b) + 3 * BEAT, 0.95)
    if b >= 9 and b not in (12, 36):
        put(dr, TOM_L, tb(b) + 2.5 * BEAT, 0.5)
        if b % 2 == 0: put(dr, TOM_R, tb(b) + 3.75 * BEAT, 0.4)
# build: soft toms only, no kick
for b in (19, 20):
    for k in range(4):
        put(dr, TOM_L if k % 2 == 0 else TOM_R, tb(b) + k * BEAT, 0.35 + 0.1 * (b - 19))
duck = np.ones(N)
for kt in kick_times:
    i = int(kt * SR); n = int(0.30 * SR); ts = np.arange(n) / SR
    g = 1.0 - 0.38 * np.exp(-ts / 0.10) * np.clip(ts / 0.004, 0, 1)
    j = min(N, i + n); duck[i:j] = np.minimum(duck[i:j], g[:j - i])
dr = dr + 0.18 * fdn_verb(dr, 1.5, 61, damp=9000.0)
kick = nm(kick) * R["levels"]["kick"]; dr = nm(dr) * R["levels"]["snare"]

# ---------------- NOISE SWELL into drop (smooth, band-limited) ----------------
sw = np.zeros((N, 2))
s0, s1 = tb(19), tb(21); i0 = int(s0 * SR); n = int(s1 * SR) - i0; ts = np.arange(n) / SR
nz = np.stack([rng.standard_normal(n), rng.standard_normal(n)], 1)
nz = bw("band", [1500.0, 8000.0], nz, 2)
e = (ts / ts[-1]) ** 2.2; e *= np.clip((ts[-1] - ts) / 0.03, 0, 1)
sw[i0:i0+n] = nz * e[:, None] * R["levels"]["noiseSwell"]

# ---------------- MIX ----------------
musical = (pad + ssaw) * duck[:, None] + bass_st * (0.35 + 0.65 * duck[:, None])
mix = musical + lead + kick + dr + sw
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
