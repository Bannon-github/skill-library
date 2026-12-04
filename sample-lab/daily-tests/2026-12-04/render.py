#!/usr/bin/env python3
"""Daily 3-skill test 2026-12-04 "Cents Apart" (C major / Csus2 home, 72 BPM):
binaural chord instrument: duplicated FM chord synth, copy B +cents, hard L/R, pitch-scaled beat rates, major-7 progression (XiuEzb7ze4E, brainwave-binaural-isochronic-layers)
+ complex unison-spread wavetable pad: 3-voice WT osc w/ table spread + ring mod from silent -7 st osc, 16-voice saw w/ centre-voice octave drop + light FM, stereo-random WT/cutoff, river noise, 12 dB LP keytrack + 32-bar LFO, chorus->phaser->dist->2-band comp->note-tracked EQ cut->dotted-1/4 delay->reverb (6IiC5jUKv4A, wavetable-and-vector-morph-pads)
+ ambient loop de-sequencing: irregular fade sections, found-sound bed via feedback frequency shifter, single lead notes placed by ear, wet-only send, wall-of-sound rides (CEKBMJHj-V4, generative-ambient-drones-and-soundscapes).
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
from numba import njit as _nj
svf = dsp.svf
def runs_f(spec, ms):  # fractional-bar runs -> smoothed gain with long fades
    g = np.zeros(N)
    for a, b in spec: g[int(tb(a) * SR):min(int(tb(b) * SR), N)] = 1
    return sm(sm(g, ms / 2), ms / 2)
def srand(hz_, seed):  # smooth random modulator in [-1,1] (timbre only; never routed to pitch)
    r = np.random.default_rng(seed); k = int(SR / hz_ / 4); pts = r.uniform(-1, 1, N // k + 3)
    return np.interp(np.arange(N) / k, np.arange(len(pts)), pts)
CH = R["chords"]
# ================= KICK (soft, no click layer)
K = R["kick"]; Lk = int(0.45 * SR); tk = np.arange(Lk) / SR
fk = hz(K["rootMidi"]) * 2 ** (K["pitchSt"] * np.exp(-tk / K["tau"]) / 12)
k1 = nm(fade(np.sin(2 * np.pi * np.cumsum(fk) / SR) * np.exp(-tk / K["dec"]) * np.minimum(tk / 0.004, 1), 30)); kick = np.zeros(N)
for a, b in K["bars"]:
    bb = a
    while bb < b - 1e-9:
        for q in (0, 2):
            if bb + q / 4 < b: put(kick, k1, tb(bb) + q * BT, 1.0 if q == 0 else 0.8); events += 1
        bb += 1
kenv = sm(sm(sm(np.abs(kick), 1), 3), 150); kenv /= kenv.max() + 1e-9
# ================= WAVETABLE PAD (6IiC5jUKv4A)
W = R["wt"]; pad = np.zeros((N, 2))
lfo32 = np.sin(2 * np.pi * t / (W["lfoBars"] * BL) - np.pi / 2)       # free-running tempo-synced 32-bar LFO (not retriggered)
rnd = [srand(W["randHz"], 300 + c) for c in (0, 1)]                    # stereo random: different L/R
for ci, (b0, b1, n_, tones, root) in enumerate(CH):
    i0, i1, tt, env = chord_env(b0, b1, W["atk"], W["rel"]); n = i1 - i0
    for ch in (0, 1):
        o1 = np.zeros(n); o3 = np.zeros(n)
        for m in tones:
            f1 = hz(m + W["o1Oct"]); f2 = hz(m + W["o1Oct"] + W["ringSt"])
            ring = np.sin(2 * np.pi * f2 * tt)                          # osc 2: silent, phase reset, -7 st -> ring-mod source
            s1 = np.zeros(n)
            for v in range(W["o1Voices"]):
                ph0 = rng.uniform() if ch == 0 else None
                ph0 = (0.37 * v + 0.13 * m + 0.29 * ci) % 1             # random start phase (deterministic per note/voice)
                ph = (ph0 + f1 * tt) % 1
                pos = np.clip(W["tableSpread"][v] * 0 + W["posBase"] + (W["tableSpread"][v] - 0.5) + W["posRand"] * rnd[ch][i0:i1], 0, 1)  # table spread + stereo random WT pos
                fr_saw = saw(ph, np.full(n, f1)); fr_pul = saw(ph, np.full(n, f1)) - saw((ph + W["pw"]) % 1, np.full(n, f1))
                y = (1 - pos) * fr_saw + pos * 0.8 * fr_pul
                y = (1 - W["ringMix"]) * y + W["ringMix"] * y * ring        # second warp: ring mod from osc 2
                pv = W["o1Pans"][v]; s1 += y * (np.cos((pv + 1) * np.pi / 4) if ch == 0 else np.sin((pv + 1) * np.pi / 4)) * np.sqrt(2) / W["o1Voices"]
            o1 += s1
            f3 = hz(m + W["o3Oct"]); nv = W["o3Voices"]
            for v in range(nv):                                          # osc 3: 16-voice saw, 20 % detune, centre 2 voices drop an octave
                d = (v / (nv - 1) - 0.5) * 2 * W["o3Detune"] * 0.5          # +-0.5 st * detune -> +-10 cents static
                centre = v in (nv // 2 - 1, nv // 2)
                fv = f3 * 2 ** (d / 12) * (0.5 if centre else 1.0)
                pv = 0.0 if centre else (v / (nv - 1) - 0.5) * 1.6
                ph = ((0.61 * v + 0.17 * m) % 1 + fv * tt + W["fmIdx"] / (2 * np.pi) * s1 * 0.5) % 1   # light FM (PM) from osc 1
                dist = W["distSpread"][0] + (W["distSpread"][1] - W["distSpread"][0]) * (v / (nv - 1))   # per-voice distortion spread
                y = np.tanh(dist * saw(ph, np.full(n, fv))) / np.tanh(dist)
                o3 += y * (np.cos((pv + 1) * np.pi / 4) if ch == 0 else np.sin((pv + 1) * np.pi / 4)) * np.sqrt(2) / nv * 2.5
        x = (o1 + W["o3Level"] * o3) * env
        kt = 2 ** (W["keyTrack"] * (np.mean(tones) - 57) / 12)
        cut = W["cutoff"] * kt * 2 ** (W["lfoOct"] * lfo32[i0:i1] + W["randOct"] * rnd[ch][i0:i1] + W["envOct"] * np.minimum(tt / 1.5, 1) * np.exp(-tt / 6))
        pad[i0:i1, ch] += svf(C(x), C(cut), W["res"], 0, SR)
pad = bw("high", W["hp"], pad, 2)
Nz = W["noise"]; rv = rng.standard_normal((N, 2)); rv = bw("low", Nz["lp"], bw("high", Nz["hp"], bw("high", Nz["hp"], rv, 2), 2), 2)   # 24 dB HP river noise
rv *= (0.6 + 0.4 * np.abs(srand(3.0, 77)))[:, None]                                                     # bubbling
nenv = np.minimum(t / Nz["atk"], 1) * (1 - (1 - Nz["dip"]) * np.clip((t - Nz["atk"]) / 10, 0, 1)) * np.clip((T - t) / Nz["rel"], 0, 1)
pad += rv * nenv[:, None] * Nz["level"] * np.max(np.abs(pad))
counts["wt_cut_range"] = [int(W["cutoff"] * 2 ** -(W["lfoOct"] + W["randOct"])), int(W["cutoff"] * 2 ** (W["lfoOct"] + W["randOct"] + W["envOct"]))]
# FX 1: chorus (8 static-offset voices: no delay modulation so pitch stays dead steady)
ch_ = np.zeros_like(pad)
for j, ms in enumerate((7.1, 9.3, 11.8, 13.2, 15.7, 17.4, 19.9, 22.3)):
    ch_[:, j % 2] += dly(pad[:, j % 2], ms / 1000) / 4
pad = pad + W["chorusMix"] * ch_
# FX 2: phaser at the same 32-bar rate, small stereo offset
outp = []
for c in (0, 1):
    lf = 0.5 + 0.5 * np.sin(2 * np.pi * t / (W["lfoBars"] * BL) - np.pi / 2 + c * 2 * np.pi * W["phaserStereo"])
    fcv = W["phaserFc"] * 2 ** (1.5 * (lf - 0.5)); outp.append(phaser_spread(C(pad[:, c]), C(fcv), C(np.full(N, W["phaserSpread"])), W["phaserStages"], 0.3, W["phaserMix"], SR))
pad = np.stack(outp, 1)
# FX 3: distortion mixed low
pad = (1 - W["distMix"]) * pad + W["distMix"] * np.tanh(W["dist"] * pad / (np.max(np.abs(pad)) + 1e-9)) * np.max(np.abs(pad))
# FX 4: 2-band multiband comp at 50 %
lo, hi = dsp.lr4_split(pad.T, W["mbXover"]); lo = lo.T; hi = hi.T
gl = dsp.env_follow_gain(C(lo.mean(1)), SR, 20 * np.log10(np.max(np.abs(lo)) + 1e-9) - 10, 3.0, 0.03, 0.4)
gh = dsp.env_follow_gain(C(hi.mean(1)), SR, 20 * np.log10(np.max(np.abs(hi)) + 1e-9) - 12, 2.5, 0.01, 0.2)
pad = (1 - W["mbMix"]) * pad + W["mbMix"] * (lo * gl[:, None] + hi * gh[:, None] * 1.25)
# FX 5: EQ cut whose frequency follows the played chord root
roots = sorted(set(c[4] for c in CH)); eqd = np.zeros_like(pad); wsum = np.zeros(N)
for r_ in roots:
    gsel = runs_f([[c[0], c[1]] for c in CH if c[4] == r_], 250); fx = sg.sosfilt(dsp.biquad_sos("peak", hz(r_ + W["eqOct"]), W["eqQ"], W["eqCutDb"]), pad, axis=0)
    eqd += fx * gsel[:, None]; wsum += gsel
pad = eqd + pad * np.clip(1 - wsum, 0, 1)[:, None]
# FX 6-7: dotted-1/4 mono delay, high feedback; reverb mix down
dm = pad.mean(1); dl = np.zeros(N); dt_ = 0.75 * BL / 1; dsec = 3 * BT / 2
x_ = dm.copy()
for r_ in range(8): x_ = dly(x_, dsec) * (W["dlyFb"] if r_ else 1.0); dl += bw("low", 5000, x_, 1)
pad = pad + W["dlyMix"] * dl[:, None]
pad = pad + W["verbMix"] * nm(verb(C(pad), W["verbRt"], 11, 9000.0, 2.0)) * np.max(np.abs(pad))
rg = bars_gain(W["ride"], 2500); rg[: int(2.5 * SR)] = np.maximum(rg[: int(2.5 * SR)], W["ride"][0][2]); pad *= rg[:, None]   # (start at full: no smoothing ramp from 0)                                 # de-seq: wall-of-sound fader rides (long ramps)
# ================= BINAURAL CHORD INSTRUMENT (XiuEzb7ze4E): copy A 0 c hard L, copy B +cents hard R
Bn = R["binaural"]; bnL = np.zeros(N); bnR = np.zeros(N)
def fmchord(f, n, tt):
    idx = Bn["fmIdx1"] + (Bn["fmIdx0"] - Bn["fmIdx1"]) * np.exp(-tt / Bn["fmTau"])   # timbre envelope only, ratio fixed -> steady pitch
    return np.sin(2 * np.pi * f * tt + idx * np.sin(2 * np.pi * f * Bn["fmRatio"] * tt)) + Bn["bright"] * np.sin(2 * np.pi * 2 * f * tt + 0.5 * idx * np.sin(2 * np.pi * f * tt))
for b0, b1, n_, tones, root in CH:
    i0, i1, tt, env = chord_env(b0, b1, Bn["atk"], Bn["rel"]); n = i1 - i0
    for m in tones:
        f = hz(m); bnL[i0:i1] += fmchord(f, n, tt) * env / 4
        bnR[i0:i1] += fmchord(f * 2 ** (Bn["cents"] / 1200), n, tt) * env / 4
bgate = runs_f(Bn["runs"], 1800); binp = np.stack([bnL, bnR], 1) * bgate[:, None]   # de-seq: irregular entries/exits
binv = nm(verb(C(np.stack([binp.mean(1)] * 2, 1)), 5.0, 21, 8000.0, 2.2))           # separate, centred send fed by both copies
# measured L/R partial offset check at the lowest chord tone (skill step 6)
seg = slice(int(tb(18) * SR), int(tb(19) * SR)); fL = np.abs(np.fft.rfft(bnL[seg] * np.hanning(seg.stop - seg.start), 2 ** 20)); fR = np.abs(np.fft.rfft(bnR[seg] * np.hanning(seg.stop - seg.start), 2 ** 20))
fq = np.fft.rfftfreq(2 ** 20, 1 / SR); band = (fq > 140) & (fq < 155)
counts["binaural_check_Dm7_D3"] = {"L_Hz": round(float(fq[band][np.argmax(fL[band])]), 2), "R_Hz": round(float(fq[band][np.argmax(fR[band])]), 2), "cents": Bn["cents"]}
# ================= DE-SEQUENCING LAYERS (CEKBMJHj-V4)
D = R["desq"]
# found-sound bed: soft noise grains (no hard edges) loosely on the beat grid, pitched down, through a feedback frequency shifter with sweeping shift
grains = np.zeros(N); gt = 0.0; gi = 0
while gt < T - 2:
    L_ = rng.uniform(*D["grainLen"]); n = int(L_ * SR); e = np.sin(np.pi * np.arange(n) / n) ** 2
    fcg = D["grainHz"][gi % len(D["grainHz"])] * 0.5                     # pitched down an octave
    y = bw("low", fcg * 1.3, bw("high", fcg / 1.3, rng.standard_normal(n), 2), 2) * e; put(grains, y, gt); gi += 1
    gt += BT * [1.5, 1, 2.5, 1, 2][gi % 5]
from scipy.signal import hilbert
shift = np.interp(t, [0, T], D["fsShift"]); phs = 2 * np.pi * np.cumsum(shift) / SR
def fshift(x): return np.real(hilbert(x) * np.exp(1j * phs))
fb = np.zeros(N)
for _ in range(4): fb = fshift(grains + D["fsFb"] * dly(fb, 0.09))        # feedback loop approximated by 4 passes through a 90 ms delay
fb = bw("low", D["fsLp"], fb, 2); bed = pan2(nm(fb), -0.2) / np.sqrt(2)
bed = bed + 0.5 * nm(verb(C(bed), 4.0, 31)) * np.max(np.abs(bed)); bed *= runs_f(D["bed"], D["fade"] * 2000)[:, None]
# field recording: wind-like band noise, delayed, entering where the bed is thin
fr = bw("low", 2400, bw("high", 250, rng.standard_normal((N, 2)), 2), 2) * (0.7 + 0.3 * srand(0.4, 91))[:, None]
fr = fr + 0.4 * np.stack([dly(fr[:, 1], 0.42), dly(fr[:, 0], 0.55)], 1); fr *= runs_f(D["field"], D["fade"] * 2000)[:, None]
# lead: single notes placed by ear at irregular points; wet-only send = reverb + chorus + delay + octave-up
def pluck(m, L=3.0):
    Ln = int(L * SR); tt = np.arange(Ln) / SR; f = hz(m); y = np.zeros(Ln)
    for k, a in ((1, 1), (2, .4), (3, .18), (4, .08)): y += a * np.sin(2 * np.pi * f * k * tt) * np.exp(-tt * (0.8 + 0.6 * k))
    return fade(y * np.minimum(tt / D["leadAtk"], 1) ** 2, 400)
ld = np.zeros(N); lu = np.zeros(N)
for bpos, m in D["lead"]: put(ld, pluck(m), tb(bpos)); put(lu, pluck(m + 12, 2.0), tb(bpos)); events += 1
ld = bw("low", D["leadLp"], ld, 2); lead = pan2(ld, 0.25) / np.sqrt(2) * D["leadDry"]
send = np.stack([ld + D["octUp"] * lu, ld + D["octUp"] * lu], 1)
send = send + 0.5 * np.stack([dly(send[:, 0], 11.3e-3), dly(send[:, 1], 17.9e-3)], 1)
send = send + 0.45 * np.stack([dly(send[:, 0], 3 * BT / 2), dly(send[:, 1], 3 * BT)], 1)
leadwet = nm(verb(C(send), 6.0, 41, 7500.0, 2.4)); leadwet = bw("low", 6000, leadwet, 2)
# ================= BASS (mono roots, beats 1 and 3)
Ba = R["bass"]; bs = np.zeros(N)
for a, b in Ba["bars"]:
    for bb in range(a, b):
        root = [c[4] for c in CH if c[0] <= bb < c[1]][0]
        for q in (0, 2):
            Ln = int(1.9 * BT * SR); tt = np.arange(Ln) / SR; ph = (hz(root) * tt) % 1
            put(bs, fade((np.sin(2 * np.pi * ph) + Ba["triMix"] * tri(ph)) * np.minimum(tt / 0.006, 1) * np.exp(-tt / 2.5), 40), tb(bb) + q * BT)
bs = bw("low", Ba["lp"], bs, 2) * (1 - 0.3 * np.clip(kenv * 1.5, 0, 1))
# layer-set fingerprint per bar -> check no two 8-bar windows match (de-seq render check)
lay = {"pad": bars_gain(W["ride"], 1), "bin": bgate, "bed": runs_f(D["bed"], 1), "field": runs_f(D["field"], 1), "kick": runs_f(K["bars"], 1), "bass": runs_f(Ba["bars"], 1)}
fp = [tuple(sorted(k_ + ("" if v_[int(tb(bb + 0.5) * SR)] > 0.8 else "~") for k_, v_ in lay.items() if v_[int(tb(bb + 0.5) * SR)] > 0.3)) + tuple(1 for bp, _ in D["lead"] if bb <= bp < bb + 1) for bb in range(NB)]
wins = [tuple(fp[i:i + 8]) for i in range(NB - 7)]; counts["desq_8bar_windows"] = len(wins); counts["desq_unique_windows"] = len(set(wins))
# ================= MIX
LV = R["levels"]
stems = {"pad": nm(pad) * LV["pad"], "bin": nm(binp) * LV["bin"], "binverb": binv * LV["binverb"], "bed": nm(bed) * LV["bed"], "field": nm(fr) * LV["field"],
         "lead": nm(lead) * LV["lead"], "leadwet": leadwet * LV["leadwet"],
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
