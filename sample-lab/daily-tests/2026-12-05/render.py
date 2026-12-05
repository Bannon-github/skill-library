#!/usr/bin/env python3
"""Daily 3-skill test 2026-12-05 "Common Tone" (C-G-Bb-F parallel maj7, 90 BPM):
one progression -> ambient layers: parallel maj7, root bass + alt bass, tight upper pad, common-tone 4-5 arp, seconds dyad trill, anticipated guide-tone melody + octave double, long-attack common-tone swells, mute-based arrangement (ET1CvImwzxw, harmony-chords-voicing-and-slow-motion)
+ sampler loop chord-scrub pad: bounced synth note -> repitch sampler, ping-pong sustain loop, close roots + 9ths up, slow filter LFO, resampled chord as parallel-harmony layer (XAch1Q0Iodc, granular-and-spectral-texture-design)
+ interval-aware kick/bass: kick fundamental E1, bass octave-fix, notch on kick overtone F#2, asymmetric saturation for octave harmonics, exciters, transient expander, beating check (27ewHn5SAiI, bass-design-sub-reese-808-and-layering).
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

# ================= SAMPLER SOURCE (XA step 1): bounce one sustained pad note (C4), stereo, with its own slow tone evolution
S = R["sampler"]; ns = int(S["srcSec"] * SR); ts = np.arange(ns) / SR; f0 = hz(S["srcMidi"]); src = np.zeros((ns, 2))
for ch in (0, 1):
    x = np.zeros(ns)
    for v in range(S["saws"]):
        d = S["detuneC"] * (v / (S["saws"] - 1) - 0.5) * 2 * (1 if ch == 0 else -1) * (0.8 + 0.2 * v / S["saws"])   # static detune, no pitch motion
        f = f0 * 2 ** (d / 1200); ph = (np.arange(ns) * f / SR + 0.21 * v + 0.5 * ch) % 1; x += saw(ph, np.full(ns, f))
    x += 1.2 * np.sin(2 * np.pi * f0 * ts)
    cut = S["srcLp"][0] * (S["srcLp"][1] / S["srcLp"][0]) ** (0.5 - 0.5 * np.cos(2 * np.pi * ts / S["srcSec"]))   # rise and fall inside the bounce
    x = dsp.svf(C(x), C(cut), 0.9, 0, SR)
    src[:, ch] = x * np.minimum(ts / 0.08, 1) * (0.85 + 0.15 * np.sin(2 * np.pi * ts / 1.7 + ch))
src = nm(src)
def sampler_read(buf, rate, n, loop):  # XA steps 2-4: repitch playback, sustain loop in ping-pong
    a, b = int(loop[0] * SR), int(loop[1] * SR); L = b - a
    pos = np.arange(n) * rate
    over = pos >= b; u = (pos[over] - b) % (2 * L)
    pos[over] = np.where(u < L, b - u, a + (u - L))
    return np.stack([np.interp(pos, np.arange(len(buf)), buf[:, c]) for c in (0, 1)], 1)
def env_ar(n, atk, held, rel):
    tt = np.arange(n) / SR; return np.minimum(tt / atk, 1) * np.where(tt < held, 1, np.exp(-(tt - held) / (rel / 3)))
pad = np.zeros((N, 2)); voices = 0
for c in CH:
    if not inr(c["bar"], S["bars"]): continue
    held = BL; n = int((held + S["rel"]) * SR); e = env_ar(n, S["firstAtk"] if c["bar"] == 0 else S["atk"], held, S["rel"])
    for m in [c["rootPad"]] + c["pad"] + [c["ninth"]]:
        y = sampler_read(src, 2 ** ((m - S["srcMidi"]) / 12), n, S["loop"]) * e[:, None]
        put(pad, y, tb(c["bar"]), 0.8 if m == c["ninth"] else 1.0); voices += 1
counts["sampler_voices"] = voices
lfo = np.sin(2 * np.pi * t / (S["lfoBars"] * BL) - np.pi / 2)             # XA step 6: slow LFO on sampler filter
cutp = S["cut"] * 2 ** (S["lfoOct"] * lfo)
pad = np.stack([dsp.svf(C(pad[:, c]), C(cutp), S["q"], 0, SR) for c in (0, 1)], 1)
pad = bw("high", S["hp"], pad, 2) * runs(S["bars"], 400)[:, None]
# XA step 7: resample a played chord (Cmaj7, drift baked in), new sampler -> each key plays the whole shape (parallel harmony)
RS = S["resample"]; c0 = CH[RS["chord"]]; nr = int(RS["sec"] * SR); rb = np.zeros((nr, 2))
for m in [c0["rootPad"]] + c0["pad"] + [c0["ninth"]]:
    rb += sampler_read(src, 2 ** ((m - S["srcMidi"]) / 12), nr, S["loop"])
rb = nm(bw("high", RS["hp"], rb)) * np.minimum(np.arange(nr) / SR / 0.4, 1)[:, None]
res_ = np.zeros((N, 2))
for c in CH:
    if not inr(c["bar"], RS["bars"]): continue
    n = int((BL + 1.6) * SR); y = sampler_read(rb, 2 ** (RS["shift"][c["name"]] / 12), n, RS["loop"]) * env_ar(n, 0.9, BL, 1.6)[:, None]
    put(res_, y[:, ::-1], tb(c["bar"]))                                     # L/R swapped vs main pad for width
res_ = dsp.svf(C(res_[:, 0]), C(cutp * 1.3), 0.7, 0, SR)[:, None] * [1, 0] + dsp.svf(C(res_[:, 1]), C(cutp * 1.3), 0.7, 0, SR)[:, None] * [0, 1]

# ================= KICK (27e steps 1,3,4,5,6)
K = R["kick"]; Lk = int(0.5 * SR); tk = np.arange(Lk) / SR; fk0 = hz(K["midi"])
fk = fk0 * 2 ** (K["pitchSt"] * np.exp(-tk / K["tau"]) / 12)
body = np.sin(2 * np.pi * np.cumsum(fk) / SR) * np.exp(-tk / K["dec"])
mode = K["modeLevel"] * np.sin(2 * np.pi * np.cumsum(fk * K["modeRatio"]) / SR) * np.exp(-tk / K["modeDec"])   # stray overtone ~F#2
k1 = (body + mode) * np.minimum(tk / 0.004, 1)
fov = fk0 * K["modeRatio"]
k1 = sg.sosfilt(dsp.biquad_sos("peak", fov, K["notchQ"], K["notchDb"]), k1)            # step 3: narrow cut on the overtone next to bass F2
kb = K["satBias"]; k1 = (np.tanh(K["satDrive"] * k1 + kb) - np.tanh(kb)) / K["satDrive"]  # step 4: asymmetric sat -> even (octave) harmonics E2/E3
k1 = k1 + K["exciteMix"] * bw("low", K["exciteLp"], bw("high", K["exciteHp"], np.tanh(4 * k1), 2), 2)   # step 5: exciter
k1 *= 1 + K["transient"] * np.exp(-tk / (K["transientMs"] / 1000))                       # step 6: transient expander (first ~50 ms)
k1 = nm(fade(k1 - np.mean(k1[-100:]) * 0, 40)); kick = np.zeros(N); khits = []
for spec in K["bars"]:
    a, b = spec[0], spec[1]; beats = (0,) if len(spec) > 2 else (0, 2)
    for bb in range(a, b):
        for q in beats: put(kick, k1, tb(bb) + q * BT, 1.0 if q == 0 else 0.8); khits.append(tb(bb) + q * BT); events += 1
kenv = sm(sm(sm(np.abs(kick), 1), 3), 150); kenv /= kenv.max() + 1e-9
# ================= BASS (ET step 2; 27e steps 2,5,6)
Ba = R["bass"]; bs = np.zeros(N); beat_chk = []
for c in CH:
    if not inr(c["bar"], Ba["bars"]): continue
    f = hz(c["bass"]); n = int((BL + 0.06) * SR); tt = np.arange(n) / SR; ph = (tt * f) % 1
    y = (1 - Ba["triMix"]) * np.sin(2 * np.pi * ph) + Ba["triMix"] * (2 * np.abs(2 * ph - 1) - 1)
    y *= np.minimum(tt / 0.012, 1) * (1 + Ba["transient"] * np.exp(-tt / 0.03)); y = fade(y, 50)
    put(bs, y, tb(c["bar"])); events += 1
    # 27e step 7: beating check on simultaneous kick+bass hits (semitone distance kick fund / overtone vs bass)
    beat_chk.append(round(min(abs(c["bass"] - K["midi"]), abs(c["bass"] - (K["midi"] + 12 * np.log2(K["modeRatio"])))), 2))
bs = bw("low", Ba["lp"], bs, 2)
bs = bs + Ba["exciteMix"] * bw("low", Ba["exciteLp"], bw("high", Ba["exciteHp"], np.tanh(3 * nm(bs)), 2), 2)
bs = bs * (1 - Ba["duck"] * np.clip(kenv * 1.5, 0, 1)) * runs(Ba["bars"], 200)
counts["bass_min_semitones_from_kick_partials"] = min(beat_chk); counts["bass_moved_octave"] = [c["name"] + "@" + str(c["bar"]) for c in CH if c["bassMoved"]][:2]

# ================= ARP: FM keys on common-tone set D-G-A, root-4th-5th-octave (ET step 4)
A = R["arp"]; arp = np.zeros(N); step = A["step"] * BT * 4 / 4 * 1  # step in beats
for a, b in A["bars"]:
    k = 0; tt0 = tb(a)
    while tt0 < tb(b) - 1e-6:
        m = A["notes"][k % 4]; f = hz(m); n = int(1.2 * SR); tt = np.arange(n) / SR
        idx = A["fmIdx"] * np.exp(-tt / 0.18)
        y = np.sin(2 * np.pi * f * tt + idx * np.sin(2 * np.pi * f * tt)) * np.exp(-tt / A["dec"]) * np.minimum(tt / 0.006, 1)
        put(arp, fade(y, 60), tt0, 1.0 if k % 2 == 0 else 0.8); k += 1; tt0 += A["step"] * BT; events += 1
arp = bw("low", A["lp"], arp); arpS = pan2(arp, A["pan"]); arpS = arpS + 0.3 * dly(arpS[:, ::-1], A["dly"] * BT)
# ================= DYAD trill (ET step 5): semitone-moving thirds C-E > B-D > Bb-D > A-C, slow alternation on a vibraphone tone
D = R["dyads"]; dy = np.zeros(N)
for c in CH:
    if not inr(c["bar"], D["bars"]): continue
    lo, hi = D["pairs"][c["name"]]
    for q in range(4):
        m = lo if q % 2 == 0 else hi; f = hz(m); n = int(2.0 * SR); tt = np.arange(n) / SR
        y = (np.sin(2 * np.pi * f * tt) + 0.12 * np.sin(2 * np.pi * 4 * f * tt) * np.exp(-tt / 0.35)) * np.exp(-tt / D["dec"]) * np.minimum(tt / 0.04, 1) ** 2
        put(dy, fade(y, 80), tb(c["bar"]) + q * D["step"] * BT, 0.9 if q else 1.0); events += 1
dyS = pan2(bw("low", 5000, dy), D["pan"])
# ================= MELODY with anticipations (ET step 6) + octave double (ET step 7)
M = R["melody"]; mel = np.zeros(N); dbl = np.zeros(N); b0, b1 = M["bars"]; Dd = M["double"]
loop_beats = 16; first = True
for lp in range(int((b1 - b0) / 4)):
    for (sb, m, L) in M["loop"]:
        if sb == 0 and not first: continue                       # held over from previous loop's anticipation
        st = tb(b0) + (lp * loop_beats + sb) * BT; f = hz(m); dur = L * BT + (2 * BT if sb == 15.5 else 0)
        n = int((dur + 0.8) * SR); tt = np.arange(n) / SR; e = env_ar(n, M["atk"], dur, 0.8)
        y = (0.7 * np.sin(2 * np.pi * f * tt) + 0.3 * (2 * np.abs(2 * ((tt * f) % 1) - 1) - 1)) * e
        put(mel, y, st); events += 1
        if Dd["bars"][0] * BL <= st < Dd["bars"][1] * BL:
            f2 = hz(m + Dd["oct"]); ph = (tt * f2) % 1
            y2 = (saw(ph, np.full(n, f2)) - saw((ph + 0.35) % 1, np.full(n, f2))) * e    # pulse: contrasting timbre
            put(dbl, y2, st + Dd["lateMs"] / 1000)
    first = False
mel = bw("low", M["lp"], mel); dbl = bw("low", Dd["lp"], bw("high", 160, dbl))
melS = pan2(mel, 0.05); dblS = pan2(dbl, -0.15)
# ================= SWELLS on common tones G/A (ET step 8): long attack, heavy reverb, no bend
W = R["swells"]; sw = np.zeros((N, 2))
for bar, m in W["at"]:
    f = hz(m); n = int((W["hold"] + W["rel"]) * SR); tt = np.arange(n) / SR
    e = np.minimum(tt / W["atk"], 1) ** 2 * np.where(tt < W["hold"], 1, np.exp(-(tt - W["hold"]) / (W["rel"] / 3)))
    for ch, dc in ((0, -4), (1, 4)):
        ff = f * 2 ** (dc / 1200); ph = (tt * ff) % 1
        y = (saw(ph, np.full(n, ff)) * 0.4 + np.sin(2 * np.pi * ff * tt)) * e
        put(sw[:, ch], y, tb(bar)); events += 1
sw = bw("low", 4000, sw); swv = verb(sw, W["verbRt"], 51, damp=6000, size=2.2)
# ================= SPACE + MIX
send = nm(pad) * 0.5 + nm(arpS) * 0.4 + nm(dyS) * 0.5 + nm(melS) * 0.4
sv = verb(bw("high", 250, send), 4.2, 7, damp=7000)
stems = {"pad": nm(pad) * LV["pad"], "resample": nm(res_) * LV["resample"], "arp": nm(arpS) * LV["arp"], "dyad": nm(dyS) * LV["dyad"],
         "mel": nm(melS) * LV["mel"], "dbl": nm(dblS) * LV["dbl"], "swell": nm(sw * 0.4 + swv) * LV["swell"], "verb": nm(sv) * LV["verb"],
         "bass": pan2(nm(bs) * LV["bass"], 0) / np.sqrt(2), "kick": pan2(kick * LV["kick"], 0) / np.sqrt(2)}
mix = sum(stems.values())
if os.environ.get("CLICKDBG"):
    for k_, x_ in stems.items():
        m_ = x_.mean(1); e3_ = sm(np.abs(bw("high", 4000, m_, 4)), 3); e200_ = sm(np.abs(bw("high", 4000, m_, 4)), 200)
        ii = np.where(e3_[int(30 * SR):int(44 * SR)] > 2.5 * (e200_[int(30 * SR):int(44 * SR)] + 1e-6))[0]
        print(k_, sorted(set(round(30 + i / SR, 1) for i in ii))[:12])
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
