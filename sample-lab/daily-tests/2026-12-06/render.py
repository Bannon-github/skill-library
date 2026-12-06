#!/usr/bin/env python3
"""Daily 3-skill test 2026-12-06 "Pipe Bloom" (D minor, 84 BPM): CW3jk3BgE1E variation sets + focus map, lzRl8gfa-M8 shimmer reverb, VP3OmHcvMew industrial drums.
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
FC = R["focus"]
def vgain(spec, name, ms=500):
    g = np.zeros(N)
    for a, b, v in spec:
        if v == name: g[int(tb(a) * SR):min(int(tb(b) * SR), N)] = 1
    if g[0] == 1: return 1 - sm(sm(1 - g, ms / 2), ms / 2)      # voice already on at t=0: no smoothing ramp-in
    return sm(sm(g, ms / 2), ms / 2)
def smooth_rand(period_s, lo=0.0, hi=1.0):
    k = int(T / period_s) + 3; pts = rng.uniform(lo, hi, k); x = t / period_s; i = np.floor(x).astype(int); fr = x - i
    w = 0.5 - 0.5 * np.cos(np.pi * fr); return pts[i] * (1 - w) + pts[i + 1] * w

# ================= PAD (CW step 2-3): two oscillators fed by 3-step and 4-step sequences (paraphonic polymeter) -> mixer -> HP/LP; gate -> decay env opens LP
P = R["pad"]; st_s = P["stepBeats"] * BT
f1 = np.zeros(N); f2 = np.zeros(N); gate_env = np.zeros(N); amp = np.zeros(N)
nsteps = int(NB * BL / st_s); k3 = 0; k4 = 0
for s in range(nsteps):
    t0 = s * st_s; bar = int(t0 / BL); c = CH[bar]
    i0, i1 = int(t0 * SR), int((t0 + st_s) * SR)
    f1[i0:i1] = hz(c["seq3"][s % 3]); f2[i0:i1] = hz(c["seq4"][s % 4])
    n = N - i0; tt = np.arange(min(n, int(4 * SR))) / SR
    gate_env[i0:i0 + len(tt)] = np.maximum(gate_env[i0:i0 + len(tt)], np.exp(-tt / P["envDec"]) * np.minimum(tt / 0.15, 1) ** 2)
f1[int(NB * BL * SR):] = f1[int(NB * BL * SR) - 1]; f2[int(NB * BL * SR):] = f2[int(NB * BL * SR) - 1]
ph1 = np.cumsum(f1) / SR % 1; ph2 = np.cumsum(f2) / SR
shape = smooth_rand(P["shapeRandBars"] * BL)                          # CW step 3: slow smooth random on osc1 wave shape (saw<->tri), timbre only
o1 = (1 - shape) * saw(ph1, f1) + shape * (2 * np.abs(2 * ph1 - 1) - 1)
fmi = P["fmIdx"] * (1 + P["fmLfoDepth"] * np.sin(2 * np.pi * P["fmLfoHz"] * t))   # CW step 3: LFO -> VCA -> FM input of osc2
o2 = np.sin(2 * np.pi * ph2 + fmi * np.sin(2 * np.pi * P["fmRatio"] * ph2))
padmix = np.stack([0.6 * o1 + 0.5 * o2, 0.5 * o1 + 0.6 * o2], 1)
padmix *= (np.clip(t / 0.3, 0, 1) * np.clip((NB * BL + 2.0 - t) / 2.0, 0, 1))[:, None]
pad = np.zeros((N, 2)); counts["pad_variations"] = {}
for name, V in P["var"].items():
    g = vgain(FC["pad"], name)
    if g.max() < 1e-3: continue
    cut = np.clip(V["lp"] * 2 ** (P["envOct"] * gate_env - P["envOct"] * 0.3), 60, 16000)
    y = np.stack([dsp.svf(C(np.tanh(V["drive"] * padmix[:, ch]) / np.tanh(V["drive"])), C(cut), P["q"], 0, SR) for ch in (0, 1)], 1)
    y = bw("high", V["hp"], y, 2)
    pad += y * (g * V["gain"])[:, None]; counts["pad_variations"][name] = [V["hp"], V["lp"]]
# ================= TEXTURE (CW step 4): looping 'sample' (rain/air noise bed bounced once) through a band-pass, variations deep/back/bright
X = R["tex"]; nl = int(X["loopSec"] * SR); src = np.stack([dsp.noise(nl + int(X["xfade"] * SR), 1, rng) for _ in (0, 1)], 1)
src = bw("low", 9000, src) * (0.7 + 0.3 * np.sin(2 * np.pi * np.arange(len(src)) / SR / 1.3))[:, None]
xf = int(X["xfade"] * SR); w = np.linspace(0, 1, xf)[:, None]; loop = src[:nl].copy(); loop[:xf] = loop[:xf] * w + src[nl:nl + xf] * (1 - w)
texsrc = np.tile(loop, (N // nl + 1, 1))[:N]
tex = np.zeros((N, 2))
for name, V in X["var"].items():
    g = vgain(FC["tex"], name, 1500)
    if g.max() < 1e-3: continue
    fc = V["bp"] * 2 ** (V["mod"] * np.sin(2 * np.pi * t / (8 * BL)))
    y = np.stack([dsp.svf(C(texsrc[:, ch]), C(fc), V["q"], 1, SR) for ch in (0, 1)], 1)
    if "hp" in V: y = bw("high", V["hp"], y, 2)
    tex += nm(y) * (g * V["gain"])[:, None]
# ================= MELODY (CW step 4): single osc, HP+LP, sequencer + decay env, LFOs on filter spread and wave shape
M = R["mel"]; mel = np.zeros(N); fm_ = np.zeros(N); em = np.zeros(N)
for lp in range(int(NB / 4)):
    for sb, m, L in M["loop"]:
        st = (lp * 16 + sb) * BT; i0 = int(st * SR); n = int((L * BT + 0.8) * SR); tt = np.arange(n) / SR
        e = np.minimum(tt / M["atk"], 1) ** 2 * np.exp(-tt / M["dec"]) * np.clip((L * BT + 0.6 - tt) / 0.2, 0, 1)
        f = hz(m); ph = (tt * f) % 1; sh = 0.5 + 0.35 * np.sin(2 * np.pi * M["shapeLfoHz"] * (st + tt))
        y = (1 - sh) * np.sin(2 * np.pi * ph) + sh * (2 * np.abs(2 * ph - 1) - 1) * 0.9 + 0.15 * saw(ph, np.full(n, f))
        put(mel, fade(y * e, 60), st); events += 1
spread = 1 + 0.5 * np.sin(2 * np.pi * M["spreadLfoHz"] * t)
mel = dsp.svf(C(mel), C(np.clip(M["lp"] * spread, 500, 15000)), 0.8, 0, SR); mel = bw("high", M["hp"], mel, 2)
melg = sum(vgain(FC["mel"], k, 800) * v for k, v in M["var"].items())
melS = pan2(mel * melg, 0.12)
# ================= SHIMMER (lz): send -> +12 st pitch-shift in feedback delay (lows cut, highs shaved in loop) -> long lush reverb -> HP wet
S_ = R["shimmer"]; send = (nm(pad) * 0.6 * np.clip(t / S_["sendRampSec"], 0, 1)[:, None])  + nm(melS) * 0.5 + nm(tex) * 0.15
shL = dsp.pitch_shift_delay(C(send[:, 0]), SR, float(S_["semis"]), S_["delayL"], S_["fb"], float(S_["hp"]), float(S_["lp"]), S_["win"])
shR = dsp.pitch_shift_delay(C(send[:, 1]), SR, float(S_["semis"]), S_["delayR"], S_["fb"], float(S_["hp"]), float(S_["lp"]), S_["win"])
vin = S_["dryIn"] * bw("high", 200, send) + S_["shIn"] * nm(np.stack([shL, shR], 1)) * np.max(np.abs(send))
shim = bw("high", S_["wetHp"], verb(vin, S_["rt"], 17, damp=S_["damp"], size=S_["size"], mod=0.0, diff=0.8), 2)
# ================= DRUMS (VP3)
Dr = R["drums"]; KK = Dr["kick"]; root_hz = hz(Dr["rootMidi"])
def shape_poly(x, amt, bias): return (np.tanh((1 + 4 * amt) * (x + bias)) - np.tanh((1 + 4 * amt) * bias)) / (1 + 2 * amt)
def fold(x, amt): return np.sin(np.pi / 2 * x * (1 + 3 * amt)) / (1 + amt)
def split3(x, lo, mid, hi):
    L_ = bw("low", lo, bw("low", lo, x)); H_ = bw("high", hi, bw("high", hi, x)); M_ = bw("high", lo, bw("low", hi, x)); return L_, M_, H_
def glue(x, thr_db, makeup_db):
    th = 10 ** (thr_db / 20); m = np.max(np.abs(x)) + 1e-9; y = x / m
    return np.tanh(y / th) * th * 10 ** (makeup_db / 20) / (th * 10 ** (makeup_db / 20)) 
def slow(x, st):                                                       # transpose by resampling (-24 st = 4x slower)
    r = 2 ** (st / 12); n = int(len(x) / r); return np.interp(np.arange(n) * r, np.arange(len(x)), x)
Lk = int(1.4 * SR); tk = np.arange(Lk) / SR
fk = root_hz * 2 ** (KK["sweepSt"] * np.exp(-tk / KK["tau"]) / 12)
k = np.sin(2 * np.pi * np.cumsum(fk) / SR) * np.exp(-tk / (KK["boomDec"] * 0.5)) * np.minimum(tk / 0.003, 1)   # key-tuned boom, decay ~62%
kd = bw("low", KK["damp"], np.tanh(KK["drive"] * k)); k = 0.6 * k + 0.4 * kd                                     # drum-bus drive/crunch, damping ~2 kHz
lo, mi, hi = split3(k, *KK["split"]); k = lo + shape_poly(mi * 3, KK["midShape"], KK["midBias"] * 0.3) * 0.5 + fold(hi * 3, KK["hiFold"]) * 0.25   # 3-band dist: mids/highs only
k = sg.sosfilt(dsp.biquad_sos("peak", 200, 0.9, KK["eq200"]), k); k = bw("high", KK["hp"], k); k = bw("low", KK["lp"], k)
k = nm(fade(glue(k, KK["glueThr"], KK["makeup"]), 300)) * np.minimum(tk / 0.004, 1)
SN = Dr["snare"]; Ls = int(0.6 * SR); ts_ = np.arange(Ls) / SR
s = sum(np.sin(2 * np.pi * f * ts_) * np.exp(-ts_ / 0.12) for f in SN["tones"]) * 0.6 + bw("high", SN["noiseHp"], rng.standard_normal(Ls)) * np.exp(-ts_ / 0.15) * 0.5
s = slow(s * np.minimum(ts_ / 0.002, 1), SN["pitchSt"])                 # -24 st, long fade
d_ = int(round(SR / hz(SN["res"]["midi"]))); rs = s.copy()
for i in range(1, 40): rs[i * d_:] += s[:len(s) - i * d_] * SN["res"]["fb"] ** i if i * d_ < len(s) else 0   # pipe resonator tuned to D3
s = (1 - SN["res"]["mix"]) * s + SN["res"]["mix"] * nm(rs) * np.max(np.abs(s))
lo, mi, hi = split3(s, 136, 746, 2230); s = lo + shape_poly(mi * 2, SN["midShape"], -0.2) * 0.6 + fold(hi * 2, 0.2) * 0.3
s = bw("low", SN["lp"], bw("high", SN["hp"], s), 4); s *= np.minimum(np.arange(len(s)) / SR / 0.012, 1) ** 2; s = nm(fade(s, 400))
Hd = Dr["hand"]; Lh = int(0.4 * SR); th_ = np.arange(Lh) / SR
h = np.sin(2 * np.pi * np.cumsum(Hd["f0"] * (1 + 0.3 * np.exp(-th_ / 0.01))) / SR) * np.exp(-th_ / 0.09) + 0.2 * bw("band", [800, 4000], rng.standard_normal(Lh)) * np.exp(-th_ / 0.02)
h = slow(h * np.minimum(th_ / 0.002, 1), Hd["pitchSt"]); h = np.tanh(2 * h)
lo, mi, hi = split3(h, 136, 746, 2230); h = lo + fold(mi * 2, 0.3) * 0.6 + fold(hi * 2, 0.2) * 0.3
h = nm(fade(glue(h, Hd["glueThr"], 0), 300)) * 10 ** (Hd["db"] / 20) * 3.0      # source ~-19.7 dB; brought up 3x so it reads after bus
kick = np.zeros(N); sn = np.zeros(N); hd = np.zeros(N)
a, b = Dr["bars"]; vel_var = [1.0, 0.9, 0.95, 0.85]
for bb in range(a, b):
    vv = vel_var[bb % 4]
    for q, v in KK["hits"]: put(kick, k, tb(bb) + q * BT, v * vv); events += 1
    for q, v in SN["hits"]: put(sn, s, tb(bb) + q * BT, v * (0.9 + 0.1 * vv)); events += 1
    if not (12 <= bb < 20 and bb % 2):                                   # CW focus: drums step back a little while melody is focal
        for q, v in Hd["hits"]: put(hd, h, tb(bb) + q * BT, v * vv); events += 1
snS = np.stack([sn, sn], 1); sv_ = verb(bw("band", SN["verb"]["bp"], snS), SN["verb"]["rt"], 23, damp=5000, size=1.2)
snS = snS + SN["verb"]["wet"] * nm(sv_) * np.max(np.abs(sn))
snS = sg.sosfilt(dsp.biquad_sos("peak", 900, 0.8, 2.0), snS, axis=0); snS = glue(snS, -6, SN["makeup"])
drum = np.stack([kick, kick], 1) + 0.55 * nm(snS) + pan2(hd, -0.2) * 0.5
Bu = Dr["bus"]; bv = verb(bw("high", 150, drum), Bu["verbRt"], 31, damp=Bu["verbDamp"], size=3.0)
drum = drum + Bu["verbWet"] * nm(bv) * np.max(np.abs(drum)) * 3
dlo, dmi, dhi = split3(drum, 136, 746, 2230)
g_lo = 10 ** (Bu["lowSoftDb"] / 20); dlo = np.tanh(g_lo * dlo / (np.max(np.abs(dlo)) + 1e-9)) * np.max(np.abs(dlo)) / g_lo * 1.4
dmi = np.tanh(2.5 * dmi / (np.max(np.abs(dmi)) + 1e-9)) * np.max(np.abs(dmi)) * 0.6
dhi = shape_poly(dhi / (np.max(np.abs(dhi)) + 1e-9), Bu["hiSoft"], 0) * np.max(np.abs(dhi))
drum = dlo + dmi + 0.5 * bw("low", 6000, dhi)
key = drum.mean(1); gpc = dsp.env_follow_gain(C(key / (np.max(np.abs(key)) + 1e-9)), SR, Bu["parThr"], float(Bu["parRatio"]), 0.005, 0.12)
drum = (1 - Bu["parMix"]) * nm(drum) + Bu["parMix"] * nm(drum * gpc[:, None]) 
drum = glue(drum, -3, 1.0)
kenv = sm(sm(np.abs(kick), 3), 150); kenv /= kenv.max() + 1e-9
# ================= BASS: chord roots under the kick (low slot), ducked
Ba = R["bass"]; bs = np.zeros(N)
for c in CH:
    if not inr(c["bar"], Ba["bars"]): continue
    f = hz(c["bass"]); n = int((BL + 0.06) * SR); tt = np.arange(n) / SR; ph = (tt * f) % 1
    y = (1 - Ba["triMix"]) * np.sin(2 * np.pi * ph) + Ba["triMix"] * (2 * np.abs(2 * ph - 1) - 1)
    put(bs, fade(y * np.minimum(tt / 0.015, 1), 50), tb(c["bar"])); events += 1
bs = bw("low", Ba["lp"], bs) * (1 - Ba["duck"] * np.clip(kenv * 1.5, 0, 1)) * runs(Ba["bars"], 200)
stems = {"pad": nm(pad) * LV["pad"], "tex": nm(tex) * LV["tex"], "mel": nm(melS) * LV["mel"], "shim": nm(shim) * LV["shim"],
         "drums": nm(drum) * LV["drums"] / np.sqrt(2) * np.sqrt(2) * 0.75, "bass": pan2(nm(bs) * LV["bass"], 0) / np.sqrt(2)}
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
