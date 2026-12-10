#!/usr/bin/env python3
"""Daily 3-skill test 2026-12-10 "Upbeat Lantern" (E minor, 80 BPM, 26 bars):
N3L7UeMk4sk epic cinematic percussion by register, zrWA9rglG24 huge-but-tight bass, spaqBr-cCFw mono-compatible wide mix.
usage: render.py recipe.json out.wav"""
import sys, os, json, numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy import signal as sg
from scipy.signal import lfilter
LAB = os.environ.get("LAB", "/workspace/skill-library/sample-lab"); sys.path.insert(0, LAB + "/engine")
import dsp, metrics
SR = 48000
R = json.load(open(sys.argv[1])); OUT = sys.argv[2]
NB = R["bars"]; BPM = R["bpm"]; hz = lambda m: 440 * 2 ** ((m - 69) / 12); C = np.ascontiguousarray
BEAT = 60.0 / BPM; BAR = 4 * BEAT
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
def verb(x, rt, seed, damp=9000.0, size=1.8, mod=0.0, diff=0.75, pre=0.02):
    l, r = dsp.fdn_reverb(C(x[:, 0]), C(x[:, 1]), SR, float(rt), size, damp, pre, mod, diff, 0.0, seed); return np.stack([l, r], 1)
db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
def peq(x, f, gdb, q): return dsp.eq(x, "peak", f, q, gdb)
def osc_fixed(m, n, det=0.0, ph0=0.0):
    f = hz(m) * 2 ** (det / 12); ph = (ph0 + np.arange(n) * f / SR) % 1; return saw(ph, f)
def win(in_, out_):
    g = np.zeros(N); a0, a1 = tb(in_[0]), tb(in_[1]); b0, b1 = tb(out_[0]), tb(out_[1])
    up = np.clip((t - a0) / max(a1 - a0, 1e-3), 0, 1); dn = np.clip((t - b0) / max(b1 - b0, 1e-3), 0, 1)
    g = 0.5 - 0.5 * np.cos(np.pi * up); g *= 0.5 + 0.5 * np.cos(np.pi * dn); return g
def ms(x): return 0.5 * (x[:, 0] + x[:, 1]), 0.5 * (x[:, 0] - x[:, 1])
counts = {}; rng = np.random.default_rng(R["seed"])
HARM = R["harm"]
def in_ranges(bar, ranges): return any(a <= bar < b for a, b in ranges)

# ================= pad (intro carrier, from t=0; not a tested skill)
P = R["pad"]; pad = np.zeros((N, 2)); ov = P["overlapSec"]
for a, b, n_ in HARM:
    tones = P["tones"][n_]; L_ = min(tb(b) - tb(a) + ov, T - tb(a)); n = int(L_ * SR); seg = np.zeros((n, 2))
    for m in tones:
        for v in range(P["voices"]):
            det = (v - (P["voices"] - 1) / 2) * P["detune"]; y = osc_fixed(m, n, det, v * 0.37)
            p = ((v / max(P["voices"] - 1, 1)) * 2 - 1) * 0.5; seg += pan2(y, p) / (P["voices"] * len(tones))
    ctr = sum(osc_fixed(m, n) for m in tones) / len(tones)
    seg += P["centreMix"] * pan2(ctr, 0.0) / np.sqrt(2)
    tt = np.arange(n) / SR; atk = 0.3 if a == 0 else 0.9
    env = np.minimum(tt / atk, 1) * np.clip((L_ - tt) / ov, 0, 1) ** 1.5
    put(pad, seg * env[:, None], tb(a))
pad = bw("high", P["hp"], bw("low", P["lp"], pad))
pad_rev = verb(pad, P["verbRt"], 21, damp=6000)
op = np.clip(t / tb(P["openBars"]), 0, 1); pad = bw("low", 800, pad) * (1 - op)[:, None] + pad * op[:, None]

# ================= melody (steady pitch, soft tone) - in the space section and B
Mo = R["melody"]; mel = np.zeros(N)
def mel_tone(m, beats):
    dur = beats * BEAT; n = int((dur + 1.2) * SR); tt = np.arange(n) / SR; f = hz(m)
    y = 0.6 * np.sin(2 * np.pi * f * tt) + 0.22 * np.sin(4 * np.pi * f * tt) + 0.08 * np.sin(6 * np.pi * f * tt)
    rel = np.clip((dur + 0.9 - tt) / 0.9, 0, 1) ** 2
    env = np.sin(np.minimum(tt / Mo["atk"], 1) * np.pi / 2) ** 2 * (0.45 + 0.55 * np.exp(-tt / Mo["dec"])) * rel
    return bw("low", Mo["lp"], y) * env
for bar, bt, m, d in Mo["notes"]:
    put(mel, mel_tone(m, d), tb(bar) + bt * BEAT)
mel = pan2(mel, 0.0)

# ================= SKILL 1 (N3L7UeMk4sk): percussion written by register, each part on its own
PC = R["perc"]; HUM = PC["humanizeMs"] / 1000
def hum(): return float(rng.uniform(-HUM, HUM))
def atk_env(n, atk_ms, dec):
    tt = np.arange(n) / SR; return np.sin(np.minimum(tt / (atk_ms / 1000), 1) * np.pi / 2) ** 2 * np.exp(-tt / dec)
def low_kick(K, vel):
    n = int(0.9 * SR); tt = np.arange(n) / SR
    f = K["fEnd"] + (K["fStart"] - K["fEnd"]) * np.exp(-tt / K["pdec"]); ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) * atk_env(n, K["atkMs"], K["adec"])
    y = y + 0.25 * np.tanh(2.0 * y)                      # aggressive: mild saturation for harmonics
    return fade(bw("low", K["lp"], y), 30) * (vel / 127) ** 1.3
def sub_hit(S, vel):
    n = int(1.4 * SR); y = np.sin(2 * np.pi * S["f"] * np.arange(n) / SR) * atk_env(n, S["atkMs"], S["dec"])
    # track delay for a slow-attack hit: sign not stated in source; negative (advance) so the loudest point lands on the beat
    return fade(y, 40) * (vel / 127) ** 1.3 * 10 ** (S["levelDb"] / 20)
def tom_hit(f0, dec, atk_ms, vel):
    n = int((dec * 1.6 + 0.1) * SR); tt = np.arange(n) / SR
    f = f0 * (1 + 0.35 * np.exp(-tt / 0.03)); ph = 2 * np.pi * np.cumsum(f) / SR
    y = (np.sin(ph) + 0.25 * np.sin(1.59 * ph)) * atk_env(n, atk_ms, dec / 3.2)
    return fade(y, 30) * (vel / 127) ** 1.3
def sticks_hit(H, vel):
    n = int(0.3 * SR); tt = np.arange(n) / SR
    y = (np.sin(2 * np.pi * H["f1"] * tt) + 0.6 * np.sin(2 * np.pi * H["f2"] * tt) * np.exp(-tt / 0.03)) * atk_env(n, H["atkMs"], H["dec"])
    return fade(bw("low", 4500, y), 20) * (vel / 127) ** 1.3
def darbuka_hit(D, vel):
    n = int(0.6 * SR); tt = np.arange(n) / SR
    y = (np.sin(2 * np.pi * D["f1"] * tt) + 0.45 * np.sin(2 * np.pi * D["f2"] * tt)) * atk_env(n, D["atkMs"], D["dec"])
    return fade(y, 20) * (vel / 127) ** 1.3

low = np.zeros((N, 2)); mid = np.zeros((N, 2)); high = np.zeros((N, 2)); darb = np.zeros((N, 2))
hitlog = {"low": [], "mid": [], "high": [], "darbuka": [], "upbeats": []}
LO = PC["low"]; MI = PC["mid"]; HI = PC["high"]; DA = PC["darbuka"]
for bar in range(NB):
    # low register: sparse accent on beat 1 = aggressive kick + almost-inaudible sub
    if in_ranges(bar, PC["active"]["low"]):
        for pb, bt, vel in LO["hits"]:
            if pb != bar % LO["period"]: continue
            s = tb(bar) + bt * BEAT + hum()
            put(low, pan2(low_kick(LO["kick"], vel), 0.0), s)
            put(low, pan2(sub_hit(LO["sub"], vel), 0.0), s + LO["sub"]["trackDelayMs"] / 1000)
            hitlog["low"].append(round(s, 3))
    p4 = bar % 4
    if in_ranges(bar, PC["active"]["mid"]):
        for pb, bt, vel, di in MI["hits"]:
            if pb != p4: continue
            d = MI["drums"][di]; s = tb(bar) + bt * BEAT + hum()
            put(mid, pan2(tom_hit(d["f0"], MI["dec"], MI["atkMs"], vel), d["pan"]), s); hitlog["mid"].append(round(s, 3))
    if in_ranges(bar, PC["active"]["high"]):
        for pb, bt, vel in HI["hits"]:
            if pb != p4: continue
            s = tb(bar) + bt * BEAT + hum()
            put(high, pan2(sticks_hit(HI, vel), HI["pan"]), s); hitlog["high"].append(round(s, 3))
    if in_ranges(bar, PC["active"]["darbuka"]):
        for pb, bt, vel in DA["hits"]:
            if pb != p4: continue
            s = tb(bar) + bt * BEAT + hum()
            put(darb, pan2(darbuka_hit(DA, vel), DA["pan"]), s); hitlog["darbuka"].append(round(s, 3))
# space section: main accents only = low beat-1 (already active) + sticks accent on beat 1
for bar in range(*PC["spaceBars"]):
    s = tb(bar) + hum(); put(high, pan2(sticks_hit(HI, 127), HI["pan"]), s); hitlog["high"].append(round(s, 3))
# full bar of upbeats into the accent at bar 15: eighths then triplets, rising velocity
UP = PC["upbeats"]; seq = UP["eighths"] + UP["triplets"]
for k, bt in enumerate(seq):
    vel = UP["velStart"] + (UP["velEnd"] - UP["velStart"]) * k / max(len(seq) - 1, 1)
    s = tb(UP["bar"]) + bt * BEAT + hum(); put(high, pan2(sticks_hit(HI, vel), HI["pan"]), s); hitlog["upbeats"].append(round(s, 3))
counts["percHits"] = {k: len(v) for k, v in hitlog.items()}

# ================= SKILL 2 (zrWA9rglG24): bass bus - max low boost near 40 Hz fundamental, HP ~40, small 240 Hz cut, 4:1 comp
B = R["bass"]; bass = np.zeros(N)
for a, b, n_ in HARM:
    r_ = B["roots"][n_]; s0 = tb(a); L_ = tb(b) - s0 + B["overlapSec"]; n = int(L_ * SR); tt = np.arange(n) / SR; f = hz(r_)
    sub = np.sin(2 * np.pi * f * tt) * B["subLevel"]
    midl = bw("low", B["midLp"], osc_fixed(r_ + 12, n) * 0.5 + 0.5 * saw((np.arange(n) * f * 2 ** (4 / 1200) / SR) % 1, f)) * B["midLevel"]
    env = np.minimum(tt / B["noteAtk"], 1) * np.clip((L_ - tt) / B["overlapSec"], 0, 1)
    put(bass, (sub + midl) * env, s0)
bass_raw = bass.copy(); stages = {"raw": bass_raw.copy()}
bass = peq(bass, B["boostF"], B["boostDb"], B["boostQ"])          # EQ 1: boost near fundamental
stages["boost"] = bass.copy()
bass = bw("high", B["hp"], bass, 2); bass = bw("low", B["lp"], bass, 2)   # EQ 2: HP ~40 Hz, LP top
stages["hp_lp"] = bass.copy()
bass = peq(bass, B["cutF"], B["cutDb"], B["cutQ"])                 # low-mid cut
stages["cut240"] = bass.copy()
Cp = B["comp"]
lv_db = 20 * np.log10(sm(np.abs(bass), 30) + 1e-9); act0 = slice(int(tb(B["in"]) * SR), int(tb(B["out"][0]) * SR))
Cp = dict(Cp); Cp["threshDb"] = float(np.percentile(lv_db[act0], Cp.get("threshPct", 70))) + Cp.get("threshOffsetDb", 0.0)
g = dsp.env_follow_gain(C(np.abs(bass)), SR, Cp["threshDb"], Cp["ratio"], Cp["attMs"] / 1000, Cp["relMs"] / 1000)
bass = bass * g; stages["comp"] = bass.copy()
# loudness-matched A/B: compare band energies processed vs raw over the bass-active region
act = slice(int(tb(B["in"]) * SR), int(tb(B["out"][0]) * SR))
def band_db(x, lo, hi):
    f_, Pw = sg.welch(x[act], SR, nperseg=16384); return round(float(10 * np.log10(Pw[(f_ >= lo) & (f_ < hi)].sum() + 1e-20)), 1)
gain_match = db(bass_raw[act]) - db(bass[act]); bm = bass * 10 ** (gain_match / 20)
counts["bassAB_matched"] = {bn: {"raw": band_db(bass_raw, lo, hi), "processed": band_db(bm, lo, hi)} for bn, lo, hi in
                            [("20-35", 20, 35), ("35-50", 35, 50), ("50-120", 50, 120), ("200-300", 200, 300), ("300-800", 300, 800)]}
if os.environ.get("BASSDBG"):
    for k_, v_ in stages.items():
        gm = db(bass_raw[act]) - db(v_[act]); vv = v_ * 10 ** (gm / 20)
        print(k_, "matchGain", round(gm, 1), [band_db(vv, lo, hi) for lo, hi in [(20, 35), (35, 50), (50, 80), (80, 120), (120, 200), (200, 300), (300, 600)]])
    print("g min/median", float(g[act].min()), float(np.median(g[act])), "bass peak", float(np.max(np.abs(stages["cut240"]))))
counts["bassCompThreshDb"] = round(Cp["threshDb"], 1); counts["bassCompGRdB_median"] = round(float(-20 * np.log10(max(np.median(g[act]), 1e-9))), 2)
counts["bassCompGRdB_max"] = round(float(-20 * np.log10(max(g[act].min(), 1e-9))), 2)
bass = pan2(bass, 0.0) * win([B["in"], B["in"] + 0.5], B["out"])[:, None]

# ================= SKILL 3 (spaqBr-cCFw): mono-compatible width
W = R["width"]
# balance in mono first: set levels on mono sums (backbone: bass, low drums, melody; textures: pad)
LV = R["levels"]
perc_all = low * LV["low"] / (np.max(np.abs(low)) + 1e-9) + mid * LV["mid"] / (np.max(np.abs(mid)) + 1e-9) + \
           high * LV["high"] / (np.max(np.abs(high)) + 1e-9) + darb * LV["darbuka"] / (np.max(np.abs(darb)) + 1e-9)
perc_rev = verb(perc_all, PC["verbRt"], 31, damp=5000)
pw = W["reverbWidth"]   # narrowed reverb return: side scaled down so dry/wet stays similar in mono
pm, ps = ms(perc_rev); perc_rev = np.stack([pm + pw * ps, pm - pw * ps], 1)
padn = nm(pad) * LV["pad"]; padr = P["verbMix"] * nm(pad_rev) * LV["pad"]
padtex = padn + padr
# textures wide: raise side gain (M/S), make up? source: turn the mid down / side up - here side +3 dB on pad texture
tm, ts = ms(padtex); sg_ = 10 ** (W["textureSideGainDb"] / 20); padtex = np.stack([tm + sg_ * ts, tm - sg_ * ts], 1)
meln = nm(mel) * LV["melody"]
# mono delay from melody, panned hard opposite (melody centred -> delay to the left)
dl, dr = dsp.stereo_delay(C(meln[:, 0]), C(meln[:, 1]), SR, Mo["delayBeats"] * BEAT, Mo["delayBeats"] * BEAT, Mo["delayFb"], Mo["delayFb"], 0.0, 0.0, 0, Mo["delayHp"], Mo["delayLp"], 0.0, 0.0, 0.0)
dmono = 0.5 * (dl + dr); dret = pan2(dmono, W["delayPan"]) * 0.45
bassn = nm(bass) * LV["bass"]
stems = {"pad": padtex, "melody": meln, "melDelay": dret, "bass": bassn, "perc": perc_all, "percRev": PC["verbMix"] * perc_rev}
mix = sum(stems.values())
if os.environ.get("STEMS"):
    def obands(x):
        x = x.mean(1) if x.ndim > 1 else x; f, Pw = sg.welch(x[act], SR, nperseg=8192)
        return [round(10 * np.log10(Pw[(f >= c / 1.414) & (f < c * 1.414)].sum() + 1e-20), 1) for c in (40, 80, 160, 315, 630, 1250, 2500, 5000)]
    for k_, x_ in stems.items():
        m_, s_ = ms(x_[act]); print(k_, obands(x_), "rms", round(db(x_[act]), 1), "side/mid dB", round(db(s_) - db(m_), 1), "corr", round(float(np.corrcoef(x_[act][:, 0], x_[act][:, 1])[0, 1]), 3))
    sys.exit()

Mm = R["master"]
mix = sg.sosfiltfilt(sg.butter(2, 22, "high", fs=SR, output="sos"), mix, axis=0)
if "air" in Mm:
    Ai = Mm["air"]; mix = mix + Ai["gain"] * bw("low", Ai["lp"], bw("high", Ai["hz"], mix, 1), 2)
Mn, Sd = ms(mix); Sd = sg.sosfiltfilt(sg.butter(4, Mm["sideHp"], "high", fs=SR, output="sos"), Sd); mix = np.stack([Mn + Sd, Mn - Sd], 1)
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
res = metrics.compute(mix, {"limiter_gr_db": gr_max}, R.get("category", "pad"), False, tb(NB), start_body_s=0.0, f_low=hz(28), bar_s=BAR)
res["lengthSec"] = round(T, 2); res["lufs"] = round(meter.integrated_loudness(mix), 2); res["drumsInSec"] = round(tb(R["drumsIn"]), 2)
side = 0.5 * (mix[:, 0] - mix[:, 1]); midc = 0.5 * (mix[:, 0] + mix[:, 1])
e3 = sm(np.abs(bw("high", 4000, midc, 4)), 3); e200 = sm(np.abs(bw("high", 4000, midc, 4)), 200); clk = np.where(e3[int(0.5 * SR):] > 2.5 * (e200[int(0.5 * SR):] + 1e-6))[0]
clicks = sorted(set(round((i + int(0.5 * SR)) / SR, 1) for i in clk))
def cent(x):
    f_, tt_, Z = sg.stft(x.mean(1), SR, nperseg=4800); P_ = np.abs(Z) ** 2; c_ = (P_ * f_[:, None]).sum(0) / (P_.sum(0) + 1e-12); return float(np.median(c_))
blocks = [s["b"] for s in R["sections"]]; sec = lambda b0, b1: mix[int(tb(b0) * SR):int(tb(b1) * SR)]
cents = [cent(sec(a, b)) for a, b in blocks]
# mono A/B: level change per stem when summed to mono (backbone should hold, textures may drop)
mono_ab = {}
for k_, x_ in stems.items():
    s_ = x_[act]; mono_ab[k_] = round(db(0.5 * (s_[:, 0] + s_[:, 1])) - db(s_), 2)
counts["monoFoldPerStemDb"] = mono_ab
counts["sectionStartSec"] = [round(tb(a), 2) for a, b in blocks]
res["checks"] = {"side_below_120Hz_db": round(db(bw("low", 120, side, 4)) - db(bw("low", 120, midc, 4)), 1), "click_scan_times_s": clicks[:30], "click_scan_n": len(clicks),
  "section_lufs": [round(meter.integrated_loudness(sec(a, b)), 1) for a, b in blocks], "section_centroid_hz": [round(c) for c in cents],
  "centroid_span_oct": round(float(np.log2(max(cents) / min(cents))), 2), "info": counts}
json.dump(res, open(OUT + ".stats.json", "w"), indent=1, default=float)
print(json.dumps({"score": res["score"], "pass": res["pass"], "lufs": res["lufs"], "tp": res["extra"].get("true_peak_dbtp"), "gates": res["gates"],
                  "subs": {k: round(v, 3) for k, v in res["subs"].items()}, "vals": {k: (round(v, 3) if isinstance(v, float) else v) for k, v in res["values"].items()},
                  "gr": round(gr_max, 2), "len": res["lengthSec"], "drumsIn": res["drumsInSec"], "checks": res["checks"]}, default=float))
