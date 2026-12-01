#!/usr/bin/env python3
"""Daily 3-skill test 2026-12-01 "Home Base" (A minor, 88 BPM): steady home-base tonic figure + expand-and-return piano excursions in one key with a
late echo copy (TfBMKlJV96U) + punchy bass: filter-env punch, HP'd just-audible parallel clip, kick-keyed 79 Hz dip, saturated top with short verb,
fixed in-key ring-mod 165/220 Hz (W7EK9Y7io88) + band exciter ~3 kHz -> slight drive -> ~8 kHz harmonics, swept to just-before-grit (u76m19NKFmA).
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
# ================= HOME BASE (TfBMKlJV96U s1/s4): 2-voice tonic figure, identical every bar, timbre-only motion, dry
H = R["home"]
def hnote(m):
    Ln = int(1.2 * SR); tt = np.arange(Ln) / SR; ph = (hz(m) * tt) % 1
    y = np.sin(2 * np.pi * ph) + 0.35 * tri((2 * ph) % 1) + 0.18 * saw(ph, np.full(Ln, hz(m)))
    return fade(y * np.minimum(tt / 0.006, 1) * np.exp(-tt / H["dec"]), 60)
hv = [hnote(m) for m in H["notes"]]; home = np.zeros(N); hbar = None
for bb in range(NB):
    for k, v in enumerate(H["pattern"]): put(home, hv[v], tb(bb) + k * BT / 2, 0.9 if k % 2 == 0 else 0.75); events += 1
fc_h = H["lpLo"] * (H["lpHi"] / H["lpLo"]) ** (0.5 - 0.5 * np.cos(2 * np.pi * H["timbreHz"] * t))   # slow deterministic filter sweep = timbre motion only
home = dsp.svf(C(home), C(fc_h), 0.8, 0, SR)
counts["home_lp_range"] = [int(fc_h.min()), int(fc_h.max())]
homeS = np.stack([home, dly(home, 0.0)], 1) * np.array([1.0, 0.92])
# ================= PIANO excursions (s2/s3/s5/s6)
Pn = R["piano"]
def pnote(m, vel):
    Ln = int(4.5 * SR); tt = np.arange(Ln) / SR; f0 = hz(m); y = np.zeros(Ln)
    for k in Pn["partials"]:
        fk = f0 * k * np.sqrt(1 + 0.0004 * k * k)
        if fk > 16000: break
        y += np.sin(2 * np.pi * fk * tt + 0.3 * k) * np.minimum(tt / (Pn.get("atkS", 0.004) * (1 + Pn.get("hiAtk", 0) * k)), 1) * k ** -Pn.get("rolloff", 1.1) * np.exp(-tt * k ** Pn.get("hiDecPow", 0.7) / Pn["decS"])
    y *= np.minimum(tt / Pn.get("atkS", 0.004), 1) * vel; return fade(y, 300)
pL = np.zeros(N); pR = np.zeros(N)
for b0, b1, n_, tones, root, v in R["chords"]:
    for bb in range(b0, b1):
        for q in Pn["strikes"]:
            for j, m in enumerate(tones):
                y = pnote(m, 0.85 if q else 1.0); p_ = -0.4 + 0.8 * j / 3; s0 = tb(bb) + q * BT + 0.012 * j
                put(pL, y * np.cos((p_ + 1) * np.pi / 4), s0); put(pR, y * np.sin((p_ + 1) * np.pi / 4), s0); events += 1
piano = np.stack([pL, pR], 1) * gate([[4, 28]], 600)[:, None]          # intro + outro = home only (s6)
echo = dly(piano, Pn["echo16"] * BT / 4)                                   # s5 slightly-late fixed-offset echo copy, processed, under the dry
echo = bw("low", Pn["echoLp"], echo, 2); echo = echo[:, ::-1] * 0.6 + 0.4 * nm(verb(C(echo), Pn["echoVerb"], 13, 7000.0, 2.0)) * np.max(np.abs(echo))
pianoBus = piano + Pn["echoGain"] * echo
pianoBus = pianoBus + 0.25 * nm(verb(C(pianoBus), 2.8, 17, 8000.0, 2.0)) * np.max(np.abs(pianoBus))
# soft pad bed under the chords (ours, holds the intro so only pad + home before the drums)
Pd = R["pad"]; pad = np.zeros((N, 2))
for b0, b1, n_, tones, root, v in R["chords"]:
    s0 = tb(b0); held = tb(b1) - s0; i0 = int(s0 * SR); i1 = min(int((tb(b1) + Pd["rel"]) * SR), N); n = i1 - i0; tt = np.arange(n) / SR
    env = np.minimum(tt / Pd["atk"], 1) * np.where(tt < held, 1, np.exp(-(tt - held) / (Pd["rel"] / 3)))
    for j, m in enumerate(tones):
        for c, ch in ((-Pd["detuneC"], 0), (Pd["detuneC"], 1)):
            f = hz(m) * 2 ** (c / 1200); ph = (0.21 * j + 0.5 * ch + np.cumsum(np.full(n, f / SR))) % 1
            pad[i0:i1, ch] += saw(ph, np.full(n, f)) * env * 0.25
pad = bw("low", Pd["lp"], bw("high", 150, pad, 2), 2); pad = nm(pad + 0.6 * nm(verb(C(pad), 4.0, 19, 7000.0, 2.2)) * np.max(np.abs(pad)))
# ================= EXCITER (u76m19NKFmA) on the melodic bus (piano+echo+pad+home)
padG = 1 + R["pad"].get("homeOnlyBoost", 0) * (1 - gate([[4, 28]], 3000))   # pad carries the home-only intro/outro (s6)
pad = pad * padG[:, None]
X = R["exciter"]; bus = pianoBus * LV["piano"] + pad * LV["pad"] + homeS * LV["home"]
def excite(x, fc):
    band = sg.sosfiltfilt(sg.butter(2, fc, "high", fs=SR, output="sos"), x, axis=0)                                            # s1 isolate band (HP 12 dB/oct)
    env = 1.4 * sm(np.abs(band).max(1), 30)[:, None] + 1e-7; d = 10 ** (X["driveDb"] / 20)   # level-follow so the drive is the same 'slight' amount on quiet notes
    e = np.tanh(d * band / env) * env / d                                      # s2 slight drive (tanh) -> new upper harmonics
    e = sg.sosfiltfilt(sg.butter(2, X["hp2"], "high", fs=SR, output="sos"), e, axis=0)   # zero-phase so the blend adds, never cancels      # s2 keep only the new overtones above ~5 kHz
    return e
def bandE(x, lo, hi):
    f, P = sg.welch(x.mean(1), SR, nperseg=8192); return 10 * np.log10(P[(f >= lo) & (f < hi)].sum() + 1e-20)
def grit(x):
    h = np.abs(bw("high", 8000, x.mean(1), 4)); return int(np.sum(h > 8 * (sm(h, 50) + 1e-9)))
seg = bus[int(tb(16) * SR):int(tb(22) * SR)]; g0 = 10 ** (X["blendDb"] / 20); sweep = []
gd = grit(seg)
for fc in X["bands"]:                                                         # s4/s5 sweep frequency (exaggerated amount first, then blend)
    ex = excite(seg, fc); y = seg + g0 * ex; yx = seg + 0.5 * ex
    sweep.append({"hz": fc, "rise_6_10k_db": round(bandE(y, 6000, 10000) - bandE(seg, 6000, 10000), 2), "chg_200_2k_db": round(bandE(y, 200, 2000) - bandE(seg, 200, 2000), 2),
                  "grit": grit(y), "grit_exaggerated": grit(yx)})
ok = [s for s in sweep if s["rise_6_10k_db"] >= X.get("minRise", 1.5) and s["grit"] <= gd + X.get("gritTol", 5)]
pick = (min(ok, key=lambda s: s["hz"]) if ok else max(sweep, key=lambda s: s["rise_6_10k_db"]))
counts["exciter_sweep"] = sweep; counts["exciter_pick_hz"] = pick["hz"]; counts["exciter_dry_grit"] = gd
exc = excite(bus, pick["hz"]); bus = bus + g0 * exc
# ================= KICK
K = R["kick"]; Lk = int(0.45 * SR); tk = np.arange(Lk) / SR
fk = hz(K["rootMidi"]) * 2 ** (K["pitchSt"] * np.exp(-tk / K["tau"]) / 12)
k1 = nm(fade(np.sin(2 * np.pi * np.cumsum(fk) / SR) * np.exp(-tk / K["dec"]) * np.minimum(tk / 0.0015, 1), 30))
kick = np.zeros(N)
for bb in range(*K["bars"]):
    for q in ((0, 1, 2, 3) if bb >= K["four"] else (0, 2)): put(kick, k1, tb(bb) + q * BT, 1.0 if q in (0, 2) else 0.85); events += 1
kenv = sm(sm(np.abs(kick), 2), 60); kenv /= kenv.max() + 1e-9                # s6 envelope follower on the kick
# ================= PUNCHY BASS (W7EK9Y7io88)
B = R["bass"]; bsrc = np.zeros(N); fcb = np.full(N, float(B["lp"])); fsub = np.zeros(N)
for b0, b1, n_, tones, root, v in R["chords"]:
    for bb in range(max(b0, B["bars"][0]), min(b1, B["bars"][1])):
        for q, ln in zip(B["hits"], B["len"]):
            s0 = tb(bb) + q * BT; Ln = int(ln * BT * SR); tt = np.arange(Ln) / SR; f = hz(root); ph = (f * tt) % 1
            y = np.sin(2 * np.pi * ph) + B["triMix"] * tri(ph)                    # s1 sine + triangle harmonics
            put(bsrc, fade(y * np.minimum(tt / 0.004, 1), 30), s0)
            i0 = int(s0 * SR); L_ = min(Ln, N - i0)                               # s2 filter-env punch: fast peak on cutoff per note
            fcb[i0:i0 + L_] = np.maximum(fcb[i0:i0 + L_], B["lp"] + (B["punchHz"] - B["lp"]) * np.exp(-tt[:L_] / (B["punchMs"] / 1000)))
bass = dsp.svf(C(bsrc), C(fcb), 0.9, 0, SR) * gate([B["bars"]], 40)
low = bw("low", B["parLp"], bass, 4)                                          # s4/s8 clean lows (LP at the split)
bp = dsp.svf(C(low), C(np.full(N, float(B["dipHz"]))), B["dipQ"], 1, SR)       # s7 one EQ band at the kick fundamental centre
lowD = low - B["dipDepth"] * kenv * bp                                        #     gain driven by the kick follower (dip only on hits)
d = 10 ** (B["parDriveDb"] / 20); top = np.clip(d * nm(bass), -1, 1)           # s3/s9 parallel copy, hard clip BEFORE the band EQ
top = bw("high", B["parHp"], top, 4)                                          # s4 HP all lows from the copy
car = np.zeros(N)
for a, b, f in B["ring"]: car[int(tb(a) * SR):int(tb(b) * SR)] = f              # s11/s12 fixed in-key ring-mod note, switch only at a section boundary
top = top * (1 - B["ringMix"]) + top * np.sin(2 * np.pi * np.cumsum(car) / SR) * B["ringMix"]
if B.get("bNotch"):                                                           # s13 B-section contrast: fixed notch + LP
    Bn = B["bNotch"]; alt = bw("low", Bn["lp"], dsp.svf(C(top), C(np.full(N, float(Bn["hz"]))), 1.0, 3, SR), 2); gB = gate([Bn["bars"]], 200); top = top * (1 - gB) + alt * gB
topS = pan2(top, 0); topS = topS * (1 - B["topVerbMix"]) + B["topVerbMix"] * nm(verb(C(topS), B["topVerbRt"], 29, 6000.0, 1.2)) * np.max(np.abs(topS))  # s9 short verb top only
# verification: parallel layer below its HP, dip depth during hits, outside-band change
hit = kenv > 0.5; oth = ~hit & (gate([B["bars"]], 40) > 0.9)
bpD = dsp.svf(C(lowD), C(np.full(N, float(B["dipHz"]))), B["dipQ"], 1, SR); bp0 = dsp.svf(C(low), C(np.full(N, float(B["dipHz"]))), B["dipQ"], 1, SR)
counts["dip_band_db_on_hits"] = round(db(bpD[hit]) - db(bp0[hit]), 2)
outb = lambda x: bw("high", 150, x, 4)
counts["dip_outside_band_change_db"] = round(db(outb(lowD)[hit]) - db(outb(low)[hit]), 2)
counts["ring_hz"] = B["ring"]
# ================= MIX
mix = bus.copy()
mix += pan2(lowD * LV["bassLow"] + kick * LV["kick"], 0) / np.sqrt(2)
mix += topS * LV["bassTop"] / np.sqrt(2)
counts["par_top_vs_clean_db"] = round(db(top * LV["bassTop"]) - db(lowD * LV["bassLow"]), 1)
def obands(x):
    x = x.mean(1) if x.ndim > 1 else x; f, Pw = sg.welch(x, SR, nperseg=8192)
    return [round(10 * np.log10(Pw[(f >= c / 1.414) & (f < c * 1.414)].sum() + 1e-20), 1) for c in (63, 125, 250, 500, 1000, 2000, 4000, 8000)]
if os.environ.get("STEMS"):
    for nm_, x_ in (("piano", pianoBus * LV["piano"]), ("pad", pad * LV["pad"]), ("home", homeS * LV["home"]), ("exc", g0 * exc), ("low", lowD * LV["bassLow"]), ("top", topS * LV["bassTop"]), ("kick", kick * LV["kick"])): x1 = x_.mean(1) if x_.ndim > 1 else x_; h3 = sm(np.abs(bw("high", 4000, x1, 4)), 3); h2 = sm(np.abs(bw("high", 4000, x1, 4)), 200); print(nm_, obands(x_), "clickscan", int(np.sum(np.diff((h3 > 2.5 * (h2 + 1e-6)).astype(int)) == 1)))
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
