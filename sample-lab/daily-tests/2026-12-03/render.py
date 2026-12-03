#!/usr/bin/env python3
"""Daily 3-skill test 2026-12-03 "Clearing Notch" (E minor, 80 BPM):
AAABAA incremental-complexity six-phrase template (YtGqFx2W_FQ, arrangement-ambient-cinematic-score)
+ plain progression -> emotional cue: hold i, quality swaps, major V, major tonic + mixolydian turnaround, felt piano with ducked long reverb, steady drone (JUz2rnmJ8Zo, harmony-chords-voicing-and-slow-motion)
+ phaser pad: all-pass multi-notch, flipped feedback, L/R spin at two rates, spread-with-blend (static centre), slow envelope follower, warmth LP + drive (VRq4PzW4ztU, pad-phaser-notch-comb-movement).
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
def bars_gain(spec, ms=300):
    g = np.zeros(N)
    for a, b, *v in spec: g[int(tb(a) * SR):min(int(tb(b) * SR), N)] = v[0] if v else 1
    return sm(sm(g, ms / 2), ms / 2)
def chord_env(b0, b1, atk, rel):
    s0 = tb(b0); held = tb(b1) - s0; i0 = int(s0 * SR); i1 = min(int((tb(b1) + rel) * SR), N); n = i1 - i0; tt = np.arange(n) / SR
    return i0, i1, tt, np.minimum(tt / atk, 1) * np.where(tt < held, 1, np.exp(-(tt - held) / (rel / 3)))
from numba import njit
@njit(cache=True)
def phaser_spread(x, fc, spread, stages, fb, mix, sr):
    """all-pass phaser; stage k centred at fc*2^(spread*(k/(S-1)-0.5)) -> blend=max: centre static, notches expand/compress around it"""
    n = x.shape[0]; zs = np.zeros(16); y = np.zeros(n); last = 0.0
    for i in range(n):
        v = x[i] + fb * last
        for s in range(stages):
            f = fc[i] * 2.0 ** (spread[i] * (s / (stages - 1) - 0.5))
            if f > 0.45 * sr: f = 0.45 * sr
            tt = np.tan(np.pi * f / sr); a = (tt - 1.0) / (tt + 1.0)
            o = a * v + zs[s]; zs[s] = v - a * o; v = o
        last = v; y[i] = (1.0 - mix) * x[i] + mix * v
    return y
def runs(spec, ms=300):  # spec [[a,b],...] -> smoothed 0/1 gain
    return bars_gain([[a, b, 1.0] for a, b in spec], ms)
CH = R["chords"]; ACT = np.array(R["act"], float)
# ================= KICK (+ follower)
K = R["kick"]; Lk = int(0.45 * SR); tk = np.arange(Lk) / SR
fk = hz(K["rootMidi"]) * 2 ** (K["pitchSt"] * np.exp(-tk / K["tau"]) / 12)
k1 = nm(fade(np.sin(2 * np.pi * np.cumsum(fk) / SR) * np.exp(-tk / K["dec"]) * np.minimum(tk / 0.0015, 1), 30)); kick = np.zeros(N)
four = lambda bb: any(a <= bb < b for a, b in K["four"])
for a, b in K["bars"]:
    for bb in range(a, b):
        for q in ((0, 1, 2, 3) if four(bb) else (0, 2)): put(kick, k1, tb(bb) + q * BT, 1.0 if q in (0, 2) else 0.85); events += 1
kenv = sm(sm(sm(np.abs(kick), 1), 3), 150); kenv /= kenv.max() + 1e-9
# ================= VOICE GAINS (AAABAA): per-voice activity per bar, crossfaded
St = R["strings"]
def vgain(v):
    g = np.repeat(ACT[:, v], int(BL * SR) + 1)[:N]; g = np.concatenate([g, np.zeros(max(0, N - len(g)))])
    return sm(sm(g, St["xfadeMs"] / 2), St["xfadeMs"] / 2)
VG = [vgain(v) for v in range(6)]
wide = lambda b0: R["wideBars"][0] <= b0 < R["wideBars"][1]
pans = R.get("pans", [0.0, -0.45, 0.45, -0.25, 0.25, 0.0])
# ================= STRINGS / CHOIR PAD (voices double the lines) -> PHASER (VRq4PzW4ztU)
sp = np.zeros((N, 2))
for b0, b1, n_, tones, root in CH:
    i0, i1, tt, env = chord_env(b0, b1, St["atk"], St["rel"]); n = i1 - i0
    for v, m in enumerate(tones):
        if v == 2 and wide(b0): m -= 12                                     # YtG P4: middle voice down an octave (wide open voicing)
        y = np.zeros(n)
        for c in (-St["detuneC"], St["detuneC"]):
            f = hz(m) * 2 ** (c / 1200); ph = (0.21 * v + (0.5 if c > 0 else 0) + np.cumsum(np.full(n, f / SR))) % 1
            y += St["sawMix"] * saw(ph, np.full(n, f)) + (1 - St["sawMix"]) * tri(ph)
        sp[i0:i1] += pan2(y * env * VG[v][i0:i1] * (0.7 if v == 0 else 0.5), pans[v]) / np.sqrt(2)
sp = bw("high", St["hp"], sp, 2)
Ph = R["phaser"]
ef = sm(sm(np.abs(sp.mean(1)), Ph["envAtk"] * 1000 / 2), Ph["envRel"] * 1000 / 2); ef = ef / (ef.max() + 1e-9)   # s6 envelope follower, slow att/rel
fcp = Ph["fc"] * 2 ** (Ph["envOct"] * ef)                                   # louder swells push the centre up
outp = []
for ch, rb in ((0, Ph["rateBarsL"]), (1, Ph["rateBarsR"])):                # s4 spin: L and R LFOs at two slightly different slow rates
    lf = 0.5 + 0.5 * np.sin(2 * np.pi * t / (rb * BL) - np.pi / 2)        # s3 sine, slow (4-4.6 bars)
    spread = Ph["spreadOct"] + Ph["spreadMod"] * (lf - 0.5) * 2 * 0.5      # s5 modulate spread (blend max): centre stays still
    outp.append(phaser_spread(C(sp[:, ch]), C(fcp), C(spread), Ph["stages"], Ph["fb"], Ph["mix"], SR))   # s1 8 stages, s2 flipped fb
strings = np.stack(outp, 1)
strings = np.tanh(Ph["drive"] * bw("low", Ph["warmLp"], strings, 2)) / Ph["drive"]   # s7 warmth: LP + light drive
strings = strings + 0.35 * nm(verb(C(strings), 4.0, 11, 9000.0, 2.0)) * np.max(np.abs(strings))   # YtG: plenty of reverb
counts["phaser_fc_range"] = [int(fcp.min()), int(fcp.max())]
# ================= FELT PIANO (JUz2rnmJ8Zo): sparse, one strike per chord, LP'd hammer + slow attack; long verb ducked by dry piano
Pi = R["piano"]
def felt(m, vel=1.0, L=4.0):
    Ln = int(L * SR); tt = np.arange(Ln) / SR; f = hz(m); y = np.zeros(Ln)
    for k, a in ((1, 1), (2, .45), (3, .22), (4, .12), (5, .06), (6, .03)): y += a * np.sin(2 * np.pi * f * k * tt) * np.exp(-tt * (0.6 + 0.5 * k) / Pi["dec"])
    return fade(y * np.minimum(tt / Pi["atk"], 1) * vel, 300)
pn = np.zeros((N, 2))
for b0, b1, n_, tones, root in CH:
    for v, m in enumerate(tones):
        if ACT[b0, v] < 0.5 or v >= 5: continue
        if v == 2 and wide(b0): m -= 12
        put(pn[:, 0], felt(m, 0.8 if v else 1.0) * (1 - 0.15 * pans[v]), tb(b0) + 0.012 * v); put(pn[:, 1], felt(m, 0.8 if v else 1.0) * (1 + 0.15 * pans[v]), tb(b0) + 0.012 * v); events += 1
    if b1 - b0 >= 2: put(pn[:, 0], felt(tones[0], 0.6), tb(b0 + 1) + 2 * BT); put(pn[:, 1], felt(tones[0], 0.6), tb(b0 + 1) + 2 * BT); events += 1   # held i: only the top note again
pn = bw("low", Pi["lp"], pn, 2)                                             # low-passed hammer
pv = nm(verb(C(pn), Pi["verbRt"], 41, 8000.0, 2.4, diff=0.8))
pf = sm(sm(np.abs(pn.mean(1)), 10), Pi["duckRelMs"]); pf /= pf.max() + 1e-9
pv = pv * (1 - Pi["duckDepth"] * np.clip(pf * 2.0, 0, 1))[:, None]          # reverb return sidechained from dry piano: blooms on release
counts["pverb_duck_min"] = round(float((1 - Pi["duckDepth"] * np.clip(pf * 2.0, 0, 1)).min()), 2)
# ================= DRONE: root + fifth across octaves, steady (both skills)
Dr = R["drone"]; dr = np.zeros(N)
for j, m in enumerate(Dr["notes"]):
    f = hz(m); ph = (0.19 * j + f * t) % 1; dr += (np.sin(2 * np.pi * ph) + 0.25 * tri(ph)) * (0.9 ** j)
dr = bw("low", Dr["lp"], dr, 2); dr = dr / (np.max(np.abs(dr)) + 1e-9)
air = bw("low", 7000, bw("high", 2500, rng.standard_normal((N, 2)), 2), 2) * Dr["air"]
drone = pan2(dr, 0) / np.sqrt(2) + air * 4
drone = drone + 0.3 * nm(verb(C(drone), 5.0, 51, 7000.0, 2.2)) * np.max(np.abs(drone))
# ================= PEDAL (high tonic) + OSTINATI (P3, P6)
Pe = R["pedal"]; pd = np.zeros(N); f = hz(Pe["note"]); pd = (np.sin(2 * np.pi * f * t) + 0.15 * np.sin(4 * np.pi * f * t)) * runs(Pe["bars"], 1200)
pedal = pan2(pd, 0.2) / np.sqrt(2); pedal = pedal + 0.5 * nm(verb(C(pedal), 4.0, 61)) * np.max(np.abs(pedal))
Os = R["ost"]; o1 = np.zeros((N, 2)); o2 = np.zeros((N, 2))
def chord_at(bb):
    for b0, b1, n_, tones, root in CH:
        if b0 <= bb < b1: return tones
inbars = lambda bb, spec: any(a <= bb < b for a, b in spec)
for bb in range(R["bars"]):
    tones = chord_at(bb); tri3 = sorted([tones[1], tones[3], tones[0]])
    if inbars(bb, Os["bars1"]):                                             # ost 1: quarter-note arpeggio through chord tones (+12)
        for q, ix in enumerate((0, 1, 2, 1)):
            y = felt(tri3[ix] + 12 if tri3[ix] < 72 else tri3[ix], 0.55, 1.6); put(o1[:, 0], y * 1.1, tb(bb) + q * BT); put(o1[:, 1], y * 0.8, tb(bb) + q * BT); events += 1
    if inbars(bb, Os["bars2"]):                                             # ost 2: 3+3+2 eighth rhythm, lower, first 2 bars repeated
        for q, ix in zip((0, 1.5, 3), (0, 2, 1)):
            y = felt(tri3[ix], 0.5, 1.6); put(o2[:, 0], y * 0.8, tb(bb) + q * BT); put(o2[:, 1], y * 1.1, tb(bb) + q * BT); events += 1
fo_ = 1 - np.clip((t - tb(Os["fadeOut"][0])) / (tb(Os["fadeOut"][1]) - tb(Os["fadeOut"][0])), 0, 1) * (t < tb(16))   # P4: ostinati fade while chords continue
o1 *= fo_[:, None]; o2 *= fo_[:, None]
ost1 = o1 + 0.4 * nm(verb(C(o1), 3.0, 71)) * np.max(np.abs(o1)); ost2 = o2 + 0.4 * nm(verb(C(o2), 3.0, 73)) * np.max(np.abs(o2))
# ================= ATMOS pads fading in as voices drop out (P6 reverse drop-out)
At = R["atmos"]; am = np.zeros((N, 2))
for b0, b1, n_, tones, root in CH:
    if b1 <= At["bars"][0][0]: continue
    i0, i1, tt, env = chord_env(b0, b1, 1.5, 2.5); n = i1 - i0
    for j, m in enumerate(tones[:4]):
        f = hz(m + 12); ph = (0.3 * j + np.cumsum(np.full(n, f / SR))) % 1; am[i0:i1] += pan2((np.sin(2 * np.pi * ph) + 0.2 * tri(ph)) * env, [-0.6, 0.6, -0.3, 0.3][j]) / np.sqrt(2)
ramp = np.clip((t - tb(20)) / tb(3), 0, 1); am *= ramp[:, None]
atmos = am + 0.6 * nm(verb(C(am), 6.0, 81, 9000.0, 2.4)) * np.max(np.abs(am))
# ================= BASS (mono roots, beats 1 and 3)
Ba = R["bass"]; bs = np.zeros(N)
for a, b in Ba["bars"]:
    for bb in range(a, b):
        root = [c[4] for c in CH if c[0] <= bb < c[1]][0]
        for q in (0, 2):
            Ln = int(1.9 * BT * SR); tt = np.arange(Ln) / SR; ph = (hz(root) * tt) % 1
            put(bs, fade((np.sin(2 * np.pi * ph) + Ba["triMix"] * tri(ph)) * np.minimum(tt / 0.006, 1) * np.exp(-tt / 2.5), 40), tb(bb) + q * BT)
bs = bw("low", Ba["lp"], bs, 2) * (1 - 0.3 * np.clip(kenv * 1.5, 0, 1))
# ================= MIX
LV = R["levels"]
stems = {"strings": nm(strings) * LV["strings"], "piano": nm(pn) * LV["piano"], "pverb": pv * LV["pverb"], "drone": nm(drone) * LV["drone"],
         "pedal": nm(pedal) * LV["pedal"], "ost1": nm(ost1) * LV["ost1"], "ost2": nm(ost2) * LV["ost2"], "atmos": nm(atmos) * LV["atmos"],
         "bass": pan2(nm(bs) * LV["bass"], 0) / np.sqrt(2), "kick": pan2(kick * LV["kick"], 0) / np.sqrt(2)}
mix = sum(stems.values())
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
