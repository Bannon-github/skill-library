#!/usr/bin/env python3
"""Daily 3-skill test 2026-11-28 "Half Cadence" (F major -> D minor, 92 BPM): empty-loop seamless wet-only drone loop (2faaqrLjTs8)
+ kick punch by compression (mxUQyUs1eGo) + seamless theme-to-theme transition sentence (GXNWpGSkgBo). usage: render.py recipe.json out.wav"""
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
# ================= DRONE (2faaqrLjTs8): counted empty loop first, then wet-only long-reverb drone layers overdubbed on it
D = R["drone"]; LN = int(round(D["loopBars"] * BL * SR)); tl = np.arange(LN) / SR
def make_loop(layers, seed):
    src = np.zeros((LN, 2))                                             # the empty, counted loop (length fixed by the count)
    for k, (b0, dur, m, wav, g) in enumerate(layers):                  # overdubs; anything past the loop end wraps to the start
        n = int(dur * BT * SR); tt = np.arange(n) / SR; f = hz(m); ph = (f * tt + 0.13 * k) % 1
        y = (np.sin(2 * np.pi * ph) if wav == "sine" else tri(ph)) * np.sin(np.pi * np.clip(tt / (dur * BT), 0, 1)) ** 2 * g
        idx = (int(b0 * BT * SR) + np.arange(n)) % LN; pn = (0.0, 0.0, -0.4, 0.4, -0.25, 0.3)[k % 6]   # low layers centred
        np.add.at(src, idx, pan2(y, pn))
    wet = verb(C(np.tile(src, (D["cycles"], 1))), D["rt"], seed, D["damp"], D["size"])   # 100% wet, dry removed
    lp = wet[(D["cycles"] - 1) * LN:]                                 # steady-state cycle: tails from the previous pass already overdubbed
    return bw("low", D["lp"], bw("high", 90, np.tile(lp, (3, 1)), 2), 2)[LN:2 * LN]
loopA = make_loop(D["A"], 11); loopB = make_loop(D["B"], 23)
def seam(lp):
    w = int(0.05 * SR); db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
    step = np.abs(lp[0] - lp[-1]).max(); p999 = np.percentile(np.abs(np.diff(lp, axis=0)), 99.9)
    return {"edge_level_diff_db": round(abs(db(lp[-w:]) - db(lp[:w])), 2), "seam_step": round(float(step), 5), "p99.9_step": round(float(p999), 5)}
counts["drone_seam"] = {"A": seam(loopA), "B": seam(loopB)}
drone = np.zeros((N, 2))
for lp, (b0, b1), fin in ((loopA, D["aBars"], 0.0), (loopB, D["bBars"], 1.5)):
    i0 = int(tb(b0) * SR); n = min(N, int(tb(b1) * SR) + int(3 * SR)) - i0
    seg = np.tile(lp, (n // LN + 1, 1))[:n]; drone[i0:i0 + n] += seg
dg = np.zeros(N); dg[:int(tb(12) * SR)] = 1; i12, i14 = int(tb(12) * SR), int(tb(14) * SR); dg[i12:i14] = np.linspace(1, 0, i14 - i12) ** 1.5
i20 = int(tb(20) * SR); k = int(1.5 * SR); dg[i20:i20 + k] = np.linspace(0, 1, k) ** 2; dg[i20 + k:] = 1
dgA = np.zeros(N); dgA[:i14] = dg[:i14]; dgB = np.zeros(N); dgB[i20:] = dg[i20:]
drA = np.zeros((N, 2)); i0 = 0; n = int(tb(14) * SR); drA[:n] = np.tile(loopA, (n // LN + 1, 1))[:n]
drB = np.zeros((N, 2)); n = N - i20; drB[i20:] = np.tile(loopB, (n // LN + 1, 1))[:n]
drone = nm(drA * dgA[:, None] + drB * dgB[:, None])
# ================= transition dynamics (GXNWpGSkgBo): mp -> mf -> ff, decrescendo in the last bar, breath before theme B
dyn = autom(R["transDyn"], 600, 1.0)
br = R["breath"]; ib0 = int(tb(br["bar"]) * SR); ib1 = int((tb(br["bar"]) + br["restBeat"] * BT) * SR); ib2 = int(tb(br["bar"] + 1) * SR)
breath = np.ones(N); breath[ib0:ib1] = np.linspace(1, br["downTo"], ib1 - ib0); breath[ib1:ib2] = np.linspace(br["downTo"], 0.12, ib2 - ib1)
breath = sm(sm(breath, 40), 40); rest = np.ones(N); rest[ib1:ib2] = 0; rest = sm(sm(rest, 30), 30)
# ================= chord PAD (supports harmony; transition pad is the A-pad voice)
P = R["pad"]; pad = np.zeros((N, 2))
for b0, b1, nmz, tones, root in R["chords"]:
    s0 = tb(b0); held = tb(b1) - s0; i0 = int(s0 * SR); i1 = min(int((tb(b1) + P["rel"] * 3) * SR), N); tt = t[i0:i1] - s0
    env = (1 - np.exp(-tt / (P["atk"] / 3))) * np.where(tt < held, 1.0, np.exp(-(tt - held) / (P["rel"] / 3)))
    for vi, m in enumerate(tones):
        for j, o in enumerate((-1, 1)):
            f = hz(m) * 2 ** (o * P["detuneC"] / 1200); ph = (0.29 * (j + 2 * vi) + np.cumsum(np.full(i1 - i0, f / SR))) % 1
            pad[i0:i1] += pan2((0.55 * saw(ph, np.full(i1 - i0, f)) + 0.6 * np.sin(2 * np.pi * ph)) * env, o * 0.5 * (0.5 + 0.15 * vi)) / 2
pad = bw("low", P["lp"], bw("high", 120, pad, 2), 2)
pad = pad * (1 - P["verbMix"] * 0.5) + P["verbMix"] * nm(verb(C(pad), P["verbRt"], 7, 8000.0, 2.0)) * np.max(np.abs(pad)); pad = nm(pad)
# ================= KICK: plain synth kick, then mxUQyUs1eGo punch compression
K = R["kick"]; Lk = int(0.5 * SR); tk = np.arange(Lk) / SR
penv = np.exp(-tk / K["pitchTauS"]); fk = hz(K["rootMidi"]) * 2 ** (K["pitchSt"] * penv / 12)
dry = np.sin(2 * np.pi * np.cumsum(fk) / SR) * np.exp(-tk / K["bodyDecayS"]) * np.minimum(tk / 0.0008, 1)
nb = rng.standard_normal(Lk) * np.exp(-tk / 0.004) * np.minimum(tk / 0.0005, 1); nb = bw("band", [2000, 5000], nb, 2)
dry = np.tanh(1.6 * (dry + nb / (np.abs(nb).max() + 1e-9) * 10 ** (K["noiseDb"] / 20))); dry = fade(bw("low", 6000, dry / np.abs(dry).max(), 2), 25); dry /= np.abs(dry).max()
cp = K["comp"]; g = dsp.env_follow_gain(C(dry), SR, cp["thrDb"], cp["ratio"], cp["attS"], cp["relS"]); k1 = dry * g * 10 ** (cp["makeupDb"] / 20)
def tt_ratio(x):  # transient (first 15 ms peak) over body (100-250 ms RMS), dB
    return round(20 * np.log10(np.abs(x[:int(.015 * SR)]).max() / np.sqrt(np.mean(x[int(.1 * SR):int(.25 * SR)] ** 2))), 2)
counts["kick_comp"] = {"max_gr_db": round(float(-20 * np.log10(g.min())), 2), "transient_over_body_db_dry": tt_ratio(dry), "transient_over_body_db_comp": tt_ratio(k1)}
k1 = k1 / np.abs(k1).max()
kick = np.zeros(N)
for rng_s, beats in R["kickBeats"].items():
    a, b = map(int, rng_s.split("-"))
    for bb in range(a, b):
        for q in beats: put(kick, k1, tb(bb) + q * BT); events += 1
# ================= BASS: mono chord roots, saw LP + sine sub, ducked by kick (bars 4-29)
bs = np.zeros(N); fsub = np.zeros(N)
for b0, b1, nmz, tones, root in R["chords"]:
    fsub[int(tb(b0) * SR):int(tb(b1) * SR) if b1 < NB else N] = hz(root)
    for bb in range(b0, min(b1, 30)):
        for q in (0, 2) if bb < 16 else (0, 1.5, 2, 3.5):
            if bb == 19 and q >= 2: continue                            # breath
            s0 = tb(bb) + q * BT; Ln = int((0.55 if q % 1 else 0.95) * BT * SR); tt = np.arange(Ln) / SR; f = np.full(Ln, hz(root)); ph = np.cumsum(f / SR) % 1
            put(bs, fade((saw(ph, f) * 0.6 + saw((ph + 0.21) % 1, f * 1.003) * 0.4) * np.minimum(tt / 0.006, 1), 30), s0, 1.0 if q % 1 == 0 else 0.75); events += 1
bs = nm(np.tanh(bw("low", 280, bs, 2) * 1.3)); be = sm(np.abs(bs), 15); sub = np.sin(2 * np.pi * np.cumsum(sm(fsub, 3)) / SR) * be / (be.max() + 1e-9)
bassOn = bargate(4, 30, 80)
# ================= voices: A = pad voice (sine+tri), B = brass/saw voice (LP), transition = blend of both
def note(m, ln16, voice):
    held = ln16 * BT / 4; Ln = int((held + 0.5) * SR); tt = np.arange(Ln) / SR; f = np.full(Ln, hz(m)); ph = np.cumsum(f / SR) % 1
    if voice == "A":
        y = 0.6 * np.sin(2 * np.pi * ph) + 0.5 * tri(ph); atk = 0.04
    else:
        y = 0.6 * saw(ph, f) + 0.4 * saw((ph + 0.33) % 1, f * 1.002); atk = 0.03
    rel = 0.18; env = np.minimum(tt / atk, 1) * np.where(tt < held, 1, np.exp(-(tt - held) / rel))
    return fade(y * env, 30)
def line(notes, voice):
    buf = np.zeros(N)
    for bb, s16, m, ln in notes: put(buf, note(m, ln, voice), st(bb, s16))
    return buf
K = R["kick"]
leadA = line(R["leadA"], "A"); leadB = dsp.svf(C(line(R["leadB"], "B")), C(np.full(N, float(K["leadBLp"]))), 0.8, 0, SR)
transA = line(R["trans"], "A"); transB = dsp.svf(C(line(R["trans"], "B")), C(np.full(N, float(K["leadBLp"]))), 0.8, 0, SR)
trans = 0.55 * transA + 0.45 * transB
counts["notes"] = {"leadA": len(R["leadA"]), "trans": len(R["trans"]), "leadB": len(R["leadB"])}
# quiet arpeggio above the transition harmony: chord tones + B's half-step neighbour, thinning toward the end
A_ = R["arp"]; arp = np.zeros(N); na = 0
for b0, b1, nmz, tones, root in R["chords"]:
    for bb in range(b0, b1):
        if not (A_["bars"][0] <= bb < A_["bars"][1]): continue
        top = tones[-1] + 12; seq = [tones[0] + 12, tones[1] + 12, tones[2] + 12, top, tones[2] + 12, tones[1] + 12, top - 1, top]
        for i, m in enumerate(seq):
            if bb >= A_["thinFrom"] and i % 2: continue
            Ln = int(0.5 * SR); tt = np.arange(Ln) / SR; ph = (hz(m) * tt) % 1
            put(arp, fade(tri(ph) * np.minimum(tt / 0.008, 1) * np.exp(-tt / 0.22), 20), tb(bb) + i * BT / 2); na += 1
counts["notes"]["arp"] = na; arp = bw("low", A_["lp"], arp, 2)
# ================= mix
tg = bargate(12, 20, 200)
padg = (1 - tg) + tg * dyn
kenv = sm(sm(np.abs(kick), 3), 120); kenv /= kenv.max() + 1e-9
bduck = 1 - (1 - 10 ** (-LV["bassDuckDb"] / 20)) * np.clip(kenv * 2.5, 0, 1)
fg = (pan2(leadA, 0.15) * LV["leadA"] + pan2(trans * dyn * rest, 0.05) * LV["trans"] + pan2(leadB, -0.1) * LV["leadB"]) * breath[:, None] \
     + pan2(arp * dyn, 0.35) * LV["arp"]
vb = verb(C(fg), 3.2, 41, 7000.0, 2.0)
mix = drone * LV["drone"] + pad * (LV["pad"] * padg * breath)[:, None] + fg + nm(vb) * LV["verb"] * np.max(np.abs(fg))
mix += pan2((bs * LV["bass"] + sub * LV["sub"]) * bassOn * bduck * breath * rest + kick * LV["kick"], 0) / np.sqrt(2)
Mm = R["master"]
mix = sg.sosfiltfilt(sg.butter(2, 22, "high", fs=SR, output="sos"), mix, axis=0)
Mn = 0.5 * (mix[:, 0] + mix[:, 1]); Sd = 0.5 * (mix[:, 0] - mix[:, 1])
Sd = sg.sosfiltfilt(sg.butter(4, Mm["sideHpHz"], "high", fs=SR, output="sos"), Sd); mix = np.stack([Mn + Sd, Mn - Sd], 1)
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
res = metrics.compute(mix, {"limiter_gr_db": gr_max}, R.get("category", "pad"), False, NB * BL, start_body_s=0.0, f_low=hz(28), bar_s=BL)
res["events"] = events; res["lengthSec"] = round(T, 2); res["lufs"] = round(meter.integrated_loudness(mix), 2); res["drumsInSec"] = round(tb(R["drumsIn"]), 2)
side = 0.5 * (mix[:, 0] - mix[:, 1]); mid = 0.5 * (mix[:, 0] + mix[:, 1]); db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
hf = bw("high", 8000, mid, 4); he = np.abs(hf); spikes = int(np.sum(he > 8 * (sm(he, 50) + 1e-9)))
def cent(x):
    f_, tt_, Z = sg.stft(x.mean(1), SR, nperseg=4800); P_ = np.abs(Z) ** 2; c_ = (P_ * f_[:, None]).sum(0) / (P_.sum(0) + 1e-12); return float(np.median(c_))
blocks = [s["b"] for s in SEC]; sec = lambda b0, b1: mix[int(tb(b0) * SR):int(tb(b1) * SR)]
cents = [cent(sec(a, b)) for a, b in blocks]
res["checks"] = {"side_below_120Hz_db": round(db(bw("low", 120, side, 4)) - db(bw("low", 120, mid, 4)), 1), "hf_spikes_over_8x": spikes,
  "section_lufs": [round(meter.integrated_loudness(sec(a, b)), 1) for a, b in blocks], "section_centroid_hz": [round(c) for c in cents],
  "centroid_span_oct": round(float(np.log2(max(cents) / min(cents))), 2), "info": counts}
json.dump(res, open(OUT + ".stats.json", "w"), indent=1, default=float)
print(json.dumps({"score": res["score"], "pass": res["pass"], "lufs": res["lufs"], "tp": res["extra"].get("true_peak_dbtp"), "gates": res["gates"], "subs": res["subs"], "tilt": res["extra"].get("tilt_db_oct"), "gr": round(gr_max, 2), "len": res["lengthSec"], "drumsIn": res["drumsInSec"], "checks": res["checks"]}, default=float))
