#!/usr/bin/env python3
"""Daily 3-skill test 2026-11-29 "Meta Chord" (C minor, 90 BPM): ambient meta-chord loop (MycI9ZOSPRk) + pad/drone layering with
aux-reverb layer, split-chord octave ensemble and tuned drone mixed last (X2xijc3S8cc) + correlation-guided widening: stereo phaser,
M/S side gain, multiband width map (LcAcmBKryxE). usage: render.py recipe.json out.wav"""
import sys, os, json, numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy import signal as sg
from scipy.signal import lfilter
LAB = os.environ.get("LAB", "/workspace/skill-library/sample-lab"); sys.path.insert(0, LAB + "/engine")
import dsp, metrics
SR = 48000
R = json.load(open(sys.argv[1])); OUT = sys.argv[2]; rng = np.random.default_rng(R["seed"])
NB = R["bars"]; BL = 240 / R["bpm"]; BT = BL / 4; tb = lambda x: x * BL
T = NB * BL + R["tailSec"]; N = int(T * SR); t = np.arange(N) / SR; bar = t / BL
hz = lambda m: 440 * 2 ** ((m - 69) / 12); C = np.ascontiguousarray
def bw(k, f, x, o=2): return sg.sosfilt(sg.butter(o, f, k, fs=SR, output="sos"), x, axis=0)
def pan2(x, p): return np.stack([x * np.cos((p + 1) * np.pi / 4), x * np.sin((p + 1) * np.pi / 4)], 1) * np.sqrt(2)
def put(buf, y, s, g=1.0):
    i = int(round(s * SR)); L = min(len(y), len(buf) - i)
    if L > 0 and i >= 0: buf[i:i+L] += y[:L] * g
def verb(x, rt, seed, damp=9000.0, size=1.8, mod=0.15, diff=0.75, pre=0.02):
    l, r = dsp.fdn_reverb(C(x[:, 0]), C(x[:, 1]), SR, float(rt), size, damp, pre, mod, diff, 0.0, seed); return np.stack([l, r], 1)
nm = lambda x: x / (np.max(np.abs(x)) + 1e-9)
def sm(x, ms): a = np.exp(-1 / (ms / 1000 * SR)); return lfilter([1 - a], [1, -a], x, axis=0)
def fade(y, ms=8):
    k = min(int(ms / 1000 * SR), len(y) // 2); y[-k:] *= np.cos(np.linspace(0, np.pi / 2, k)) ** 2; return y
def blep(p, dt):
    out = np.zeros_like(p); a = p < dt; x = p[a] / dt[a]; out[a] = x + x - x * x - 1
    b = p > 1 - dt; x = (p[b] - 1) / dt[b]; out[b] = x * x + x + x + 1; return out
saw = lambda ph, f: 2 * ph - 1 - blep(ph, f / SR)
tri = lambda ph: 2 * np.abs(2 * ph - 1) - 1
st = lambda b, s16: tb(b) + s16 * BT / 4
def autom(lst, ms=400, default=0.0):
    a = np.full(N, default)
    for b0, b1, v in lst: a[int(tb(b0) * SR):min(int(tb(b1) * SR), N)] = v
    return sm(sm(a, ms / 2), ms / 2)
def bargate(b0, b1, ms=60):
    g = np.zeros(N); g[int(tb(b0) * SR):min(int(tb(b1) * SR), N)] = 1; return sm(sm(g, ms / 2), ms / 2)
events = 0; counts = {}; LV = R["levels"]; SEC = R["sections"]
P = R["pad"]
# ================= PAD (X2xijc3S8cc): poly saw + second waveform (tri), unison, octave-down sub, slow atk/rel, slow small cutoff LFO
padm = np.zeros(N); octup = np.zeros(N); splitL = np.zeros(N); splitH = np.zeros(N); Sp = R["split"]
def envAR(i0, i1, s0, held, atk, rel):
    tt = t[i0:i1] - s0; return (1 - np.exp(-tt / (atk / 3))) * np.where(tt < held, 1.0, np.exp(-(tt - held) / (rel / 3)))
def osc(f, n, ph0, kind):
    ph = (ph0 + np.cumsum(np.full(n, f / SR))) % 1
    return saw(ph, np.full(n, f)) if kind == "saw" else tri(ph) if kind == "tri" else np.sin(2 * np.pi * ph)
# sampler layer: one-note sample, ping-pong looped with crossfade (built per pitch)
def pingpong(f, n):
    Ls = int(Sp["loopSec"] * SR); ts = np.arange(Ls) / SR
    s = sum(np.sin(2 * np.pi * f * h * ts + 0.7 * h) / h ** 1.6 for h in (1, 2, 3, 4, 5)); s *= 0.5
    xf = int(Sp["xfadeSec"] * SR); fw = s.copy(); bk = s[::-1].copy(); w = np.linspace(0, 1, xf)
    cyc = np.concatenate([fw[:-xf], fw[-xf:] * (1 - w) + bk[:xf] * w, bk[xf:-xf], bk[-xf:] * (1 - w) + fw[:xf] * w])
    return np.tile(cyc, n // len(cyc) + 1)[:n]
for b0, b1, nmz, tones, root in R["chords"]:
    s0 = tb(b0); held = tb(b1) - s0; i0 = int(s0 * SR); i1 = min(int((tb(b1) + P["rel"] * 3) * SR), N); n = i1 - i0
    env = envAR(i0, i1, s0, held, P["atk"], P["rel"]); envS = envAR(i0, i1, s0, held, Sp["atk"], Sp["rel"])
    for vi, m in enumerate(tones):
        for j, c in enumerate(P["unisonC"]):
            f = hz(m) * 2 ** (c / 1200); padm[i0:i1] += (osc(f, n, 0.31 * (j + 3 * vi), "saw") + P["wave2Mix"] * osc(f, n, 0.17 * j, "tri")) * env / len(P["unisonC"])
        padm[i0:i1] += P["subOctMix"] * osc(hz(m - 12), n, 0.1 * vi, "sine") * env
        octup[i0:i1] += osc(hz(m + 12), n, 0.2 * vi, "sine") * env            # octave-up 'crystallizing' feed (aux only)
    for m in tones[:2]: splitL[i0:i1] += (osc(hz(m + 12 * Sp["lowOct"]), n, .4, "saw") * 0.5 + osc(hz(m + 12 * Sp["lowOct"]), n, .4, "sine")) * envS
    for m in tones[2:]: splitH[i0:i1] += pingpong(hz(m + 12 * Sp["highOct"]), n) * envS
lpA = np.interp(bar, P["lpOpenBars"], [P["lpStart"], P["lpEnd"]]) * (1 + P["lfoDepth"] * np.sin(2 * np.pi * P["lfoHz"] * t))
padm = dsp.svf(C(padm), C(lpA), 0.7, 0, SR); padm = nm(bw("high", R["padHp"], padm, 2))     # top-down mix: low end cut where bass lives
split = nm(bw("high", R["padHp"], bw("low", 9000, splitL * 0.6 + splitH, 2), 2))
counts["pad_lp_hz"] = [int(lpA.min()), int(lpA.max())]
# ================= WIDTH (LcAcmBKryxE): mono pad -> stereo phaser (different all-pass chain per channel) -> M/S side gain
Ph = R["phaser"]
def apchain(x, fs_):
    y = x
    for fc in fs_:
        k = np.tan(np.pi * fc / SR); a = (k - 1) / (k + 1); y = lfilter([a, 1], [1, a], y)
    return y
pl = (1 - Ph["mix"]) * padm + Ph["mix"] * apchain(padm, Ph["fL"]); pr = (1 - Ph["mix"]) * padm + Ph["mix"] * apchain(padm, Ph["fR"])
pad = np.stack([pl, pr], 1)
def corr(x):
    return round(float(np.sum(x[:, 0] * x[:, 1]) / (np.sqrt(np.sum(x[:, 0] ** 2) * np.sum(x[:, 1] ** 2)) + 1e-12)), 3)
seg = slice(int(tb(4) * SR), int(tb(8) * SR))
haas = np.stack([padm, np.roll(padm, int(0.008 * SR))], 1)
def mono_notch(x):  # deepest 1/3-oct dip of the mono fold vs the source, 150 Hz-8 kHz (comb-filter test)
    f_, PL = sg.welch(x[seg, 0], SR, nperseg=8192); f_, PR = sg.welch(x[seg, 1], SR, nperseg=8192); Px = 0.5 * (PL + PR)
    f_, Pm = sg.welch(0.5 * (x[seg, 0] + x[seg, 1]), SR, nperseg=8192)
    ed = 150 * 2 ** (np.arange(0, 17) / 3); r = [10 * np.log10(Pm[(f_ >= a) & (f_ < a * 1.26)].sum() / (Px[(f_ >= a) & (f_ < a * 1.26)].sum() + 1e-20)) for a in ed]
    f2, Pm2 = sg.welch(0.5 * (x[seg, 0] + x[seg, 1]), SR, nperseg=1024); f2, Px2 = sg.welch(x[seg, 0], SR, nperseg=1024); Px2 = 0.5 * (Px2 + sg.welch(x[seg, 1], SR, nperseg=1024)[1])
    fine = 10 * np.log10(Pm2[(f2 > 150) & (f2 < 8000)] / (Px2[(f2 > 150) & (f2 < 8000)] + 1e-20))
    return {"worst_third_oct_db": round(min(r), 1), "deepest_fine_notch_db": round(float(fine.min()), 1)}
counts["width_tests"] = {"haas8ms_corr": corr(haas[seg]), "haas8ms_mono": mono_notch(haas), "phaser_corr": corr(pad[seg]), "phaser_mono": mono_notch(pad)}
M_ = 0.5 * (pad[:, 0] + pad[:, 1]); S_ = 0.5 * (pad[:, 0] - pad[:, 1])
sg_ = 1.0; k_ = 1.0
while corr(pad[seg]) > R["phaser"]["corrTarget"] and k_ < 4: k_ *= 1.15; pad = np.stack([M_ + S_ * k_, M_ - S_ * k_], 1)    # raise side gain until corr ~0.35
counts["pad_side_gain"] = round(k_, 2); counts["pad_corr_after_ms"] = corr(pad[seg])
pl_ = P["panLfoHz"]; pn = 0.15 * np.sin(2 * np.pi * pl_ * t); pad = pad * np.stack([np.sqrt(1 - pn), np.sqrt(1 + pn)], 1)   # slow pan LFO
# ================= AUX reverb as a layer: 100% wet, low-cut, octave-up feed, overdrive with slow LFO on its mix
A = R["aux"]; auxin = pan2(padm, -0.2) + pan2(nm(octup) * A["octUpMix"], 0.2) + pan2(split, 0.3) * 0.6
aux = nm(bw("high", A["lowCut"], bw("low", 8000, verb(C(auxin), A["rt"], 17, 7500.0, 2.2), 2), 2))
odm = A["odMixLfo"][0] + (A["odMixLfo"][1] - A["odMixLfo"][0]) * 0.5 * (1 - np.cos(2 * np.pi * A["odLfoHz"] * t))
aux = nm(aux * (1 - odm[:, None]) + odm[:, None] * np.tanh(A["odDrive"] * aux) / np.tanh(A["odDrive"]))
# ================= DRONE: 'tuned field recording' stand-in = noise through resonant bands at the key note, low-cut, reverb, + copy 2 oct down
Dr = R["drone"]
def tonal_noise(m, seed):
    nz = np.random.default_rng(seed).standard_normal(N); y = np.zeros(N)
    for h, g in ((1, 1.0), (2, 0.5), (3, 0.3)):
        b, a = sg.iirpeak(hz(m) * h, Dr["q"], SR); y += lfilter(b, a, nz) * g
    return y
dr = bw("high", Dr["lowCut"], tonal_noise(Dr["midi"], 5), 2); dr = nm(dr)
drs = verb(C(pan2(dr, 0.0)), 5.0, 29, 6000.0, 2.0); drone = nm(drs + pan2(dr, 0) * 0.5)
dlow = nm(tonal_noise(Dr["midi"] - 12 * Dr["copyDownOct"], 6)); drone = nm(drone + pan2(dlow, 0) * 0.7)
# ================= KICK (plain synth kick, tuned to G1) + BASS (roots)
K = R["kick"]; Lk = int(0.5 * SR); tk = np.arange(Lk) / SR
fk = hz(K["rootMidi"]) * 2 ** (K["pitchSt"] * np.exp(-tk / K["pitchTauS"]) / 12)
k1 = np.sin(2 * np.pi * np.cumsum(fk) / SR) * np.exp(-tk / K["bodyDecayS"]) * np.minimum(tk / 0.0008, 1)
nb = bw("band", [2000, 5000], rng.standard_normal(Lk) * np.exp(-tk / 0.004) * np.minimum(tk / 0.0005, 1), 2)
k1 = np.tanh(1.6 * (k1 + nb / np.abs(nb).max() * 10 ** (K["noiseDb"] / 20))); k1 = fade(bw("low", 6000, k1, 2), 25); k1 /= np.abs(k1).max()
kick = np.zeros(N)
for rs, beats in R["kickBeats"].items():
    a, b = map(int, rs.split("-"))
    for bb in range(a, b):
        for q in beats: put(kick, k1, tb(bb) + q * BT); events += 1
bs = np.zeros(N); fsub = np.zeros(N)
for b0, b1, nmz, tones, root in R["chords"]:
    fsub[int(tb(b0) * SR):int(tb(b1) * SR) if b1 < NB else N] = hz(root)
    for bb in range(max(b0, 4), min(b1, 30)):
        if 12 <= bb < 16: qs = (0,)
        else: qs = (0, 2) if bb < 16 else (0, 1.5, 2, 3.5)
        for q in qs:
            s0 = tb(bb) + q * BT; Ln = int((0.55 if q % 1 else (1.9 if len(qs) == 1 else 0.95)) * BT * SR); tt = np.arange(Ln) / SR; f = np.full(Ln, hz(root)); ph = np.cumsum(f / SR) % 1
            put(bs, fade((saw(ph, f) * 0.6 + saw((ph + 0.21) % 1, f * 1.003) * 0.4) * np.minimum(tt / 0.006, 1), 30), s0, 1.0 if q % 1 == 0 else 0.75); events += 1
bs = nm(np.tanh(bw("low", 280, bs, 2) * 1.3)); be = sm(np.abs(bs), 15); sub = np.sin(2 * np.pi * np.cumsum(sm(fsub, 3)) / SR) * be / (be.max() + 1e-9)
# ================= OSTINATO (MycI9ZOSPRk): one 3-note line, unchanged over every chord; fixed pitch mallet
def mallet(m, ln16):
    held = ln16 * BT / 4; Ln = int((held + 0.6) * SR); tt = np.arange(Ln) / SR; f = hz(m)
    y = 0.7 * tri((f * tt) % 1) + 0.5 * np.sin(2 * np.pi * f * tt) + 0.12 * np.sin(2 * np.pi * 2 * f * tt) * np.exp(-tt / 0.3)
    env = np.minimum(tt / 0.008, 1) * np.where(tt < held, np.exp(-tt / 1.2), np.exp(-held / 1.2) * np.exp(-(tt - held) / 0.2))
    return fade(y * env, 30)
ost = np.zeros(N); ostHi = np.zeros(N); no = 0
for bb in range(*R["ostBars"]):
    for s16, m, ln in R["ost"]:
        put(ost, mallet(m, ln), st(bb, s16)); no += 1
        if R["ostHiBars"][0] <= bb < R["ostHiBars"][1]: put(ostHi, mallet(m + 12, ln), st(bb, s16))
counts["notes"] = {"ost": no}
ost = bw("low", 9000, ost, 2); ostHi = bw("low", 9000, ostHi, 2)
# ================= mix (top-down: pad ducked by kick, drone in last, barely audible, less ducking)
LV = R["levels"]; kenv = sm(sm(np.abs(kick), 3), 120); kenv /= kenv.max() + 1e-9
duck = lambda dB: 1 - (1 - 10 ** (-dB / 20)) * np.clip(kenv * 2.5, 0, 1)
fg = pan2(ost, 0.2) * LV["ost"] + pan2(ostHi, -0.25) * LV["ostHi"]
vb = verb(C(fg), 3.0, 41, 7000.0, 2.0)
mix = (pad * LV["pad"] + pan2(split, 0) * LV["split"] * 0.7 + np.stack([split, np.roll(split, 1)], 1) * 0 + aux * LV["aux"]) * duck(R["padDuckDb"])[:, None]
mix += drone * LV["drone"] * duck(R["drone"]["duckDb"])[:, None] + fg + nm(vb) * LV["verb"] * np.max(np.abs(fg))
bassOn = bargate(4, 30, 80); lowB = autom([[a, b, g] for a, b, g in R["lowTrim"]], 300, 1.0)
mix += pan2((bs * LV["bass"] + sub * LV["sub"]) * bassOn * duck(LV["bassDuckDb"]) * lowB + kick * LV["kick"] * lowB, 0) / np.sqrt(2)
Mm = R["master"]; W = R["widthMap"]
mix = sg.sosfiltfilt(sg.butter(2, 22, "high", fs=SR, output="sos"), mix, axis=0)
# multiband width map on the side channel (LcAcmBKryxE): mono lows, slightly narrower low-mids, widest upper mids, restrained highs
Mn = 0.5 * (mix[:, 0] + mix[:, 1]); Sd = 0.5 * (mix[:, 0] - mix[:, 1])
lp = lambda x, f: sg.sosfiltfilt(sg.butter(4, f, "low", fs=SR, output="sos"), x)
s1 = lp(Sd, W["monoBelow"]); s2 = lp(Sd, W["lowMidTo"]); s3 = lp(Sd, W["upperMidTo"])
um = W["upperMidSide"]; Mb = lambda x: sg.sosfiltfilt(sg.butter(4, [1600, 7000], "band", fs=SR, output="sos"), x)
Mu = Mb(Mn); Su = s3 - s2
while um > 0.5 and np.sum(Mu ** 2 - (um * Su) ** 2) / (np.sum(Mu ** 2 + (um * Su) ** 2) + 1e-12) < W["upperMidMinCorr"]: um *= 0.95   # push until corr touches ~0, never below
counts["upperMidSide_used"] = round(um, 2)
Sd = (s2 - s1) * W["lowMidSide"] + (s3 - s2) * um + (Sd - s3) * W["highSide"]
Sd = sg.sosfiltfilt(sg.butter(4, 120, "high", fs=SR, output="sos"), Sd); mix = np.stack([Mn + Sd, Mn - Sd], 1)
mix *= (np.clip(t / 1.5, 0, 1) ** 2)[:, None]
fo = np.clip((T - 0.3 - t) / Mm["fadeOutSec"], 0, 1) ** 2; mix *= fo[:, None]; mix -= mix.mean(0)
meter = pyln.Meter(SR); gr_max = 0.0
for it in range(6):
    mix *= 10 ** ((Mm["targetLufs"] - meter.integrated_loudness(mix)) / 20)
    tp = np.maximum(dsp.true_peak_env(mix[:, 0]), dsp.true_peak_env(mix[:, 1])); ceil = 10 ** (Mm["tpCeil"] / 20); la = int(0.005 * SR)
    g0 = np.minimum(1, ceil / np.maximum(tp, 1e-9)); gg = np.minimum.reduce([np.roll(g0, k) for k in range(-la, la + 1, 24)]); gg = np.minimum(sg.filtfilt(np.ones(la) / la, [1], gg), 1)
    gr_max = max(gr_max, -20 * np.log10(max(gg.min(), 1e-9))); mix *= gg[:, None]
    if abs(meter.integrated_loudness(mix) - Mm["targetLufs"]) < 0.3: break
mix -= mix.mean(0); mix[-int(0.3 * SR):] = 0; mix[:int(0.002 * SR)] = 0
sf.write(OUT, mix.astype(np.float32), SR, subtype="PCM_24")
# per-band correlation of the final mix (correlation-meter check: upper mids should approach but not cross 0)
def bcorr(lo, hi):
    x = mix
    if lo: x = sg.sosfiltfilt(sg.butter(4, lo, "high", fs=SR, output="sos"), x, axis=0)
    if hi: x = sg.sosfiltfilt(sg.butter(4, hi, "low", fs=SR, output="sos"), x, axis=0)
    return corr(x)
counts["band_corr"] = {"<110": bcorr(None, 110), "110-1600": bcorr(110, 1600), "1600-7000": bcorr(1600, 7000), ">7000": bcorr(7000, None), "full": corr(mix)}
res = metrics.compute(mix, {"limiter_gr_db": gr_max}, R.get("category", "pad"), False, NB * BL, start_body_s=0.0, f_low=hz(28), bar_s=BL)
res["events"] = events; res["lengthSec"] = round(T, 2); res["lufs"] = round(meter.integrated_loudness(mix), 2); res["drumsInSec"] = round(tb(R["drumsIn"]), 2)
side = 0.5 * (mix[:, 0] - mix[:, 1]); mid = 0.5 * (mix[:, 0] + mix[:, 1]); db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
hf = bw("high", 8000, mid, 4); he = np.abs(hf); spikes = int(np.sum(he > 8 * (sm(he, 50) + 1e-9)))
def cent(x):
    f_, tt_, Z = sg.stft(x.mean(1), SR, nperseg=4800); P_ = np.abs(Z) ** 2; c_ = (P_ * f_[:, None]).sum(0) / (P_.sum(0) + 1e-12); return float(np.median(c_))
blocks = [s["b"] for s in R["sections"]]; sec = lambda b0, b1: mix[int(tb(b0) * SR):int(tb(b1) * SR)]
cents = [cent(sec(a, b)) for a, b in blocks]
res["checks"] = {"side_below_120Hz_db": round(db(bw("low", 120, side, 4)) - db(bw("low", 120, mid, 4)), 1), "hf_spikes_over_8x": spikes,
  "section_lufs": [round(meter.integrated_loudness(sec(a, b)), 1) for a, b in blocks], "section_centroid_hz": [round(c) for c in cents],
  "centroid_span_oct": round(float(np.log2(max(cents) / min(cents))), 2), "info": counts}
json.dump(res, open(OUT + ".stats.json", "w"), indent=1, default=float)
print(json.dumps({"score": res["score"], "pass": res["pass"], "lufs": res["lufs"], "tp": res["extra"].get("true_peak_dbtp"), "gates": res["gates"], "subs": res["subs"], "tilt": res["extra"].get("tilt_db_oct"), "gr": round(gr_max, 2), "len": res["lengthSec"], "drumsIn": res["drumsInSec"], "checks": res["checks"]}, default=float))
