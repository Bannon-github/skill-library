#!/usr/bin/env python3
"""Daily 3-skill test 2026-11-30 "Ember Map" (G minor, 84 BPM): outline-first ambient arrangement with subtraction method, handoff
arps and breakdown-only SFX (3KHYguJIz48) + velocity-to-LFO-rate evolving tri pad with parallel dry/doubler/grain/verb lanes (mmn6iSBKdp8)
+ hybrid explosion impact, reverb before distortion, -12 st tail, mono transient (B_Vc694xk0E). usage: render.py recipe.json out.wav"""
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
def dly(x, s): k = int(s * SR); y = np.zeros_like(x); y[k:] = x[:len(x) - k]; return y
def mask(ranges, ms=150):   # subtraction method: keep only the outline's bar ranges
    g = np.zeros(N)
    for a, b in ranges: g[int(tb(a) * SR):min(int(tb(b) * SR), N)] = 1
    return sm(sm(g, ms / 2), ms / 2)
OL = R["outline"]; LV = R["levels"]; counts = {}; events = 0
# ================= PAD (mmn6iSBKdp8) — rendered FULL LENGTH, then masked by the outline
P = R["pad"]
def wander(rate_hz, seed):   # smooth random LFO (cosine-interpolated random points, not S&H), -1..1
    r = np.random.default_rng(seed); ph = np.cumsum(rate_hz / SR); k = np.floor(ph).astype(int); fr = ph - k
    pts = r.uniform(-1, 1, k.max() + 2); w = 0.5 - 0.5 * np.cos(np.pi * fr); return pts[k] * (1 - w) + pts[k + 1] * w
velc = np.zeros(N)
for b0, b1, n_, tones, root, v in R["chords"]: velc[int(tb(b0) * SR):min(int(tb(b1) * SR), N)] = v
velc = sm(velc, 500); rate = P["lfoHz"] * velc / 0.8        # velocity -> LFO rate, full depth (0.15-0.25 Hz)
def skewtri(ph, w):           # triangle -> rising-saw shape morph (w .5 = tri)
    return np.where(ph < w, 2 * ph / w - 1, 1 - 2 * (ph - w) / (1 - w))
def adsr(n, held, a, d, s, r):
    tt = np.arange(n) / SR; e = np.where(tt < a, tt / a, s + (1 - s) * np.exp(-(tt - a) / (d / 3)))
    rel = np.exp(-(tt - held) / (r / 3)); return np.where(tt < held, e, e[min(int(held * SR), n - 1)] * rel)
def padsynth(trans, lp, seed):
    lfo = wander(rate, seed); wsh = 0.5 + 0.42 * P["shapeDepth"] * (0.5 + 0.5 * lfo)
    x = np.zeros(N)
    for b0, b1, n_, tones, root, v in R["chords"]:
        s0 = tb(b0); held = tb(b1) - s0; i0 = int(s0 * SR); i1 = min(int((tb(b1) + P["rel"]) * SR), N); n = i1 - i0
        env = adsr(n, held, P["atk"], P["dec"], P["sus"], P["rel"]) * v
        for vi, m in enumerate(tones):
            for j, c in enumerate((-4, 4)):                   # 2 triangle oscs, same octave, balanced
                f = hz(m + trans) * 2 ** (c / 1200); ph = (0.37 * (vi + 2 * j) + np.cumsum(np.full(n, f / SR))) % 1
                x[i0:i1] += skewtri(ph, wsh[i0:i1]) * env * 0.5
    fc = lp * 2 ** (P["lpModOct"] * lfo)                       # same LFO -> LP cutoff
    x = dsp.svf(C(x), C(fc), P["q"], 0, SR); x = bw("high", P["hp"], x, 2)
    if "padTone" in R:   # mix-stage tone fix (ours, not in the skill): 1st-order complementary low trim + presence lift
        Tn = R["padTone"]; lo = lfilter(*sg.butter(1, Tn["loSplit"], fs=SR), x); x = lo * Tn["loGain"] + (x - lo); x = x + Tn["presGain"] * bw("high", Tn["presHz"], x, 1)
    counts["pad_lp_range_" + str(trans)] = [int(fc.min()), int(fc.max())]
    # parallel lanes: dry / doubler / grain delay / 100 % wet steady reverb
    d1, d2 = P["doublerMs"]; dbl = np.stack([dly(x, d1 / 1000), dly(x, d2 / 1000)], 1); dbl = np.tanh(1.5 * nm(bw("low", 6000, dbl, 1))) * np.max(np.abs(x))
    G = P["grain"]; gl = int(G["lenMs"] / 1000 * SR); hop = int(G["hopMs"] / 1000 * SR); win = np.hanning(gl)
    gr = np.zeros((N, 2)); z = x.copy(); r = np.random.default_rng(seed + 7)
    for i in range(int(0.5 * SR), N - gl, hop):
        back = int((G["minBackMs"] + r.uniform(0, G["sprayMs"])) / 1000 * SR); src = z[i - back:i - back + gl] * win
        p_ = r.uniform(-0.6, 0.6); gr[i:i + gl, 0] += src * np.cos((p_ + 1) * np.pi / 4); gr[i:i + gl, 1] += src * np.sin((p_ + 1) * np.pi / 4)
        z[i:i + gl] += G["fb"] * src * 0.5
    gr *= hop / gl * 1.3
    vb = verb(C(pan2(x, 0)), P["verbRt"], 11, 7000.0, 2.2)
    La = P["lanes"]; mixl = pan2(x, 0) * La["dry"] + dbl * La["doubler"] + gr * La["grain"] + nm(vb) * np.max(np.abs(x)) * La["verb"]
    mixl *= 10 ** (P["trimDb"] / 20)
    glue = verb(C(mixl), P["glueRt"], 23, 8000.0, 2.0); mixl = mixl + P["glueMix"] * glue
    return nm(bw("low", P["outerLp"], mixl, 2))
pad1 = padsynth(0, P["lp"], 3) * mask(OL["pad1"]["bars"], 400)[:, None]
pad2 = padsynth(12, P["pad2Lp"], 5) * mask(OL["pad2"]["bars"], 1500)[:, None]
# foley bed: smooth wind, looped with long crossfade
F = R["foley"]; Lf = int(F["loopSec"] * SR); xf = int(F["xfadeSec"] * SR)
wn = bw("band", F["bp"], np.random.default_rng(9).standard_normal(Lf + xf), 2) * (0.6 + 0.4 * np.sin(2 * np.pi * np.arange(Lf + xf) / (Lf + xf)))
cyc = wn[:Lf].copy(); w = np.linspace(0, 1, xf); cyc[:xf] = wn[Lf:Lf + xf] * (1 - w) + wn[:xf] * w
fol = nm(np.tile(cyc, N // Lf + 1)[:N]); fol = np.stack([fol, np.roll(fol, int(0.4 * SR))], 1) * mask(OL["foley"]["bars"], 2500)[:, None]
# drone: deep G sine, mono
drone = (np.sin(2 * np.pi * hz(31) * t) * 0.6 + np.sin(2 * np.pi * hz(43) * t) * 0.4) * (1.0 if R.get("droneAlwaysOn") else mask(OL["drone"]["bars"], 3000))
# ================= SEQUENCES (3KHYguJIz48): chords copied to seq tracks, 1/8 arp, ping-pong dotted 1/8; full length then subtracted
S_ = R["seq"]
def pluck(m, kind):
    Ln = int(0.9 * SR); tt = np.arange(Ln) / SR; f = hz(m); ph = (f * tt) % 1
    if kind == 1: y = (saw(ph, np.full(Ln, f)) * 0.5 + (2 * np.abs(2 * ph - 1) - 1) * 0.6); y = lfilter(*sg.butter(1, S_.get("pluckLp", 2500), fs=SR), y)
    else: y = np.sin(2 * np.pi * ph) * 0.8 + 0.25 * np.sin(4 * np.pi * ph) * np.exp(-tt / 0.15) + (0.3 * np.sin(6 * np.pi * ph) * np.exp(-tt / 0.08) + 0.15 * np.sin(10 * np.pi * ph) * np.exp(-tt / 0.05) if R.get('seq2Harm') else 0)
    return fade(y * np.minimum(tt / 0.005, 1) * np.exp(-tt / (0.25 if kind == 1 else 0.4)), 40)
def arp(kind, trans, pattern):
    y = np.zeros(N); c = 0
    for b0, b1, n_, tones, root, v in R["chords"]:
        notes = [m + trans for m in tones]; seqn = notes + notes[-2:0:-1] if pattern == "updown" else notes
        for k in range((b1 - b0) * 8):
            put(y, pluck(seqn[k % len(seqn)], kind), tb(b0) + k * BT / 2, 0.8 + 0.2 * (k % 2 == 0)); c += 1
    return bw("low", S_["lp"], y, 2), c
def pingpong(x, d, fb, mix):
    out = pan2(x, 0) * (1 - mix); g = 1.0
    for e in range(1, 7): g *= fb; out += pan2(dly(x, e * d), -0.8 if e % 2 else 0.8) * g * mix * 1.6
    return out
d_ = S_["dly16"] * BT / 4
s1, c1 = arp(1, 0, "updown"); s2, c2 = arp(2, 12, "up")
seq1 = pingpong(nm(s1), d_, S_["fb"], S_["mix"]) * mask(OL["seq1"]["bars"], 200)[:, None]
seq2 = pingpong(nm(s2), d_, S_["fb"], S_["mix"]) * mask(OL["seq2"]["bars"], 200)[:, None]
counts["notes"] = {"seq1_generated": c1, "seq2_generated": c2}
# ================= KICK: short-decay synth kick + compressor, 2-bar clip + variation
K = R["kick"]; Lk = int(0.45 * SR); tk = np.arange(Lk) / SR
fk = hz(K["rootMidi"]) * 2 ** (K["pitchSt"] * np.exp(-tk / K["pitchTauS"]) / 12)
k1 = np.sin(2 * np.pi * np.cumsum(fk) / SR) * np.exp(-tk / K["decayS"]) * np.minimum(tk / 0.0008, 1); k1 = nm(k1)
ev = sm(np.abs(k1), K["attMs"]); lv = 20 * np.log10(ev + 1e-9); gdb = np.where(lv > K["compThrDb"], (lv - K["compThrDb"]) * (1 / K["ratio"] - 1), 0)
gdb = sm(gdb, K["relMs"] / 4); k1 = fade(k1 * 10 ** ((gdb + K["makeupDb"]) / 20), 30); counts["kick_comp_gr_db"] = round(float(-gdb.min()), 1); k1 = nm(k1)
kick = np.zeros(N)
for a, b in OL["kick"]["bars"]:
    for bb in range(a, b):
        clip = R["kickClip4"] if bb >= R["kick4From"] else R["kickClip"]; beats = clip["B"] if (bb - a) % 2 == 1 else clip["A"]
        for q in beats: put(kick, k1, tb(bb) + q * BT, 0.8 if q % 1 else 1.0); events += 1
# bass: full length roots, subtracted
bs = np.zeros(N); fsub = np.zeros(N)
for b0, b1, n_, tones, root, v in R["chords"]:
    fsub[int(tb(b0) * SR):int(tb(b1) * SR) if b1 < NB else N] = hz(root)
    for bb in range(b0, b1):
        for q in (0, 2):
            s0 = tb(bb) + q * BT; Ln = int(1.9 * BT * SR); tt = np.arange(Ln) / SR; f = np.full(Ln, hz(root)); ph = np.cumsum(f / SR) % 1
            put(bs, fade(saw(ph, f) * np.minimum(tt / 0.006, 1), 40), s0)
bs = nm(np.tanh(bw("low", 260, bs, 2) * 1.3)); be = sm(np.abs(bs), 15); sub = np.sin(2 * np.pi * np.cumsum(sm(fsub, 3)) / SR) * be / (be.max() + 1e-9)
bassOn = mask(OL["bass"]["bars"], 80)
# ================= IMPACT (B_Vc694xk0E) — SFX only in the breakdown, played in key, very low
I = R["impact"]
def impact(m, short=False):
    L_ = int(6.0 * SR); ti = np.arange(L_) / SR; r = np.random.default_rng(int(m) + 3)
    src = np.sin(2 * np.pi * hz(m) * ti) + 0.5 * r.standard_normal(L_)
    src = np.tanh(I["srcDrive"] * src); src = bw("low", I["srcLp"], src, 2)                       # 1 co-distort, 2 LP
    e_ = sm(np.abs(src), 20); src = src / (e_ / (e_.max() + 1e-9) + 0.3) ** 0.5                  # 2 compress to even out
    src = src + (10 ** (I["lowBoostDb"] / 20) - 1) * bw("low", 150, src, 2)                         # 2 EQ low boost
    env = np.minimum(ti / 0.002, 1) * np.exp(-ti / I["decayS"]); src = src * env                    # 4 one-shot env
    st_ = np.stack([src, dly(src, I["haasMs"] / 1000)], 1)                                          # 3 Haas (fb 0, 100 %)
    wet = verb(C(st_), I["verbRt"], 31, 6000.0, 2.4); st_ = st_ * (1 - I["verbMix"]) + nm(wet) * np.max(np.abs(st_)) * I["verbMix"] * 1.5  # 6 verb BEFORE dist
    st_ = st_ + 1.0 * bw("low", 120, st_, 2)                                                        # 7 more lows
    tsh = np.clip(sm(np.abs(st_), 1) / (sm(np.abs(st_), 30) + 1e-9), 1, 3); st_ = st_ * tsh        # 7 transient shaper
    st_ = np.tanh(I["dist"] * nm(st_))                                                              # 8 heavy distortion of the verb
    st_ = bw("low", I["postLp"], st_, 2); st_ = st_ * 0.4 + bw("low", 160, st_, 2) * 1.2           # 9 cut highs, keep very lows
    e2 = sm(np.abs(st_).max(1), 30); st_ = st_ / (e2 / e2.max() + 0.25)[:, None] ** 0.4; st_ = np.tanh(I["softClip"] * nm(st_))  # 9 comp -> soft clip
    # 10 duplicate pitched down -12 st (half-speed resample), lower both, fade
    dn = sg.resample_poly(st_, 2, 1, axis=0)[:L_] * 0.7; st_ = (st_ * 0.7 + dn) * np.clip((6.0 - ti) / 3.0, 0, 1)[:, None] ** 2
    st_ = st_ + 0.3 * nm(verb(C(st_), 3.0, 37, 5000.0, 2.0))
    # 12 mono transient on top: short white-noise hit + kick
    nh = bw("band", [200, 6000], r.standard_normal(L_), 2) * np.exp(-ti / 0.025) * np.minimum(ti / 0.001, 1)
    st_ = nm(st_) + pan2(nm(nh) * 10 ** (I["transientDb"] / 20) + np.pad(k1, (0, L_ - len(k1))) * 0.6, 0) / np.sqrt(2)
    st_ = bw("low", 9000, st_, 2)
    if short: st_ = st_ * np.clip((I["shortLenS"] - ti) / 0.25, 0, 1)[:, None] ** 2           # 13 short variant
    st_[:int(0.001 * SR)] *= np.linspace(0, 1, int(0.001 * SR))[:, None]
    return nm(st_)
imp = np.zeros((N, 2))
for k, b in enumerate(I["bars"]):
    y = impact(I["midi"] if k == 0 else I["shortMidi"], short=(k > 0)); i0 = int(tb(b) * SR); L_ = min(len(y), N - i0); imp[i0:i0 + L_] += y[:L_] * (1 if k == 0 else 0.7); events += 1
sfxm = mask([[OL["sfx"]["bars"][0][0], OL["sfx"]["bars"][0][1] + 1.2]], 300)   # tail may ring ~1 bar past the breakdown, no new hits
imp *= sfxm[:, None]
# ================= MIX
kenv = sm(sm(np.abs(kick), 3), 120); kenv /= kenv.max() + 1e-9
duck = lambda dB: 1 - (1 - 10 ** (-dB / 20)) * np.clip(kenv * 2.5, 0, 1)
mix = (pad1 * LV["pad1"] + pad2 * LV["pad2"] + fol * R["foley"]["level"]) * duck(LV["padDuckDb"])[:, None]
mix += seq1 * LV["seq1"] + seq2 * LV["seq2"] + imp * LV["impact"]
mix += pan2((bs * LV["bass"] + sub * LV["sub"]) * bassOn * duck(LV["bassDuckDb"]) + kick * LV["kick"] + drone * LV["drone"], 0) / np.sqrt(2)
def obands(x):
    x = x.mean(1) if x.ndim > 1 else x; f, Pw = sg.welch(x, SR, nperseg=8192)
    return [round(10 * np.log10(Pw[(f >= c / 1.414) & (f < c * 1.414)].sum() + 1e-20), 1) for c in (63, 125, 250, 500, 1000, 2000, 4000, 8000)]
if os.environ.get("STEMS"):
    for nm_, x_ in (("pad1", pad1 * LV["pad1"]), ("pad2", pad2 * LV["pad2"]), ("seq1", seq1 * LV["seq1"]), ("seq2", seq2 * LV["seq2"]), ("imp", imp * LV["impact"]),
                    ("bass", (bs * LV["bass"] + sub * LV["sub"]) * bassOn), ("kick", kick * LV["kick"]), ("drone", drone * LV["drone"]), ("fol", fol * R["foley"]["level"])): print(nm_, obands(x_))
Mm = R["master"]
mix = sg.sosfiltfilt(sg.butter(2, 22, "high", fs=SR, output="sos"), mix, axis=0)
if "air" in Mm:   # master air shelf (ours): + first-order HP copy above ~3.5 kHz, capped by a LP so nothing builds above 12 kHz
    Ai = Mm["air"]; mix = mix + Ai["gain"] * bw("low", Ai["lp"], bw("high", Ai["hz"], mix, 1), 2)
Mn = 0.5 * (mix[:, 0] + mix[:, 1]); Sd = sg.sosfiltfilt(sg.butter(4, Mm["sideHp"], "high", fs=SR, output="sos"), 0.5 * (mix[:, 0] - mix[:, 1])); mix = np.stack([Mn + Sd, Mn - Sd], 1)
mix *= (np.clip(t / Mm.get("fadeInSec", 1.5), 0, 1) ** 2)[:, None]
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
def corr(x): return round(float(np.sum(x[:, 0] * x[:, 1]) / (np.sqrt(np.sum(x[:, 0] ** 2) * np.sum(x[:, 1] ** 2)) + 1e-12)), 3)
i0 = int(tb(16) * SR); counts["impact_first30ms_corr"] = corr(mix[i0:i0 + int(0.03 * SR)]); counts["impact_tail_corr"] = corr(mix[i0 + int(0.3 * SR):i0 + int(1.5 * SR)])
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
