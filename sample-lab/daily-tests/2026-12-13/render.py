#!/usr/bin/env python3
"""Daily 3-skill test 2026-12-13 (D minor, 92 BPM, 4/4, 28 bars). rK0pEiBYfq8 modal pad; GcZILAUGEyU ping-pong/dual delay; vLwPvaG1_xo trailer percussion.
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

@njit(cache=True)
def modal_bank(exc, sr, f0, amps, bw, warp, pin):
    """String-profile modal resonator bank: partial k at f0*(k+1)^(1+warp) for k>=pin (partials 1..pin pinned)."""
    n = exc.shape[0]; K = amps.shape[0]; y = np.zeros(n)
    s1 = np.zeros(K); s2 = np.zeros(K); a1 = np.zeros(K); a2 = np.zeros(K); g = np.zeros(K)
    r = np.exp(-np.pi * bw / sr)
    for i in range(n):
        if i % 32 == 0:
            for k in range(K):
                h = k + 1.0
                f = f0 * h if k < pin else f0 * h ** (1.0 + warp[i])
                if f > 0.45 * sr: f = 0.45 * sr; 
                a1[k] = 2 * r * np.cos(2 * np.pi * f / sr); a2[k] = -r * r
                g[k] = (1 - r) * amps[k] * (2 * np.pi * f / sr) ** 0.0
        v = exc[i]; acc = 0.0
        for k in range(K):
            o = g[k] * v + a1[k] * s1[k] + a2[k] * s2[k]; s2[k] = s1[k]; s1[k] = o; acc += o
        y[i] = acc
    return y

# ================= rK0p evolving modal pad (alone in intro, throughout)
Mo = R["modal"]; Bd = R["bed"]; pad = np.zeros((N, 2)); bed = np.zeros((N, 2))
for ci, (a, b, c) in enumerate(HARM):
    L_ = min(tb(b) - tb(a) + Mo["rel"], T - tb(a)); n = int(L_ * SR); tt = np.arange(n) / SR
    env = np.minimum(tt / (Mo["atk"] if a == 0 else 0.8), 1) ** (0.5 if a == 0 else 1.5) * np.clip((L_ - tt) / Mo["rel"], 0, 1) ** 1.5
    fric = bw("low", Mo["frictionLp"], dsp.noise(n, Mo.get("frictionColor", "pink"), rng), 2) * env
    imp = np.zeros(n); k_ = int(0.006 * SR); imp[:k_] = np.hanning(k_) * Mo["collision"] * rng.standard_normal(k_) if a > 0 else 0
    exc = nm(fric) + imp
    for vi, m in enumerate(V[c]):
        bright = Mo["brightBase"] + (60 - m) * Mo["brightPerSemi"]; lvl = 2 ** ((m - 60) / 12 * Mo["levelPerOct"])
        amps = np.array([(k + 1) ** -bright for k in range(max(2, min(Mo["partials"], int(Mo["topHz"] / hz(m)))))])
        rate = Mo["warpRate"] + vi * Mo["voiceRateOffset"]
        warp = Mo["warpDepth"] * np.sin(2 * np.pi * rate * (tt + tb(a)) + vi * 1.3)
        for ch, dc in ((0, 0.0), (1, Mo["detuneCentsR"])):
            y = modal_bank(C(exc), SR, hz(m) * 2 ** (dc / 1200), amps, Mo["ringBwHz"], C(warp), Mo["pin"])
            buf = np.zeros((n, 2)); buf[:, ch] = y * lvl; put(pad, buf, tb(a))
        # partial-limited additive bed, partial count opened by an envelope
        Kt = Bd["kStart"] + (Bd["kEnd"] - Bd["kStart"]) * np.clip(tt / Bd["openSec"], 0, 1); yb = np.zeros(n)
        for k in range(1, Bd["kEnd"] + 1):
            if hz(m) * k > 6000: break
            yb += np.clip(Kt - k + 1, 0, 1) * np.sin(2 * np.pi * hz(m) * k * tt + k) / k
        put(bed, pan2(yb * env * lvl, (vi - 1.5) * 0.3), tb(a))
counts["modalVoices"] = sum(len(V[c]) for _, _, c in HARM)
pad = nm(pad) + Bd["level"] * nm(bed)
Cb = R["comb"]; dsamp = np.full(N, SR / Cb["hz"])
pad = np.stack([dsp.comb_ff_fb(C(pad[:, ch]), dsamp, Cb["fb"], Cb["mix"]) for ch in (0, 1)], 1)
pad = bw("high", R["padHp"], bw("low", R["masterLp"], pad, 2), 2)
pad = peq(pad, *R["padMidCut"])
Sh = R["shimmer"]; shw = dsp.pitch_shift_delay(C(pad.mean(1)), SR, float(Sh["semis"]), Sh["delay"], Sh["fb"], Sh["hp"], Sh["lp"], Sh["win"])
pad = pad + Sh["mix"] * nm(np.stack([shw, shw], 1)) * np.max(np.abs(pad))
pad = pad + R["padVerb"]["mix"] * verb(pad, R["padVerb"]["rt"], 11, damp=6000)
pad = np.tanh(1.2 * nm(pad)) / np.tanh(1.2)   # light leveller

# ================= melody: soft struck modal tone, fixed pitch
Me = R["melody"]; mel = np.zeros(N); nmel = 0
for a, b, c in HARM:
    if not (Me["bars"][0] <= a < Me["bars"][1]): continue
    for bt, m, du in R["motif"][c]:
        L_ = du * BEAT + 1.5; n = int(L_ * SR); tt = np.arange(n) / SR
        exc = bw("high", 200, rng.standard_normal(n), 2) * env_ad(n, Me["atk"], 0.03)   # soft-onset noise strike (broadband, no DC thump)
        K = max(1, min(Me["partials"], int(Me["topHz"] / hz(m))))
        amps = np.array([(k + 1) ** -Me["rolloff"] for k in range(K)])
        y = modal_bank(C(exc), SR, hz(m), amps, Me["ringBwHz"], np.zeros(n), 99)
        y *= np.clip((du * BEAT + 0.8 - tt) / 0.8, 0, 1)
        put(mel, fade(y), tb(a) + bt * BEAT); nmel += 1
counts["melodyNotes"] = nmel
mel = nm(bw("high", 150, mel, 2)); melst = pan2(mel, Me["pan"])

# ================= GcZI stereo delay motion on the melody send
Dl = R["delay"]; send_amt = Dl["sendBase"] + (Dl["sendThrow"] - Dl["sendBase"]) * tri_ranges(Dl["throwBars"])
s_pp = mel * send_amt * tri_ranges(Dl["pp"]["bars"]); s_du = mel * send_amt * tri_ranges(Dl["dual"]["bars"])
P = Dl["pp"]; l1, r1 = dsp.stereo_delay(C(s_pp), C(s_pp), SR, P["tl"], P["tr"], 0.0, 0.0, P["fbBounce"], P["fbReturn"], 1, P["hp"], P["lp"], P["sat"], P["mod"], 0.0)
Q = Dl["dual"]; l2, r2 = dsp.stereo_delay(C(s_du), C(s_du), SR, Q["tl"], Q["tr"], Q["fb_ll"], Q["fb_rr"], Q["fb_lr"], Q["fb_rl"], 0, Q["hp"], Q["lp"], Q["sat"], Q["mod"], 0.0)
dret = np.stack([l1 + l2, r1 + r2], 1)

# ================= vLwP trailer percussion role stack
Dr = R["drums"]; drv = np.zeros(N); woodL = np.zeros(N); woodR = np.zeros(N); big = np.zeros(N)
def taiko(vel, d):
    n = int(0.9 * SR); tt = np.arange(n) / SR; f = d["fEnd"] + (d["f0"] - d["fEnd"]) * np.exp(-tt / d["drop"])
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(n, d["atkMs"] / 1000, d["dec"])
    nz = bw("low", d["noiseBp"][1], bw("high", d["noiseBp"][0], rng.standard_normal(n), 2), 2) * env_ad(n, d["atkMs"] / 1000, d["noiseDec"])
    return fade(vel * (body + 0.5 * nz / (np.max(np.abs(nz)) + 1e-9)))
def woody(hz_, d, vel):
    n = int(0.4 * SR); exc = np.zeros(n); k_ = int(d["atkMs"] / 1000 * SR); exc[:k_] = np.sin(np.linspace(0, np.pi, k_)) ** 2
    exc += 0.3 * bw("low", 2500, rng.standard_normal(n), 2) * env_ad(n, d["atkMs"] / 1000, 0.012)
    y = modal_bank(C(exc), SR, hz_, np.array([1.0, 0.35, 0.15]), 1 / (np.pi * d["dec"]), np.zeros(n), 99) * vel
    return fade(bw("low", 3000, y, 2))
def boom(d):
    n = int(2.0 * SR); tt = np.arange(n) / SR; f = d["fEnd"] + (d["f0"] - d["fEnd"]) * np.exp(-tt / 0.08)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(n, 0.006, d["dec"])
    y += 0.4 * bw("low", 1500, bw("high", 150, rng.standard_normal(n), 2), 2) * env_ad(n, 0.006, 0.12)
    return fade(y)
for bar in range(Dr["bars"][0], Dr["bars"][1]):
    secB = 12 <= bar < 20
    for bt, vel in zip(Dr["driver"]["beats"], Dr["driver"]["vel"]): put(drv, taiko(vel, Dr["driver"]), tb(bar) + bt * BEAT)
    for bt in Dr["woodL"]["beats"]: put(woodL, woody(Dr["woodL"]["hz"], Dr["woodL"], 0.8), tb(bar) + bt * BEAT)
    for bt in (Dr["woodR"]["beatsB"] if secB or bar >= 20 else Dr["woodR"]["beats"]): put(woodR, woody(Dr["woodR"]["hz"], Dr["woodR"], 0.7), tb(bar) + bt * BEAT)
    if (bar - Dr["bars"][0]) % Dr["bigHit"]["every"] == 0:
        put(big, boom(Dr["bigHit"]), tb(bar))
        k_ = int(Dr["bigHit"]["preSwell"] * SR); sw = bw("low", 2000, bw("high", 200, rng.standard_normal(k_), 2), 2) * np.linspace(0, 1, k_) ** 3
        put(big, 0.25 * sw / (np.max(np.abs(sw)) + 1e-9), tb(bar) - Dr["bigHit"]["preSwell"])
dd = Dr["driver"]; drv = bw("high", dd["hp"], drv, 2); drv = dsp.eq(drv, "lowshelf", 120, 0.707, dd["lowShelfDb"]); drv = dsp.eq(drv, "highshelf", dd["hiShelfHz"], 0.707, dd["hiShelfDb"])
drv = bw("low", dd["drumLp"], drv, 8); woodL = bw("low", dd["drumLp"], woodL, 8); woodR = bw("low", dd["drumLp"], woodR, 8); big = bw("low", dd["drumLp"], big, 8)
drums = pan2(nm(drv), 0) * LV["driver"] + (pan2(woodL, Dr["woodL"]["pan"]) + pan2(woodR, Dr["woodR"]["pan"])) * LV["wood"] / (max(np.max(np.abs(woodL)), np.max(np.abs(woodR))) + 1e-9) + pan2(nm(big), 0) * LV["bigHit"]
drums = drums + Dr["verbMix"] * verb(bw("high", 200, drums, 2), Dr["verbRt"], 81, damp=5000)
# cymbal-like swells: reversed noise, LP opening, hard-compressed/distorted, tuned deeper
Sw = R["swells"]; sws = np.zeros((N, 2))
for eb in Sw["endBars"]:
    n = int(Sw["lenSec"] * SR); tt = np.arange(n) / SR; x = rng.standard_normal((n, 2)); y = np.zeros((n, 2))
    fc = Sw["lpStart"] * (Sw["lpEnd"] / Sw["lpStart"]) ** (tt / tt[-1])
    for ch in (0, 1): y[:, ch] = dsp.svf(C(x[:, ch]), C(fc), 0.9, 0, SR)
    y = y * (tt / tt[-1])[:, None] ** 2; y = np.tanh(Sw["drive"] * nm(y)); y[-int(0.03 * SR):] *= np.linspace(1, 0, int(0.03 * SR))[:, None]
    put(sws, bw("high", 150, y, 2), tb(eb) - Sw["lenSec"])
# 12-beat riser: filtered noise, lows rolled off, highs boosted, no LFO
Ri = R["riser"]; n = int(Ri["beats"] * BEAT * SR); tt = np.arange(n) / SR
fc = Ri["bpStart"] * (Ri["bpEnd"] / Ri["bpStart"]) ** (tt / tt[-1]); x = rng.standard_normal((n, 2)); rz = np.zeros((n, 2))
for ch in (0, 1): rz[:, ch] = dsp.svf(C(x[:, ch]), C(fc), 2.0, 1, SR)
rz = eqa(bw("high", Ri["hp"], rz, 2), "highshelf", 4000, 0.707, Ri["hiShelfDb"]) * (tt / tt[-1])[:, None] ** 2
rz[-int(0.05 * SR):] *= np.linspace(1, 0, int(0.05 * SR))[:, None]; riser = np.zeros((N, 2)); put(riser, rz, tb(Ri["startBar"]))
# sub bass: roots, mono (bass owns the lows the driver gave up)
Ba = R["bass"]; bass = np.zeros(N)
for a, b, c in HARM:
    if not (Ba["bars"][0] <= a < Ba["bars"][1]): continue
    L_ = tb(b) - tb(a); n = int(L_ * SR); tt = np.arange(n) / SR; f = hz(ROOT[c])
    y = np.sin(2 * np.pi * f * tt) + Ba["sawLevel"] * saw((tt * f) % 1, f)
    e = np.minimum(tt / Ba["atk"], 1) * np.clip((L_ - tt) / 0.1, 0, 1); put(bass, y * e, tb(a))
bass = bw("low", Ba["lp"], bass, 2)

# ================= stems + master
stems = {"pad": pad * LV["pad"], "melody": melst * LV["melody"], "delay": dret * LV["melody"] * LV["delay"], "drums": drums,
         "swell": nm(sws) * LV["swell"], "riser": nm(riser) * LV["riser"], "bass": pan2(nm(bass), 0) * LV["bass"]}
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
