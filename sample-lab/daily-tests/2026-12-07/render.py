#!/usr/bin/env python3
"""Daily 3-skill test 2026-12-07 "Spruce Pulse" (E minor, 96 BPM): MprrU3QmnuA track-fitting blur pad, kI4m5UBaeC8 cinematic pulse bed, 8KqTkXQRnbs scene ambience bed.
usage: render.py recipe.json out.wav"""
import sys, os, json, numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy import signal as sg
from scipy.signal import lfilter
LAB = os.environ.get("LAB", "/workspace/skill-library/sample-lab"); sys.path.insert(0, LAB + "/engine")
import dsp, metrics
SR = 48000
R = json.load(open(sys.argv[1])); OUT = sys.argv[2]; rng = np.random.default_rng(R["seed"])
NB = R["bars"]; BL = 240 / R["bpm"]; BT = BL / 4; tb = lambda x: x * BL
T = NB * BL + R["tailSec"]; N = int(T * SR); t = np.arange(N) / SR
hz = lambda m: 440 * 2 ** ((m - 69) / 12); C = np.ascontiguousarray
def bw(k, f, x, o=2): return sg.sosfilt(sg.butter(o, f, k, fs=SR, output="sos"), x, axis=0)
def pan2(x, p): return np.stack([x * np.cos((p + 1) * np.pi / 4), x * np.sin((p + 1) * np.pi / 4)], 1) * np.sqrt(2)
def put(buf, y, s, g=1.0):
    i = int(round(s * SR)); L = min(len(y), len(buf) - i)
    if L > 0 and i >= 0: buf[i:i+L] += y[:L] * g
def verb(x, rt, seed, damp=9000.0, size=1.8, mod=0.0, diff=0.75, pre=0.02):
    l, r = dsp.fdn_reverb(C(x[:, 0]), C(x[:, 1]), SR, float(rt), size, damp, pre, mod, diff, 0.0, seed); return np.stack([l, r], 1)
nm = lambda x: x / (np.max(np.abs(x)) + 1e-9)
def sm(x, ms): a = np.exp(-1 / (ms / 1000 * SR)); return lfilter([1 - a], [1, -a], x, axis=0)
def fade(y, ms=8):
    k = min(int(ms / 1000 * SR), len(y) // 2); y[-k:] *= (np.cos(np.linspace(0, np.pi / 2, k)) ** 2)[(...,) + (None,) * (y.ndim - 1)]; return y
def blep(p, dt):
    out = np.zeros_like(p); a = p < dt; x = p[a] / dt[a]; out[a] = x + x - x * x - 1
    b = p > 1 - dt; x = (p[b] - 1) / dt[b]; out[b] = x * x + x + x + 1; return out
saw = lambda ph, f: 2 * ph - 1 - blep(ph, f / SR)
def dly(x, s): k = int(s * SR); y = np.zeros_like(x); y[k:] = x[:len(x) - k]; return y
def runs(spec, ms=300):
    g = np.zeros(N)
    for a, b, *_ in spec: g[int(tb(a) * SR):min(int(tb(b) * SR), N)] = 1
    return sm(sm(g, ms / 2), ms / 2)
db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
counts = {}; events = 0; LV = R["levels"]; CH = R["chords"]
def inr(bar, spec): return any(a <= bar < b for a, b, *_ in spec)
def smooth_rand(period_s, lo=0.0, hi=1.0, n=None, seed=0):
    r_ = np.random.default_rng(seed); n = n or N; tt_ = np.arange(n) / SR
    k = int(n / SR / period_s) + 3; pts = r_.uniform(lo, hi, k); x = tt_ / period_s; i = np.floor(x).astype(int); fr = x - i
    w = 0.5 - 0.5 * np.cos(np.pi * fr); return pts[i] * (1 - w) + pts[i + 1] * w
def peq(x, f, gdb, q):
    A = 10 ** (gdb / 40); w0 = 2 * np.pi * f / SR; al = np.sin(w0) / (2 * q)
    b = [1 + al * A, -2 * np.cos(w0), 1 - al * A]; a = [1 + al / A, -2 * np.cos(w0), 1 - al / A]; return lfilter(b, a, x, axis=0)
def noise(n, seed): return np.random.default_rng(seed).standard_normal(n)
def pluck(f, dur, atk, dec, lp, eo):
    n = int(dur * SR); tt = np.arange(n) / SR; ph = (tt * f) % 1
    y = 0.6 * saw(ph, np.full(n, f)) + 0.4 * (2 * np.abs(2 * ph - 1) - 1)
    env = np.exp(-tt / dec) * np.minimum(tt / atk, 1); fe = np.exp(-tt / (dec * 0.5))
    y = bw("low", min(lp * 2 ** eo, 16000), y) * fe + bw("low", lp, y) * (1 - fe)
    return fade(y * env, 30)
def arp_track(bars_n, shift, voicing, rng_bars=None, octave=0):
    A = R["arp"]; out = np.zeros(int((bars_n * BL + 3) * SR)); n_ev = 0
    for b in range(bars_n):
        c = CH[b % len(CH)]; tones = c[voicing]
        for s in range(8):
            m = tones[A["pattern"][s] % len(tones)] + octave + shift
            y = pluck(hz(m), A["dec"] * 5, A["atk"], A["dec"], A["lp"], A["envOct"]); i = int((b * BL + s * BL / 8) * SR)
            L = min(len(y), len(out) - i); out[i:i + L] += y[:L]; n_ev += 1
    return out, n_ev
global_events = 0
# ================= SKILL 1 (MprrU3QmnuA): track-fitting blur pad from the track's own arp
Bl = R["blur"]; loopB = 8
src, ne = arp_track(int(loopB * Bl["passes"]) + 1, Bl["downSt"], "thin", octave=R["arp"]["oct"]); events += ne  # down 1 oct, thinned root/5th/top, delay OFF
src2 = np.stack([src, src], 1); src2 = src2 + 0.5 * verb(src2, Bl["verbRt"], 11)          # reverb kept
imp_n = int(Bl["impSec"] * SR); imp = np.ones(imp_n); imp[:int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR)); imp[-int(0.02 * SR):] *= np.linspace(1, 0, int(0.02 * SR))
bl = np.stack([sg.fftconvolve(src2[:, ch], imp * noise(imp_n, 70 + ch), "full")[imp_n // 2: imp_n // 2 + len(src2)] for ch in (0, 1)], 1)   # flat impulse, offset centred, mix 100%
i0, i1 = int(loopB * BL * SR), int(2 * loopB * BL * SR); seg = bl[i0:i1].copy()                    # keep only the middle pass
k = int(Bl["seamMs"] / 1000 * SR); seg[:k] *= np.linspace(0, 1, k)[:, None] ** 0.5; seg[-k:] *= np.linspace(1, 0, k)[:, None] ** 0.5
seg = bw("high", Bl["hp"], bw("low", Bl["lp"], seg))
for f_, g_, q_ in Bl["dips"]: seg = peq(seg, f_, g_, q_)
reps = int(np.ceil(N / len(seg))); blur = np.tile(seg, (reps, 1))[:N]
blur *= np.clip((T - 1.0 - t) / 3.0, 0, 1)[:, None]
counts["blurLoopSec"] = round(len(seg) / SR, 2)
# arp itself back at normal octave with delay restored (B and D)
A = R["arp"]; arp, ne = arp_track(NB, 0, "tones", octave=A["oct"]); events += ne; arp = arp[:N]
arp = arp * runs(A["bars"], 300); arp2 = pan2(arp, 0.0)
d = int(A["delayBeats"] * BT * SR); dl = np.zeros_like(arp2); fb = A["delayFb"]
for j in range(1, 5): dl[:, j % 2] += np.pad(arp, (d * j, 0))[:N] * fb ** (j - 1)
arp2 = arp2 + A["delayMix"] * bw("low", 3500, dl); arp2 = arp2 + 0.25 * verb(arp2, A["verbRt"], 12)
# ================= SKILL 2 (kI4m5UBaeC8): cinematic pulse bed
P = R["pulse"]; s16 = BT / 4; rootf = np.array([hz(CH[min(int(x / BL), NB - 1)]["root"]) for x in np.arange(0, T, 0.01)])
fr = np.repeat(rootf, int(0.01 * SR))[:N]; fr = np.pad(fr, (0, N - len(fr)), mode="edge")
env16 = np.zeros(N); envF = np.zeros(N); n16 = int(NB * BL / s16)
for s in range(n16):
    i = int(s * s16 * SR); L = min(int(s16 * SR), N - i); tt = np.arange(L) / SR
    env16[i:i + L] = np.exp(-tt / P["dec"]) * np.minimum(tt / P["atk"], 1); envF[i:i + L] = np.exp(-tt / P["sawDec"]) * np.minimum(tt / P["atk"], 1)
env16 = sm(env16, 1.0); envF = sm(envF, 1.0)
ph = np.cumsum(fr * 2 ** (P["sineOct"] / 12)) / SR; pulse = np.sin(2 * np.pi * ph) + 0.08 * np.sin(4 * np.pi * ph)   # near-sine on root, 16ths
pulse = pulse * env16 * runs(P["bars"], 400); events += n16
sawL = np.zeros(N); sawR = np.zeros(N); V = P["sawVoices"]
for v in range(V):
    det = (v - (V - 1) / 2) / ((V - 1) / 2) * P["sawDetune"]; f_ = fr * 2 ** (det / 12); p_ = (np.cumsum(f_) / SR + v * 0.21) % 1
    y = saw(p_, f_); pw = (v / (V - 1)) * 2 - 1; sawL += y * np.cos((pw + 1) * np.pi / 4); sawR += y * np.sin((pw + 1) * np.pi / 4)
us = np.stack([sawL, sawR], 1) / V
sweep = 0.5 - 0.5 * np.cos(2 * np.pi * ((t / (4 * BL)) % 1))        # slow cutoff automation per 4-bar phrase (filter only, pitch fixed)
lo_, hi_ = bw("low", P["sawLp"][0], us), bw("low", P["sawLp"][1], us); w_ = np.clip(0.5 * sweep + 0.5 * envF, 0, 1)[:, None]
us = bw("high", P["sawHp"], lo_ * (1 - w_) + hi_ * w_) * envF[:, None] * runs(P["sawBars"], 400)[:, None]
# low unpitched muted-drum loop (highs out, tape-ish saturation)
Lo = R["lowloop"]; ll = np.zeros(N)
for b in range(NB):
    if not inr(b, Lo["bars"]): continue
    for bt, v in Lo["hits"]:
        n = int(0.5 * SR); tt = np.arange(n) / SR; f_ = Lo["f0"] * (1 + 0.6 * np.exp(-tt / 0.02))
        y = (np.sin(2 * np.pi * np.cumsum(f_) / SR) + 0.3 * bw("low", 900, noise(n, b * 7 + int(bt * 4))) * np.exp(-tt / 0.04)) * np.exp(-tt / 0.16) * np.minimum(tt / 0.003, 1)
        put(ll, fade(y, 40) * v, tb(b) + bt * BT); events += 1
ll = np.tanh(Lo["sat"] * bw("low", Lo["lp"], ll) / (np.max(np.abs(ll)) + 1e-9))
# filtered hand perc: squash -> swept band-pass -> dotted-1/8 delay, slight pan
Pc = R["perc"]; pc = np.zeros(N)
for b in range(NB):
    if not inr(b, Pc["bars"]): continue
    for j, (bt, v) in enumerate(Pc["hits"]):
        n = int(0.4 * SR); tt = np.arange(n) / SR
        y = (np.sin(2 * np.pi * Pc["f0"] * tt) * np.exp(-tt / 0.09) + 0.5 * bw("band", [400, 2500], noise(n, 900 + b * 5 + j)) * np.exp(-tt / 0.03)) * np.minimum(tt / 0.004, 1)
        put(pc, fade(y, 40) * v, tb(b) + bt * BT); events += 1
pc = np.tanh(4 * pc / (np.max(np.abs(pc)) + 1e-9))                       # squash dynamics
ctr = np.exp(np.log(Pc["bpLo"]) + (np.log(Pc["bpHi"]) - np.log(Pc["bpLo"])) * (0.5 - 0.5 * np.cos(2 * np.pi * t / (4 * BL))))
bands = [bw("band", [c_ / 1.5, c_ * 1.5], pc) for c_ in (Pc["bpLo"], np.sqrt(Pc["bpLo"] * Pc["bpHi"]), Pc["bpHi"])]
pos = np.clip((np.log(ctr) - np.log(Pc["bpLo"])) / (np.log(Pc["bpHi"]) - np.log(Pc["bpLo"])) * 2, 0, 2)
pc = bands[0] * np.clip(1 - pos, 0, 1) + bands[1] * (1 - np.abs(pos - 1)) + bands[2] * np.clip(pos - 1, 0, 1)
pc = bw("low", Pc["lp"], pc); d = int(Pc["dlyBeats"] * BT * SR); pd = np.zeros(N)
for j in range(1, 4): pd += np.pad(pc, (d * j, 0))[:N] * Pc["dlyFb"] ** (j - 1)
pcS = pan2(pc, Pc["pan"]) + Pc["dlyMix"] * pan2(bw("low", 2500, pd), -Pc["pan"])
# wavetable-scan texture: one long envelope scans the table top -> down per phrase, lows cut, gentle LP, delay
W = R["wt"]; ff = np.array([hz(CH[min(int(x / BL), NB - 1)]["tones"][2] + 12) for x in np.arange(0, T, 0.01)])
ff = np.pad(np.repeat(ff, int(0.01 * SR))[:N], (0, max(0, N - len(np.repeat(ff, int(0.01 * SR))))), mode="edge")[:N]
scan = 1 - ((t / (W["phraseBars"] * BL)) % 1); scan = sm(sm(scan, 150), 150)
php = np.cumsum(ff) / SR; wt = np.zeros(N)
for h in range(1, W["harm"] + 1): wt += np.sin(2 * np.pi * h * php + h * 0.7) * np.exp(-(h - 1) / (0.6 + 4 * scan)) / h ** 0.3
chg = np.ones(N)
for b in range(0, NB, 2):
    i = int(tb(b) * SR); k = int(0.06 * SR); chg[max(0, i - k):i + k] = np.abs(np.linspace(-1, 1, len(chg[max(0, i - k):i + k])))
wt = bw("high", W["hp"], bw("low", W["lp"], wt * sm(chg, 5))) * runs(W["bars"], 1500)
wtS = pan2(wt, -0.2); wtS = wtS + 0.3 * np.stack([dly(wt, BT * 1.0), dly(wt, BT * 1.5)], 1)
# simple kick, sparse, low-mids cut, enters bar 4
K = R["kick"]; kick = np.zeros(N)
for b in range(NB):
    if not inr(b, K["bars"]): continue
    for bt in K["hits"]:
        n = int(0.8 * SR); tt = np.arange(n) / SR; f_ = K["f0"] * (1 + (K["sweep"] - 1) * np.exp(-tt / 0.03))
        y = np.sin(2 * np.pi * np.cumsum(f_) / SR) * np.exp(-tt / K["dec"]) * np.minimum(tt / 0.002, 1)
        put(kick, fade(y, 40), tb(b) + bt * BT); events += 1
kick = peq(kick, K["dip"][0], K["dip"][1], 1.0); kenv = sm(sm(np.abs(kick), 3), 150); kenv /= kenv.max() + 1e-9
# clean same-pitch sub (mono)
Su = R["sub"]; bf = np.array([hz(CH[min(int(x / BL), NB - 1)]["bass"]) for x in np.arange(0, T, 0.01)])
bf = np.repeat(bf, int(0.01 * SR)); bf = np.pad(bf, (0, max(0, N - len(bf))), mode="edge")[:N]
chg2 = np.ones(N)
for b in range(2, NB, 2):
    i = int(tb(b) * SR); k = int(0.04 * SR); chg2[i - k:i + k] = np.abs(np.linspace(-1, 1, 2 * k))
sub = np.sin(2 * np.pi * np.cumsum(bf) / SR) * sm(chg2, 4) * runs(Su["bars"], 300) * (1 - Su["duck"] * np.clip(kenv * 1.5, 0, 1))
# ================= SKILL 3 (8KqTkXQRnbs): scene ambience bed (boreal conifer forest, lake nearby, dusk, cool autumn)
Am = R["amb"]; aenv = np.clip((t - tb(Am["in"])) / 2.0, 0, 1) * np.clip((tb(Am["out"]) - t) / 3.0, 0, 1)
wind = np.stack([bw("band", [150, 900], noise(N, 501)), bw("band", [150, 900], noise(N, 502))], 1) * Am["wind"]          # static bed, wide
grass = pan2(bw("band", [1500, 4000], noise(N, 503)), 0.0) * Am["grass"] * 0.5 + 0.15 * Am["grass"] * np.stack([bw("band", [1500, 4000], noise(N, 504))] * 2, 1)
insect = np.stack([bw("band", [5000, 7000], noise(N, 505)), bw("band", [5000, 7000], noise(N, 506))], 1) * Am["insect"]   # distant insects, constant
gust = smooth_rand(4.5, 0.1, 1.0, seed=507) ** 2
rm_ = bw("low", 280, noise(N, 508)); roar = np.stack([rm_, 0.85 * rm_ + 0.15 * bw("low", 280, noise(N, 509))], 1) * (Am["roar"] * gust)[:, None] * 4     # automated low wind roar
lv = bw("low", 7000, bw("high", 2000, noise(N, 510))) * np.roll(gust, int(0.3 * SR)); leaves = pan2(lv, -0.8) * Am["leaves"]
leaves = leaves + 0.3 * verb(leaves, 1.2, 13)                                                                          # tree moved by the gust, hard left
call = np.zeros(N)
for j, m in enumerate(Am["callNotes"]):
    n = int(0.5 * SR); tt = np.arange(n) / SR; f0 = hz(m)
    y = sum(np.sin(2 * np.pi * f0 * h * tt) / h ** 1.5 for h in (1, 2, 3)) * np.minimum(tt / 0.05, 1) * np.exp(-tt / 0.25)
    put(call, fade(y, 60), tb(Am["callBar"]) + j * 0.55)
call = bw("low", 2500, call); cS = pan2(call, 0.6) * 0.35; cd = np.zeros_like(cS)
for j in range(1, 5): cd += np.stack([dly(call, 0.5 * j)] * 2, 1) * 0.4 ** j
callS = cS + 0.6 * cd + 1.2 * verb(cS + cd, 4.5, 14, damp=4000)                                                       # single distant call: far, reverb + delay
clim = pan2(bw("band", [3800, 4500], noise(N, 511)) * (0.8 + 0.2 * smooth_rand(3.0, 0, 1, seed=512)), -0.3) * Am["climate"]   # barely-audible sustained insect
amb = (wind + grass + insect + roar + leaves + clim) * aenv[:, None] + callS
LV = R["levels"]
stems = {"blur": nm(blur) * LV["blur"], "arp": nm(arp2) * LV["arp"], "pulse": pan2(nm(pulse) * LV["pulse"], 0) / np.sqrt(2), "saw": nm(us) * LV["saw"],
         "sub": pan2(nm(sub) * LV["sub"], 0) / np.sqrt(2), "lowloop": pan2(nm(ll) * LV["lowloop"], 0) / np.sqrt(2), "perc": nm(pcS) * LV["perc"],
         "wt": nm(wtS) * LV["wt"], "kick": pan2(nm(kick) * LV["kick"], 0) / np.sqrt(2), "amb": nm(amb) * LV["amb"]}
mix = sum(stems.values())
if os.environ.get("HFDBG"):
    for k_, x_ in stems.items():
        hf_ = np.abs(bw("high", 8000, x_.mean(1), 4)); print(k_, int(np.sum(hf_ > 8 * (sm(hf_, 50) + 1e-9))), round(db(bw("high", 8000, x_.mean(1), 4)), 1))
    sys.exit()
if os.environ.get("CLICKDBG"):
    a0, a1 = [float(v) for v in os.environ["CLICKDBG"].split(",")]
    for k_, x_ in stems.items():
        m_ = x_.mean(1); e3_ = sm(np.abs(bw("high", 4000, m_, 4)), 3); e200_ = sm(np.abs(bw("high", 4000, m_, 4)), 200)
        ii = np.where(e3_[int(a0 * SR):int(a1 * SR)] > 2.5 * (e200_[int(a0 * SR):int(a1 * SR)] + 1e-6))[0]
        print(k_, sorted(set(round(a0 + i / SR, 1) for i in ii))[:12])
    sys.exit()
def obands(x):
    x = x.mean(1) if x.ndim > 1 else x; f, Pw = sg.welch(x, SR, nperseg=8192)
    return [round(10 * np.log10(Pw[(f >= c / 1.414) & (f < c * 1.414)].sum() + 1e-20), 1) for c in (63, 125, 250, 500, 1000, 2000, 4000, 8000)]
if os.environ.get("STEMS"):
    for k_, x_ in stems.items(): print(k_, obands(x_))
Mm = R["master"]
mix = sg.sosfiltfilt(sg.butter(2, 22, "high", fs=SR, output="sos"), mix, axis=0)
if "air" in Mm:
    Ai = Mm["air"]; mix = mix + Ai["gain"] * bw("low", Ai["lp"], bw("high", Ai["hz"], mix, 1), 2)
Mn = 0.5 * (mix[:, 0] + mix[:, 1]); Sd = sg.sosfiltfilt(sg.butter(4, Mm["sideHp"], "high", fs=SR, output="sos"), 0.5 * (mix[:, 0] - mix[:, 1])); mix = np.stack([Mn + Sd, Mn - Sd], 1)
mix *= (np.clip(t / Mm.get("fadeInSec", 1.5), 0, 1) ** 2)[:, None]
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
res = metrics.compute(mix, {"limiter_gr_db": gr_max}, R.get("category", "pad"), False, NB * BL, start_body_s=0.0, f_low=hz(33), bar_s=BL)
res["events"] = events; res["lengthSec"] = round(T, 2); res["lufs"] = round(meter.integrated_loudness(mix), 2); res["drumsInSec"] = round(tb(R["drumsIn"]), 2)
side = 0.5 * (mix[:, 0] - mix[:, 1]); mid = 0.5 * (mix[:, 0] + mix[:, 1])
hf = bw("high", 8000, mid, 4); he = np.abs(hf); spikes = int(np.sum(he > 8 * (sm(he, 50) + 1e-9)))
e3 = sm(np.abs(bw("high", 4000, mid, 4)), 3); e200 = sm(np.abs(bw("high", 4000, mid, 4)), 200); clk = np.where(e3[int(0.5 * SR):] > 2.5 * (e200[int(0.5 * SR):] + 1e-6))[0]
clicks = sorted(set(round((i + int(0.5 * SR)) / SR, 1) for i in clk))
def cent(x):
    f_, tt_, Z = sg.stft(x.mean(1), SR, nperseg=4800); P_ = np.abs(Z) ** 2; c_ = (P_ * f_[:, None]).sum(0) / (P_.sum(0) + 1e-12); return float(np.median(c_))
blocks = [s["b"] for s in R["sections"]]; sec = lambda b0, b1: mix[int(tb(b0) * SR):int(tb(b1) * SR)]
cents = [cent(sec(a, b)) for a, b in blocks]
res["checks"] = {"side_below_120Hz_db": round(db(bw("low", 120, side, 4)) - db(bw("low", 120, mid, 4)), 1), "hf_spikes_over_8x": spikes, "click_scan_times_s": clicks[:30], "click_scan_n": len(clicks),
  "section_lufs": [round(meter.integrated_loudness(sec(a, b)), 1) for a, b in blocks], "section_centroid_hz": [round(c) for c in cents],
  "centroid_span_oct": round(float(np.log2(max(cents) / min(cents))), 2), "info": counts}
json.dump(res, open(OUT + ".stats.json", "w"), indent=1, default=float)
print(json.dumps({"score": res["score"], "pass": res["pass"], "lufs": res["lufs"], "tp": res["extra"].get("true_peak_dbtp"), "gates": res["gates"], "subs": res["subs"], "tilt": res["extra"].get("tilt_db_oct"), "gr": round(gr_max, 2), "len": res["lengthSec"], "drumsIn": res["drumsInSec"], "checks": res["checks"]}, default=float))
