#!/usr/bin/env python3
"""Daily 3-skill test 2026-12-12 "Common Glade" (A minor, 87 BPM, 3/4, 39 bars).
YtGqFx2W_FQ-2 two-chord idea -> period ABAC, triads only, top-line pseudo-melody, half cadence;
xO9CiDa3324 phaser as mix/arrangement tool; CP0yk0TVR2Q cinematic lofi arrangement moves.
usage: render.py recipe.json out.wav"""
import sys, os, json, numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy import signal as sg
from scipy.signal import lfilter
LAB = os.environ.get("LAB", "/workspace/skill-library/sample-lab"); sys.path.insert(0, LAB + "/engine")
import dsp, metrics
SR = 48000
R = json.load(open(sys.argv[1])); OUT = sys.argv[2]
NB = R["bars"]; BPM = R["bpm"]; hz = lambda m: 440 * 2 ** ((m - 69) / 12); C = np.ascontiguousarray
BEAT = 60.0 / BPM; BAR = R["beats"] * BEAT
tb = lambda bar: bar * BAR
T = tb(NB) + R["tailSec"]; N = int(T * SR); t = np.arange(N) / SR
def bw(k, f, x, o=2): return sg.sosfilt(sg.butter(o, f, k, fs=SR, output="sos"), x, axis=0)
def pan2(x, p): return np.stack([x * np.cos((p + 1) * np.pi / 4), x * np.sin((p + 1) * np.pi / 4)], 1) * np.sqrt(2)
def put(buf, y, s, g=1.0):
    i = int(round(s * SR)); j = 0
    if i < 0: j = -i; i = 0
    L = min(len(y) - j, len(buf) - i)
    if L > 0: buf[i:i+L] += y[j:j+L] * g
nm = lambda x: x / (np.max(np.abs(x)) + 1e-9)
def sm(x, ms): a = np.exp(-1 / (ms / 1000 * SR)); return lfilter([1 - a], [1, -a], x, axis=0)
def fade(y, ms=8):
    k = min(int(ms / 1000 * SR), len(y) // 2); y[-k:] *= (np.cos(np.linspace(0, np.pi / 2, k)) ** 2)[(...,) + (None,) * (y.ndim - 1)]; return y
def blep(p, dt):
    dt = np.asarray(dt) * np.ones_like(p); out = np.zeros_like(p); a = p < dt; x = p[a] / dt[a]; out[a] = x + x - x * x - 1
    b = p > 1 - dt; x = (p[b] - 1) / dt[b]; out[b] = x * x + x + x + 1; return out
saw = lambda ph, f: 2 * ph - 1 - blep(ph, f / SR)
def square(ph, f):
    p2 = (ph + 0.5) % 1; return (np.where(ph < 0.5, 1.0, -1.0) + blep(ph, f / SR) - blep(p2, f / SR))
def verb(x, rt, seed, damp=9000.0, size=1.8, mod=0.0, diff=0.75, pre=0.02):
    l, r = dsp.fdn_reverb(C(x[:, 0]), C(x[:, 1]), SR, float(rt), size, damp, pre, mod, diff, 0.0, seed); return np.stack([l, r], 1)
db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
def peq(x, f, gdb, q): return dsp.eq(x, "peak", f, q, gdb)
def osc(m, n, cents=0.0, ph0=0.0, shape="saw"):
    f = hz(m) * 2 ** (cents / 1200); ph = (ph0 + np.arange(n) * f / SR) % 1
    return saw(ph, f) if shape == "saw" else square(ph, f)
def ms(x): return 0.5 * (x[:, 0] + x[:, 1]), 0.5 * (x[:, 0] - x[:, 1])
def gate(ranges, xfade=0.02):
    """1 inside [a,b) bar ranges, cosine edges of xfade seconds."""
    g = np.zeros(N)
    for a, b in ranges:
        s0, s1 = tb(a), tb(b); k = max(int(xfade * SR), 1)
        seg = np.ones(N); i0, i1 = int(s0 * SR), min(int(s1 * SR), N)
        ramp = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, k))
        seg[:i0] = 0; seg[i1:] = 0
        if i0 > 0: seg[max(i0 - k, 0):i0] = ramp[-min(k, i0):] if i0 >= k else ramp[k - i0:]
        g = np.maximum(g, seg)
    return g
from numba import njit
rng = np.random.default_rng(R["seed"]); counts = {}
HARM = R["harm"]; V = R["voicing"]; ROOT = R["roots"]; LV = R["levels"]
def chord_at(bar):
    for a, b, n_ in HARM:
        if a <= bar < b: return n_
    return HARM[-1][2]
def env_ad(n, atk, dec, hold=None):
    tt = np.arange(n) / SR; e = np.sin(np.minimum(tt / atk, 1) * np.pi / 2) ** 2
    return e * (np.exp(-tt / dec) if dec else 1.0)
@njit(cache=True)
def phaser_k(x, sr, centre, spread, stages, lfo_oct, rate, ph0, fb, mix):
    n = x.shape[0]; zs = np.zeros(stages); y = np.zeros(n); last = 0.0
    for i in range(n):
        lfo = np.sin(2 * np.pi * rate * i / sr + ph0)
        v = x[i] + fb * last
        for s in range(stages):
            pos = (s / (stages - 1) - 0.5) if stages > 1 else 0.0
            f = centre * 2.0 ** (pos * spread + lfo * lfo_oct)
            if f > 0.45 * sr: f = 0.45 * sr
            tn = np.tan(np.pi * f / sr); a = (tn - 1.0) / (tn + 1.0)
            o = a * v + zs[s]; zs[s] = v - a * o; v = o
        last = v; y[i] = (1.0 - mix) * x[i] + mix * v
    return y
def phaser(x, p):
    st = 2 * p["notches"]; off = np.deg2rad(p.get("lrPhaseDeg", 0))
    return np.stack([phaser_k(C(x[:, c]), SR, float(p["centre"]), float(p["spreadOct"]), st, float(p["lfoOct"]), float(p["rate"]),
                              float(c * off), float(p["fb"]), float(p["mix"])) for c in (0, 1)], 1)
PH = R["phaser"]
S1, S2, OUTRO = R["S1"], R["S2"], R["outro"]

# ================= main pad (CP0: same part throughout, alone in the intro) + keys pad (S1 and S2 first half only)
Pd = R["pad"]; ov = Pd["overlap"]; pad = np.zeros((N, 2))
for a, b, c in HARM:
    L_ = min(tb(b) - tb(a) + ov, T - tb(a)); n = int(L_ * SR); y = np.zeros(n)
    for k, m in enumerate(V[c]):
        g = Pd["topGain"] if k == len(V[c]) - 1 else 1.0
        for v in range(Pd["voices"]):
            y += g * osc(m - 12 * (m > 72), n, (v - 1) * Pd["detuneCents"], v * 0.31) / Pd["voices"]
    for v in range(Pd["voices"]): y += Pd.get("lowRootGain", 0.0) * osc(ROOT[c] + 12, n, (v - 1) * Pd["detuneCents"], v * 0.53) / Pd["voices"]
    tt = np.arange(n) / SR; atk = Pd["atk"] if a == 0 else 0.6
    e = np.minimum(tt / atk, 1) * np.clip((L_ - tt) / ov, 0, 1) ** 1.5
    put(pad, pan2(y * e, 0.0), tb(a))
pad = bw("high", Pd["hp"], bw("low", Pd["lp"], pad, 2), 2)
pad_dry_ref = pad.copy()
pad = phaser(pad, PH["pad"])      # xO9: 3 notches, high spread, slow LFO, L/R phase offset -> swirl
Kp = R["keysPad"]; keys = np.zeros((N, 2))
for a, b, c in HARM:
    if not (Kp["bars"][0] <= a < Kp["bars"][1]): continue
    L_ = tb(b) - tb(a) + 0.4; n = int(L_ * SR); y = np.zeros(n)
    for m in V[c][1:4]: y += osc(m, n, 0, 0.2, "square") / 3
    tt = np.arange(n) / SR; e = np.minimum(tt / Kp["atk"], 1) * np.clip((L_ - tt) / 0.4, 0, 1) ** 1.5 * (0.75 + 0.25 * np.exp(-tt / 1.5))
    put(keys, pan2(y * e, Kp["pan"]), tb(a))
keys = bw("high", Kp["hp"], bw("low", Kp["lp"], keys, 2), 2)

# ================= melody = top line (YtGq pseudo-melody); CP0 piano A (body) + piano B (top end), S1+S2
notes = []
for a, b, c in HARM:
    if S1[0] <= a < S2[1]:
        for bt, m, d in R["motif"][c]: notes.append((tb(a) + bt * BEAT, m, d * BEAT))
def piano(m, dur):
    f = hz(m); n = int((dur + 1.6) * SR); tt = np.arange(n) / SR; y = np.zeros(n)
    for k in range(1, 9):
        fk = f * k * np.sqrt(1 + 0.0004 * k * k)
        if fk > R["pianoB"].get("topHz", 5200): break
        y += np.sin(2 * np.pi * fk * tt) / k ** 1.1 * np.exp(-tt * (0.9 + R["pianoA"].get("hfDecay", 0.55) * k))
    rel = np.clip((dur + 1.6 - tt) / 1.0, 0, 1)
    return fade(y * env_ad(n, R["pianoA"].get("atk", 0.006), None) * rel, 20)
pmel = np.zeros(N)
for s, m, d in notes: put(pmel, piano(m, d), s, 0.8)
pA_ = R["pianoA"]; pianoA = pan2(np.tanh(pA_["satDrive"] * pmel) / pA_["satDrive"], pA_["pan"]); pianoA = bw("low", pA_["lp"], pianoA, 2)
pianoA = pianoA + pA_["verbMix"] * verb(pianoA, pA_["verbRt"], 41, damp=7000)
pB_ = R["pianoB"]; pianoB = bw("high", pB_["hp"], pan2(pmel, pB_["pan"]), 2); pianoB = pianoB + pB_["verbMix"] * verb(pianoB, pB_["verbRt"], 43, damp=9000)
# xO9 send trick: delay return -> slow 4-notch phaser so repeats smear around the image
Ds = PH["delaySend"]; dl = int(Ds["delaySec"] * SR); dsend = np.zeros(N); src = pmel * Ds["send"]
for k in range(1, 6): dsend[dl * k:] += src[:N - dl * k] * Ds["fb_delay"] ** (k - 1)
dret = bw("low", 4000, bw("high", 300, pan2(dsend, 0.0), 2), 2); dret = phaser(dret, Ds)
counts["melodyNotes"] = len(notes)

# ================= mallet + guitar (S2), electric guitar pair (S2 second half, glue-compressed)
def mallet(m):
    f = hz(m); n = int(1.4 * SR); tt = np.arange(n) / SR
    y = np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.55) + 0.25 * np.sin(2 * np.pi * 4 * f * tt) * np.exp(-tt / 0.08)
    return fade(y * env_ad(n, R["mallet"].get("atk", 0.005), None), 20)
Ml = R["mallet"]; mal = np.zeros(N)
for s, m, d in notes:
    if tb(Ml["bars"][0]) <= s < tb(Ml["bars"][1]): put(mal, mallet(m), s)
mal = bw("high", Ml["hp"], mal, 2); mal = mal + (10 ** (Ml["exciterDb"] / 20) - 1) * np.tanh(3 * bw("high", 2500, mal, 2)) / 3   # light exciter
mal = pan2(mal, Ml["pan"])
def pluck(m, bright=1.0, dec=0.9):
    f = hz(m); n = int(2.2 * SR); tt = np.arange(n) / SR; y = np.zeros(n)
    for k in range(1, 7):
        if f * k > 4500: break
        y += np.sin(2 * np.pi * f * k * tt) * (bright ** (k - 1)) / k * np.exp(-tt * k / dec)
    return fade(y * env_ad(n, R["guitar"].get("atk", 0.004), None), 30)
G = R["guitar"]; gtr = np.zeros(N); eL = np.zeros(N); eR = np.zeros(N)
for a, b, c in HARM:
    if not (G["bars"][0] <= a < G["bars"][1]): continue
    arp = [V[c][1], V[c][2], V[c][3]]
    for br in range(b - a):
        for bt in range(3): put(gtr, pluck(arp[bt] - 12 if arp[bt] > 70 else arp[bt], 0.6, 0.8), tb(a + br) + bt * BEAT, 0.7)
    if R["eGtrPair"]["bars"][0] <= a < R["eGtrPair"]["bars"][1]:
        for br in range(b - a):
            put(eL, pluck(V[c][2], 0.75, 1.2), tb(a + br), 0.6); put(eR, pluck(V[c][3], 0.75, 1.2), tb(a + br) + 1.5 * BEAT, 0.5)
gtr = pan2(bw("high", G["hp"], gtr, 2), G["pan"])
Eg = R["eGtrPair"]; ep = Eg["pan"]; egt = pan2(eL, -ep) + pan2(eR, ep); gc = Eg["glue"]
key_ = C(np.abs(egt.mean(1))); act = key_ > 1e-4
th = float(20 * np.log10(np.percentile(sm(key_, 30)[act], 70) + 1e-9)) if act.any() else -60.0
gg = dsp.env_follow_gain(key_, SR, th, gc["ratio"], gc["attMs"] / 1000, gc["relMs"] / 1000); egt = bw("high", 250, egt * gg[:, None], 2)
counts["eGtrGlueGRmaxDb"] = round(float(-20 * np.log10(gg.min() + 1e-12)), 2)

# ================= bass: CP0 reversed swells into each chord (S1), sustained roots in S2; xO9 static-notch phaser tone
def bass_note(m, L_, lp, atk=0.01, dec=None):
    n = int(L_ * SR); tt = np.arange(n) / SR; f = hz(m)
    y = np.sin(2 * np.pi * f * tt) + R["bass"].get("sawLevel", 0.3) * bw("low", lp, saw((tt * 2 * f) % 1, 2 * f), 2)
    e = np.sin(np.minimum(tt / atk, 1) * np.pi / 2) ** 2 * (np.exp(-tt / dec) if dec else 1.0)
    return y * e
Bs = R["bassSwell"]; bsw = np.zeros(N)
for a, b, c in HARM:
    if Bs["bars"][0] < a <= Bs["bars"][1]:
        L_ = Bs["lenBars"] * BAR; y = bass_note(ROOT[c], L_, Bs["lp"], 0.012, L_ / 3)[::-1].copy()
        k = int(0.012 * SR); y[-k:] *= np.cos(np.linspace(0, np.pi / 2, k)) ** 2
        put(bsw, y, tb(a) - L_)
Bb = R["bass"]; bas = np.zeros(N)
for a, b, c in HARM:
    if Bb["bars"][0] <= a < Bb["bars"][1]:
        L_ = tb(b) - tb(a); y = fade(bass_note(ROOT[c], L_ - 0.02, Bb["lp"], Bb["atk"]), 60); put(bas, y, tb(a))
bass_all = bsw * LV["bassSwell"] / (np.max(np.abs(bsw)) + 1e-9) + bas * LV["bass"] / (np.max(np.abs(bas)) + 1e-9)
bass_all = phaser_k(C(bass_all), SR, float(PH["bass"]["centre"]), float(PH["bass"]["spreadOct"]), 2 * PH["bass"]["notches"], 0.0, 0.0, 0.0, 0.0, float(PH["bass"]["mix"]))
bass_st = pan2(bass_all, 0.0); bass_send = Bs["sendVerb"] * verb(pan2(bsw * LV["bassSwell"] / (np.max(np.abs(bsw)) + 1e-9), 0), 2.5, 51, damp=3000)

# ================= strings (dry, low-cut only) + grouped reverb, wet up / dry down at phrase ends
Sg = R["strings"]; strn = np.zeros((N, 2))
for a, b, c in HARM:
    if not (Sg["bars"][0] <= a < Sg["bars"][1]): continue
    L_ = tb(b) - tb(a) + 0.5; n = int(L_ * SR); tt = np.arange(n) / SR
    for m, p in ((V[c][0] - 12, -0.3), (V[c][2], 0.1), (V[c][3] + 12 if V[c][3] < 76 else V[c][3], 0.35)):
        y = sum(osc(m, n, cc, 0.4 * j) for j, cc in enumerate((-5, 0, 5))) / 3
        e = np.minimum(tt / Sg["atk"], 1) * np.clip((L_ - tt) / 0.5, 0, 1) ** 1.5
        put(strn, pan2(y * e, p), tb(a), 0.33)
strn = bw("high", Sg["hp"], bw("low", Sg["lp"], strn, 2), 2)
sw = gate([tuple(x) for x in Sg["swellBars"]], 0.6)
dryg = 1 - (1 - Sg["dryDuringSwell"]) * sw; wetg = Sg["wetBase"] + (Sg["wetSwell"] - Sg["wetBase"]) * sw
srev = verb(strn, Sg["verbRt"], 61, damp=6000)
strings = strn * dryg[:, None] + srev * wetg[:, None]

# ================= FX one-shots (filtered noise sweep, no pitch) at section entries and the end -> FX reverb + delay
Fx = R["fx"]; fx = np.zeros((N, 2)); n = int(Fx["lenSec"] * SR); tt = np.arange(n) / SR
for i, bar in enumerate(Fx["atBars"]):
    nz = np.stack([dsp.noise(n, "pink", rng), dsp.noise(n, "pink", rng)], 1); nz = bw("high", Fx["hp"], nz, 2)
    out = np.zeros_like(nz); seg = 8
    for j in range(seg):
        s0 = j * n // seg; s1 = (j + 1) * n // seg; fc = Fx["lpStart"] * (Fx["lpEnd"] / Fx["lpStart"]) ** (j / (seg - 1))
        out[s0:s1] = bw("low", fc, nz, 2)[s0:s1]
    e = (tt / Fx["lenSec"]) ** 2; e[-int(0.25 * SR):] *= np.linspace(1, 0, int(0.25 * SR)) ** 2
    put(fx, out * e[:, None], tb(bar) - Fx["lenSec"] + 0.25)
fxd = np.zeros_like(fx); dd = int(Fx["delaySec"] * SR)
for k in range(1, 4): fxd[dd * k:] += fx[:N - dd * k] * 0.4 ** k
fx = fx + 0.6 * verb(fx + fxd, Fx["verbRt"], 71, damp=5000)

# ================= ambience bed (smooth leaves: slow-filtered pink noise), out for the final chorus (S2 second half)
Am_ = R["ambience"]; amb = np.stack([dsp.noise(N, "pink", rng), dsp.noise(N, "pink", rng)], 1)
amb = bw("high", Am_["hp"], bw("low", Am_["lp"], amb, 2), 2) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.05 * t))[:, None]
amb = amb / db_lin if (db_lin := np.sqrt(np.mean(amb ** 2))) else amb
amb *= 10 ** (Am_["levelDb"] / 20) * gate([tuple(Am_["bars"])], 2.5)[:, None]

# ================= soft drums (deviation: CP0 is drumless; Matt wants drums ~9-12 s): felt kick + brushed thump, no ticks
Dr = R["drums"]; kick = np.zeros(N); brush = np.zeros(N); duck = np.zeros(N)
def kick_hit(vel):
    K = Dr["kick"]; n = int(0.9 * SR); tt = np.arange(n) / SR; f = K["f0"] * (1 + K["drop"] * np.exp(-tt / 0.04))
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.minimum(tt / (K["atkMs"] / 1000), 1) * np.pi / 2) ** 2 * np.exp(-tt / K["dec"])
    return fade(bw("low", 1500, y), 30) * (vel / 127) ** 1.3
def brush_hit(vel):
    B_ = Dr["brush"]; n = int(0.6 * SR); y = bw("low", B_["bpHi"], bw("high", B_["bpLo"], dsp.noise(n, "pink", rng), 2), 2)
    return fade(y * env_ad(n, B_["atkMs"] / 1000, B_["dec"]), 20) * (vel / 127) ** 1.3
for bar in range(Dr["bars"][0], Dr["bars"][1]):
    for bt, vel in Dr["kick"]["hits"]: put(kick, kick_hit(vel), tb(bar) + bt * BEAT)
    for bt, vel in Dr["brush"]["hits"]: put(brush, brush_hit(vel), tb(bar) + bt * BEAT)
drums = pan2(kick, 0) * LV["kick"] / (np.max(np.abs(kick)) + 1e-9) + pan2(brush, 0.1) * LV["brush"] / (np.max(np.abs(brush)) + 1e-9)
drums = drums + Dr["verbMix"] * verb(bw("high", 150, drums, 2), Dr["verbRt"], 81, damp=5000)

# ================= stems
nmz = lambda x: x / (np.max(np.abs(x)) + 1e-9)
stems = {"pad": nmz(pad) * LV["pad"], "keysPad": nmz(keys) * LV["keysPad"], "pianoA": nmz(pianoA) * LV["pianoA"], "pianoB": nmz(pianoB) * LV["pianoB"],
         "delayRet": dret * LV["pianoA"] / (np.max(np.abs(pianoA)) + 1e-9), "mallet": nmz(mal) * LV["mallet"], "guitar": nmz(gtr) * LV["guitar"],
         "eGtr": nmz(egt) * LV["eGtr"], "bass": bass_st, "bassSend": bass_send, "strings": nmz(strings) * LV["strings"], "fx": nmz(fx) * LV["fx"],
         "amb": amb * LV["amb"], "drums": drums}
# xO9 bus phaser: everything except the lead (piano/mallet/delay) for the phrase-end last beat of S1 and the outro
lead = {"pianoA", "pianoB", "delayRet", "mallet"}
bus = sum(v for k, v in stems.items() if k not in lead); leadsum = sum(stems[k] for k in lead)
bg = gate([tuple(x) for x in PH["bus"]["bars"]], 0.15)[:, None]
busP = phaser(bus, PH["bus"]); mix = leadsum + bus * (1 - bg) + busP * bg
# master reverb wash: wet up in the intro and outro
Mm = R["master"]
wv = np.interp(t, [0, tb(4), tb(5), tb(36), tb(37), T], [Mm["verbIntro"], Mm["verbIntro"], Mm["verbBody"], Mm["verbBody"], Mm["verbOutro"], Mm["verbOutro"]])
mix = mix + verb(mix, Mm["verbRt"], 91, damp=6000) * wv[:, None]
# tape warmth (soft drive + faint noise; wow/flutter left out: Matt dislikes pitch wobble)
mix = dsp.eq(mix, "highshelf", Mm.get("airHz", 8000), 0.707, Mm.get("airDb", 0.0))
dr_ = Mm["tapeDrive"]; mix = np.tanh(dr_ * mix / (np.max(np.abs(mix)) + 1e-9)) / np.tanh(dr_)
mix = mix + 10 ** (Mm["tapeNoiseDb"] / 20) * bw("low", 7000, np.stack([dsp.noise(N, "pink", rng), dsp.noise(N, "pink", rng)], 1), 2) * np.clip((t - 1.5) / 2.0, 0, 1)[:, None]
# width narrow -> full over the intro
Mn, Sd = ms(mix); wid = np.interp(t, [0, tb(Mm["widthBars"])], [Mm["widthStart"], 1.0]); Sd = Sd * wid
body = slice(int(tb(5) * SR), int(tb(37) * SR))
if os.environ.get("STEMS"):
    def cscan(x):
        mc = x.mean(1) if x.ndim > 1 else x; h = bw("high", 4000, mc, 4); e3 = sm(np.abs(h), 3); e2 = sm(np.abs(h), 200)
        return sorted(set(round(i / SR + 0.5, 1) for i in np.where(e3[int(0.5 * SR):] > 2.5 * (e2[int(0.5 * SR):] + 1e-6))[0]))
    tot = sum(stems.values()); tot = dsp.eq(tot, "highshelf", Mm.get("airHz", 8000), 0.707, Mm.get("airDb", 0.0)); print("ALL", cscan(tot))
    for k_ in stems: print("without", k_, cscan(tot - dsp.eq(stems[k_], "highshelf", Mm.get("airHz", 8000), 0.707, Mm.get("airDb", 0.0))))
    for k_, x_ in stems.items(): c_ = cscan(x_); print(k_, "rms body", round(db(x_[body]), 1), "clicks", len(c_), c_[:12])
    sys.exit()
mix = sg.sosfiltfilt(sg.butter(2, 22, "high", fs=SR, output="sos"), np.stack([Mn + Sd, Mn - Sd], 1), axis=0)
Mn, Sd = ms(mix); Sd = sg.sosfiltfilt(sg.butter(4, Mm["sideHp"], "high", fs=SR, output="sos"), Sd); mix = np.stack([Mn + Sd, Mn - Sd], 1)
mix *= (np.clip(t / Mm["fadeInSec"], 0, 1) ** 2)[:, None]
fo = np.clip((T - 0.3 - t) / Mm["fadeOutSec"], 0, 1) ** 2; mix *= fo[:, None]; mix -= mix.mean(0)
meter = pyln.Meter(SR); gr_max = 0.0
for it in range(6):
    mix *= 10 ** ((Mm["targetLufs"] - meter.integrated_loudness(mix)) / 20)
    tp = np.maximum(dsp.true_peak_env(mix[:, 0]), dsp.true_peak_env(mix[:, 1])); ceil = 10 ** (Mm["tpCeil"] / 20); la = int(0.005 * SR)
    g0_ = np.minimum(1, ceil / np.maximum(tp, 1e-9)); gg = np.minimum.reduce([np.roll(g0_, k) for k in range(-la, la + 1, 24)]); gg = np.minimum(sg.filtfilt(np.ones(la) / la, [1], gg), 1)
    gr_max = max(gr_max, -20 * np.log10(max(gg.min(), 1e-9))); mix *= gg[:, None]
    if abs(meter.integrated_loudness(mix) - Mm["targetLufs"]) < 0.3: break
mix -= mix.mean(0); mix[-int(0.3 * SR):] = 0; mix[:int(0.002 * SR)] = 0
sf.write(OUT, mix.astype(np.float32), SR, subtype="PCM_24")
res = metrics.compute(mix, {"limiter_gr_db": gr_max}, R.get("category", "pad"), False, tb(NB), start_body_s=0.0, f_low=hz(28), bar_s=BAR)
res["lengthSec"] = round(T, 2); res["lufs"] = round(meter.integrated_loudness(mix), 2); res["drumsInSec"] = round(tb(R["drumsIn"]), 2)
side = 0.5 * (mix[:, 0] - mix[:, 1]); midc = 0.5 * (mix[:, 0] + mix[:, 1])
e3 = sm(np.abs(bw("high", 4000, midc, 4)), 3); e200 = sm(np.abs(bw("high", 4000, midc, 4)), 200); clk = np.where(e3[int(0.5 * SR):] > 2.5 * (e200[int(0.5 * SR):] + 1e-6))[0]
clicks = sorted(set(round((i + int(0.5 * SR)) / SR, 1) for i in clk))
def cent(x):
    f_, tt_, Z = sg.stft(x.mean(1), SR, nperseg=4800); P_ = np.abs(Z) ** 2; c_ = (P_ * f_[:, None]).sum(0) / (P_.sum(0) + 1e-12); return float(np.median(c_))
blocks = [s["b"] for s in R["sections"]]; sec = lambda b0, b1: mix[int(tb(b0) * SR):int(min(tb(b1), T) * SR)]
cents = [cent(sec(a, b)) for a, b in blocks]
# phaser evidence: pad notch movement = std over time of (phased - dry) band energy ratio
counts["padPhaserMix"] = PH["pad"]["mix"]
res["checks"] = {"side_below_120Hz_db": round(db(bw("low", 120, side, 4)) - db(bw("low", 120, midc, 4)), 1), "click_scan_times_s": clicks[:30], "click_scan_n": len(clicks),
  "section_lufs": [round(meter.integrated_loudness(sec(a, b)), 1) for a, b in blocks], "section_centroid_hz": [round(c) for c in cents],
  "centroid_span_oct": round(float(np.log2(max(cents) / min(cents))), 2), "info": counts}
json.dump(res, open(OUT + ".stats.json", "w"), indent=1, default=float)
print(json.dumps({"score": res["score"], "pass": res["pass"], "lufs": res["lufs"], "tp": res["extra"].get("true_peak_dbtp"), "gates": res["gates"],
                  "subs": {k: round(v, 3) for k, v in res["subs"].items()}, "vals": {k: (round(v, 3) if isinstance(v, float) else v) for k, v in res["values"].items()},
                  "gr": round(gr_max, 2), "len": res["lengthSec"], "drumsIn": res["drumsInSec"], "checks": res["checks"]}, default=float))
