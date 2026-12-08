#!/usr/bin/env python3
"""Daily 3-skill test 2026-12-08 "Break Lantern" (G minor, Gm-F-Dm-F, 80 BPM half-time ambient breakbeat, 26 bars):
g11aNq3C7gg ambient breakbeat drum bed, FA2iwomjy8M two-layer bass sub-first, UC2hLWImUEA phaser on the reverb return.
usage: render.py recipe.json out.wav"""
import sys, os, json, numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy import signal as sg
from scipy.signal import lfilter
LAB = os.environ.get("LAB", "/workspace/skill-library/sample-lab"); sys.path.insert(0, LAB + "/engine")
import dsp, metrics
SR = 48000
R = json.load(open(sys.argv[1])); OUT = sys.argv[2]
NB = R["bars"]; BL = 240 / R["bpm"]; BT = BL / 4; tb = lambda x: x * BL
T = NB * BL + R["tailSec"]; N = int(T * SR); t = np.arange(N) / SR
hz = lambda m: 440 * 2 ** ((m - 69) / 12); C = np.ascontiguousarray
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
def square(ph, f):
    dt = f / SR; y = np.where(ph < 0.5, 1.0, -1.0) + blep(ph, dt); return y - blep((ph + 0.5) % 1.0, dt)
def verb(x, rt, seed, damp=9000.0, size=1.8, mod=0.0, diff=0.75, pre=0.02):
    l, r = dsp.fdn_reverb(C(x[:, 0]), C(x[:, 1]), SR, float(rt), size, damp, pre, mod, diff, 0.0, seed); return np.stack([l, r], 1)
def runs(spec, ms=300):
    g = np.zeros(N)
    for a, b, *_ in spec: g[int(tb(a) * SR):min(int(tb(b) * SR), N)] = 1
    return sm(sm(g, ms / 2), ms / 2)
def inr(bar, spec): return any(a <= bar < b for a, b, *_ in spec)
db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
def peq(x, f, gdb, q):
    A = 10 ** (gdb / 40); w0 = 2 * np.pi * f / SR; al = np.sin(w0) / (2 * q)
    b = [1 + al * A, -2 * np.cos(w0), 1 - al * A]; a = [1 + al / A, -2 * np.cos(w0), 1 - al / A]; return lfilter(b, a, x, axis=0)
def noise(n, seed): return np.random.default_rng(seed).standard_normal(n)
def osc_fixed(m, n, shape="saw", det=0.0, ph0=0.0):
    f = hz(m) * 2 ** (det / 12); ph = (ph0 + np.arange(n) * f / SR) % 1
    return square(ph, f) if shape == "square" else saw(ph, f)
def adsr_perc(n, atk_ms, dec, sus, sdec):
    tt = np.arange(n) / SR
    e = sus + (1 - sus) * np.exp(-tt / dec); e *= np.exp(-tt / sdec) if sus > 0 else 1
    return e * np.minimum(tt / (atk_ms / 1000), 1)
counts = {}; events = 0; LV = R["levels"]; CH = R["chords"]

# ================= SKILL 1 (g11aNq3C7gg) s1: pad foundation - chords, middle notes up an octave, long deep reverb
Pd = R["pad"]; pad = np.zeros((N, 2))
ov = Pd.get("overlapSec", 1.2)
for b in range(0, NB, 2):
    c = CH[b]; L_ = min(2 * BL + ov, T - tb(b)); n = int(L_ * SR); seg = np.zeros((n, 2))
    for m in c["tones"]:
        for v in range(Pd["voices"]):
            det = (v - (Pd["voices"] - 1) / 2) * Pd["detune"]; y = osc_fixed(m, n, "saw", det, v * 0.37)
            p = ((v / max(Pd["voices"] - 1, 1)) * 2 - 1) * 0.6; seg += pan2(y, p) / (Pd["voices"] * len(c["tones"]))
    if Pd.get("centreMix", 0) > 0:   # centred undetuned voice per chord tone: anchors the low-mids so detuned side voices don't beat there
        ctr_ = np.zeros(n)
        for m in c["tones"]: ctr_ += osc_fixed(m, n, "saw")
        seg += Pd["centreMix"] * pan2(ctr_ / len(c["tones"]), 0.0) / np.sqrt(2)
    tt = np.arange(n) / SR
    atk = 0.25 if b == 0 else 0.9          # first chord starts already up (intro pad present from t=0)
    env = np.minimum(tt / atk, 1) * np.clip((L_ - tt) / ov, 0, 1) ** 1.5
    put(pad, seg * env[:, None], tb(b))
pad = bw("high", Pd["hp"], bw("low", Pd["lp"], pad))
pad = pad + Pd["verbMix"] * verb(pad, Pd["verbRt"], 21, damp=6000)
# intro: chords opened up by a slow filter/fade over openBars
op = np.clip(t / (Pd["openBars"] * BL), 0, 1); pad = bw("low", 700, pad) * (1 - op)[:, None] + pad * op[:, None]
Sh = Pd["shim"]; shim = np.zeros((N, 2))
for b in range(0, NB, 2):
    if not inr(b, Sh["bars"]): continue
    c = CH[b]; L_ = min(2 * BL + 1.5, T - tb(b)); n = int(L_ * SR); seg = np.zeros((n, 2))
    for m in [x + 12 for x in c["tones"]]:
        for v in range(Sh["voices"]):
            det = (v - (Sh["voices"] - 1) / 2) / ((Sh["voices"] - 1) / 2) * Sh["detune"]; y = osc_fixed(m, n, "saw", det, v * 0.19)
            p = (v / (Sh["voices"] - 1)) * 2 - 1; seg += pan2(y, p) / (Sh["voices"] * 3)
    tt = np.arange(n) / SR; env = np.minimum(tt / 1.0, 1) * np.clip((L_ - tt) / 1.5, 0, 1) ** 1.5
    put(shim, seg * env[:, None], tb(b))
shim = bw("high", Sh["hp"], bw("low", Sh["lp"], shim)); shim = shim + 0.5 * verb(shim, 4.0, 22)

# ================= SKILL 1 s2: spine - basic kick/snare, every second snare a different sample
Sp = R["spine"]; kick = np.zeros(N); snA = np.zeros(N); snB = np.zeros(N); sn_i = 0
for b in range(NB):
    if not inr(b, Sp["bars"]): continue
    for bt, v in Sp["kick"]:
        n = int(0.7 * SR); tt = np.arange(n) / SR; f_ = Sp["kickF0"] * (1 + (Sp["kickSweep"] - 1) * np.exp(-tt / 0.025))
        y = np.sin(2 * np.pi * np.cumsum(f_) / SR) * np.exp(-tt / Sp["kickDec"]) * np.sin(np.minimum(tt / (Sp.get("kickAtkMs", 3) / 1000), 1) * np.pi / 2) ** 2
        y = y + Sp.get("kickClick", 0.0) * bw("band", [1500, 5000], noise(n, 77 + b)) * np.exp(-tt / 0.004)
        put(kick, fade(y, 40) * v, tb(b) + bt * BT); events += 1
    for bt, v in Sp["snare"]:
        kind = sn_i % 2; sn_i += 1; S_ = Sp["snareA"] if kind == 0 else Sp["snareB"]
        n = int(0.6 * SR); tt = np.arange(n) / SR; atk = np.minimum(tt / (Sp["snareAtkMs"] / 1000), 1)
        body = np.sin(2 * np.pi * S_["tone"] * tt) * np.exp(-tt / (S_["dec"] * 0.7))
        nz = bw("band", S_["noise"], noise(n, 300 + sn_i)) * np.exp(-tt / S_["dec"])
        if Sp.get("snareSmoothMs"):
            nz = sm(nz, Sp["snareSmoothMs"]) * 3.0
        atk = np.sin(np.minimum(tt / (Sp["snareAtkMs"] / 1000), 1) * np.pi / 2) ** 2
        nz_atk = np.sin(np.minimum(tt / (Sp.get("snareNoiseAtkMs", Sp["snareAtkMs"]) / 1000), 1) * np.pi / 2) ** 2
        y = 0.7 * body * atk + 0.6 * nz / (np.std(nz[:2000]) + 1e-9) * 0.3 * nz_atk
        put(snA if kind == 0 else snB, fade(y, 40) * v, tb(b) + bt * BT); events += 1
kick = peq(kick, Sp["kickDip"][0], Sp["kickDip"][1], 1.0)
snare = snA + snB
if "snareLp" in Sp: snare = bw("low", Sp["snareLp"], snare, 4)

# ================= SKILL 1 s3/s4: top loop = break with lows/mids cut (HP ~500), phrase-end swap to a different break
Tp = R["top"]
def tophit(kind, seed):
    n = int(0.45 * SR); tt = np.arange(n) / SR; atk = np.sin(np.minimum(tt / (Tp["atkMs"] / 1000), 1) * np.pi / 2) ** 2
    if kind == "t":   # soft damped mid tom: tonal body ~330 Hz + low-mid noise 0.8-2.5k
        y = np.sin(2 * np.pi * 330 * tt) * np.exp(-tt / 0.09) + 0.5 * bw("band", [800, 2500], noise(n, seed)) * np.exp(-tt / 0.07)
    else:             # soft brush: noise 1.2-3.2k, slow-ish swell
        y = bw("band", [1200, 3200], noise(n, seed)) * np.exp(-tt / 0.07)
    return fade(y * atk, 40)
loops = {}
for name in ("loopA", "loopB"):
    buf = np.zeros(int(2 * BL * SR))
    for j, (bt, kind, v) in enumerate(Tp[name]): put(buf, tophit(kind, 800 + j * 3 + (0 if name == "loopA" else 50)), bt * BT, v)
    loops[name] = buf
top = np.zeros(N); swaps = []
b = 0
while b < NB:
    if not inr(b, Tp["bars"]): b += 1; continue
    if inr(b + 1, Tp["bars"]):                      # place 2-bar break loops on 2-bar grid
        put(top, loops["loopA"], tb(b)); events += len(Tp["loopA"]); b += 2
    else:
        put(top, loops["loopA"][:int(BL * SR)], tb(b)); b += 1
for b in range(NB):                                  # phrase end (last bar of each 4-bar phrase): swap in break B, clean 30 ms gap at the joins
    if not inr(b, Tp["bars"]) or b % Tp["swapEveryBars"] != Tp["swapEveryBars"] - 1 or b == Tp["bars"][0][0]: continue
    i0, i1 = int(tb(b) * SR), min(int(tb(b + 1) * SR), N); top[i0:i1] = 0
    seg = loops["loopB"][int(BL * SR):int(2 * BL * SR)][:i1 - i0].copy()
    k = int(0.03 * SR); seg[:k] *= np.linspace(0, 1, k) ** 0.5; seg[-k:] *= np.linspace(1, 0, k) ** 0.5
    top[i0:i0 + len(seg)] += seg * (10 ** (Tp.get("swapGainDb", 0) / 20)); swaps.append(b); events += len(Tp["loopB"])
top = bw("low", Tp["lp"], bw("high", Tp["hp"], top, Tp.get("hpOrder", 4)))
counts["topSwapBars"] = swaps
f_, Pw = sg.welch(top[int(tb(4) * SR):int(tb(22) * SR)], SR, nperseg=16384)
counts["topBelow300Hz_vs_peak_db"] = round(10 * np.log10(Pw[f_ < 300].sum() / Pw.max() + 1e-20), 1)

# ================= SKILL 1 s5: drum bus saturation (mild + crunchy highs)
Sa = R["sat"]
drums_pre = pan2(nm(kick) * LV["kick"], 0) / np.sqrt(2) + pan2(nm(snare) * LV["snare"], 0) / np.sqrt(2) + pan2(nm(top) * LV["top"], 0) / np.sqrt(2)
d_ = drums_pre / (np.max(np.abs(drums_pre)) + 1e-9)
drums = np.tanh(Sa["drive"] * d_) / Sa["drive"]
hi = bw("high", Sa["hiHp"], d_); drums = drums + Sa["hiMix"] * (np.tanh(Sa["hiDrive"] * hi) / Sa["hiDrive"] - hi) * 0.5
drums = drums * (np.max(np.abs(drums_pre)) / (np.max(np.abs(drums)) + 1e-9))

# ================= SKILL 1 s6: 4-bar call melody fading in/out with half-bar gaps + brighter response filling the gaps; bridge = one melodic instrument
def tone(m, dur, bright=1.0, atk=0.06, dec=0.6):
    n = int((dur + 0.6) * SR); tt = np.arange(n) / SR; f = hz(m); ph = (tt * f) % 1
    y = 0.5 * osc_fixed(m, n, "saw") + 0.5 * np.sin(2 * np.pi * f * tt) + 0.15 * bright * np.sin(4 * np.pi * f * tt)
    env = np.minimum(tt / atk, 1) * (0.3 + 0.7 * np.exp(-tt / dec)) * np.clip((dur + 0.4 - tt) / 0.4, 0, 1)
    return fade(bw("low", 3200 * bright, y) * env, 50)
Me = R["melody"]
def mel(pattern, period_bars, bars_spec, bright):
    out = np.zeros(N); cnt = 0
    for b in range(0, NB, period_bars):
        for bt, m, d in pattern:
            bb = b + bt / 4
            if bb >= NB or not inr(int(bb), bars_spec): continue
            y = tone(m, d * BT, bright); i = int(tb(bb) * SR)
            # fade in/out per note (half-bar gaps are in the pattern): gentle attack already, add swell shape
            sw = np.sin(np.minimum(np.arange(len(y)) / SR / 0.12, 1) * np.pi / 2); put(out, y * sw, tb(bb)); cnt += 1
    return out, cnt
call, c1 = mel(Me["call"], 4, Me["callBars"], 0.9); resp, c2 = mel(Me["resp"], 4, Me["respBars"], 1.3); events += c1 + c2
Br = Me["bridge"]; bridge = np.zeros(N)
for bt, m, d in Br["notes"]:
    bb = Br["bars"][0][0] + bt / 4
    if bb >= NB: continue
    put(bridge, tone(m, d * BT, 0.8, atk=0.02, dec=1.2), tb(bb)); events += 1
d_ = int(0.75 * BT * SR)   # piano-like bridge: dotted-1/8 delay + reverb
bd = np.zeros_like(bridge)
for j in range(1, 4): bd += np.pad(bridge, (d_ * j, 0))[:N] * 0.35 ** j
bridgeS = pan2(bridge, -0.15) + 0.35 * pan2(bd, 0.3); bridgeS = bridgeS + 0.5 * verb(bridgeS, 3.5, 23)

# ================= SKILL 2 (FA2iwomjy8M): two-layer bass, sub-first
Ba = R["bass"]; sub = np.zeros(N); high = np.zeros((N, 2)); subinfo = []
def bass_note(m, dur, P_, shape, voices=1, detune=0.0):
    n = int((dur + 0.25) * SR); tt = np.arange(n) / SR
    y = np.zeros(n) if voices == 1 else np.zeros((n, 2))
    for v in range(voices):
        det = 0 if voices == 1 else (v - (voices - 1) / 2) / ((voices - 1) / 2) * detune
        o = osc_fixed(m, n, shape, det, v * 0.29)
        if voices == 1: y += o
        else: y += pan2(o, ((v / (voices - 1)) * 2 - 1) * 0.7)
    y /= voices
    fenv = np.exp(-tt / P_["fdec"]); fc_lo = P_["closedHz"]; fc_hi = P_["closedHz"] + P_["envHz"]
    y = bw("low", fc_lo, y) * (1 - fenv)[(...,) + (None,) * (y.ndim - 1)] + bw("low", fc_hi, y) * fenv[(...,) + (None,) * (y.ndim - 1)]
    aenv = adsr_perc(n, P_["atkMs"], P_["adec"], P_["sus"], P_["sdec"]) * np.clip((dur + 0.2 - tt) / 0.15, 0, 1)
    return fade(y * aenv[(...,) + (None,) * (y.ndim - 1)], 30)
bass_notes = []
for b in range(NB):
    if not inr(b, Ba["bars"]): continue
    root = CH[b]["root"]
    cands = [root + 12 * k for k in range(-3, 4)]
    lo_, hi_ = Ba["sub"]["f0"]; ctr = np.sqrt(lo_ * hi_)
    inb = [m for m in cands if lo_ <= hz(m) <= hi_]
    if inb: m_sub = min(inb, key=lambda m: abs(np.log(hz(m) / ctr)))
    else:   # no octave inside 40-60: take the nearest octave, preferring the one above (stays <= 80 Hz)
        up = [m for m in cands if hz(m) > hi_]; m_sub = min(up, key=hz) if up else max(cands, key=hz)
    for bt, d in Ba["rhythm"]:
        s0 = tb(b) + bt * BT
        put(sub, bass_note(m_sub, d * BT, Ba["sub"], "square"), s0)
        if not inr(b, Ba["bridgeSubOnly"]):
            put(high, bass_note(m_sub + Ba["high"]["oct"], d * BT, Ba["high"], "square", Ba["high"]["voices"], Ba["high"]["detune"]), s0)
        bass_notes.append((m_sub, round(hz(m_sub), 1))); events += 1
high = bw("high", Ba["high"]["hp"], high, Ba["high"].get("hpOrder", 4))
for _ in range(Ba["high"].get("hpPasses", 1) - 1): high = bw("high", Ba["high"]["hp"], high, Ba["high"].get("hpOrder", 4))           # FA2 s5 low-cut the high layer
kenv = sm(np.abs(kick), 5); kenv /= kenv.max() + 1e-9
sub = sub * (1 - Ba["duck"] * np.clip(kenv * 1.5, 0, 1))
counts["bassSubNotes"] = sorted(set(bass_notes))
f_, Pw = sg.welch(sub[int(tb(4) * SR):int(tb(22) * SR)], SR, nperseg=65536); sel = (f_ > 20) & (f_ < 400)
counts["subPeakHz"] = round(float(f_[sel][np.argmax(Pw[sel])]), 1)
f_, Pw = sg.welch(high[int(tb(4) * SR):int(tb(22) * SR)].mean(1), SR, nperseg=65536)
counts["highLayerBelow90Hz_vs_peak_db"] = round(10 * np.log10(Pw[f_ < 90].sum() / Pw[f_ > 20].max() + 1e-20), 1)

# ================= SKILL 1 s7 / outro: one instrument left (pad) -- handled by section gating
stems = {"pad": nm(pad) * LV["pad"], "shim": nm(shim) * LV["shim"], "drums": drums,
         "call": pan2(nm(call) * LV["call"], 0.2), "resp": pan2(nm(resp) * LV["resp"], -0.25), "bridge": nm(bridgeS) * LV["bridge"],
         "sub": pan2(nm(sub) * LV["sub"], 0) / np.sqrt(2), "high": nm(high) * LV["high"]}
for k_ in ("call", "resp"): stems[k_] = stems[k_] + 0.25 * verb(stems[k_], 2.8, 24)

# ================= SKILL 3 (UC2hLWImUEA): phaser on the reverb return
Rt = R["ret"]; send = np.zeros((N, 2))
srcmap = {"snare": pan2(nm(snare) * LV["snare"], 0) / np.sqrt(2), "melody": stems["call"] + stems["resp"]}
for k_, g_ in Rt["sendParts"].items(): send += srcmap[k_] * g_
send *= Rt["send"]
wet = verb(send, Rt["rt"], 31, damp=7000, diff=Rt["diffusion"], pre=Rt["predelay"])      # 100% wet return, 150 ms predelay, 5 s decay
Ph = Rt["phaser"]; spr = Ph["spread"]
pl = dsp.phaser(C(wet[:, 0]), Ph["rate"], Ph["depth"], Ph["fb"], Ph["stages"], Ph["mix"], 0.0, SR)
pr = dsp.phaser(C(wet[:, 1]), Ph["rate"], Ph["depth"], Ph["fb"], Ph["stages"], Ph["mix"], np.pi * spr, SR)
ret = np.stack([pl, pr], 1) * Rt["return"]
stems["ret"] = ret * LV["ret"] / (np.sqrt(np.mean(send ** 2)) + 1e-9)
mix = sum(stems.values())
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
res = metrics.compute(mix, {"limiter_gr_db": gr_max}, R.get("category", "pad"), False, NB * BL, start_body_s=0.0, f_low=hz(31), bar_s=BL)
res["events"] = events; res["lengthSec"] = round(T, 2); res["lufs"] = round(meter.integrated_loudness(mix), 2); res["drumsInSec"] = round(tb(R["drumsIn"]), 2)
side = 0.5 * (mix[:, 0] - mix[:, 1]); mid = 0.5 * (mix[:, 0] + mix[:, 1])
hf = bw("high", 8000, mid, 4); he = np.abs(hf); spikes = int(np.sum(he > 8 * (sm(he, 50) + 1e-9)))
e3 = sm(np.abs(bw("high", 4000, mid, 4)), 3); e200 = sm(np.abs(bw("high", 4000, mid, 4)), 200); clk = np.where(e3[int(0.5 * SR):] > 2.5 * (e200[int(0.5 * SR):] + 1e-6))[0]
clicks = sorted(set(round((i + int(0.5 * SR)) / SR, 1) for i in clk))
def cent(x):
    f_, tt_, Z = sg.stft(x.mean(1), SR, nperseg=4800); P_ = np.abs(Z) ** 2; c_ = (P_ * f_[:, None]).sum(0) / (P_.sum(0) + 1e-12); return float(np.median(c_))
blocks = [s["b"] for s in R["sections"]]; sec = lambda b0, b1: mix[int(tb(b0) * SR):int(tb(b1) * SR)]
cents = [cent(sec(a, b)) for a, b in blocks]
# drum entry time: first kick onset
kk = np.abs(kick); on = np.where(kk > 0.05 * kk.max())[0]
counts["kickOnsetSec"] = round(float(on[0] / SR), 2) if len(on) else None
res["checks"] = {"side_below_120Hz_db": round(db(bw("low", 120, side, 4)) - db(bw("low", 120, mid, 4)), 1), "hf_spikes_over_8x": spikes, "click_scan_times_s": clicks[:30], "click_scan_n": len(clicks),
  "section_lufs": [round(meter.integrated_loudness(sec(a, b)), 1) for a, b in blocks], "section_centroid_hz": [round(c) for c in cents],
  "centroid_span_oct": round(float(np.log2(max(cents) / min(cents))), 2), "info": counts}
json.dump(res, open(OUT + ".stats.json", "w"), indent=1, default=float)
print(json.dumps({"score": res["score"], "pass": res["pass"], "lufs": res["lufs"], "tp": res["extra"].get("true_peak_dbtp"), "gates": res["gates"], "subs": res["subs"], "gr": round(gr_max, 2), "len": res["lengthSec"], "drumsIn": res["drumsInSec"], "checks": res["checks"]}, default=float))
