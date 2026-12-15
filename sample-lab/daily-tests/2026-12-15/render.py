#!/usr/bin/env python3
"""Daily 3-skill test 2026-12-15 (B minor, 120 BPM, 40 bars). u2V7FaccThA rhythmic half-ramp phaser pad; _8dGQGJf4sg dub-techno ghost-kick duck/stab/tone chasing; YwfMpeXHotM smooth breakdown HP/LP converge.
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

# ================= u2V7 rhythmic phaser pad (saw -> LP -> half-ramp phaser), dub pad body (_8dG: unison, 12 dB LP, 5-bar LFO, sub osc)
P = R["pad"]; Ph = P["phaser"]; lfo = lambda hz_, ph=0.0: np.sin(2 * np.pi * hz_ * t + ph)
padr = np.zeros((N, 2)); subo = np.zeros(N)
def ampenv(n, atk, rel, L_, sh=2.0):
    tt = np.arange(n) / SR; return (np.sin(np.minimum(tt / atk, 1) * np.pi / 2) ** sh) * np.clip((L_ - tt) / rel, 0, 1) ** 1.5
for a, b, c in HARM:
    L_ = min(tb(b) - tb(a) + P["rel"], T - tb(a)); n = int(L_ * SR); e = ampenv(n, P["atk"] if a > 0 else P["introAtk"], P["rel"], L_, 2.0 if a > 0 else 1.0)
    for vi, m in enumerate(V[c]):
        for ui, cents in enumerate(P["unisonC"]):
            for ch in (0, 1):
                cc = cents * (1 if ch == 0 else -1) if cents else 0.0
                y = osc(m, n, cc, ph0=(vi * 0.31 + ui * 0.17 + ch * 0.5) % 1)
                hm = P["harmonizer"]["lvl"] * osc(m + P["harmonizer"]["semis"], n, -cc, ph0=(vi * 0.23 + ui * 0.41 + ch * 0.25) % 1) if vi >= 1 else 0
                buf = np.zeros((n, 2)); buf[:, ch] = (y + hm) * e / len(P["unisonC"]); put(padr, buf, tb(a))
    tt = np.arange(n) / SR; put(subo, 2 / np.pi * np.arcsin(np.sin(2 * np.pi * hz(V[c][0] - 12) * tt)) * e, tb(a))   # triangle sub osc
cut = P["lp"] * 2 ** (P["lfoOct"] * lfo(1.0 / (P["lfo5bar"] * BAR), 0.0))            # 5-bar free LFO vs 4-bar phrase
padr = np.stack([dsp.svf(C(padr[:, ch]), C(cut), P["lpQ"], 0, SR) for ch in (0, 1)], 1)
# drawn phaser LFO: rise over first half of cycle, flat (down) for second half; mirrored = flat then fall
cyc = Ph["cycleBeats"] * BEAT; p = (t / cyc) % 1
up = np.where(p < 0.5, p / 0.5, 0.0); mir = np.where(p >= 0.5, (1 - p) / 0.5, 0.0)
mb = P["mirrorBars"]; wm = np.clip(np.minimum((t - tb(mb[0]) + BAR) / BAR, (tb(mb[1]) + BAR - t) / BAR), 0, 1)
shape = sm((1 - wm) * up + wm * mir, Ph["smoothMs"])
@njit(cache=True)
def phaser_arr(x, fc, fb, stages, mix, sr):
    n = x.shape[0]; zs = np.zeros(12); y = np.zeros(n); last = 0.0
    for i in range(n):
        tg = np.tan(np.pi * fc[i] / sr); a = (tg - 1.0) / (tg + 1.0); v = x[i] + fb * last
        for s in range(stages):
            o = a * v + zs[s]; zs[s] = v - a * o; v = o
        last = v; y[i] = (1.0 - mix) * x[i] + mix * v
    return y
fph = Ph["fLo"] * 2 ** (Ph["oct"] * shape)
padr = np.stack([phaser_arr(C(padr[:, ch]), C(fph), Ph["fb"], Ph["stages"], Ph["mix"], SR) for ch in (0, 1)], 1)
pad = nm(padr) + P["subLvl"] * pan2(nm(subo), 0) / np.sqrt(2)
pad = bw("high", 70, pad, 2)
pad = pad + P["wet"] * nm(verb(pad, P["verbRt"], 21, damp=11000, size=2.0)) * np.max(np.abs(pad))
pm, ps = ms(pad); ps = bw("high", P["sideHp"], ps, 4); pad = np.stack([pm + ps, pm - ps], 1)
# ---- _8dG offset ghost-kick key (silent kick on the offbeats) -> compressor at the end of the pad chain
Du = P["duck"]; key = np.zeros(N); kk = np.exp(-np.arange(int(0.25 * SR)) / SR / 0.08)
for bar in range(Du["fromBar"], NB):
    for bt in (0.5, 1.5, 2.5, 3.5): put(key, kk, tb(bar) + bt * BEAT)
g = dsp.env_follow_gain(C(key), SR, Du["thrDb"], Du["ratio"], Du["attMs"] / 1000, Du["relMs"] / 1000)
g = sm(g, 3); counts["padDuckMaxDb"] = round(float(-20 * np.log10(g[int(tb(Du["fromBar"]) * SR):].min())), 1)
pad = pad * (g * 10 ** (Du["makeupDb"] / 20 * (t >= tb(Du["fromBar"]))))[:, None]
counts["phaserShape"] = "half-ramp up, mirrored bars %d-%d" % tuple(mb)

# ================= _8dG stab: saw chord, 24 dB LP + res, filter env, slow free LFO, chorus, dotted-1/8 delay, parallel wet reverb
S = R["stab"]; stab = np.zeros(N); fenv = np.zeros(N); ns = 0
for bar in range(S["bars"][0], S["bars"][1]):
    c = chord_at(bar)
    for bt in S["steps"]:
        n = int(0.6 * SR); tt = np.arange(n) / SR; e = env_ad(n, S["atkMs"] / 1000, S["dec"])
        y = sum(osc(m, n, 0, ph0=(k * 0.29) % 1) for k, m in enumerate(R["stabNotes"][c])) / 3
        put(stab, fade(y * e, 20), tb(bar) + bt * BEAT); ns += 1
        i0 = int((tb(bar) + bt * BEAT) * SR); fe = np.exp(-tt / S["fDec"]); fenv[i0:i0 + n] = np.maximum(fenv[i0:i0 + n], fe[:N - i0])
counts["stabs"] = ns
fcs = S["cutLo"] * (S["cutHi"] / S["cutLo"]) ** np.clip(sm(fenv, 2) + 0.08 * lfo(S["lfoHz"]), 0, 1)
stab = dsp.ladder(C(stab), C(fcs), S["res"], 1.2, 0, 0, SR); stab = nm(bw("high", 120, stab, 2))
cl, cr = dsp.chorus(C(stab), C(stab), SR, 1, 0.3, 1.0, 12.0, 0.3, 1.0, S["chorusWet"], 0.0, 0.0)
st = np.stack([cl, cr], 1)
dl_ = S["delayBeats"] * BEAT; dly = np.stack(dsp.stereo_delay(C(st[:, 0]), C(st[:, 1]), SR, dl_, dl_, S["fb"], S["fb"], 0.0, 0.0, 1, 200.0, 4500.0, 0.0, 0.0, 0.0), 1)
stab_st = st + 0.6 * dly
stab_st = stab_st + S["verbLvl"] * nm(verb(stab_st, S["verbRt"], 41, damp=8000, size=2.0)) * np.max(np.abs(stab_st))

# ================= tone-chasing lead (fixed pitch)
Le = R["lead"]; lead = np.zeros(N); nl = 0; LG = gate([tuple(x) for x in Le["bars"]], 0.05)
for a, b, c in HARM:
    if not any(x0 <= a < x1 for x0, x1 in Le["bars"]): continue
    for bt, m, du in R["leadNotes"][c]:
        L_ = du * BEAT + Le["rel"]; n = int(L_ * SR); tt = np.arange(n) / SR; fr = np.full(n, hz(m))
        y = 0.7 * dsp.osc_va(fr, 0, 0.5, 0.0, SR) + 0.3 * np.sin(2 * np.pi * hz(m) * tt)
        e = (np.sin(np.minimum(tt / Le["atk"], 1) * np.pi / 2) ** 2) * np.clip((L_ - tt) / Le["rel"], 0, 1) ** 2
        put(lead, y * e, tb(a) + bt * BEAT); nl += 1
counts["leadNotes"] = nl
lead = nm(bw("low", Le["lp"], bw("high", 200, lead, 2), 4)); leadst = pan2(lead, 0)
ld = np.stack(dsp.stereo_delay(C(lead), C(lead), SR, 0.75 * BEAT, 0.75 * BEAT, 0.3, 0.3, 0.0, 0.0, 1, 300.0, 4000.0, 0.0, 0.0, 0.0), 1)
leadst = leadst + Le["delayLvl"] * ld; leadst = leadst + 0.2 * nm(verb(leadst, 3.0, 61, damp=9000)) * np.max(np.abs(leadst))

# ================= kick (4-on-floor + ghosts, LP + res) and square sub (decaying LP env)
K = R["kick"]; kick = np.zeros(N)
def kick1(vel):
    n = int(0.6 * SR); tt = np.arange(n) / SR; f = K["fEnd"] + (K["f0"] - K["fEnd"]) * np.exp(-tt / K["drop"])
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(n, K["atkMs"] / 1000, K["dec"]); return fade(vel * np.tanh(K["drive"] * y) / np.tanh(K["drive"]))
for bar in range(K["bars"][0], K["bars"][1]):
    for bt in range(4): put(kick, kick1(1.0), tb(bar) + bt * BEAT)
    for cb, gb in K["ghosts"]:
        if (bar - K["bars"][0]) % 4 == cb: put(kick, kick1(K["ghostVel"]), tb(bar) + gb * BEAT)
kick = bw("low", 1600, dsp.svf(C(kick), C(np.full(N, float(K["lp"]))), K["lpQ"], 0, SR), 8)
B = R["bass"]; bass = np.zeros(N); benv = np.zeros(N)
for bar in range(B["bars"][0], B["bars"][1]):
    c = chord_at(bar); f = hz(ROOT[c] + 12 if ROOT[c] < 33 else ROOT[c])
    for bt in B["steps"]:
        n = int(0.5 * SR); tt = np.arange(n) / SR; y = square((f * tt) % 1, f) * env_ad(n, 0.006, B["dec"])
        put(bass, fade(y, 30), tb(bar) + bt * BEAT); i0 = int((tb(bar) + bt * BEAT) * SR); fe = np.exp(-tt / B["fDec"]); benv[i0:i0 + n] = np.maximum(benv[i0:i0 + n], fe[:N - i0])
bass = dsp.ladder(C(bass), C(B["fLo"] * (B["fHi"] / B["fLo"]) ** sm(benv, 2)), 0.1, 1.0, 0, 0, SR); bass = bw("low", 900, bw("high", 30, bass, 2), 8)

# ================= YwfM transition: kick+bass group LP down + HP up converge, short tail; reverse open to come back from nowhere
Tr = R["trans"]; grp = nm(kick) * LV["kick"] + nm(bass) * LV["bass"]
pos = np.ones(N)                                     # 1 = fully open, 0 = closed (filters crossed)
o0, o1 = tb(Tr["outBars"][0]), tb(Tr["outBars"][1]); i0_, i1_ = tb(Tr["inBars"][0]), tb(Tr["inBars"][1])
pos = np.where((t >= o0) & (t < o1), 1 - (t - o0) / (o1 - o0), pos); pos = np.where((t >= o1) & (t < i0_), 0.0, pos)
pos = np.where((t >= i0_) & (t < i1_), (t - i0_) / (i1_ - i0_), pos); pos = sm(pos, 20)
lpf = Tr["cross"] * (Tr["lpFrom"] / Tr["cross"]) ** pos; hpf = Tr["cross"] * (Tr["hpFrom"] / Tr["cross"]) ** pos
for _ in range(2): grp = dsp.svf(C(grp), C(lpf), 0.707, 0, SR); grp = dsp.svf(C(grp), C(hpf), 0.707, 2, SR)
grp = grp * np.clip(pos * 6, 0, 1)                   # the crossing point: sound disappears
grp_st = pan2(grp, 0); grp_st = grp_st + Tr["tailLvl"] * verb(bw("high", 150, grp_st, 2), Tr["tailRt"], 71, damp=5000)
nz = rng.standard_normal((N, 2)); nz = bw("low", Tr["noiseBp"][1], bw("high", Tr["noiseBp"][0], nz, 2), 4)
ng = np.zeros(N)
for a, b in Tr["noise"]:
    sa, sb = tb(a), tb(b); ng = np.maximum(ng, np.clip((t - sa) / (sb - sa), 0, 1) ** 2 * (t < sb) + np.clip((sb + 1.0 - t) / 1.0, 0, 1) * (t >= sb))
pb = (t / BEAT) % 1; lfotool = 1 - Tr["duckDepth"] * np.clip(1 - pb / 0.6, 0, 1) ** 2               # LFO-tool volume shaper ~50%
noise = nz / (np.std(nz) + 1e-9) * (sm(ng, 30) * sm(lfotool, 15))[:, None] * Tr["noiseLvl"]
Sd_ = Tr["subDrop"]; n = int(Sd_["len"] * SR); tt = np.arange(n) / SR; f = Sd_["f1"] + (Sd_["f0"] - Sd_["f1"]) * np.exp(-tt / 0.5)
sd = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(tt / 0.3, 1) * np.clip((Sd_["len"] - tt) / 0.8, 0, 1); subd = np.zeros(N); put(subd, sd, tb(Sd_["bar"]) - 0.3)

# ================= stems
stems = {"pad": pad * LV["pad"] / (np.max(np.abs(pad)) + 1e-9), "stab": stab_st * LV["stab"] / (np.max(np.abs(stab_st)) + 1e-9),
         "lead": leadst * LV["lead"] / (np.max(np.abs(leadst)) + 1e-9), "drums_bass": grp_st, "noise": noise,
         "subdrop": pan2(subd, 0) * Sd_["lvl"] * LV["bass"]}

# ================= stems + master
mix = sum(stems.values()); Mm = R["master"]
mix = mix + Mm["verbMix"] * verb(mix, Mm["verbRt"], 91, damp=6000)
mix = eqa(mix, "highshelf", Mm["airHz"], 0.707, Mm["airDb"])
mix = np.tanh(Mm["drive"] * nm(mix)) / np.tanh(Mm["drive"])
Mn, Sd = ms(mix); body = slice(int(tb(5) * SR), int(tb(38) * SR))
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
