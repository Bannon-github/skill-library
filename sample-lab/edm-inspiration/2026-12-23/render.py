#!/usr/bin/env python3
"""EDM inspiration 2026-12-23 - Northern Tides (inspired by Zedd feat. Foxes "Clarity")."""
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
rng = np.random.default_rng(20261223)
info = {}

def bw(k, f, x, o=2):
    f = np.clip(f, 10.0, SR * 0.45)
    return sg.sosfilt(sg.butter(o, f, k, fs=SR, output="sos"), x, axis=0)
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

def saw(ph, f):
    nh = int(max(1, min(48, (SR * 0.45) / f)))
    return sum(np.sin(k * ph) / k for k in range(1, nh + 1)) * (2 / np.pi)

# ================= SECTIONS =================
SEC = {s["name"]: s["b"] for s in R["sections"]}
INTRO = range(*SEC["intro"]); GROOVE = range(*SEC["groove_piano_verse"]); BUILD1 = range(*SEC["build1"])
DROP1 = range(*SEC["drop1"]); BRK = range(*SEC["breakdown"]); BUILD2 = range(*SEC["build2"])
DROP2 = range(*SEC["drop2_harmony"]); OUTRO = range(*SEC["outro"])
CH = R["chordsBar"]
chord_bar = lambda b: CH[b % 4]

# ================= NATURAL PIANO / STRINGS (FluidR3_GM SoundFont via FluidSynth) =================
from sfmidi import render_sf
HERE = os.path.dirname(os.path.abspath(__file__))
SFD = os.path.join(HERE, "sf"); os.makedirs(SFD, exist_ok=True)
LAT = 0.0035
def sfr(events, program, name, channel=0):
    return render_sf(events, BPM, program, T, os.path.join(SFD, name + ".wav"), channel=channel)
def shift_early(x, s=LAT):
    k = int(round(s * SR)); return np.vstack([x[k:], np.zeros((k, 2))])

# ---- Acoustic piano (GM 0): broken-chord arpeggio in 8ths, fixed pattern ----
ARP = [0, 2, 3, 4, 3, 2, 3, 1]
ev_p = []
for b in range(NB):
    c = chord_bar(b); v = c["piano"]
    if b in INTRO or b in BRK or b in OUTRO:
        base_vel = 70
    elif b in GROOVE:
        base_vel = 80
    elif b in BUILD1 or b in BUILD2:
        base_vel = 76
    else:
        base_vel = 84
    if b == NB - 1:
        for n in v: ev_p.append((b * 4, 6.0, n, 64))
        ev_p.append((b * 4, 6.0, 68, 60))
        continue
    ev_p.append((b * 4, 3.9, c["low"], base_vel - 4))
    for k in range(8):
        n = v[ARP[k] % len(v)] + 12
        ev_p.append((b * 4 + k * 0.5, 0.95, n, base_vel + (6 if k % 2 == 0 else -4)))
piano = shift_early(sfr(ev_p, 0, "piano"))
piano = bw("high", 90.0, piano, 2)
piano = biquad(piano, 4000.0, 0.8, 1.5, "peak")
piano = bw("low", 3300.0, piano, 4)  # soften hammer clicks above 4 kHz
piano = piano + 0.20 * ping_pong(piano, 0.75 * BEAT, fb=0.28, damp=7000.0) + 0.26 * fdn_verb(piano, 2.4, 13, damp=11000.0, hp=300.0)
piano = nm(piano) * R["levels"]["piano"]

# ---- String ensemble pad (GM 48): warm sustained chords, voice-led ----
ev_s = []
for b in range(NB):
    c = chord_bar(b)
    d = 4.1 if b < NB - 1 else 6.0
    if b in INTRO: vel = 70
    elif b in BRK: vel = 76
    elif b in DROP1 or b in DROP2: vel = 80
    elif b in OUTRO: vel = 68
    else: vel = 74
    for n in c["strings"]:
        ev_s.append((b * 4, d, n, vel))
strings = shift_early(sfr(ev_s, 48, "strings"))
strings = bw("high", 150.0, strings, 2)
exc = np.tanh(R["exciter"]["drive"] * nm(bw("high", R["exciter"]["hpHz"], strings, 3)))
exc *= np.sqrt(np.mean(strings ** 2)) / (np.sqrt(np.mean(exc ** 2)) + 1e-12)
strings = strings + exc * 10 ** (R["exciter"]["relDb"] / 20)
strings = biquad(strings, 7000.0, 0.71, 4.0, "highshelf")
strings = strings + 0.32 * fdn_verb(strings, 3.0, 11, damp=12000.0, hp=250.0)
strings = nm(strings) * R["levels"]["strings"]

# ================= SUPERSAW CHORDS (fixed detune, no pitch modulation) =================
SS = R["supersaw"]
def supersaw_chord(notes, dur, att=0.02, rel=0.12):
    ns = int((dur + rel) * SR); ts = np.arange(ns) / SR
    L = np.zeros(ns); Rr = np.zeros(ns)
    nv = SS["voices"]; spread = np.linspace(-1, 1, nv)
    for n in notes:
        f0 = hz(n)
        for vi, sp in enumerate(spread):
            f = f0 * 2 ** (sp * SS["detuneCents"] / 1200.0)
            ph0 = rng.uniform(0, 2 * np.pi)
            y = saw(2 * np.pi * f * ts + ph0, f)
            gL = np.cos((sp + 1) * np.pi / 4) if vi != nv // 2 else 0.9
            gR = np.sin((sp + 1) * np.pi / 4) if vi != nv // 2 else 0.9
            L += y * gL; Rr += y * gR
    env = np.clip(ts / att, 0, 1) * np.where(ts < dur, 1.0, np.clip(1 - (ts - dur) / rel, 0, 1))
    return np.stack([L, Rr], 1) * env[:, None] / len(notes)

sawb = np.zeros((N, 2))
for b in list(DROP1) + list(DROP2) + list(BUILD1) + list(BUILD2):
    c = chord_bar(b)
    y = supersaw_chord(c["saw"], BAR * 0.98, att=0.03 if b not in (BUILD1[0], BUILD2[0]) else 0.6)
    put(sawb, y, tb(b), 1.0)
# filter sweep: builds open from dark to bright (no pitch change)
def sweep_lp(x, b0, b1, f_start, f_end):
    i0, i1 = int(tb(b0) * SR), int(tb(b1) * SR)
    seg = x[i0:i1].copy(); n = len(seg)
    chunks = 32; out = np.zeros_like(seg)
    prev = None
    for ci in range(chunks):
        a = ci * n // chunks; e = (ci + 1) * n // chunks
        fc = f_start * (f_end / f_start) ** (ci / (chunks - 1))
        y = bw("low", fc, seg, 2)
        # crossfade chunk boundaries
        out[a:e] = y[a:e]
    xf = int(0.01 * SR)
    return i0, i1, out
for (b0, b1) in (SEC["build1"], SEC["build2"]):
    i0, i1, seg = sweep_lp(sawb, b0, b1, 450.0, 9000.0)
    ramp = np.linspace(0.35, 1.0, i1 - i0)[:, None]
    sawb[i0:i1] = seg * ramp
sawb = bw("low", SS["lpHz"], sawb, 2)
sawb = bw("high", 160.0, sawb, 2)
sawb = biquad(sawb, 3500.0, 0.8, 1.5, "peak")
sawb = sawb + 0.18 * fdn_verb(sawb, 1.8, 23, damp=11000.0, hp=400.0)
sawb = nm(sawb) * R["levels"]["saw"]

# ================= LEAD (steady, fixed-pitch synth lead: saw+triangle, no vibrato) =================
def lead_note(m, dur, att=0.012, rel=0.10):
    ns = int((dur + rel) * SR); ts = np.arange(ns) / SR
    f = hz(m)
    y = 0.7 * saw(2 * np.pi * f * ts, f) + 0.3 * np.sin(2 * np.pi * f * ts)
    y += 0.18 * saw(2 * np.pi * 2 * f * ts, 2 * f) * (f < 1500)
    env = (np.clip(ts / att, 0, 1) ** 1.2) * np.where(ts < dur, 1.0, np.clip(1 - (ts - dur) / rel, 0, 1) ** 1.5)
    env *= 0.85 + 0.15 * np.exp(-ts / 0.25)
    return y * env
# (bar_offset, beat, midi, len_beats)
LEAD1 = [
 (0, 0.0, 75, 1.5), (0, 1.5, 77, 0.5), (0, 2.0, 80, 2.0),
 (1, 0.0, 77, 1.0), (1, 1.0, 80, 1.0), (1, 2.0, 84, 2.0),
 (2, 0.0, 84, 1.5), (2, 1.5, 82, 0.5), (2, 2.0, 80, 1.0), (2, 3.0, 79, 1.0),
 (3, 0.0, 79, 2.0), (3, 2.0, 82, 1.0), (3, 3.0, 84, 1.0),
 (4, 0.0, 87, 1.5), (4, 1.5, 84, 0.5), (4, 2.0, 80, 2.0),
 (5, 0.0, 82, 1.0), (5, 1.0, 84, 1.0), (5, 2.0, 85, 2.0),
 (6, 0.0, 84, 1.5), (6, 1.5, 80, 0.5), (6, 2.0, 79, 1.0), (6, 3.0, 80, 1.0),
 (7, 0.0, 82, 2.0), (7, 2.0, 79, 2.0)]
LEAD_BRK = [
 (0, 0.0, 72, 2.0), (0, 2.0, 75, 1.0), (0, 3.0, 77, 1.0),
 (1, 0.0, 77, 1.5), (1, 1.5, 75, 0.5), (1, 2.0, 73, 2.0),
 (2, 0.0, 72, 1.0), (2, 1.0, 75, 1.0), (2, 2.0, 80, 2.0),
 (3, 0.0, 79, 2.0), (3, 2.0, 75, 2.0),
 (4, 0.0, 77, 1.5), (4, 1.5, 80, 0.5), (4, 2.0, 84, 2.0),
 (5, 0.0, 82, 1.0), (5, 1.0, 80, 1.0), (5, 2.0, 77, 2.0),
 (6, 0.0, 75, 1.5), (6, 1.5, 77, 0.5), (6, 2.0, 79, 2.0),
 (7, 0.0, 77, 3.0)]
LEAD2 = [  # drop 2: LEAD1 restated, lifted variant in bars 8-9
 (0, 0.0, 75, 1.5), (0, 1.5, 77, 0.5), (0, 2.0, 80, 2.0),
 (1, 0.0, 77, 1.0), (1, 1.0, 80, 1.0), (1, 2.0, 84, 2.0),
 (2, 0.0, 84, 1.5), (2, 1.5, 82, 0.5), (2, 2.0, 80, 1.0), (2, 3.0, 79, 1.0),
 (3, 0.0, 79, 2.0), (3, 2.0, 82, 1.0), (3, 3.0, 84, 1.0),
 (4, 0.0, 87, 1.5), (4, 1.5, 84, 0.5), (4, 2.0, 80, 2.0),
 (5, 0.0, 82, 1.0), (5, 1.0, 84, 1.0), (5, 2.0, 85, 2.0),
 (6, 0.0, 84, 1.5), (6, 1.5, 87, 0.5), (6, 2.0, 89, 2.0),
 (7, 0.0, 87, 2.0), (7, 2.0, 84, 2.0),
 (8, 0.0, 80, 1.0), (8, 1.0, 84, 1.0), (8, 2.0, 87, 2.0),
 (9, 0.0, 85, 2.0), (9, 2.0, 84, 1.0), (9, 3.0, 82, 1.0)]
SCALE = [56, 58, 60, 61, 63, 65, 67, 68, 70, 72, 73, 75, 77, 79, 80, 82, 84, 85, 87, 89, 91, 92]
def third_below(m):
    return SCALE[SCALE.index(m) - 2]

lead = np.zeros(N); harm = np.zeros(N)
lead_blocks = [(SEC["drop1"][0], LEAD1, 1.0), (SEC["breakdown"][0], LEAD_BRK, 0.8), (SEC["drop2_harmony"][0], LEAD2, 1.0)]
harm_notes = []
for blk, mel, g in lead_blocks:
    for (bo, bt, m, ln) in mel:
        b = blk + bo
        if b >= NB: continue
        s = tb(b) + bt * BEAT
        put(lead, lead_note(m, ln * BEAT * 0.95), s, g)
        if blk == SEC["drop2_harmony"][0]:
            h = third_below(m) if not (bo >= 6 and bt >= 2.0) else m - 12
            put(harm, lead_note(h, ln * BEAT * 0.95), s, g)
            harm_notes.append(h)
# outro: closing lead phrase on piano register lead, soft
for (bo, bt, m, ln) in [(0, 0.0, 80, 1.5), (0, 1.5, 77, 0.5), (0, 2.0, 75, 2.0), (1, 0.0, 77, 2.0), (1, 2.0, 72, 2.0), (2, 0.0, 75, 4.0)]:
    b = SEC["outro"][0] + bo
    put(lead, lead_note(m, ln * BEAT * 0.95), tb(b) + bt * BEAT, 0.6)
lead_st = np.stack([lead, lead], 1)
lead_st = bw("low", 9000.0, lead_st, 2)
lead_st = biquad(lead_st, 3000.0, 0.9, 1.5, "peak")
lead_st = lead_st + 0.24 * ping_pong(lead_st, 0.75 * BEAT, fb=0.34, damp=7000.0) + 0.26 * fdn_verb(lead_st, 2.6, 41, damp=12000.0, hp=350.0)
lead_st = nm(lead_st) * R["levels"]["lead"]
harm_st = np.stack([harm * 0.9, harm * 0.9], 1)
# slight static stereo spread for the harmony layer (short fixed delay, no modulation)
hd = int(0.011 * SR)
harm_st = np.stack([harm, np.concatenate([np.zeros(hd), harm[:-hd]])], 1)
harm_st = bw("low", 7000.0, harm_st, 2)
harm_st = harm_st + 0.22 * ping_pong(harm_st, 0.75 * BEAT, fb=0.3, damp=6500.0) + 0.24 * fdn_verb(harm_st, 2.4, 43, damp=11000.0, hp=350.0)
harm_st = nm(harm_st) * R["levels"]["harm"]

# ================= BASS: clean sine sub + soft saw mid, offbeat 8ths =================
bass = np.zeros(N)
bass_bars = list(GROOVE) + list(DROP1) + list(DROP2)
OFFB = [0.5, 1.5, 2.5, 3.5]
for b in bass_bars:
    c = chord_bar(b); root = c["bass"]
    for k, bt in enumerate(OFFB):
        n = root
        if b % 4 == 3 and k == 3: n = root + 7 if root + 7 <= 41 else root - 5
        while n > 41: n -= 12
        while n < 29: n += 12
        L = 0.42 * BEAT; dur = L + 0.06; ns = int(dur * SR); ts = np.arange(ns) / SR
        f = hz(n)
        sub = np.sin(2 * np.pi * f * ts)
        mid = bw("low", 900.0, saw(2 * np.pi * 2 * f * ts, 2 * f), 2) * 0.35
        env = np.clip(ts / 0.010, 0, 1) * np.where(ts < L, 1.0, np.exp(-(ts - L) / 0.022))
        put(bass, (sub + mid) * env, tb(b) + bt * BEAT, 1.0)
bass = np.tanh(1.15 * bass)
bass_st = nm(np.stack([bass, bass], 1)) * R["levels"]["bass"]

# ================= DRUMS: GM acoustic kit, four-on-floor, softened, no hats =================
def hit(n, name):
    x = sfr([(0, 0.5, n, 112)], 0, name, channel=9)
    e = np.abs(x).max(1); on = int(np.argmax(e > 0.01 * e.max()))
    return x[on:][:int(1.2 * SR)]
KICK = nm(hit(36, "kick")); SNARE = nm(hit(38, "snare")); TOM_L = nm(hit(45, "tomL")); TOM_R = nm(hit(41, "tomR"))
KICK = bw("low", 3200.0, KICK, 4)
KICK = KICK * np.clip(np.arange(len(KICK)) / (0.004 * SR), 0, 1)[:, None]
SNARE = bw("low", 3000.0, bw("high", 160.0, SNARE, 2), 4)
SNARE = SNARE * np.clip(np.arange(len(SNARE)) / (0.005 * SR), 0, 1)[:, None]
def pan2(x, p):
    return np.stack([x * np.cos((p + 1) * np.pi / 4), x * np.sin((p + 1) * np.pi / 4)], 1) * np.sqrt(2)
TOM_L = pan2(bw("low", 2800.0, nm(hit(45, "tomL")).mean(1), 2), -0.3)
TOM_R = pan2(bw("low", 2800.0, nm(hit(41, "tomR")).mean(1), 2), 0.3)
TOM_L *= np.clip(np.arange(len(TOM_L)) / (0.004 * SR), 0, 1)[:, None]
TOM_R *= np.clip(np.arange(len(TOM_R)) / (0.004 * SR), 0, 1)[:, None]

kick = np.zeros((N, 2)); dr = np.zeros((N, 2)); kick_times = []
drum_bars = list(GROOVE) + list(DROP1) + list(DROP2)
last_drop2 = DROP2[-1]
for b in drum_bars:
    for k in range(4):
        if b in (GROOVE[-1], last_drop2) and k >= 2: continue
        put(kick, KICK, tb(b) + k * BEAT, 1.0); kick_times.append(tb(b) + k * BEAT)
    if b == GROOVE[0]:
        put(dr, SNARE, tb(b) + 3 * BEAT, 0.8); continue
    put(dr, SNARE, tb(b) + 1 * BEAT, 0.9); put(dr, SNARE, tb(b) + 3 * BEAT, 0.9)
    if b in DROP2 and b % 2 == 1 and b != last_drop2:
        put(dr, TOM_L, tb(b) + 2.5 * BEAT, 0.30)
# builds: soft toms on beats in last 2 bars of each build (rising velocity), no snare roll
for (b0, b1) in (SEC["build1"], SEC["build2"]):
    for b in (b1 - 2, b1 - 1):
        for k in range(4):
            g = 0.28 + 0.10 * (b - (b1 - 2)) + 0.03 * k
            put(dr, TOM_L if k % 2 == 0 else TOM_R, tb(b) + k * BEAT, g)
dr = dr + 0.16 * fdn_verb(dr, 1.4, 61, damp=8000.0)
dr = bw("low", 6000.0, dr, 2)
kick = nm(kick) * R["levels"]["kick"]; dr = nm(dr) * R["levels"]["snare"]

# sidechain keyed from kick times
def duck_curve(depth, rel):
    d = np.ones(N)
    for kt in kick_times:
        i = int(kt * SR); n = int(0.40 * SR); ts = np.arange(n) / SR
        g = 1.0 - depth * np.exp(-ts / rel) * np.clip(ts / 0.004, 0, 1)
        j = min(N, i + n); d[i:j] = np.minimum(d[i:j], g[:j - i])
    return d
duck_pad = duck_curve(0.45, 0.11)
duck_bass = duck_curve(0.80, 0.13)
duck_lead = duck_curve(0.22, 0.08)

# ================= BUILD FX: filtered noise swell (volume/filter only) + reverse-reverb swell =================
fx = np.zeros((N, 2))
for (b0, b1) in (SEC["build1"], SEC["build2"]):
    i0, i1 = int(tb(b0) * SR), int(tb(b1) * SR); n = i1 - i0
    nz = rng.standard_normal((n, 2))
    nz = bw("high", 1200.0, bw("low", 7000.0, nz, 2), 2)
    envr = np.linspace(0, 1, n) ** 2.2
    nz = nz * envr[:, None]
    # gentle fade at very end
    nz[-int(0.02 * SR):] *= np.linspace(1, 0, int(0.02 * SR))[:, None]
    fx[i0:i1] += nz / (np.max(np.abs(nz)) + 1e-9) * R["levels"]["build"]
for (b0, b1), src_b in ((SEC["build1"], SEC["drop1"][0]), (SEC["build2"], SEC["drop2_harmony"][0])):
    i0 = int(tb(b1 - 2) * SR); i1 = int(tb(b1) * SR)
    src = (piano + lead_st)[int(tb(src_b) * SR):int(tb(src_b + 2) * SR)]
    rv = fdn_verb(src, 2.5, 81 + b0, damp=10000.0, hp=400.0)[::-1]
    rv = rv[-min(len(rv), i1 - i0):]
    rv = rv * (np.linspace(0.15, 1.0, len(rv))[:, None] ** 1.5)
    fx[i1 - len(rv):i1] += rv * R["levels"]["swell"] / (np.max(np.abs(rv)) + 1e-9)

# ---------------- MIX ----------------
pads = (piano * 1.0 + strings) 
musical = pads * duck_pad[:, None] + sawb * duck_pad[:, None] + bass_st * duck_bass[:, None]
musical += (lead_st + harm_st) * duck_lead[:, None]
mix = musical + kick + dr + fx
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

res = metrics.compute(mix, {"limiter_gr_db": gr_max}, R.get("category", "pad"), False, tb(NB), start_body_s=0.0, f_low=hz(32), bar_s=BAR)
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
