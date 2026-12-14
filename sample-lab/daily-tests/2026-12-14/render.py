#!/usr/bin/env python3
"""Daily 3-skill test 2026-12-14 (E minor, 84 BPM, 28 bars). UShjYsGgWcM three-layer pad + post-verb degrade; cVdEtw225rA cascading doublers; 8eAQ0VdW0Cw soft/felt kick.
usage: render.py recipe.json out.wav  (STEMS=1 -> per-stem click scan)"""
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
def eqa(x, kind, f, q=0.707, gdb=0.0): return sg.sosfilt(dsp.biquad_sos(kind, f, q, gdb), x, axis=0)   # dsp.eq filters axis -1 (wrong for (N,2))
def peq(x, f, gdb, q): return eqa(x, "peak", f, q, gdb)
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
def env_ad(n, atk, dec):
    tt = np.arange(n) / SR; e = np.sin(np.minimum(tt / atk, 1) * np.pi / 2) ** 2
    return e * (np.exp(-tt / dec) if dec else 1.0)
def tri_ranges(rs): return gate([tuple(x) for x in rs], 0.05)

# ================= UShj three-layer complementary pad
P = R["pad"]; A1, A2, A3 = P["L1"], P["L2"], P["L3"]
lfo = lambda hz_, ph=0.0: np.sin(2 * np.pi * hz_ * t + ph)
L1 = np.zeros((N, 2)); L2 = np.zeros((N, 2)); fenv = np.zeros(N)
def ampenv(n, atk, rel, L_, shape=2.0):
    tt = np.arange(n) / SR; return (np.sin(np.minimum(tt / atk, 1) * np.pi / 2) ** shape) * np.clip((L_ - tt) / rel, 0, 1) ** 1.5
def morph_osc(f, i0, n, lfohz, ph):
    fr = np.full(n, f); pos = 0.5 + 0.5 * np.sin(2 * np.pi * lfohz * (i0 + np.arange(n)) / SR + ph)   # "wavetable position" saw<->pulse
    return (1 - pos) * dsp.osc_va(fr, 0, 0.5, ph % 1, SR) + pos * dsp.osc_va(fr, 1, 0.5, (ph * 0.37) % 1, SR)
for a, b, c in HARM:
    for lay, A in ((1, A1), (2, A2)):
        L_ = min(tb(b) - tb(a) + A["rel"], T - tb(a)); n = int(L_ * SR); i0 = int(tb(a) * SR)
        e = ampenv(n, A["atk"] if a > 0 else P["introAtk"], A["rel"], L_, 2.0 if a > 0 else P["introShape"])
        for vi, m in enumerate(V[c]):
            mm = m + (A.get("octUp", 0) if (lay == 2 and vi >= 2) else 0)
            for ch, sgn in ((0, 1), (1, -1)):
                det = A1["detuneC"] * sgn if lay == 1 else 2.0 * sgn
                y = morph_osc(hz(mm) * 2 ** (det / 1200), i0, n, A1["lfo1Hz"] if lay == 1 else A2["lfo2Hz"], vi * 1.1 + ch * 0.5)
                buf = np.zeros((n, 2)); buf[:, ch] = y * e * (1 - P["xmix"]); buf[:, 1 - ch] = y * e * P["xmix"]; put(L1 if lay == 1 else L2, buf, tb(a))
    # layer-2 long filter envelope (attack then close back), restarted per chord
    n = int(min(A2["fAtk"] + A2["fDec"], T - tb(a)) * SR); tt = np.arange(n) / SR
    fe = np.where(tt < A2["fAtk"], np.sin(np.minimum(tt / A2["fAtk"], 1) * np.pi / 2) ** 2, np.exp(-(tt - A2["fAtk"]) / (A2["fDec"] / 2.5)))
    i0 = int(tb(a) * SR); fenv[i0:i0 + n] = np.maximum(fenv[i0:i0 + n], fe[:N - i0])
fenv = sm(fenv, 30)
cut1 = A1["cutLo"] * (A1["cutHi"] / A1["cutLo"]) ** (0.5 + 0.5 * lfo(A1["lfo3Hz"]))      # LFO-only cutoff, no filter env
L1 = np.stack([dsp.ladder(C(L1[:, ch]), C(cut1), A1["res"], A1["drive"], 0, 0, SR) for ch in (0, 1)], 1)
fc2 = A2["bpLo"] * (A2["bpHi"] / A2["bpLo"]) ** np.clip(fenv + A2["lfoAmt"] * lfo(A1["lfo3Hz"]), 0, 1)
for _ in range(2): L2 = np.stack([dsp.svf(C(L2[:, ch]), C(fc2), A2["q"], 1, SR) for ch in (0, 1)], 1)     # 2x12 dB = 24 dB BP
nz = rng.standard_normal((N, 2)); fc3 = A3["bpLo"] * (A3["bpHi"] / A3["bpLo"]) ** (0.5 + 0.5 * lfo(A3["lfoHz"], 1.0))
L3 = np.stack([dsp.svf(C(bw("high", 800, nz[:, ch], 2)), C(fc3), A3["q"], 1, SR) for ch in (0, 1)], 1) * (1 + A3["volLfo"] * lfo(A1["lfo1Hz"]))[:, None]
padenv = np.clip(t / 6.0, 0, 1) ** 3 * np.clip((tb(NB) + 1.5 - t) / 2.5, 0, 1); L3 *= padenv[:, None]
L3 = L3 / (np.sqrt(np.mean(L3 ** 2)) + 1e-12) * np.sqrt(np.mean(nm(L1) ** 2))   # noise level set as % of layer-1 level (rms)
pad = nm(L1) * A1["level"] + nm(L2) * A2["level"] + L3 * A3["level"]
counts["padLayerRms_db"] = [round(db(nm(L1) * A1["level"]), 1), round(db(nm(L2) * A2["level"]), 1), round(db(L3 * A3["level"]), 1)]
pad = bw("high", P["hp"], pad, 2)
pad = P["dry"] * pad + P["wet"] * nm(verb(pad, P["verbRt"], 21, damp=P["verbDamp"], size=P["verbSize"], mod=0.0)) * np.max(np.abs(pad))
# degradation AFTER the reverb (no wow/flutter/drift: Matt's steady-pitch rule)
pad = nm(pad); pad = bw("low", 14000, np.tanh(P["tapeDrive"] * pad) / np.tanh(P["tapeDrive"]), 1)     # tape sat + HF loss
pad = np.tanh(P["sat2"] * (pad + 0.08 * pad ** 2)); pad -= pad.mean(0)                               # second saturator (asym heat)
hi = bw("high", P["crushHp"], pad, 2); q_ = 2 ** (P["crushBits"] - 1); henv = sm(np.abs(hi), 50) * 4 + 1e-6; hi_c = np.round(hi / henv * q_) / q_ * henv
pad = pad + P["crushMix"] * (hi_c - hi) * 8                                                          # top-end crush grit (quantisation residue of >6 kHz band)
ero = bw("high", P["erosionHz"] / 1.3, bw("low", P["erosionHz"] * 1.3, rng.standard_normal(N), 2), 2); ero = ero / (np.std(ero) * 3)
pad = pad * (1 + P["erosionAmt"] * ero[:, None])                                                     # erosion around 3 kHz, low
# subtle multiband upward expander last (lifts tails)
lo_b = bw("low", P["expBands"][0], pad, 4); hi_b = bw("high", P["expBands"][1], pad, 4); mid_b = pad - lo_b - hi_b
out = np.zeros_like(pad); counts["expLiftDb"] = []
for bnd in (lo_b, mid_b, hi_b):
    lv = 20 * np.log10(sm(np.abs(bnd.mean(1)), 300) + 1e-7); thr = np.percentile(lv[int(tb(1) * SR):int(tb(26) * SR)], 60)
    gdb = sm(np.clip((thr - lv) * P["expDepth"], 0, P["expMaxDb"]), 200); out += bnd * (10 ** (gdb / 20))[:, None]
    counts["expLiftDb"].append(round(float(np.mean(gdb[int(tb(1) * SR):int(tb(26) * SR)])), 2))
pad = out
pm, ps = ms(pad); ps = bw("high", P["sideHp"], ps, 4) * P["sideGain"]; pad = np.stack([pm + ps, pm - ps], 1)   # keep reverb lows mono
pad = peq(pad, *P["lowMidBoost"])

# ================= lead (fixed pitch, mono, centred) -> cVdE cascading parallel doublers
Le = R["lead"]; lead = np.zeros(N); nl = 0
for a, b, c in HARM:
    if not (Le["bars"][0] <= a < Le["bars"][1]): continue
    for bt, m, du in R["motif"][c]:
        L_ = du * BEAT + Le["rel"]; n = int(L_ * SR); tt = np.arange(n) / SR; fr = np.full(n, hz(m))
        y = 0.6 * dsp.osc_va(fr, 1, Le["pw"], 0.0, SR) + 0.4 * dsp.osc_va(fr, 0, 0.5, 0.25, SR)
        e = (np.sin(np.minimum(tt / Le["atk"], 1) * np.pi / 2) ** 2) * np.clip((L_ - tt) / Le["rel"], 0, 1) ** 2
        put(lead, y * e, tb(a) + bt * BEAT); nl += 1
counts["leadNotes"] = nl
lead = nm(bw("low", Le["lp"], bw("high", 180, lead, 2), 4))
D = R["doubler"]; idx = np.arange(N)
def fdelay(x, dsamp): return np.interp(idx - dsamp, idx, x, left=0.0)
chains = np.zeros((N, 2))
for dms, gdb_, rate, dep in zip(D["ms"], D["db"], D["rateHz"], D["depthMs"]):
    mod = dep * np.sin(2 * np.pi * rate * t)
    l = fdelay(lead, (dms - D["spreadMs"] / 2 + mod) / 1000 * SR); r = fdelay(lead, (dms + D["spreadMs"] / 2 - mod) / 1000 * SR)
    chains += 10 ** (gdb_ / 20) * np.stack([l, r], 1)                      # each chain 100% wet, balanced by chain fader
Ch = D["chorus"]; cl, cr = dsp.chorus(C(lead), C(lead), SR, 1, Ch["rate"], Ch["depthMs"], Ch["baseMs"], 0.0, 1.0, 1.0, 0.0, 0.0)
chor = np.stack([cl, cr], 1) * tri_ranges(Ch["bars"])[:, None] * 10 ** (Ch["db"] / 20)
leadst = pan2(lead, 0) + chains + chor
trim = db(pan2(lead, 0)) - db(leadst); leadst *= 10 ** (trim / 20)   # utility trim back to dry level
counts["doublerTrimDb"] = round(trim, 2)
lm = leadst.mean(1); counts["leadMonoMinusStereoDb"] = round(db(lm) - db(leadst) - 0.0, 2)

# ================= 8eAQ soft/felt kick (attack + tone) + felt snare
Dr = R["drums"]; K = Dr["kick"]; S = Dr["snare"]; kick = np.zeros(N); snr = np.zeros(N)
def felt_kick(vel):
    n = int(0.7 * SR); tt = np.arange(n) / SR
    f = K["fEnd"] + (K["f0"] - K["fEnd"]) * np.exp(-tt / K["drop"])                                   # moderate amount, 60 ms drop
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(n, K["atkMs"] / 1000, K["dec"])
    body = np.tanh(K["drive"] * body) / np.tanh(K["drive"])                                           # gentle drive colour
    nzb = dsp.svf(C(rng.standard_normal(n)), C(np.full(n, float(K["noiseBp"]))), K["noiseQ"], 1, SR) * env_ad(n, K["atkMs"] / 1000, K["noiseDec"])
    fs_ = 200 + (K["sawF0"] - 200) * np.exp(-tt / K["sawDrop"]); sw = saw((np.cumsum(fs_) / SR) % 1, fs_) * env_ad(n, K["atkMs"] / 1000, K["sawDec"])
    y = body + K["noiseLvl"] * nzb / (np.max(np.abs(nzb)) + 1e-9) + K["sawLvl"] * sw                 # separate attack layer, own level
    return fade(vel * y)
def felt_snare():
    n = int(0.6 * SR); tt = np.arange(n) / SR
    tone = np.sin(2 * np.pi * S["tone"] * tt) * env_ad(n, S["atkMs"] / 1000, S["toneDec"])
    nzs = bw("low", S["nzHi"], bw("high", S["nzLo"], rng.standard_normal(n), 2), 2) * env_ad(n, S["atkMs"] / 1000, S["nzDec"])
    return fade(0.6 * tone + nzs / (np.max(np.abs(nzs)) + 1e-9))
for bar in range(Dr["bars"][0], Dr["bars"][1]):
    for bt, v in zip(K["beats"], K["vel"]): put(kick, felt_kick(v), tb(bar) + bt * BEAT)
    if bar >= 12:
        for bt in K["ghostB"]: put(kick, felt_kick(K["ghostVel"]), tb(bar) + bt * BEAT)
    for bt in S["beats"]: put(snr, felt_snare(), tb(bar) + bt * BEAT)
kick = bw("low", K["lp"], kick, 8); snr = bw("low", S["lp"], bw("high", 120, snr, 2), 8)
drums = pan2(nm(kick), 0) * LV["kick"] + pan2(nm(snr), 0) * LV["snare"]
drums = drums + Dr["verbMix"] * verb(bw("high", 250, drums, 2), Dr["verbRt"], 81, damp=5000)

# ================= sub bass on roots, mono
Ba = R["bass"]; bass = np.zeros(N)
for a, b, c in HARM:
    if not (Ba["bars"][0] <= a < Ba["bars"][1]): continue
    L_ = tb(b) - tb(a); n = int(L_ * SR); tt = np.arange(n) / SR; f = hz(ROOT[c] + 12 if ROOT[c] < 33 else ROOT[c])
    y = np.sin(2 * np.pi * f * tt) + Ba["h2"] * np.sin(4 * np.pi * f * tt)
    e = np.minimum(tt / Ba["atk"], 1) * np.clip((L_ - tt) / 0.12, 0, 1); put(bass, y * e, tb(a))
bass = bw("low", Ba["lp"], bass, 2)

# ================= stems + master
stems = {"pad": pad * LV["pad"] / (np.max(np.abs(pad)) + 1e-9), "lead": leadst * LV["lead"], "drums": drums, "bass": pan2(nm(bass), 0) * LV["bass"]}
mix = sum(stems.values()); Mm = R["master"]
mix = mix + Mm["verbMix"] * verb(mix, Mm["verbRt"], 91, damp=6000)
mix = eqa(mix, "highshelf", Mm["airHz"], 0.707, Mm["airDb"])
mix = np.tanh(Mm["drive"] * nm(mix)) / np.tanh(Mm["drive"])
Mn, Sd = ms(mix); body = slice(int(tb(4) * SR), int(tb(26) * SR))
if os.environ.get("STEMS"):
    def cscan(x):
        mc = x.mean(1) if x.ndim > 1 else x; h = bw("high", 4000, mc, 4); e3 = sm(np.abs(h), 3); e2 = sm(np.abs(h), 200)
        return sorted(set(round(i / SR + 0.5, 1) for i in np.where(e3[int(0.5 * SR):] > 2.5 * (e2[int(0.5 * SR):] + 1e-6))[0]))
    tot = sum(stems.values()); print("ALL", cscan(tot))
    def bands(x):
        m_ = x.mean(1); f_ = np.fft.rfftfreq(len(m_), 1 / SR); P_ = np.abs(np.fft.rfft(m_)) ** 2
        return [round(10 * np.log10(P_[(f_ >= c / 1.414) & (f_ < c * 1.414)].sum() + 1e-9)) for c in (63, 125, 250, 500, 1000, 2000, 4000, 8000)]
    for k_, x_ in stems.items(): print(k_, bands(x_))
    for k_, x_ in stems.items(): c_ = cscan(x_); print(k_, "rms body", round(db(x_[body]), 1), "clicks", len(c_), c_[:12])
    sys.exit()
mix = sg.sosfiltfilt(sg.butter(2, 22, "high", fs=SR, output="sos"), mix, axis=0)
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
res["checks"] = {"side_below_120Hz_db": round(db(bw("low", 120, side, 4)) - db(bw("low", 120, midc, 4)), 1), "click_scan_times_s": clicks[:30], "click_scan_n": len(clicks),
  "section_lufs": [round(meter.integrated_loudness(sec(a, b)), 1) for a, b in blocks], "section_centroid_hz": [round(c) for c in cents],
  "centroid_span_oct": round(float(np.log2(max(cents) / min(cents))), 2), "info": counts}
json.dump(res, open(OUT + ".stats.json", "w"), indent=1, default=float)
print(json.dumps({"score": res["score"], "pass": res["pass"], "lufs": res["lufs"], "tp": res["extra"].get("true_peak_dbtp"), "gates": res["gates"],
                  "subs": {k: round(v, 3) for k, v in res["subs"].items()}, "vals": {k: (round(v, 3) if isinstance(v, float) else v) for k, v in res["values"].items()},
                  "gr": round(gr_max, 2), "len": res["lengthSec"], "drumsIn": res["drumsInSec"], "checks": res["checks"]}, default=float))
