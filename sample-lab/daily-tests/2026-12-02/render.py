#!/usr/bin/env python3
"""Daily 3-skill test 2026-12-02 "Vowel Ascent" (D minor, 90 BPM): intro-first 3-layer custom pad held back with LP + drawn energy curve (GiAAduRDexw)
+ rising dark intro pad: inverted 1-bar LFO on cutoff/WT pos/PM, vowel osc3 on looped-env resonant filter, long-release sidechain, 169-sample width (MfVGjR8NlzE)
+ background pad sine+saw LP 460, M/S EQ mid HP 600 / side HP 110 + shelf 1.35k (YduLklXcofM).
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
    k = min(int(ms / 1000 * SR), len(y) // 2); y[-k:] *= np.cos(np.linspace(0, np.pi / 2, k)) ** 2; return y
def blep(p, dt):
    out = np.zeros_like(p); a = p < dt; x = p[a] / dt[a]; out[a] = x + x - x * x - 1
    b = p > 1 - dt; x = (p[b] - 1) / dt[b]; out[b] = x * x + x + x + 1; return out
saw = lambda ph, f: 2 * ph - 1 - blep(ph, f / SR)
tri = lambda ph: 2 * np.abs(2 * ph - 1) - 1
def dly(x, s): k = int(s * SR); y = np.zeros_like(x); y[k:] = x[:len(x) - k]; return y
def gate(ranges, ms=150):
    g = np.zeros(N)
    for a, b in ranges: g[int(tb(a) * SR):min(int(tb(b) * SR), N)] = 1
    return sm(sm(g, ms / 2), ms / 2)
LV = R["levels"]; counts = {}; events = 0; db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
sq = lambda ph, f: saw(ph, f) - saw((ph + 0.5) % 1, f)
Ech = np.repeat(np.array(R["energy"], float), int(BL * SR) + 1)[:N]; Ech = np.concatenate([Ech, np.full(max(0, N - len(Ech)), R["energy"][-1])])
Ecv = sm(sm(Ech, 400), 400)                                                  # smoothed per-bar energy curve (s7)
def bars_gain(spec, ms=300):
    g = np.zeros(N)
    for a, b, *v in spec: g[int(tb(a) * SR):min(int(tb(b) * SR), N)] = v[0] if v else 1
    return sm(sm(g, ms / 2), ms / 2)
def chord_env(b0, b1, atk, rel):
    s0 = tb(b0); held = tb(b1) - s0; i0 = int(s0 * SR); i1 = min(int((tb(b1) + rel) * SR), N); n = i1 - i0; tt = np.arange(n) / SR
    return i0, i1, tt, np.minimum(tt / atk, 1) * np.where(tt < held, 1, np.exp(-(tt - held) / (rel / 3)))
# ================= KICK (+ follower for sidechain)
K = R["kick"]; Lk = int(0.45 * SR); tk = np.arange(Lk) / SR
fk = hz(K["rootMidi"]) * 2 ** (K["pitchSt"] * np.exp(-tk / K["tau"]) / 12)
k1 = nm(fade(np.sin(2 * np.pi * np.cumsum(fk) / SR) * np.exp(-tk / K["dec"]) * np.minimum(tk / 0.0015, 1), 30)); kick = np.zeros(N)
for a, b in K["bars"]:
    for bb in range(a, b):
        for q in ((0, 1, 2, 3) if bb >= K["four"] else (0, 2)): put(kick, k1, tb(bb) + q * BT, 1.0 if q in (0, 2) else 0.85); events += 1
# ================= CUSTOM PAD (GiAAduRDexw s2-s6): 3 layers each kept to one band, grouped, held back by LP following the energy curve
Cu = R["custom"]; mid = np.zeros((N, 2)); lowL = np.zeros(N); up = np.zeros((N, 2))
for b0, b1, n_, tones, root in R["chords"]:
    i0, i1, tt, env = chord_env(b0, b1, Cu.get("firstAtk", Cu["atk"]) if b0 == 0 else Cu["atk"], Cu["rel"]); n = i1 - i0
    for j, m in enumerate(tones):
        for c, ch in ((-7, 0), (7, 1)):
            f = hz(m) * 2 ** (c / 1200); ph = (0.17 * j + 0.4 * ch + np.cumsum(np.full(n, f / SR))) % 1
            mid[i0:i1, ch] += (0.7 * saw(ph, np.full(n, f)) + 0.3 * tri(ph)) * env * 0.25         # s2 main mid layer
            fu = 2 * f; phu = (0.3 * j + 0.2 * ch + np.cumsum(np.full(n, fu / SR))) % 1
            up[i0:i1, ch] += (0.6 * tri(phu) + 0.4 * saw(phu, np.full(n, fu))) * env * 0.2        # s4 octave-up bright layer
    f = hz(tones[0] - 12); ph = np.cumsum(np.full(n, f / SR)) % 1                                   # s3 octave-down layer (lows)
    lowL[i0:i1] += (np.sin(2 * np.pi * ph) + 0.3 * tri(ph)) * env * 0.5
    f5 = hz(tones[0] - 5); ph = np.cumsum(np.full(n, f5 / SR)) % 1; lowL[i0:i1] += np.sin(2 * np.pi * ph) * env * 0.3
mid = bw("high", Cu["midHp"], mid, 2)                                                              # s2 cut low mud
lowS = pan2(bw("high", Cu["lowHp"], bw("low", Cu["lowLp"], lowL, 2), 2), 0) / np.sqrt(2)           # s3/s5 keep only lows
up = bw("high", Cu["upHp"], up, 2); dS = Cu["upDelay16"] * BT / 4; ud = np.zeros_like(up); x_ = up.copy()   # s4 heavy ping-pong delay on the high layer
for k in range(1, 7): x_ = bw("low", 7000, dly(x_, dS), 1)[:, ::-1] * Cu["upFb"]; ud += x_
up = up + ud
grp = nm(mid) + Cu["lowGain"] * nm(lowS) + Cu["upGain"] * nm(up)
grp = np.tanh(1.2 * grp) / 1.2                                                                     # s5 gentle glue on the group
grp = grp + 0.4 * nm(verb(C(grp), 4.5, 7, 10000.0, 2.2)) * np.max(np.abs(grp))
fcH = Cu["holdLo"] * (Cu["holdHi"] / Cu["holdLo"]) ** Ecv                                         # s6 hold-back auto-filter LP, opened along the curve
custom = np.stack([dsp.svf(C(grp[:, 0]), C(fcH), 0.75, 0, SR), dsp.svf(C(grp[:, 1]), C(fcH), 0.75, 0, SR)], 1)
counts["hold_lp_range"] = [int(fcH.min()), int(fcH.max())]
# ================= RISING PAD (MfVGjR8NlzE)
Ri = R["rise"]; ph_bar = (t / BL) % 1; rf = Ri["lfoRiseFrac"]
lfo = np.where(ph_bar < rf, ph_bar / rf, 0.5 + 0.5 * np.cos(np.pi * (ph_bar - rf) / (1 - rf)))    # s3 inverted 1-bar LFO: rises across the bar, smooth return
lfo = sm(lfo, 5)
o12 = np.zeros(N); o3 = np.zeros(N)
for b0, b1, n_, tones, root in R["chords"]:
    i0, i1, tt, env = chord_env(b0, b1, Ri["atk"], Ri["rel"]); n = i1 - i0; L_ = lfo[i0:i1]
    for j, m in enumerate(tones):
        for u in range(Ri["unison"]):                                                                # s2 6 unison voices (static detune spread)
            c = Ri["detuneC"] * (u / (Ri["unison"] - 1) - 0.5) * 2; f = hz(m - 12) * 2 ** (c / 1200)   # s1 -1 octave
            ph = (0.13 * u + 0.29 * j + np.cumsum(np.full(n, f / SR))) % 1
            phm = (ph + Ri["pmMax"] * L_ * np.sin(2 * np.pi * ph) / (2 * np.pi)) % 1                # s7 PM from same-pitch modulator, depth = rising LFO
            fa = np.full(n, f); w1 = (1 - L_) * saw(phm, fa) + L_ * sq(phm, fa)                     # s4 WT position saw -> square with the LFO
            w2 = (1 - L_) * tri(ph) + L_ * saw(ph, fa)                                              # s5 osc2 mirror (tri->saw table), same mod
            o12[i0:i1] += (w1 + 0.6 * w2) * env * 0.08
        f = hz(m); ph = (0.37 * j + np.cumsum(np.full(n, f / SR))) % 1; o3[i0:i1] += saw(ph, np.full(n, f)) * env * 0.15
fc1 = Ri["cutLo"] * (Ri["cutHi"] / Ri["cutLo"]) ** lfo; q1 = Ri["resLo"] + (Ri["resHi"] - Ri["resLo"]) * lfo   # s3 cutoff + touch of resonance on the LFO
f1 = dsp.svf(C(o12), C(fc1), float(np.mean(q1)), 0, SR)
counts["rise_cut_range"] = [int(fc1.min()), int(fc1.max())]
vow = dsp.svf(C(o3), C(np.full(N, float(Ri["vowelF"][0]))), 4.0, 1, SR) + 0.7 * dsp.svf(C(o3), C(np.full(N, float(Ri["vowelF"][1]))), 4.0, 1, SR)   # s6 vowel 'ah' table
lp_ = (t / (Ri["f2LoopBars"] * BL)) % 1; a_ = Ri["f2AtkFrac"]
e2 = np.where(lp_ < a_, lp_ / a_, 1 - 0.5 * np.minimum((lp_ - a_) / 0.15, 1)); e2 = sm(e2, 8)     # s6 looped env: slow attack, short decay to ~half
fc2 = Ri["f2Lo"] + (Ri["f2Hi"] - Ri["f2Lo"]) * e2
f2 = dsp.svf(C(vow), C(fc2), float(Ri["f2QLo"] + 0.5 * (Ri["f2QHi"] - Ri["f2QLo"])), 1, SR)
nz = bw("low", 9000, bw("high", 2000, rng.standard_normal(N), 2), 2) * Ri["noise"] * sm(np.abs(o12) > 1e-4, 300)   # s8 a little noise
rp = nm(f1) + 0.5 * nm(f2) + nz
rp = (1 - Ri["tubeWet"]) * rp + Ri["tubeWet"] * np.tanh(Ri["tubeDrive"] * rp) / Ri["tubeDrive"]   # s9 tube, low wet
rp = bw("high", Ri["hp"], rp, 2)                                                                     # s9 low shelf down / s10 HP sub
rp = rp + (10 ** (Ri["lowMidDb"] / 20) - 1) * dsp.svf(C(rp), C(np.full(N, 400.0)), 0.8, 1, SR)       # s9 small low-mid lift
rp = bw("low", 11000, rp, 1) + (10 ** (Ri["trebleDb"] / 20) - 1) * dsp.svf(C(rp), C(np.full(N, float(Ri["trebleHz"]))), 1.2, 1, SR)   # s9 highs trimmed / s10 small treble peak
wa = Ri.get("widthAboveHz", 0)
if wa: rlo = sg.sosfiltfilt(sg.butter(2, wa, "low", fs=SR, output="sos"), rp); rhi = rp - rlo; rpS = np.stack([rp, rlo + dly(rhi, Ri["widthSamples"] / SR)], 1)   # mono-check: delay only above the split
else: rpS = np.stack([rp, dly(rp, Ri["widthSamples"] / SR)], 1)                                            # s13 169-sample delay width
rpS = rpS + Ri["verbMix"] / (1 - Ri["verbMix"]) * nm(verb(C(rpS), Ri["verbRt"], 23, 12000.0, 2.4, diff=0.6)) * np.max(np.abs(rpS))   # s9 big bright verb
kf = sm(np.abs(kick), 1)
kenv = sm(sm(kf, 3), Ri["scRelMs"] / 3); kenv /= kenv.max() + 1e-9   # long-release follower
sc = 1 - Ri["scDepth"] * np.clip(kenv * 1.5, 0, 1)                                                   # s12 sidechain, long release swell back
rise = rpS * sc[:, None] * bars_gain(Ri["bars"], 800)[:, None]
# ================= BACKGROUND PAD (YduLklXcofM)
Bg = R["bg"]; bgm = np.zeros((N, 2)); pans = [-0.8, 0.0, 0.8]
for b0, b1, n_, tones, root in R["chords"]:
    if b1 <= Bg["bars"][0] or b0 >= Bg["bars"][1]: continue
    i0, i1, tt, env = chord_env(b0, b1, 1.5, 2.0); n = i1 - i0
    for j, m in enumerate(tones):
        for v in range(Bg["voices"]):                                                                 # s3 3-voice unison, amount 20% (~+-10 cents)
            c = (v - 1) * Bg["unisonPct"] / 2; f = hz(m + Bg["notes12"]) * 2 ** (c / 1200); ph = (0.23 * v + 0.31 * j + np.cumsum(np.full(n, f / SR))) % 1
            y = (np.sin(2 * np.pi * ph) + Bg["sawPos"] * saw(ph, np.full(n, f))) * env * 0.2          # s1 sine + saw (pos ~67%)
            bgm[i0:i1] += pan2(y, pans[v]) / np.sqrt(2)
bgm = bgm * bars_gain([Bg["bars"]], 1500)[:, None]
bgm = np.stack([dsp.svf(C(bgm[:, c]), C(np.full(N, float(Bg["lp"]))), 0.707, 0, SR) for c in (0, 1)], 1)   # s2 12 dB LP 460, no reso
bgm = bw("high", Bg["hp"], bgm, 1)                                                                     # s4 HP 65 low Q
bgm = np.stack([dsp.svf(C(bgm[:, c]), C(np.full(N, float(Bg["lp2"]))), Bg["lp2Q"], 0, SR) for c in (0, 1)], 1)   # s4 LP 4.33k Q .63
Mb = 0.5 * (bgm[:, 0] + bgm[:, 1]); Sb = 0.5 * (bgm[:, 0] - bgm[:, 1])
Mb = bw("high", Bg["midHp"], Mb, 2)                                                                    # s5 MID HP 600
Sb = bw("high", Bg["sideHp"], Sb, 2)                                                                   # s6 SIDE HP 110
Sb = Sb + (10 ** (Bg["shelfDb"] / 20) - 1) * bw("high", Bg["shelfHz"], Sb, 1)                          #    + high shelf from 1.35k
Sb = Sb + (10 ** (Bg["bellDb"] / 20) - 1) * dsp.svf(C(Sb), C(np.full(N, float(Bg["bellHz"]))), 1.5, 1, SR)   # small bell cut
bg = np.stack([Mb + Sb, Mb - Sb], 1)
counts["bg_side_over_mid_db"] = round(db(Sb) - db(Mb), 1)
bg = bg + 0.3 * nm(verb(C(bg), 3.0, 31, 8000.0, 2.0)) * np.max(np.abs(bg))
# ================= LEAD (fixed bell notes, the element the background pad sits behind)
Ld = R["lead"]; lead = np.zeros((N, 2))
def bell(m):
    Ln = int(3 * SR); tt = np.arange(Ln) / SR; f = hz(m); y = np.zeros(Ln)
    for k, a in ((1, 1), (2, .35), (3, .18), (4, .1), (6, .05)): y += a * np.sin(2 * np.pi * f * k * tt) * np.exp(-tt * (1 + 0.6 * k) / Ld["dec"])
    return fade(y * np.minimum(tt / Ld["atk"], 1), 200)
for a, b in Ld["bars"]:
    for b0, b1, n_, tones, root in R["chords"]:
        for bb in range(max(a, b0), min(b, b1)):
            for q, m in zip((0, 2), Ld["notes"][n_]): put(lead[:, 0], bell(m) * 0.95, tb(bb) + q * BT); put(lead[:, 1], bell(m) * 0.85, tb(bb) + q * BT + 0.004); events += 1
ldl = np.zeros_like(lead); x_ = lead.copy()
for k in range(1, 5): x_ = bw("low", 6000, dly(x_, Ld["delay16"] * BT / 4), 1)[:, ::-1] * Ld["fb"]; ldl += x_
lead = lead + ldl; lead = lead + 0.35 * nm(verb(C(lead), 3.5, 37, 10000.0, 2.0)) * np.max(np.abs(lead))
# ================= BASS (mono, sine + a little tri, on beats 1 and 3)
Ba = R["bass"]; bs = np.zeros(N)
for a, b in Ba["bars"]:
    for b0, b1, n_, tones, root in R["chords"]:
        for bb in range(max(a, b0), min(b, b1)):
            for q in (0, 2):
                Ln = int(1.9 * BT * SR); tt = np.arange(Ln) / SR; ph = (hz(root) * tt) % 1
                put(bs, fade((np.sin(2 * np.pi * ph) + Ba["triMix"] * tri(ph)) * np.minimum(tt / 0.006, 1) * np.exp(-tt / 2.5), 40), tb(bb) + q * BT)
bs = bw("low", Ba["lp"], bs, 2)
bs = bs * (1 - 0.3 * np.clip(kenv * 1.5, 0, 1))
# ================= MIX
LV = R["levels"]; eg = 0.6 + 0.4 * Ecv
mix = nm(custom) * LV["custom"] * eg[:, None] + nm(rise) * LV["rise"] + nm(bg) * LV["bg"] + nm(lead) * LV["lead"] * eg[:, None]
mix += pan2(nm(bs) * LV["bass"] + kick * LV["kick"], 0) / np.sqrt(2)
def obands(x):
    x = x.mean(1) if x.ndim > 1 else x; f, Pw = sg.welch(x, SR, nperseg=8192)
    return [round(10 * np.log10(Pw[(f >= c / 1.414) & (f < c * 1.414)].sum() + 1e-20), 1) for c in (63, 125, 250, 500, 1000, 2000, 4000, 8000)]
if os.environ.get("STEMS"):
    for nm_, x_ in (("custom", nm(custom) * LV["custom"]), ("rise", nm(rise) * LV["rise"]), ("bg", nm(bg) * LV["bg"]), ("lead", nm(lead) * LV["lead"]), ("bass", nm(bs) * LV["bass"]), ("kick", kick * LV["kick"])): print(nm_, obands(x_))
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
