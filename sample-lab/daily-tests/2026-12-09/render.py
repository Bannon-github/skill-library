#!/usr/bin/env python3
"""Daily 3-skill test 2026-12-09 "Amber Crossing" (F Lydian -> F minor, 80 BPM, ritardando to 60 into outro):
ndG-6-vONNc realistic noise-FM kick (near-field click+thump, far-field boomy burst), fOZvAyiQgd4 trailer drum mix, 5e0zB8jhYxw mood transition.
usage: render.py recipe.json out.wav"""
import sys, os, json, numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy import signal as sg
from scipy.signal import lfilter
LAB = os.environ.get("LAB", "/workspace/skill-library/sample-lab"); sys.path.insert(0, LAB + "/engine")
import dsp, metrics
SR = 48000
R = json.load(open(sys.argv[1])); OUT = sys.argv[2]
NB = R["bars"]; hz = lambda m: 440 * 2 ** ((m - 69) / 12); C = np.ascontiguousarray
# ---------- tempo map: constant bpm, smooth ritardando (smoothstep) to endBpm, then hold (free-time outro, no pulse)
RT = R["rit"]; bg = np.linspace(0, NB * 4 + 8, 40001)
def bpm_curve(beat):
    b0, b1 = RT["startBar"] * 4, RT["endBar"] * 4; u = np.clip((beat - b0) / (b1 - b0), 0, 1); u = u * u * (3 - 2 * u)
    return R["bpm"] + (RT["endBpm"] - R["bpm"]) * u
_dt = 60 / bpm_curve(bg); tg = np.concatenate([[0], np.cumsum(np.diff(bg) * (_dt[:-1] + _dt[1:]) / 2)])
tb = lambda bar: float(np.interp(bar * 4, bg, tg))          # musical bar (float) -> seconds
T = tb(NB) + R["tailSec"]; N = int(T * SR); t = np.arange(N) / SR
def bw(k, f, x, o=2): return sg.sosfilt(sg.butter(o, f, k, fs=SR, output="sos"), x, axis=0)
def pan2(x, p): return np.stack([x * np.cos((p + 1) * np.pi / 4), x * np.sin((p + 1) * np.pi / 4)], 1) * np.sqrt(2)
def put(buf, y, s, g=1.0):
    i = int(round(s * SR)); L = min(len(y), len(buf) - i)
    if L > 0 and i >= 0: buf[i:i+L] += y[:L] * g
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
def peq(x, f, gdb, q):
    A = 10 ** (gdb / 40); w0 = 2 * np.pi * f / SR; al = np.sin(w0) / (2 * q)
    b = [1 + al * A, -2 * np.cos(w0), 1 - al * A]; a = [1 + al / A, -2 * np.cos(w0), 1 - al / A]; return lfilter(b, a, x, axis=0)
def shelf(x, kind, f, gdb):   # gentle 1st-order-ish shelf via low/high band scaling
    return x + (10 ** (gdb / 20) - 1) * bw(kind, f, x, 1)
def noise(n, seed): return np.random.default_rng(seed).standard_normal(n)
def osc_fixed(m, n, det=0.0, ph0=0.0):
    f = hz(m) * 2 ** (det / 12); ph = (ph0 + np.arange(n) * f / SR) % 1; return saw(ph, f)
def win(in_, out_, ms=250):
    """gain curve 0->1 over [in0,in1] bars and 1->0 over [out0,out1] bars, raised-cosine, smoothed"""
    g = np.zeros(N); a0, a1 = tb(in_[0]), tb(in_[1]); b0, b1 = tb(out_[0]), tb(out_[1])
    up = np.clip((t - a0) / max(a1 - a0, 1e-3), 0, 1); dn = np.clip((t - b0) / max(b1 - b0, 1e-3), 0, 1)
    g = 0.5 - 0.5 * np.cos(np.pi * up); g *= 0.5 + 0.5 * np.cos(np.pi * dn); return g
counts = {}; events = 0; LV = R["levels"]
HARM = R["harm"]
def chord_at(bar):
    for a, b, n_, m_ in HARM:
        if a <= bar < b: return n_, m_
    return HARM[-1][2], HARM[-1][3]

# ================= SKILL 3 (5e0zB8jhYxw): mood A pad (F Lydian), from t=0
def pad_render(P, mood, seed):
    out = np.zeros((N, 2)); ov = P.get("overlapSec", 1.6)
    for a, b, n_, m_ in HARM:
        if m_ != mood: continue
        tones = P["tones"][n_]
        L_ = min(tb(b) - tb(a) + ov, T - tb(a)); n = int(L_ * SR); seg = np.zeros((n, 2))
        for m in tones:
            for v in range(P["voices"]):
                det = (v - (P["voices"] - 1) / 2) * P["detune"]; y = osc_fixed(m, n, det, v * 0.37)
                p = ((v / max(P["voices"] - 1, 1)) * 2 - 1) * 0.6; seg += pan2(y, p) / (P["voices"] * len(tones))
        ctr_ = np.zeros(n)
        for m in tones: ctr_ += osc_fixed(m, n)
        seg += P["centreMix"] * pan2(ctr_ / len(tones), 0.0) / np.sqrt(2)
        tt = np.arange(n) / SR
        atk = 0.25 if a == 0 else 0.9
        env = np.minimum(tt / atk, 1) * np.clip((L_ - tt) / ov, 0, 1) ** 1.5
        put(out, seg * env[:, None], tb(a))
    out = bw("high", P["hp"], bw("low", P["lp"], out))
    return out + P["verbMix"] * verb(out, P["verbRt"], seed, damp=6000)
PA = R["padA"]; padA = pad_render(PA, "L", 21)
op = np.clip(t / tb(PA["openBars"]), 0, 1); padA = bw("low", 700, padA) * (1 - op)[:, None] + padA * op[:, None]   # intro opens over 2 bars
padA *= win(PA["in"], PA["out"])[:, None]
PB = R["padB"]; padB = pad_render(PB, "m", 25) * win(PB["in"], PB["out"])[:, None]

# new-mood layer: high strings (F5 + C6, common tones of F Lydian and F minor) - brought in FIRST
St = R["strings"]; strings = np.zeros((N, 2))
for k_, m in enumerate(St["notes"]):
    n = N; y = 0.6 * osc_fixed(m, n, 0.05, 0.1) + 0.6 * osc_fixed(m, n, -0.05, 0.6) + 0.5 * np.sin(2 * np.pi * hz(m) * t)
    strings += pan2(y / 1.7, -0.35 + 0.7 * k_)
strings = bw("low", St["lp"], bw("high", 300, strings)); strings = strings + St["verbMix"] * verb(strings, St["verbRt"], 26, damp=5000)
strings *= win(St["in"], St["out"], )[:, None]
# held pedal note F2 (tonic of both moods) = "safe place"
Pd = R["pedal"]; fp = hz(Pd["note"])
pedal = 0.8 * np.sin(2 * np.pi * fp * t) + 0.35 * np.sin(4 * np.pi * fp * t) + 0.12 * np.sin(6 * np.pi * fp * t) + 0.25 * osc_fixed(Pd["note"] + 12, N)
pedal = bw("low", Pd["lp"], pedal); pedal = pan2(pedal, 0) / np.sqrt(2); pedal *= win(Pd["in"], Pd["out"])[:, None]
# sustained swell (string + soft bowed-noise, smooth) across the join
Sw = R["swell"]; s0, sp, s1 = tb(Sw["start"]), tb(Sw["peak"]), tb(Sw["end"])
sw_env = np.where(t < sp, np.clip((t - s0) / (sp - s0), 0, 1) ** 2.2, np.clip((s1 - t) / (s1 - sp), 0, 1) ** 1.6)
swell = np.zeros((N, 2))
for k_, m in enumerate(Sw["notes"]):
    y = 0.6 * osc_fixed(m, N, 0.04, 0.2) + 0.6 * osc_fixed(m, N, -0.04, 0.7) + 0.4 * np.sin(2 * np.pi * hz(m) * t)
    swell += pan2(y, -0.3 + 0.6 * k_)
nzs = bw("band", Sw["noiseBand"], noise(N, 55), 2); nzs = sm(nzs, 0.3)
swell = swell / 2 + Sw["noiseMix"] * pan2(nzs / (np.std(nzs) + 1e-9) * 0.3, 0.0)
swell = bw("low", 5000, swell); swell = swell + Sw["verbMix"] * verb(swell, Sw["verbRt"], 27, damp=5000)
swell *= sw_env[:, None]
# motif (steady pitch, soft plucked-bowed tone) - Lydian statement in A, restated in minor across the join
Mo = R["motif"]
def motif_tone(m, dur):
    n = int((dur * (tb(1) - tb(0)) / 4 + 0.8) * SR); tt = np.arange(n) / SR; f = hz(m)
    y = 0.55 * np.sin(2 * np.pi * f * tt) + 0.25 * osc_fixed(m, n) + 0.12 * np.sin(4 * np.pi * f * tt)
    env = np.sin(np.minimum(tt / Mo["atk"], 1) * np.pi / 2) ** 2 * (0.35 + 0.65 * np.exp(-tt / Mo["dec"]))
    return fade(bw("low", Mo["lp"], y) * env, 80)
def motif(spec):
    buf = np.zeros(N); c = 0
    for sb in spec["starts"]:
        for bt, m, d in spec["notes"]:
            beat = (sb + bt / 4) * 4; put(buf, motif_tone(m, d), float(np.interp(beat, bg, tg))); c += 1
    return buf, c
mL, c1 = motif(R["motifLyd"]); mM, c2 = motif(R["motifMin"]); events += c1 + c2

# ================= SKILL 1 (ndG-6-vONNc): realistic kick = near-field noise-FM click+thump + far-field noise-FM boomy burst
def env_hd(n, hold_ms, dec_ms):
    tt = np.arange(n) / SR; return np.where(tt < hold_ms / 1000, 1.0, np.exp(-(tt - hold_ms / 1000) / (dec_ms / 1000)))
def kick_near(P, vel, seed):
    n = int(P["len"] * SR); tt = np.arange(n) / SR
    f = P["fEnd"] + (P["fStart"] - P["fEnd"]) * np.exp(-tt / P["pdec"])              # designed pitch drop (batter head)
    nz = bw("low", P["nzLp"], noise(n, seed), 2); nz /= np.std(nz) + 1e-9
    fme = env_hd(n, P["fmHoldMs"], P["fmDecMs"])                                         # FM-amount env: 1 ms hold, ~6 ms decay
    y = np.sin(2 * np.pi * np.cumsum(f + P["fmHz"] * vel * fme * nz) / SR)                # noise FM on the same sine -> fused click
    y *= np.exp(-tt / P["adec"]) * np.sin(np.minimum(tt / (P["atkMs"] / 1000), 1) * np.pi / 2) ** 2
    E = P["eq"]
    y = peq(y, E["midF"], E["midDb"], E["midQ"]); y = shelf(y, "low", E["bassF"], E["bassDb"]); y = shelf(y, "high", E["hiF"], E["hiDb"])
    y = peq(y, E["resoF"], E["resoDb"], E["resoQ"])                                      # reso-head sustain 60-80 Hz, narrow high-Q
    return fade(y, 40)
def kick_far(P, vel, seed):
    n = int(P["len"] * SR); tt = np.arange(n) / SR
    nz = bw("low", P["nzLp"], noise(n, seed), 2); nz /= np.std(nz) + 1e-9
    fme = env_hd(n, P["fmHoldMs"], P["fmDecMs"])                                         # slower FM env = burst
    y = np.sin(2 * np.pi * np.cumsum(P["f"] + P["fmHz"] * vel * fme * nz) / SR)
    y *= np.exp(-tt / P["adec"]) * np.sin(np.minimum(tt / (P["atkMs"] / 1000), 1) * np.pi / 2) ** 2
    E = P["eq"]
    y = shelf(y, "low", E["bassF"], E["bassDb"]); y = bw("high", E["subHp"], y, 2); y = shelf(y, "high", E["hiF"], E["hiDb"])
    return fade(y, 60)
K = R["kick"]; kick = np.zeros((N, 2)); kick_near_bus = np.zeros(N); kick_far_bus = np.zeros(N); kcount = 0; kick_times = []
farL = 10 ** (K["farLevelDb"] / 20)
for b in range(NB):
    for spec, pat in ((K["barsA"], K["patA"]), (K["barsB"], K["patB"])):
        if not any(a <= b < e for a, e in spec): continue
        for bt, v in pat:
            s = float(np.interp((b + bt / 4) * 4, bg, tg)); kcount += 1; kick_times.append(round(s, 2))
            yn = kick_near(K["near"], v, 100 + kcount); yf = kick_far(K["far"], v, 500 + kcount)
            put(kick_near_bus, yn * v, s); put(kick_far_bus, yf * v, s + K["farDelayMs"] / 1000)
            put(kick[:, 0], yn * v, s); put(kick[:, 1], yn * v, s)                      # near-field: centre
            put(kick[:, 0], yf * v * farL, s + K["farDelayMs"] / 1000)                   # far-field: tiny delay + Haas (R later)
            put(kick[:, 1], yf * v * farL, s + (K["farDelayMs"] + K["haasMs"]) / 1000)
# far-field low end mono: high-pass the side of the kick bus
km = 0.5 * (kick[:, 0] + kick[:, 1]); ks = 0.5 * (kick[:, 0] - kick[:, 1]); ks = bw("high", K["farSideHp"], ks, 4); kick = np.stack([km + ks, km - ks], 1)
kick = bw("low", K["lp"], kick, 2)
events += kcount

# ================= SKILL 2 (fOZvAyiQgd4): trailer drums - ensemble low toms, decay shortened ~7 s -> 2.5 s, mic blend, stage spread, dynamic EQ
Tm = R["toms"]
def tom_voice(f0, decay_s, seed):
    n = int((decay_s * 1.3 + 0.2) * SR); tt = np.arange(n) / SR
    f = f0 * (1 + 0.45 * np.exp(-tt / 0.035))                                              # designed membrane pitch drop
    ph = 2 * np.pi * np.cumsum(f) / SR
    tau = decay_s / 6.907                                                                 # -60 dB at decay_s
    y = np.sin(ph) * np.exp(-tt / tau)
    y += 0.35 * np.sin(1.5 * ph) * np.exp(-tt / (tau * 0.35))                              # modes
    y += 0.18 * np.sin(2.14 * ph) * np.exp(-tt / (tau * 0.2))
    hit = bw("band", [800, 3500], noise(n, seed), 2) * np.exp(-tt / 0.012)                  # soft stick attack (single, smoothed)
    hit = sm(hit, 0.25)
    y += 0.25 * hit / (np.std(hit[:2000]) + 1e-9)
    y *= np.sin(np.minimum(tt / 0.003, 1) * np.pi / 2) ** 2
    return fade(y, 60)
toms_close = np.zeros((N, 2)); toms_room_src = np.zeros((N, 2)); toms_hall_src = np.zeros((N, 2)); toms_lfe = np.zeros(N); tom_times = []
raw7 = []; short = []
for di, D in enumerate(Tm["drums"]):
    for b in range(NB):
        for spec_name in ("barsA", "barsB"):
            if not any(a <= b < e for a, e in D[spec_name]): continue
            for hb, bt, v in D["hits"]:
                if (b % D["period"]) != hb: continue
                s = float(np.interp((b + bt / 4) * 4, bg, tg)); tom_times.append(round(s, 2))
                y_short = tom_voice(D["f0"], Tm["decaySec"], 700 + len(tom_times))
                inB = spec_name == "barsB"; MB = Tm["moodB"]
                close_g = Tm["mics"]["close"] * (MB["closeMul"] if inB else 1.0); hall_g = Tm["mics"]["hall"] * (MB["hallMul"] if inB else 1.0)
                put(toms_close, pan2(y_short * v * close_g, D["pan"] * 0.6), s)
                put(toms_room_src, pan2(y_short * v, D["pan"]), s)
                put(toms_hall_src, pan2(y_short * v * hall_g / max(Tm["mics"]["hall"], 1e-6), D["pan"] * 1.0), s)
                lfe = bw("low", Tm["lfeLp"], y_short, 2); put(toms_lfe, lfe * v * D["lfe"], s)
                events += 1
room = verb(toms_room_src, Tm["roomRt"], 41, damp=5000) * Tm["mics"]["room"]
hall = verb(toms_hall_src, Tm["hallRt"], 42, damp=4500) * Tm["mics"]["hall"]
toms = toms_close + room + hall + pan2(toms_lfe, 0) / np.sqrt(2) * Tm["lfe_gain" ] if "lfe_gain" in Tm else toms_close + room + hall + pan2(toms_lfe, 0) / np.sqrt(2) * Tm["mics"]["lfe"]
# dynamic EQ on the drum bus: find harsh band (narrow), cut default ~1.5 dB, ~3-4 dB when loud
DE = Tm["dynEq"]
def bandpass(x, f, q):
    return sg.sosfilt(sg.butter(2, [f / 2 ** (1 / (2 * q)), f * 2 ** (1 / (2 * q))], "band", fs=SR, output="sos"), x, axis=0)
def dyn_eq(x, f, q, default_db, loud_db, thresh_db):
    band = bandpass(x, f, q)
    env = sm(np.abs(band.mean(1)), 15); lv = 20 * np.log10(env / (np.max(env) + 1e-12) + 1e-9)   # rel. to band peak
    w = np.clip((lv - thresh_db) / 12.0, 0, 1)                                                   # 0 = quiet -> default cut, 1 = loud -> loud cut
    cut = default_db + (loud_db - default_db) * w
    g = 10 ** (-cut / 20)
    return x + (g - 1)[:, None] * band, float(np.max(cut)), float(np.min(cut))
drums = kick * LV["kick"] / (np.max(np.abs(kick)) + 1e-9) + toms * LV["toms"] / (np.max(np.abs(toms)) + 1e-9)
drums, deq_max, deq_min = dyn_eq(drums, DE["f"], DE["q"], DE["defaultDb"], DE["loudDb"], DE["threshDb"])
dm = 0.5 * (drums[:, 0] + drums[:, 1]); ds = 0.5 * (drums[:, 0] - drums[:, 1]); ds = bw("high", 200, ds, 4); drums = np.stack([dm + ds, dm - ds], 1)
counts["dynEqCutDb_min_max"] = [round(deq_min, 2), round(deq_max, 2)]

# ================= mix
stems = {"padA": nm(padA) * LV["padA"], "strings": nm(strings) * LV["strings"], "pedal": nm(pedal) * LV["pedal"], "padB": nm(padB) * LV["padB"],
         "swell": nm(swell) * LV["swell"], "motifLyd": pan2(nm(mL) * LV["motifLyd"], 0.15), "motifMin": pan2(nm(mM) * LV["motifMin"], -0.15), "drums": drums}
for k_ in ("motifLyd", "motifMin"): stems[k_] = stems[k_] + Mo["verbMix"] * verb(stems[k_], Mo["verbRt"], 24)
mix = sum(stems.values())
if os.environ.get("TL"):
    step = 1.5; out_ = {}
    for k_, x_ in stems.items():
        m_ = np.abs(x_).mean(1); row = []
        for a_ in np.arange(0, T, step):
            seg_ = m_[int(a_ * SR):int((a_ + step) * SR)]; row.append(round(20 * np.log10(np.sqrt(np.mean(seg_ ** 2)) + 1e-12)))
        out_[k_] = row
    print("t:", " ".join(f"{a_:g}" for a_ in np.arange(0, T, step)))
    for k_, row in out_.items(): print(k_, " ".join(str(v) for v in row))
    sys.exit()
if os.environ.get("CLICKDBG"):
    a0, a1 = [float(v) for v in os.environ["CLICKDBG"].split(",")]
    for k_, x_ in stems.items():
        m_ = x_.mean(1); e3_ = sm(np.abs(bw("high", 4000, m_, 4)), 3); e200_ = sm(np.abs(bw("high", 4000, m_, 4)), 200)
        ii = np.where(e3_[int(a0 * SR):int(a1 * SR)] > 2.5 * (e200_[int(a0 * SR):int(a1 * SR)] + 1e-6))[0]
        print(k_, sorted(set(round(a0 + i / SR, 2) for i in ii))[:20])
    sys.exit()
if os.environ.get("STEMS"):
    def obands(x):
        x = x.mean(1) if x.ndim > 1 else x; f, Pw = sg.welch(x, SR, nperseg=8192)
        return [round(10 * np.log10(Pw[(f >= c / 1.414) & (f < c * 1.414)].sum() + 1e-20), 1) for c in (31, 63, 125, 250, 500, 1000, 2000, 4000, 8000)]
    for k_, x_ in stems.items(): print(k_, obands(x_), "peak", round(float(np.max(np.abs(x_))), 3))
    sys.exit()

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
res = metrics.compute(mix, {"limiter_gr_db": gr_max}, R.get("category", "pad"), False, tb(NB), start_body_s=0.0, f_low=hz(31), bar_s=tb(1))
res["events"] = events; res["lengthSec"] = round(T, 2); res["lufs"] = round(meter.integrated_loudness(mix), 2); res["drumsInSec"] = round(tb(R["drumsIn"]), 2)
side = 0.5 * (mix[:, 0] - mix[:, 1]); mid = 0.5 * (mix[:, 0] + mix[:, 1])
hf = bw("high", 8000, mid, 4); he = np.abs(hf); spikes = int(np.sum(he > 8 * (sm(he, 50) + 1e-9)))
e3 = sm(np.abs(bw("high", 4000, mid, 4)), 3); e200 = sm(np.abs(bw("high", 4000, mid, 4)), 200); clk = np.where(e3[int(0.5 * SR):] > 2.5 * (e200[int(0.5 * SR):] + 1e-6))[0]
clicks = sorted(set(round((i + int(0.5 * SR)) / SR, 1) for i in clk))
def cent(x):
    f_, tt_, Z = sg.stft(x.mean(1), SR, nperseg=4800); P_ = np.abs(Z) ** 2; c_ = (P_ * f_[:, None]).sum(0) / (P_.sum(0) + 1e-12); return float(np.median(c_))
blocks = [s["b"] for s in R["sections"]]; sec = lambda b0, b1: mix[int(tb(b0) * SR):int(tb(b1) * SR)]
cents = [cent(sec(a, b)) for a, b in blocks]
counts["kickTimes"] = kick_times; counts["tomTimes"] = tom_times
counts["sectionStartSec"] = [round(tb(a), 2) for a, b in blocks]; counts["barSec"] = [round(tb(b + 1) - tb(b), 3) for b in range(NB)]
res["checks"] = {"side_below_120Hz_db": round(db(bw("low", 120, side, 4)) - db(bw("low", 120, mid, 4)), 1), "hf_spikes_over_8x": spikes, "click_scan_times_s": clicks[:30], "click_scan_n": len(clicks),
  "section_lufs": [round(meter.integrated_loudness(sec(a, b)), 1) for a, b in blocks], "section_centroid_hz": [round(c) for c in cents],
  "centroid_span_oct": round(float(np.log2(max(cents) / min(cents))), 2), "info": counts}
json.dump(res, open(OUT + ".stats.json", "w"), indent=1, default=float)
print(json.dumps({"score": res["score"], "pass": res["pass"], "lufs": res["lufs"], "tp": res["extra"].get("true_peak_dbtp"), "gates": res["gates"], "subs": res["subs"], "gr": round(gr_max, 2), "len": res["lengthSec"], "drumsIn": res["drumsInSec"], "checks": res["checks"]}, default=float))
