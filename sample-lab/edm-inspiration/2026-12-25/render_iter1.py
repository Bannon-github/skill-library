#!/usr/bin/env python3
"""EDM inspiration 2026-12-25 - Lantern Bloom (inspired by Porter Robinson & Madeon 'Shelter').
Future bass in G major at 100 BPM. Warm Rhodes syncopated chord stabs, natural sampled
grand piano topline in the warm mid register (A3-D5), nylon-guitar lower-third harmony,
harp arpeggios, string ensemble, softly filtered static-detune supersaw bed, mono sub bass,
half-time acoustic-kit groove entering at bar 4 (9.6 s)."""
import json, os, sys
import numpy as np
import scipy.signal as sg
from scipy.signal import lfilter
import soundfile as sf
import pyloudnorm as pyln

LAB = os.environ.get("LAB", "/workspace/skill-library/sample-lab")
sys.path.insert(0, LAB + "/engine"); pass
import metrics, dsp
from sfmidi import render_sf

SR = 48000
R = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
BPM = R["bpm"]
NB = R["bars"]
BEAT = 60.0 / BPM
BAR = BEAT * 4
T = NB * BAR + R["tailSec"]
N = int(round(T * SR))
t = np.arange(N) / SR
tb = lambda b: b * BAR
hz = lambda m: 440.0 * (2.0 ** ((m - 69.0) / 12.0))
rng = np.random.default_rng(20261225)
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
    a = np.exp(-1.0 / (ms / 1000.0 * SR))
    return lfilter([1 - a], [1, -a], x, axis=0)

def ms(x): return 0.5 * (x[:, 0] + x[:, 1]), 0.5 * (x[:, 0] - x[:, 1])
def from_ms(m, s): return np.stack([m + s, m - s], 1)

def biquad(x, f0, q, gdb, kind="peak"):
    A = 10.0 ** (gdb / 40.0)
    w0 = 2 * np.pi * f0 / SR; cw = np.cos(w0); al = np.sin(w0) / (2 * q); sq = 2 * np.sqrt(A) * al
    if kind == "peak":
        b = [1 + al * A, -2 * cw, 1 - al * A]; a = [1 + al / A, -2 * cw, 1 - al / A]
    elif kind == "highshelf":
        b = [A * ((A + 1) + (A - 1) * cw + sq), -2 * A * ((A - 1) + (A + 1) * cw), A * ((A + 1) + (A - 1) * cw - sq)]
        a = [(A + 1) - (A - 1) * cw + sq, 2 * ((A - 1) - (A + 1) * cw), (A + 1) - (A - 1) * cw - sq]
    else:
        b = [A * ((A + 1) - (A - 1) * cw + sq), 2 * A * ((A - 1) - (A + 1) * cw), A * ((A + 1) - (A - 1) * cw - sq)]
        a = [(A + 1) + (A - 1) * cw + sq, -2 * ((A - 1) + (A + 1) * cw), (A + 1) + (A - 1) * cw - sq]
    b = np.array(b); a = np.array(a)
    return lfilter(b / a[0], a / a[0], x, axis=0)

def fdn_verb(x, rt60, seed, damp=9000.0, hp=200.0):
    r = np.random.default_rng(seed); n_len = len(x)
    ir_len = min(int((rt60 * 1.4 + 0.2) * SR), SR * 5); tt = np.arange(ir_len) / SR
    env = np.exp(-6.907755 * tt / max(rt60, 0.05)); onset = np.minimum(tt / 0.016, 1.0) ** 2
    ir = r.standard_normal((ir_len, 2)) * (env * onset)[:, None]
    ir = bw("low", damp, bw("high", hp, ir, 2), 2)
    ir /= (np.sqrt(np.mean(ir ** 2)) * np.sqrt(ir_len) + 1e-9)
    return np.stack([sg.fftconvolve(x[:, ch], ir[:, ch], mode="full")[:n_len] for ch in range(2)], 1)

def ping_pong(x, delay_s, fb=0.35, damp=6200.0):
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
    nh = int(max(1, min(42, (SR * 0.45) / f)))
    return sum(np.sin(k * ph) / k for k in range(1, nh + 1)) * (2 / np.pi)


# ================= SECTIONS =================
SEC = {s["name"]: s["b"] for s in R["sections"]}
INTRO = range(*SEC["intro"])
GROOVE = range(*SEC["groove_verse"])
BUILD1 = range(*SEC["build1"])
DROP1 = range(*SEC["drop1"])
BRK = range(*SEC["breakdown"])
BUILD2 = range(*SEC["build2"])
DROP2 = range(*SEC["drop2_lift"])
OUTRO = range(*SEC["outro"])
CH = R["chordsBar"]
chord_bar = lambda b: CH[b % 4]
DROPS = list(DROP1) + list(DROP2)

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SFD = os.path.join(HERE, "sf"); os.makedirs(SFD, exist_ok=True)
LAT = 0.0035
def sfr(events, program, name, channel=0):
    return render_sf(events, BPM, program, T, os.path.join(SFD, name + ".wav"), channel=channel)
def shift_early(x, s=LAT):
    k = int(round(s * SR)); return np.vstack([x[k:], np.zeros((k, 2))])

# ================= 1. WARM RHODES FUTURE-BASS CHORDS (GM 4): sustained in verses, syncopated gated stabs in drops =================
# Drop stab pattern (beats): syncopated future-bass rhythm, last stab held
STAB = [(0.0, 0.70), (0.75, 0.45), (1.5, 0.45), (2.0, 0.70), (2.75, 0.45), (3.5, 0.48)]
STAB_LIFT = [(0.0, 0.70), (0.75, 0.45), (1.5, 0.45), (2.25, 0.45), (2.75, 0.45), (3.25, 0.70)]
ev_rh = []
for b in range(NB):
    c = chord_bar(b); v = c["rhodes"]
    if b == NB - 1:
        for n in v: ev_rh.append((b * 4, 6.0, n, 62))
    elif b in DROPS:
        pat = STAB_LIFT if (b in DROP2 and (b - DROP2[0]) >= 4) else STAB
        if b in (DROP1[-1], DROP2[-1]): pat = [(0.0, 1.4), (1.5, 0.9)]
        for (bt, ln) in pat:
            for n in v: ev_rh.append((b * 4 + bt, ln, n, 80 if bt in (0.0, 2.0) else 72))
    elif b in INTRO or b in OUTRO or b in BRK:
        for n in v: ev_rh.append((b * 4, 3.9, n, 64))
    else:
        for n in v: ev_rh.append((b * 4, 3.9, n, 70))
        if b in BUILD1 or b in BUILD2:
            for n in v: ev_rh.append((b * 4 + 2.5, 1.4, n, 64))
rhodes = shift_early(sfr(ev_rh, 4, "rhodes_chords"))
rhodes = bw("high", 120.0, rhodes, 2)
rhodes = bw("low", 3200.0, rhodes, 4)
# fixed static Haas spread (no modulation)
hd = int(0.011 * SR)
rhodes = np.stack([rhodes[:, 0], np.concatenate([np.zeros(hd), rhodes[:-hd, 1]])], 1)
rhodes = rhodes + 0.20 * ping_pong(rhodes, 0.75 * BEAT, fb=0.28, damp=5200.0) + 0.26 * fdn_verb(rhodes, 2.2, 17, damp=9500.0, hp=280.0)
rhodes = nm(rhodes) * R["levels"]["rhodes_chords"]

# ================= 2. NATURAL SAMPLED GRAND PIANO LEAD (GM 0), warm mid register (G3-D5) =================
SCALE_G = [55, 57, 59, 60, 62, 64, 66, 67, 69, 71, 72, 74, 76, 78, 79]
def third_below_g(m):
    return SCALE_G[max(0, SCALE_G.index(m) - 2)]

# Original future-bass topline, steady fixed pitches (MIDI 57-74 = A3-D5)
MEL_DROP1 = [
    (0, 0.0, 71, 1.5, 92), (0, 1.5, 69, 0.5, 84), (0, 2.0, 67, 1.0, 88), (0, 3.0, 66, 1.0, 86),
    (1, 0.0, 66, 1.5, 90), (1, 1.5, 69, 0.5, 84), (1, 2.0, 69, 2.0, 90),
    (2, 0.0, 67, 1.0, 88), (2, 1.0, 71, 1.0, 92), (2, 2.0, 74, 1.5, 96), (2, 3.5, 71, 0.5, 86),
    (3, 0.0, 72, 2.0, 92), (3, 2.0, 71, 1.0, 88), (3, 3.0, 67, 1.0, 86),
    (4, 0.0, 71, 1.5, 94), (4, 1.5, 72, 0.5, 86), (4, 2.0, 74, 1.0, 96), (4, 3.0, 71, 1.0, 90),
    (5, 0.0, 69, 1.5, 92), (5, 1.5, 66, 0.5, 84), (5, 2.0, 69, 2.0, 90),
    (6, 0.0, 67, 1.0, 88), (6, 1.0, 66, 1.0, 86), (6, 2.0, 64, 1.0, 88), (6, 3.0, 67, 1.0, 88),
    (7, 0.0, 67, 3.0, 90), (7, 3.0, 66, 1.0, 84),
]
MEL_BRK = [
    (0, 0.0, 62, 2.0, 76), (0, 2.0, 67, 2.0, 78),
    (1, 0.0, 69, 3.0, 80), (1, 3.0, 66, 1.0, 74),
    (2, 0.0, 67, 2.0, 78), (2, 2.0, 64, 2.0, 76),
    (3, 0.0, 64, 3.0, 76), (3, 3.0, 62, 1.0, 72),
    (4, 0.0, 59, 2.0, 76), (4, 2.0, 62, 2.0, 78),
    (5, 0.0, 66, 3.0, 80),
]
MEL_DROP2 = [
    (0, 0.0, 71, 1.5, 96), (0, 1.5, 69, 0.5, 88), (0, 2.0, 67, 1.0, 92), (0, 3.0, 66, 1.0, 90),
    (1, 0.0, 66, 1.5, 94), (1, 1.5, 69, 0.5, 88), (1, 2.0, 71, 2.0, 96),
    (2, 0.0, 67, 1.0, 92), (2, 1.0, 71, 1.0, 96), (2, 2.0, 74, 1.5, 98), (2, 3.5, 72, 0.5, 90),
    (3, 0.0, 72, 2.0, 96), (3, 2.0, 74, 2.0, 96),
    (4, 0.0, 74, 1.5, 98), (4, 1.5, 72, 0.5, 90), (4, 2.0, 71, 1.0, 94), (4, 3.0, 69, 1.0, 90),
    (5, 0.0, 69, 1.5, 94), (5, 1.5, 71, 0.5, 88), (5, 2.0, 74, 2.0, 98),
    (6, 0.0, 72, 1.0, 94), (6, 1.0, 71, 1.0, 92), (6, 2.0, 67, 1.0, 90), (6, 3.0, 69, 1.0, 90),
    (7, 0.0, 71, 3.0, 94), (7, 3.0, 69, 1.0, 88),
]
MEL_OUTRO = [
    (0, 0.0, 71, 1.5, 76), (0, 1.5, 69, 0.5, 70), (0, 2.0, 67, 2.0, 74),
    (1, 0.0, 66, 2.0, 72), (1, 2.0, 62, 2.0, 70),
    (2, 0.0, 64, 2.0, 72), (2, 2.0, 62, 2.0, 68),
    (3, 0.0, 67, 5.5, 66),
]
ev_lead, ev_harm = [], []
for blk, mel, add_harm in [
    (SEC["drop1"][0], MEL_DROP1, False),
    (SEC["breakdown"][0], MEL_BRK, False),
    (SEC["drop2_lift"][0], MEL_DROP2, True),
    (SEC["outro"][0], MEL_OUTRO, False),
]:
    for (bo, bt, m, ln, vel) in mel:
        b = blk + bo
        if b >= NB: continue
        ev_lead.append((b * 4 + bt, ln * 0.96, m, vel))
        if add_harm:
            ev_harm.append((b * 4 + bt, ln * 0.96, third_below_g(m), max(60, vel - 12)))
piano_lead = shift_early(sfr(ev_lead, 0, "piano_lead"))
piano_lead = bw("high", 130.0, piano_lead, 2)
piano_lead = biquad(piano_lead, 1800.0, 0.85, 1.8, "peak")
piano_lead = bw("low", 2950.0, piano_lead, 4)
piano_lead = piano_lead + 0.26 * ping_pong(piano_lead, 0.75 * BEAT, fb=0.34, damp=5800.0) + 0.28 * fdn_verb(piano_lead, 2.6, 41, damp=9800.0, hp=300.0)
piano_lead = nm(piano_lead) * R["levels"]["piano_lead"]

# Lower-third harmony in Drop 2 on warm nylon guitar (GM 24), mid register
harm = shift_early(sfr(ev_harm, 24, "nylon_harm")) if ev_harm else np.zeros((N, 2))
harm = bw("low", 3000.0, bw("high", 150.0, harm, 2), 3)
harm = harm + 0.22 * ping_pong(harm, 0.75 * BEAT, fb=0.28, damp=5200.0) + 0.24 * fdn_verb(harm, 2.3, 43, damp=9200.0, hp=320.0)
harm = nm(harm) * 0.20

# ================= 2b. SOFT PLUCKED ARPEGGIO (GM 46 Orchestral Harp) in groove / builds / drops =================
ARP = [0, 2, 1, 3, 2, 4, 3, 1]
ev_pl = []
for b in list(GROOVE) + list(BUILD1) + DROPS + list(BUILD2):
    v = chord_bar(b)["rhodes"]
    for k in range(8):
        n = v[ARP[k] % len(v)] + 12
        while n > 79: n -= 12
        ev_pl.append((b * 4 + k * 0.5, 0.6, n, 62 + (6 if k % 2 == 0 else -4)))
pluck = shift_early(sfr(ev_pl, 46, "harp_arp"))
pluck = bw("low", 3400.0, bw("high", 220.0, pluck, 2), 4)
pluck = pluck + 0.24 * ping_pong(pluck, 0.75 * BEAT, fb=0.30, damp=5000.0) + 0.22 * fdn_verb(pluck, 2.0, 29, damp=9000.0, hp=350.0)
pluck = nm(pluck) * R["levels"]["pluck"]

# ================= 3. STRING ENSEMBLE PAD (GM 48) =================
ev_s = []
for b in range(NB):
    c = chord_bar(b)
    d = 4.15 if b < NB - 1 else 6.0
    if b in INTRO: vel = 72
    elif b in BRK: vel = 80
    elif b in DROPS: vel = 78
    elif b in OUTRO: vel = 66
    else: vel = 74
    for n in c["strings"]:
        ev_s.append((b * 4, d, n, vel))
strings = shift_early(sfr(ev_s, 48, "strings"))
strings = bw("high", 160.0, strings, 2)
exc = np.tanh(R["exciter"]["drive"] * nm(bw("high", R["exciter"]["hpHz"], strings, 3)))
exc *= np.sqrt(np.mean(strings ** 2)) / (np.sqrt(np.mean(exc ** 2)) + 1e-12)
strings = strings + exc * 10 ** (R["exciter"]["relDb"] / 20)
strings = biquad(strings, 7200.0, 0.71, 3.8, "highshelf")
strings = strings + 0.34 * fdn_verb(strings, 3.2, 11, damp=11500.0, hp=260.0)
strings = nm(strings) * R["levels"]["strings"]

# ================= 4. WARM FILTERED SUPERSAW CHORD BED (fixed detune, no pitch wobble) =================
SS = R["supersaw"]
def supersaw_chord(notes, dur, att=0.03, rel=0.14):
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
for b in DROPS + list(BUILD1) + list(BUILD2):
    c = chord_bar(b)
    if b in DROPS and b not in (DROP1[-1], DROP2[-1]):
        pat = STAB_LIFT if (b in DROP2 and (b - DROP2[0]) >= 4) else STAB
        for (bt, ln) in pat:
            put(sawb, supersaw_chord(c["saw"], ln * BEAT, att=0.012, rel=0.08), tb(b) + bt * BEAT, 1.0)
    else:
        put(sawb, supersaw_chord(c["saw"], BAR * 0.98, att=0.5 if b in (BUILD1[0], BUILD2[0]) else 0.03), tb(b), 1.0)

def sweep_lp(x, b0, b1, f_start, f_end):
    i0, i1 = int(tb(b0) * SR), int(tb(b1) * SR)
    seg = x[i0:i1].copy(); n = len(seg)
    chunks = 32; out = np.zeros_like(seg)
    for ci in range(chunks):
        a = ci * n // chunks; e = (ci + 1) * n // chunks
        fc = f_start * (f_end / f_start) ** (ci / (chunks - 1))
        y = bw("low", fc, seg, 2)
        out[a:e] = y[a:e]
    return i0, i1, out

for (b0, b1) in (SEC["build1"], SEC["build2"]):
    i0, i1, seg = sweep_lp(sawb, b0, b1, 400.0, SS["lpHz"])
    ramp = np.linspace(0.32, 1.0, i1 - i0)[:, None]
    sawb[i0:i1] = seg * ramp

sawb = bw("low", SS["lpHz"], sawb, 2)
sawb = bw("high", 170.0, sawb, 2)
sawb = sawb + 0.20 * fdn_verb(sawb, 2.0, 23, damp=9500.0, hp=380.0)
sawb = nm(sawb) * R["levels"]["saw"]

# ================= 5. FUTURE-BASS BASS: mono sine sub + warm filtered mid, following the chord rhythm =================
bass = np.zeros(N)
def bass_note(n, start_beat_s, L_beats, g=1.0):
    while n > 43: n -= 12
    while n < 28: n += 12
    L = L_beats * BEAT; dur = L + 0.08; ns = int(dur * SR); ts = np.arange(ns) / SR
    f = hz(n)
    sub = np.sin(2 * np.pi * f * ts)
    mid_ = bw("low", 700.0, saw(2 * np.pi * 2 * f * ts, 2 * f), 2) * 0.30
    env = np.clip(ts / 0.012, 0, 1) * np.where(ts < L, 1.0, np.exp(-(ts - L) / 0.035))
    put(bass, (sub + mid_) * env, start_beat_s, g)

for b in list(GROOVE) + DROPS:
    root = chord_bar(b)["bass"]
    if b in DROPS and b not in (DROP1[-1], DROP2[-1]):
        pat = STAB_LIFT if (b in DROP2 and (b - DROP2[0]) >= 4) else STAB
        for (bt, ln) in pat:
            bass_note(root, tb(b) + bt * BEAT, ln)
    else:
        bass_note(root, tb(b), 2.0)
        bass_note(root, tb(b) + 2.5 * BEAT, 1.4, 0.85)
bass = np.tanh(1.12 * bass)
bass_st = nm(np.stack([bass, bass], 1)) * R["levels"]["bass"]

# ================= 6. DRUMS: half-time future-bass groove, GM acoustic kit, soft & click-free (no hats) =================
def hit(n, name):
    x = sfr([(0, 0.5, n, 112)], 0, name, channel=9)
    e = np.abs(x).max(1); on = int(np.argmax(e > 0.01 * e.max()))
    return x[on:][:int(1.2 * SR)]

def pan2(x, p):
    return np.stack([x * np.cos((p + 1) * np.pi / 4), x * np.sin((p + 1) * np.pi / 4)], 1) * np.sqrt(2)

KICK = nm(hit(36, "kick"))
KICK = bw("low", 3000.0, KICK, 4)
KICK = KICK * np.clip(np.arange(len(KICK)) / (0.004 * SR), 0, 1)[:, None]
SNARE = nm(hit(38, "snare"))
SNARE = bw("low", 2500.0, bw("high", 170.0, SNARE, 2), 4)
SNARE = SNARE * np.clip(np.arange(len(SNARE)) / (0.008 * SR), 0, 1)[:, None]
TOM_L = pan2(bw("low", 2600.0, nm(hit(45, "tomL")).mean(1), 2), -0.3)
TOM_R = pan2(bw("low", 2600.0, nm(hit(41, "tomR")).mean(1), 2), 0.3)
TOM_L *= np.clip(np.arange(len(TOM_L)) / (0.005 * SR), 0, 1)[:, None]
TOM_R *= np.clip(np.arange(len(TOM_R)) / (0.005 * SR), 0, 1)[:, None]

kick = np.zeros((N, 2)); dr = np.zeros((N, 2)); kick_times = []
drum_bars = list(GROOVE) + DROPS
for b in drum_bars:
    if b in DROPS:
        ks = [0.0, 1.75, 2.5] if b % 2 == 0 else [0.0, 2.5, 3.25]
    else:
        ks = [0.0, 2.5]
    if b in (GROOVE[-1], DROP2[-1]): ks = [k for k in ks if k < 2.0]
    if b == DROP1[-1]: ks = [0.0]
    for k in ks:
        put(kick, KICK, tb(b) + k * BEAT, 1.0 if k == 0.0 else 0.85)
        kick_times.append(tb(b) + k * BEAT)
    if b in (DROP1[-1], DROP2[-1]): continue
    if b == GROOVE[0]:
        put(dr, SNARE, tb(b) + 2 * BEAT, 0.70); continue
    put(dr, SNARE, tb(b) + 2 * BEAT, 0.90)          # half-time backbeat on beat 3
    if b in DROPS and b % 2 == 1:
        put(dr, SNARE, tb(b) + 3.5 * BEAT, 0.30)    # soft ghost

for (b0, b1) in (SEC["build1"], SEC["build2"]):
    for b in (b1 - 2, b1 - 1):
        for k in range(4):
            g = 0.24 + 0.10 * (b - (b1 - 2)) + 0.03 * k
            put(dr, TOM_L if k % 2 == 0 else TOM_R, tb(b) + k * BEAT, g)

dr = dr + 0.18 * fdn_verb(dr, 1.5, 61, damp=7500.0)
dr = bw("low", 5500.0, dr, 2)
kick = nm(kick) * R["levels"]["kick"]
dr = nm(dr) * R["levels"]["snare"]

def duck_curve(depth, rel):
    d = np.ones(N)
    for kt in kick_times:
        i = int(kt * SR); n = int(0.40 * SR); ts = np.arange(n) / SR
        g = 1.0 - depth * np.exp(-ts / rel) * np.clip(ts / 0.004, 0, 1)
        j = min(N, i + n); d[i:j] = np.minimum(d[i:j], g[:j - i])
    return d

duck_pad = duck_curve(0.40, 0.12)
duck_bass = duck_curve(0.80, 0.13)
duck_chords = duck_curve(0.55, 0.14)   # future-bass pumping chords
duck_lead = duck_curve(0.16, 0.07)

# ================= 7. BUILD FX: smooth filtered noise wash + reverse-reverb swell =================
fx = np.zeros((N, 2))
for (b0, b1) in (SEC["build1"], SEC["build2"]):
    i0, i1 = int(tb(b0) * SR), int(tb(b1) * SR); n = i1 - i0
    nz = rng.standard_normal((n, 2))
    nz = bw("high", 1100.0, bw("low", 6200.0, nz, 2), 2)
    envr = np.linspace(0, 1, n) ** 2.2
    nz = nz * envr[:, None]
    nz[-int(0.025 * SR):] *= np.linspace(1, 0, int(0.025 * SR))[:, None]
    fx[i0:i1] += nz / (np.max(np.abs(nz)) + 1e-9) * R["levels"]["build"]

for (b0, b1), src_b in ((SEC["build1"], SEC["drop1"][0]), (SEC["build2"], SEC["drop2_lift"][0])):
    i0 = int(tb(b1 - 2) * SR); i1 = int(tb(b1) * SR)
    src = (rhodes + piano_lead)[int(tb(src_b) * SR):int(tb(src_b + 2) * SR)]
    rv = fdn_verb(src, 2.5, 81 + b0, damp=9200.0, hp=380.0)[::-1]
    rv = rv[-min(len(rv), i1 - i0):]
    rv = rv * (np.linspace(0.15, 1.0, len(rv))[:, None] ** 1.5)
    fx[i1 - len(rv):i1] += rv * R["levels"]["swell"] / (np.max(np.abs(rv)) + 1e-9)

# ================= 8. MIX & MASTER =================
pads = pluck + strings
musical = pads * duck_pad[:, None] + sawb * duck_pad[:, None] + bass_st * duck_bass[:, None]
musical += rhodes * duck_chords[:, None] + sawb * 0.0
musical += (piano_lead + harm) * duck_lead[:, None]
mix = musical + kick + dr + fx

Mm = R["master"]
mix = mix + Mm["verbMix"] * fdn_verb(mix, Mm["verbRt"], 901, damp=11500.0)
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

res = metrics.compute(mix, {"limiter_gr_db": gr_max}, R.get("category", "pad"), False, tb(NB), start_body_s=0.0, f_low=hz(34), bar_s=BAR)
res["lengthSec"] = round(T, 2)
res["lufs"] = round(meter.integrated_loudness(mix), 2)
res["drumsInSec"] = round(tb(R["drumsIn"]), 2)
Mn_f, Sd_f = ms(mix)
info["side_lt120_db"] = round(db(bw("low", 120.0, Sd_f, 4)) - db(bw("low", 120.0, Mn_f, 4)), 2)
e3 = sm(np.abs(bw("high", 4000, Mn_f, 4)), 3)
e200 = sm(np.abs(bw("high", 4000, Mn_f, 4)), 200)
clk = np.where(e3[int(0.5 * SR):] > 2.5 * (e200[int(0.5 * SR):] + 1e-6))[0]
clicks = sorted(set(round((i + int(0.5 * SR)) / SR, 1) for i in clk))
def cent(x):
    f_, tt_, Z = sg.stft(x.mean(1), SR, nperseg=4800); P_ = np.abs(Z) ** 2
    return float(np.median((P_ * f_[:, None]).sum(0) / (P_.sum(0) + 1e-12)))
blocks = [s["b"] for s in R["sections"]]
sx = lambda b0, b1: mix[int(tb(b0) * SR):int(min(tb(b1), T) * SR)]
info["section_peaks_dbfs"] = [round(float(20 * np.log10(np.max(np.abs(sx(a, b))) + 1e-12)), 1) for a, b in blocks]
res["checks"] = {
    "click_scan_n": len(clicks),
    "click_scan_times_s": clicks[:20],
    "section_lufs": [round(meter.integrated_loudness(sx(a, b)), 1) for a, b in blocks],
    "section_centroid_hz": [round(cent(sx(a, b)), 1) for a, b in blocks],
    "info": info,
}
open(OUT + ".stats.json", "w").write(json.dumps(res, indent=2) + "\n")
print(json.dumps(res))
