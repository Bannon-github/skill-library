#!/usr/bin/env python3
"""Daily 3-skill test 2026-12-16 (E minor, 96 BPM, 32 bars). 32xOzCW3M78 self-running ambient set (60 s one-shot MSEG, follower swaps,
always-on mono drone); ra-mZivYchk three-part Operator snare/kick; yQkspYcBuvU breakdown-and-break root hold + transform reprise.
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
def gsec(ranges, xf=0.05): return gate([tuple(x) for x in ranges], xf)
def ramp(b0, b1, up=True):
    r = np.clip((t - tb(b0)) / (tb(b1) - tb(b0)), 0, 1); return r if up else 1 - r
def lp_arr(x, fc, q=0.707):
    if x.ndim == 1: return dsp.svf(C(x), C(fc), q, 0, SR)
    return np.stack([dsp.svf(C(x[:, c]), C(fc), q, 0, SR) for c in (0, 1)], 1)
def sidehp(x, f):
    m_, s_ = ms(x); s_ = bw("high", f, s_, 4); return np.stack([m_ + s_, m_ - s_], 1)

# ================= 32xO project-level one-shot MSEG (~60 s, bipolar up/down/back), fired by a dummy note at t=0
Mg = R["mseg"]; tm = t - Mg["fireAt"]
mseg = np.where((tm >= 0) & (tm < Mg["lenSec"]), np.sin(2 * np.pi * np.clip(tm, 0, None) / Mg["lenSec"]), 0.0); mseg = sm(mseg, 50)

# ================= chord pad (inverted MSEG on brightness -> counter-motion vs arp)
P = R["pad"]; padr = np.zeros((N, 2))
def ampenv(n, atk, rel, L_, sh=2.0):
    tt = np.arange(n) / SR; return (np.sin(np.minimum(tt / atk, 1) * np.pi / 2) ** sh) * np.clip((L_ - tt) / rel, 0, 1) ** 1.5
for a, b, c in HARM:
    if not any(x0 <= a < x1 for x0, x1 in P["bars"]): continue
    L_ = min(tb(b) - tb(a) + P["rel"], T - tb(a)); n = int(L_ * SR); e = ampenv(n, P["introAtk"] if a == 0 else (P["themeAtk"] if a == P["bars"][1][0] else P["atk"]), P["rel"], L_, 2.0 if a > 0 else 1.0)
    for vi, m in enumerate(V[c]):
        for ui, cents in enumerate(P["unisonC"]):
            for ch in (0, 1):
                cc = cents * (1 if ch == 0 else -1) if cents else 0.0
                y = osc(m, n, cc, ph0=(vi * 0.31 + ui * 0.17 + ch * 0.5) % 1)
                buf = np.zeros((n, 2)); buf[:, ch] = y * e / len(P["unisonC"]); put(padr, buf, tb(a))
padcut = P["lp"] * 2 ** (P["msegOct"] * mseg)
pad = lp_arr(padr, padcut, 0.8); pad = bw("high", 110, pad, 2)
pad = nm(pad); pad = pad + P["wet"] * nm(verb(pad, P["verbRt"], 21, damp=10000, size=2.0))
pad = sidehp(pad, P["sideHp"]); pad = nm(pad) * P["lvl"]

# ================= yQks held root pad across the break (single E note, steady)
RP = R["rootPad"]; a0, a1 = tb(RP["bars"][0]), tb(RP["bars"][1]); n = int((a1 - a0 + RP["rel"]) * SR); tt = np.arange(n) / SR
e = (np.sin(np.minimum(tt / RP["atk"], 1) * np.pi / 2) ** 2) * np.clip((a1 - a0 + RP["rel"] - tt) / RP["rel"], 0, 1) ** 2
rp = np.zeros((N, 2))
for k, m in enumerate(RP["notes"]):
    for ch, cc in ((0, -5), (1, 5)):
        buf = np.zeros((n, 2)); buf[:, ch] = osc(m, n, cc if m > 45 else 0, ph0=0.2 * k + 0.5 * ch) * e; put(rp, buf, a0)
rp = lp_arr(rp, np.full(N, float(RP["lp"])), 0.7); rp = rp + 0.3 * nm(verb(rp, 5.0, 23, damp=6000)) * np.max(np.abs(rp))
rp = sidehp(rp, 150); rootpad = nm(rp) * RP["lvl"]; counts["rootHold"] = "E2+E3 bars %d-%d" % tuple(RP["bars"])

# ================= 32xO FM arp (fixed pitches, less-regular mask, velocity), MSEG + brightness
A = R["arp"]; arp = np.zeros(N); arpenv = np.zeros(N); na = 0; AG = gsec(A["bars"])
for bar in range(NB):
    if not any(x0 <= bar < x1 for x0, x1 in A["bars"]): continue
    c = chord_at(bar)
    for st in range(8):
        if not A["mask"][st]: continue
        m = R["arpNotes"][c][A["order"][st]]; s0 = tb(bar) + st * BEAT / 2; n = int((A["dec"] * 4) * SR); tt = np.arange(n) / SR; f = hz(m)
        idx = A["index"] * (0.5 + 0.5 * A["vel"][st]) * np.exp(-tt / A["idxDec"])
        y = np.sin(2 * np.pi * f * tt + idx * np.sin(2 * np.pi * f * A["ratio"] * tt))
        ev = env_ad(n, A["atkMs"] / 1000, A["dec"]); put(arp, fade(y * ev * A["vel"][st], 30), s0); put(arpenv, ev * A["vel"][st], s0); na += 1
counts["arpNotes"] = na
arp = lp_arr(arp, A["lp"] * 2 ** (A["msegOct"] * mseg)); arp = bw("low", A["ceil"], bw("high", 180, arp, 2), 8)
arp = arp * AG * (1 - ramp(*A["peel"]) * (t < tb(A["bars"][1][0])))
arp = nm(arp)

# ================= 32xO occasional noisy/plucky layer + slow RMS follower -> arp dry down, reverb send up, drone up
Nz = R["noise"]; nzl = np.zeros((N, 2)); nr = np.random.default_rng(R["seed"] + 7)
for bar, bt in Nz["hits"]:
    n = int(Nz["len"] * SR); tt = np.arange(n) / SR; w = nr.standard_normal((n, 2))
    w = bw("low", Nz["bp"][1], bw("high", Nz["bp"][0], w, 2), 2); ev = env_ad(n, Nz["atkMs"] / 1000, 0.3)[:, None]
    put(nzl, fade(w * ev, 60), tb(bar) + bt * BEAT)
nzl = nzl + 0.4 * nm(verb(nzl, 3.0, 31, damp=7000)) * np.max(np.abs(nzl)); nzl = nm(nzl) * Nz["lvl"]
fol = np.sqrt(sm(nzl.mean(1) ** 2, Nz["followMs"])); fol = np.clip(fol / (fol.max() + 1e-9), 0, 1)
arp_dry = arp * (1 - Nz["dryDuck"] * fol)
arp_wet = nm(verb(pan2(arp * (A["send"] * (1 + Nz["sendBoost"] * fol)), 0), A["verbRt"], 33, damp=8000, size=1.8))
arp_wet *= A["send"] * 1.5
dl = np.stack(dsp.stereo_delay(C(arp_dry), C(arp_dry), SR, 0.75 * BEAT, 0.75 * BEAT, 0.3, 0.3, 0.0, 0.0, 1, 300.0, 4000.0, 0.0, 0.0, 0.0), 1)
arp_st = pan2(arp_dry, 0.1) * float(os.environ.get("AD", 1)) + 0.25 * dl * float(os.environ.get("ADL", 1)) + arp_wet * float(os.environ.get("AW", 1)); arp_st = sidehp(arp_st, 150) * A["lvl"]
counts["followerMaxDuckDb"] = round(float(-20 * np.log10(1 - Nz["dryDuck"] * fol.max())), 1)

# ================= 32xO always-on true-mono drone aux (ignores notes), steep LP + 2-bar LFO, MSEG bass macro, followers
D = R["drone"]; dr = np.zeros((N, 2)); fdr = hz(D["note"])
for ch in (0, 1):
    c1 = D["detC"][ch]; c2 = -D["detC"][ch] + D["msegDetC"] * mseg * (1 if ch == 0 else -1)
    ph1 = (0.1 + np.cumsum(np.full(N, fdr * 2 ** (c1 / 1200))) / SR) % 1; ph2 = (0.6 + np.cumsum(fdr * 2 ** (c2 / 1200)) / SR) % 1
    dr[:, ch] = 0.5 * (saw(ph1, fdr) + saw(ph2, fdr))
dcut = D["lp"] * 2 ** (D["lfoOct"] * np.sin(2 * np.pi * t / (D["lfoBars"] * BAR)) + D["msegCutOct"] * mseg)
dr = np.stack([dsp.ladder(C(dr[:, c]), C(dcut), D["lpRes"], 1.0, 0, 0, SR) for c in (0, 1)], 1)
sub = np.sin(2 * np.pi * hz(D["note"] + D["subOct"]) * t) * (D["subLvl"] + D["msegSub"] * mseg)
af = sm(np.abs(arp), 8); af = af / (af.max() + 1e-9)                               # fast arp follower, boosted
drone = (nm(dr) + pan2(sub, 0) / np.sqrt(2)) * ((1 + D["arpFollow"] * af) * (1 + D["noiseFollow"] * fol) * np.clip(t / 1.5, 0, 1))[:, None]
drone = sidehp(drone, 150); drone = nm(bw("high", 30, drone, 2)) * D["lvl"]

# ================= granular cloud from pad (random position/size/pan only; pitch untouched)
Gr = R["grain"]; gr = np.zeros((N, 2)); src = pad; g0, g1 = tb(Gr["bars"][0]), tb(Gr["bars"][1]); ng_ = 0; gt = g0
while gt < g1:
    sz = int(nr.uniform(*Gr["sizeMs"]) / 1000 * SR); pos = int(np.clip(gt + nr.uniform(-1, 1) * Gr["posSpreadSec"], 0, T - 0.3) * SR)
    seg = src[pos:pos + sz].mean(1) * np.hanning(min(sz, N - pos)); put(gr, pan2(seg, nr.uniform(-0.8, 0.8)), gt); ng_ += 1
    gt += nr.exponential(1 / Gr["rate"])
gr = bw("high", 300, gr, 2); gr = nm(gr + 0.6 * verb(gr, 4.0, 37, damp=7000)) * Gr["lvl"] * (ramp(Gr["bars"][0], Gr["bars"][0] + 2) * ramp(Gr["bars"][1] - 2, Gr["bars"][1], False))[:, None]
counts["grains"] = ng_

# ================= theme lead (fixed pitch) with transform fade (first half of 26-30) and return
Le = R["lead"]; lead = np.zeros(N); nl = 0
for a, b, c in HARM:
    if not any(x0 <= a < x1 for x0, x1 in Le["bars"]): continue
    for bt, m, du in R["leadNotes"][c]:
        L_ = du * BEAT + Le["rel"]; n = int(L_ * SR); tt = np.arange(n) / SR; fr = np.full(n, hz(m))
        y = 0.6 * dsp.osc_va(fr, 0, 0.5, 0.0, SR) + 0.4 * np.sin(2 * np.pi * hz(m) * tt)
        e = (np.sin(np.minimum(tt / Le["atk"], 1) * np.pi / 2) ** 2) * np.clip((L_ - tt) / Le["rel"], 0, 1) ** 2
        put(lead, y * e, tb(a) + bt * BEAT); nl += 1
counts["leadNotes"] = nl
fb0, fb1 = Le["fadeBars"]; lg = np.where((t >= tb(fb0)) & (t < tb(fb1)), 1 - (t - tb(fb0)) / (tb(fb1) - tb(fb0)) * 0.9, 1.0)
lg = np.where((t >= tb(fb1)) & (t < tb(fb1) + BAR), 0.1 + 0.9 * (t - tb(fb1)) / BAR, lg); lg = lg * np.where(t < tb(Le["bars"][0][0] + 1), np.clip((t - tb(Le["bars"][0][0])) / BAR, 0, 1) ** 2, 1.0); lead = lead * sm(lg, 30)
lead = nm(bw("low", Le["lp"], bw("high", 220, lead, 2), 4)); leadst = pan2(lead, 0)
ld = np.stack(dsp.stereo_delay(C(lead), C(lead), SR, 0.75 * BEAT, 0.75 * BEAT, 0.3, 0.3, 0.0, 0.0, 1, 300.0, 4000.0, 0.0, 0.0, 0.0), 1)
leadst = leadst + Le["delayLvl"] * ld; leadst = leadst + 0.35 * nm(verb(leadst, 4.0, 61, damp=9000)) * np.max(np.abs(leadst))
leadst = sidehp(leadst, 150) * Le["lvl"]

# ================= ra-mZ three-part drums
def looped_noise(n, f0, phase, seed):
    per = int(round(SR / f0)); cyc = np.random.default_rng(seed).standard_normal(per * 8)[phase * per: phase * per + per]
    return np.tile(cyc, n // per + 1)[:n]
def fshift(x, hz_):
    a = sg.hilbert(np.concatenate([x, np.zeros(2048)])); tt = np.arange(len(a)) / SR; return np.real(a * np.exp(2j * np.pi * hz_ * tt))[:len(x)]
def hold_dec(tt, hold, dec): return np.where(tt < hold, 1.0, np.exp(-(tt - hold) / dec))
Sn = R["snare"]; n = int(0.7 * SR); tt = np.arange(n) / SR
fb_ = Sn["bodyHz"] * 2 ** (Sn["pitchSemis"] / 12 * np.exp(-tt / (Sn["pitchDec"] / 3)))
body = np.sin(2 * np.pi * np.cumsum(fb_) / SR) * hold_dec(tt, Sn["bodyHold"], Sn["bodyDec"]) * np.sin(np.minimum(tt / 0.006, 1) * np.pi / 2) ** 2
trn = looped_noise(n, Sn["trHz"], Sn["trPhase"], 11) * np.sin(np.minimum(tt / (Sn["trAtkMs"] / 1000), 1) * np.pi / 2) ** 2 * np.exp(-np.maximum(tt - Sn["trAtkMs"] / 1000, 0) / Sn["trDec"])
tail = bw("high", 300, np.random.default_rng(12).standard_normal(n), 2) * np.sin(np.minimum(tt / Sn["tailAtk"], 1) * np.pi / 2) ** 2 * np.exp(-np.maximum(tt - Sn["tailAtk"], 0) / Sn["tailDec"])
mx = Sn["mix"]; sn = mx[0] * nm(body) + mx[1] * nm(trn) + mx[2] * nm(tail)
sn = bw("low", R["snare"]["eqLp"], sn, 4); sn = np.tanh(Sn["drive"] * sn) / np.tanh(Sn["drive"])                     # drive filter + trim
lo_, md_, hi_ = bw("low", 1000, sn, 4), bw("low", 6000, bw("high", 1000, sn, 4), 4), bw("high", 6000, sn, 4)   # multiband tail shaping
md_ = md_ * (1 + Sn["mbMidBoost"] * np.clip((tt - 0.06) / 0.15, 0, 1)); hi_ = hi_ * np.exp(-np.maximum(tt - 0.05, 0) / Sn["mbTopDec"]); sn = lo_ + md_ + hi_
sn = np.tanh(1.5 * nm(sn)) / np.tanh(1.5)                                                          # soft clip
hpf = Sn["hp"][0] * (Sn["hp"][1] / Sn["hp"][0]) ** np.clip(tt / Sn["hpSweep"], 0, 1); sn = dsp.svf(C(sn), C(hpf), 0.8, 2, SR)  # up-sweeping HP env
sn = fshift(sn, Sn["shiftHz"]); sn = fade(nm(sn) * np.clip((0.7 - tt) / 0.25, 0, 1), 20)             # freq-shift retune 200 -> 164.8 Hz (E3)
Kk = R["kick"]; n = int(0.6 * SR); tt = np.arange(n) / SR
fk = Kk["bodyHz"] * 2 ** (Kk["pitchOct"] * np.exp(-tt / Kk["pitchTau"]) ** 1.5)
kb = np.sin(2 * np.pi * np.cumsum(fk) / SR) * hold_dec(tt, Kk["hold"], Kk["dec"]) * np.sin(np.minimum(tt / 0.004, 1) * np.pi / 2) ** 2
kt = looped_noise(n, Kk["trHz"], Kk["trPhase"], 13) * np.sin(np.minimum(tt / 0.008, 1) * np.pi / 2) ** 2 * np.exp(-tt / Kk["trDec"])
kk_ = np.tanh(Kk["drive"] * (nm(kb) + Kk["trLvl"] * nm(bw("low", 5000, kt, 2))))
for f_, g_, q_ in Kk["eq"]: kk_ = peq(kk_, f_, g_, q_)
kk_ = fade(np.tanh(1.3 * nm(kk_)) / np.tanh(1.3) * np.clip((0.6 - tt) / 0.2, 0, 1), 20)
kick = np.zeros(N); snare = np.zeros(N); hits = []; nk = 0
for bar in range(NB):
    if any(x0 <= bar < x1 for x0, x1 in Kk["bars"]):
        for bt in Kk["steps"]: put(kick, kk_, tb(bar) + bt * BEAT); nk += 1
        for cb, bt in Kk["extra"]:
            if bar % 4 == cb: put(kick, kk_ * 0.6, tb(bar) + bt * BEAT); nk += 1
    if any(x0 <= bar < x1 for x0, x1 in Sn["bars"]):
        for bt in (1, 3): put(snare, sn, tb(bar) + bt * BEAT); hits.append(tb(bar) + bt * BEAT)
counts["kicks"] = nk; counts["snares"] = len(hits)
lo0, lo1 = Sn["lpOut"]; scut = np.where((t >= tb(lo0)) & (t < tb(lo1)), 12000 * (300 / 12000) ** ((t - tb(lo0)) / (tb(lo1) - tb(lo0))), 12000.0)  # filter the 'hats' (snare) out
snare = dsp.svf(C(snare), C(sm(scut, 10)), 0.7, 0, SR)
gv = np.zeros(N)
for h in hits: i0 = int(h * SR); i1 = min(int((h + Sn["gateSec"]) * SR), N); gv[i0:i1] = 1.0
snv = verb(pan2(bw("high", 250, snare, 2), 0), Sn["verbRt"], 51, damp=7000) * sm(sm(gv, 15), 15)[:, None]
snare_st = pan2(snare, 0) + Sn["verbLvl"] * nm(snv) * np.max(np.abs(snare)); snare_st = sidehp(snare_st, 200)
Bs = R["bass"]; bass = np.zeros(N)
for bar in range(NB):
    if not any(x0 <= bar < x1 for x0, x1 in Bs["bars"]): continue
    f = hz(ROOT[chord_at(bar)])
    for bt in Bs["steps"]:
        n = int(Bs["dur"] * BEAT * SR); tt = np.arange(n) / SR
        y = np.tanh(1.5 * np.sin(2 * np.pi * f * tt)) * np.minimum(tt / 0.02, 1) * np.clip((n / SR - tt) / 0.08, 0, 1); put(bass, y, tb(bar) + bt * BEAT)
bass = bw("low", Bs["lp"], bass, 4) * (1 - ramp(*Bs["fadeBars"]) * (t < tb(28)))
LV = R["levels"]
drums = bw("low", R["drumLp"], pan2(nm(kick) * LV["kick"], 0) + nm(snare_st) * LV["snare"], 8) + pan2(nm(bass) * LV["bass"], 0)

# ================= stems
stems = {"pad": pad, "rootpad": rootpad, "drone": drone, "arp": arp_st, "noise": nzl, "grain": gr, "lead": leadst, "drums_bass": drums}

# ================= master
if os.environ.get("DUMP"): np.savez("/tmp/stems1216.npz", **{k: v[int(53*SR):int(57*SR)] for k, v in stems.items()})
for _k in os.environ.get("SKIP", "").split(","):
    if _k: stems[_k] = stems[_k] * 0
mix = sum(stems.values()); Mm = R["master"]
mix = mix + Mm["verbMix"] * verb(mix, Mm["verbRt"], 91, damp=6000)
mix = eqa(mix, "highshelf", Mm["airHz"], 0.707, Mm["airDb"]); mix = eqa(mix, "lowshelf", Mm["lowHz"], 0.707, Mm["lowDb"]); mix = peq(mix, *Mm["presence"])
mix = np.tanh(Mm["drive"] * nm(mix)) / np.tanh(Mm["drive"])
Mn, Sd = ms(mix); body = slice(int(tb(4) * SR), int(tb(30) * SR))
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
