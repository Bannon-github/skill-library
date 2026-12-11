#!/usr/bin/env python3
"""Daily 3-skill test 2026-12-11 "Gap Answer" (D minor, 80 BPM, 23 bars).
oxJBrhyQ5jk 16-bar block story (bass call and response, Reese closes, thinned top percussion, riser);
Z6IUhXyOvFc clear-bass workflow (low-cut others 100-150 Hz, bass 40-80 Hz, sustained-root main bass);
pYHFKgJSkeQ section-switched pad mix (EQ A keeps body in quiet parts, EQ B rolls lows in the busy block).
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
def square(ph, f):
    p2 = (ph + 0.5) % 1; return (np.where(ph < 0.5, 1.0, -1.0) + blep(ph, f / SR) - blep(p2, f / SR))
def verb(x, rt, seed, damp=9000.0, size=1.8, mod=0.0, diff=0.75, pre=0.02):
    l, r = dsp.fdn_reverb(C(x[:, 0]), C(x[:, 1]), SR, float(rt), size, damp, pre, mod, diff, 0.0, seed); return np.stack([l, r], 1)
db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
def peq(x, f, gdb, q): return dsp.eq(x, "peak", f, q, gdb)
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
rng = np.random.default_rng(R["seed"]); counts = {}
HARM = R["harm"]
def chord_at(bar):
    for a, b, n_ in HARM:
        if a <= bar < b: return n_
    return HARM[-1][2]
BS = R["block"]["start"]; BL = R["block"]["bars"]
ST = R["story"]

# ================= SKILL 3 (pYHFKgJSkeQ): section-switched pad mix
P = R["pad"]; ov = P["overlapSec"]
padL = np.zeros(N); padR = np.zeros(N)   # orchestral seating: low chord tones left, upper tones right
for a, b, n_ in HARM:
    tones = P["tones"][n_]; L_ = min(tb(b) - tb(a) + ov, T - tb(a)); n = int(L_ * SR)
    lo = [m for m in tones if m < P["seatSplitMidi"]]; hi = [m for m in tones if m >= P["seatSplitMidi"]]
    yl = np.zeros(n); yr = np.zeros(n)
    for grp, dst in ((lo, yl), (hi, yr)):
        for m in grp:
            for v in range(P["voices"]):
                det = (v - (P["voices"] - 1) / 2) * P["detune"] * 100
                dst += osc(m, n, det, v * 0.37) / (P["voices"] * max(len(grp), 1))
    tt = np.arange(n) / SR; atk = 0.3 if a == 0 else 0.9
    env = np.minimum(tt / atk, 1) * np.clip((L_ - tt) / ov, 0, 1) ** 1.5
    put(padL, yl * env, tb(a)); put(padR, yr * env, tb(a))
sp = P["seatPan"]
pad = pan2(padL, -sp) * 0.8 + pan2(padR, sp) * 0.8 + pan2(0.5 * (padL + padR), 0.0) * 0.4
pad = bw("low", P["lp"], pad)
op = np.clip(t / tb(P["openBars"]), 0, 1); pad = bw("low", 800, pad) * (1 - op)[:, None] + pad * op[:, None]
pad = dsp.eq(pad, "highshelf", P["highShelfHz"], 0.707, P["highShelfDb"])
# EQ A (quiet: intro/outro) keeps low body: HP 60. EQ B (busy block) cloned, HP 200.
padA = bw("high", P["hpA"], pad, 2); padB = bw("high", P["hpB"], pad, 2)
# glue compression on the pad submix: slow attack, long release, ~2 dB GR
Pc = P["comp"]; mono_pad = 0.5 * (padA[:, 0] + padA[:, 1])
lv = 20 * np.log10(sm(np.abs(mono_pad), 30) + 1e-9); body = slice(int(1.0 * SR), int(tb(NB) * SR))
th = float(np.percentile(lv[body], 60))
for _ in range(8):
    gp = dsp.env_follow_gain(C(np.abs(mono_pad)), SR, th, Pc["ratio"], Pc["attMs"] / 1000, Pc["relMs"] / 1000)
    grd = -20 * np.log10(np.median(gp[body][gp[body] < 0.999]) + 1e-12) if np.any(gp[body] < 0.999) else 0.0
    if abs(grd - Pc["grTargetDb"]) < 0.3: break
    th += (grd - Pc["grTargetDb"]) * 1.2 * (-1)
padA = padA * gp[:, None]; padB = padB * gp[:, None]
counts["padGlueGRdB_medianActive"] = round(float(grd), 2)
# reverb AFTER the compressor, modest
rev_plain = verb(padA, P["verbRt"], 21, damp=6000)

# ================= drums (groove stretched across the block; in at bar 3 = 9 s)
D = R["drums"]
def low_drum(vel):
    K = D["low"]; n = int(1.1 * SR); tt = np.arange(n) / SR
    f = K["f0"] * (1 + K["drop"] * np.exp(-tt / 0.05)); ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) * np.sin(np.minimum(tt / (K["atkMs"] / 1000), 1) * np.pi / 2) ** 2 * np.exp(-tt / K["dec"])
    return fade(bw("low", 1800, y), 30) * (vel / 127) ** 1.3
def wood(W_, vel):
    n = int(0.5 * SR); tt = np.arange(n) / SR
    nz = dsp.noise(n, "white", rng)
    y = bw("low", W_["bp"] * 1.35, bw("high", W_["bp"] / 1.35, nz, 2), 2)
    tone = np.sin(2 * np.pi * W_["bp"] * tt) * 0.5
    env = np.sin(np.minimum(tt / (W_["atkMs"] / 1000), 1) * np.pi / 2) ** 2 * np.exp(-tt / W_["dec"])
    return fade((y * 0.8 + tone) * env, 15) * (vel / 127) ** 1.3
def ride_hit(vel):
    Rd = D["ride"]; n = int(2.2 * SR); tt = np.arange(n) / SR
    y = sum(np.sin(2 * np.pi * f * tt) * a for f, a in zip(Rd["partials"], (1.0, 0.6, 0.35)))
    env = np.sin(np.minimum(tt / (Rd["atkMs"] / 1000), 1) * np.pi / 2) ** 2 * np.exp(-tt / Rd["dec"])
    return fade(bw("low", Rd.get("lp", 7500), y * env), 20) * (vel / 127) ** 1.3
low = np.zeros((N, 2)); woodb = np.zeros((N, 2)); ride = np.zeros((N, 2)); kick_key = np.zeros(N)
hitlog = {"low": 0, "wood": 0, "ride": 0}
last2 = [BS + ST["lastTwoBars"][0], BS + ST["lastTwoBars"][1]]
rideR = [BS + ST["rideBars"][0], BS + ST["rideBars"][1]]
for bar in range(BS, BS + BL):
    for bt, vel in D["low"]["hits"]:
        s = tb(bar) + bt * BEAT; y = low_drum(vel); put(low, pan2(y, 0.0), s); put(kick_key, np.abs(y), s); hitlog["low"] += 1
    if not (last2[0] <= bar < last2[1]):
        for k_ in ("woodL", "woodR"):
            W_ = D[k_]
            for bt, vel in W_["hits"]:
                put(woodb, pan2(wood(W_, vel), W_["pan"]), tb(bar) + bt * BEAT); hitlog["wood"] += 1
    if rideR[0] <= bar < rideR[1]:
        for bt, vel in D["ride"]["hits"]:
            put(ride, pan2(ride_hit(vel), 0.25), tb(bar) + bt * BEAT); hitlog["ride"] += 1
counts["drumHits"] = hitlog

# ================= SKILL 2 (Z6IUhXyOvFc): clear-bass workflow -> main bass = sustained root per bar, 40-80 Hz
B = R["bass"]; ROOTS = B["roots"]
def note_env(n, atk, rel, dur):
    tt = np.arange(n) / SR
    return np.sin(np.minimum(tt / atk, 1) * np.pi / 2) ** 2 * np.clip((dur + rel - tt) / rel, 0, 1) ** 1.5
def main_note(m, beats):
    M = B["main"]; dur = beats * BEAT; n = int((dur + M["rel"] + 0.05) * SR); tt = np.arange(n) / SR; f = hz(m)
    sub = np.sin(2 * np.pi * f * tt) * M["subLevel"]
    sawl = bw("low", M["sawLp"], osc(m + 12, n), 2) * M["sawLevel"]
    return fade((sub + sawl) * note_env(n, M["atk"], M["rel"], dur), 20)
def gnarly_note(m, beats, var):
    G = B[var]; dur = beats * BEAT; n = int((dur + G["rel"] + 0.05) * SR); tt = np.arange(n) / SR; f = hz(m)
    y = osc(m + 12, n, 0, 0.0, G["shape"])
    if var == "gnarly2": y = y + G["fifth"] * osc(m + 19, n, 0, 0.2, "saw")
    y = np.tanh(y * 10 ** (G["driveDb"] / 20))          # gnarly = driven
    y = bw("low", G["lp"], y, 4)
    sub = np.sin(2 * np.pi * f * tt) * 0.7
    return fade((y * 0.6 + sub) * note_env(n, G["atk"], G["rel"], dur), 20)
def noise_note(m, beats):
    Nz = B["noise"]; dur = beats * BEAT; n = int((dur + Nz["rel"] + 0.05) * SR); tt = np.arange(n) / SR; f = hz(m)
    nz = dsp.noise(n, "pink", rng)
    nz = bw("low", Nz["bpHi"], bw("high", Nz["bpLo"], nz, 2), 2)
    tone = np.sin(2 * np.pi * f * tt) * Nz["toneLevel"] + 0.25 * np.sin(4 * np.pi * f * tt)
    y = tone + nz * Nz["noiseLevel"] / (np.std(nz) + 1e-9) * 0.3
    return fade(bw("low", Nz["lp"], y, 2) * note_env(n, Nz["atk"], Nz["rel"], dur), 20)
def reese_phrase(m_list):
    """2-bar Reese: three octave-down saws, outer pair 3-voice unison 10% detune, fine +/- cents; soft clip; HP opens over phrase."""
    Rs = B["reese"]; out = np.zeros(N)
    for (bar, beats, m) in m_list:
        dur = beats * BEAT; n = int((dur + 0.25) * SR); tt = np.arange(n) / SR
        mm = m - 12 if (Rs.get("subOctaveDown", True) and hz(m) > 55) else m   # octave-down saws only if fundamental stays >= ~35 Hz
        y = np.zeros(n)
        for u in (-1, 0, 1):
            y += osc(mm, n, Rs["fineCents"] + u * Rs["unisonDetunePct"] * 25, 0.1 * (u + 1)) / 3 * 0.8
        y += osc(mm, n, 0.0, 0.5) * 0.6
        for u in (-1, 0, 1):
            y += osc(mm, n, -Rs["fineCents"] + u * Rs["unisonDetunePct"] * 25, 0.2 * (u + 1)) / 3 * 0.8
        y = np.tanh(y * 10 ** (Rs["driveDb"] / 20) * 0.5)
        y = bw("high", Rs.get("sawHp", 20), y, 2)
        sub = np.sin(2 * np.pi * hz(m) * tt) * 0.8
        env = note_env(n, 0.03, 0.2, dur)
        put(out, (y * 0.5 + sub) * env, tb(bar))
    return out
bass_main = np.zeros(N); bass_g1 = np.zeros(N); bass_g2 = np.zeros(N); bass_nz = np.zeros(N)
story_log = []
reese_notes = []
for bb in range(BL):
    bar = BS + bb; root = ROOTS[chord_at(bar)]
    is_reese = any(a <= bb < b for a, b in ST["reeseBars"])
    if is_reese:
        reese_notes.append((bar, 4.0, root)); story_log.append((bb + 1, "reese")); continue
    a0, a1 = ST["mainPhrase"]
    put(bass_main, main_note(root, a1 - a0), tb(bar) + a0 * BEAT)
    ans = ST["answers"][str(bb % 4)]
    b0, b1 = ST["answerPhrase"]; s = tb(bar) + (b0 + 0.1) * BEAT
    if ans == "gnarly1": put(bass_g1, gnarly_note(root, b1 - b0 - 0.3, "gnarly1"), s)
    elif ans == "gnarly2": put(bass_g2, gnarly_note(root, b1 - b0 - 0.3, "gnarly2"), s)
    else: put(bass_nz, noise_note(root, b1 - b0 - 0.3), s)
    story_log.append((bb + 1, "main + " + ans))
counts["blockStory"] = story_log
reese = reese_phrase(reese_notes)
Rs = B["reese"]
for (bar_, beats_, m_) in reese_notes:
    print("reese note", bar_, beats_, m_, round(hz(m_), 1), "played osc midi", (m_ - 12 if (Rs.get("subOctaveDown", True) and hz(m_) > 55) else m_))
# Reese: resonant HP automated open across each 2-bar phrase; top roll-off; small mid dip
hp_curve = np.full(N, Rs["hpStart"])
for a, b in ST["reeseBars"]:
    s0, s1 = tb(BS + a), tb(BS + b); m_ = (t >= s0) & (t < s1)
    u_ = (t[m_] - s0) / (s1 - s0)
    if Rs.get("hpShape", "up") == "updown":   # opens then closes again over the 2-bar phrase
        u_ = 1 - np.abs(2 * u_ - 1)
    hp_curve[m_] = Rs["hpStart"] * (Rs["hpEnd"] / Rs["hpStart"]) ** u_
reese_hp = dsp.svf(C(reese), C(hp_curve), Rs.get("hpQ", 1.4), 2, SR)
reese_hp = peq(bw("low", Rs["topLp"], reese_hp, 2), Rs["midDipHz"], Rs["midDipDb"], 1.0)

# ================= melody (steady pitch, soft)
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

# ================= riser at end of 16-bar block (2 bars), lows rolled off
Ri = R["riser"]; rs0, rs1 = tb(BS + ST["riserBars"][0]), tb(BS + ST["riserBars"][1])
nz = dsp.noise(N, "pink", rng); prog = np.clip((t - rs0) / (rs1 - rs0), 0, 1)
lpc = Ri["lpStart"] * (Ri["lpEnd"] / Ri["lpStart"]) ** prog
rz = dsp.svf(C(nz), C(lpc), 0.9, 0, SR); rz = bw("high", Ri["hp"], rz, 2)
rz_env = np.where((t >= rs0) & (t < rs1), prog ** 2, 0) * np.clip((rs1 + 0.05 - t) / 0.25, 0, 1)
riser = pan2(rz * rz_env, 0.0)

def widen_upper(x, w, fc=180):
    """mono low end, gently decorrelated highs: side = w * HP(delayed copy) (fixed 11 ms), lows stay centred."""
    if w <= 0: return pan2(x, 0.0)
    d = int(0.011 * SR); dl = np.concatenate([np.zeros(d), x[:-d]])
    side = w * bw("high", fc, dl, 2)
    mid_ = x - bw("high", fc, x, 2) + bw("high", fc, x, 2)
    return np.stack([mid_ + side, mid_ - side], 1)

# ================= mix
LV = R["levels"]
def norm_to(x, ref_db, ref):
    return x * 10 ** ((ref_db - db(x[ref])) / 20)
blk = slice(int(tb(BS) * SR), int(tb(BS + BL) * SR))
# pad section switching: intro/outro EQ A (body), block EQ B (lows rolled off) + pad pulled back bodyDropDb
gB = gate([(BS, BS + BL)], 0.05)[:, None]
pad_sw = padA * (1 - gB) + padB * 10 ** (P["bodyDropDb"] / 20) * gB
# reverb swap: plain reverb in quiet parts; kick-sidechained copy in the block (dry pad not ducked)
kd = sm(kick_key, 5); kd = kd / (np.percentile(kd[blk], 99.5) + 1e-9)
duck = 1 - 0.7 * np.clip(kd, 0, 1) ** 0.5
rev_duck = rev_plain * duck[:, None]
pad_rev = P["verbMix"] * (rev_plain * (1 - gB) + rev_duck * gB)
padtex = nm(pad_sw + pad_rev)
# widen pad moderately (M/S side +3 dB)
pm, ps = ms(padtex); padtex = np.stack([pm + 1.41 * ps, pm - 1.41 * ps], 1)
stems = {
  "pad": padtex * LV["pad"],
  "bassMain": pan2(bass_main, 0) * LV["bassMain"] / (np.max(np.abs(bass_main)) + 1e-9),
  "bassGnarly1": pan2(bass_g1, 0) * LV["bassGnarly"] / (np.max(np.abs(bass_g1)) + 1e-9),
  "bassGnarly2": pan2(bass_g2, 0) * LV["bassGnarly"] / (np.max(np.abs(bass_g2)) + 1e-9),
  "bassNoise": pan2(bass_nz, 0) * LV["bassNoise"] / (np.max(np.abs(bass_nz)) + 1e-9),
  "bassReese": pan2(reese_hp, 0) * LV["bassReese"] / (np.max(np.abs(reese_hp)) + 1e-9),
  "low": low * LV["low"] / (np.max(np.abs(low)) + 1e-9),
  "wood": woodb * LV["wood"] / (np.max(np.abs(woodb)) + 1e-9),
  "ride": ride * LV["ride"] / (np.max(np.abs(ride)) + 1e-9),
  "melody": mel * LV["melody"] / (np.max(np.abs(mel)) + 1e-9),
}
riser_ref = db(stems["pad"][int(rs0 * SR):int(rs1 * SR)])
stems["riser"] = riser * 10 ** ((riser_ref + Ri["peakOverPadDb"] - db(riser[int((rs1 - 0.5) * SR):int(rs1 * SR)])) / 20)
perc = stems["low"] + stems["wood"] + stems["ride"]
perc_rev = D["verbMix"] * verb(perc, D["verbRt"], 31, damp=5000)
stems["percRev"] = perc_rev
# Z6: low-cut every non-bass instrument at 100-150 Hz (120 Hz), in the block where bass plays; pad handled by EQ B
nb_gate = gate([(BS, BS + BL)], 0.05)[:, None]
for k_ in ("wood", "ride", "melody", "percRev"):
    stems[k_] = stems[k_] * (1 - nb_gate) + bw("high", B["lowCutOthersHz"], stems[k_], 2) * nb_gate
# outro: bass and drums already end with the block
mix = sum(stems.values())
if os.environ.get("STEMS"):
    os.makedirs("stems", exist_ok=True)
    for k_, x_ in stems.items():
        sf.write(f"stems/{k_}.wav", x_.astype(np.float32), SR)
    for k_, x_ in stems.items():
        print(k_, "rms block", round(db(x_[blk]), 1), "rms all", round(db(x_), 1))
    sys.exit()
Mm = R["master"]
mix = sg.sosfiltfilt(sg.butter(2, 22, "high", fs=SR, output="sos"), mix, axis=0)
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
res = metrics.compute(mix, {"limiter_gr_db": gr_max}, R.get("category", "pad"), False, tb(NB), start_body_s=0.0, f_low=hz(29), bar_s=BAR)
res["lengthSec"] = round(T, 2); res["lufs"] = round(meter.integrated_loudness(mix), 2); res["drumsInSec"] = round(tb(R["drumsIn"]), 2)
side = 0.5 * (mix[:, 0] - mix[:, 1]); midc = 0.5 * (mix[:, 0] + mix[:, 1])
e3 = sm(np.abs(bw("high", 4000, midc, 4)), 3); e200 = sm(np.abs(bw("high", 4000, midc, 4)), 200); clk = np.where(e3[int(0.5 * SR):] > 2.5 * (e200[int(0.5 * SR):] + 1e-6))[0]
clicks = sorted(set(round((i + int(0.5 * SR)) / SR, 1) for i in clk))
def cent(x):
    f_, tt_, Z = sg.stft(x.mean(1), SR, nperseg=4800); P_ = np.abs(Z) ** 2; c_ = (P_ * f_[:, None]).sum(0) / (P_.sum(0) + 1e-12); return float(np.median(c_))
blocks = [s["b"] for s in R["sections"]]; sec = lambda b0, b1: mix[int(tb(b0) * SR):int(tb(b1) * SR)]
cents = [cent(sec(a, b)) for a, b in blocks]
# pad low-band A/B: EQ A vs EQ B in intro vs block
def lowband(x, lo, hi, sl):
    f_, Pw = sg.welch(x[sl].mean(1), SR, nperseg=16384); return round(float(10 * np.log10(Pw[(f_ >= lo) & (f_ < hi)].sum() + 1e-20)), 1)
intro_sl = slice(int(tb(0.5) * SR), int(tb(3) * SR))
counts["padLowBand_intro_vs_block"] = {"intro_EQA_30_150": lowband(pad_sw, 30, 150, intro_sl), "block_EQB_30_150": lowband(pad_sw, 30, 150, blk)}
stemlv = {k_: round(db(x_[blk]), 1) for k_, x_ in stems.items()}
counts["stemRmsBlockDb"] = stemlv
res["checks"] = {"side_below_120Hz_db": round(db(bw("low", 120, side, 4)) - db(bw("low", 120, midc, 4)), 1), "click_scan_times_s": clicks[:30], "click_scan_n": len(clicks),
  "section_lufs": [round(meter.integrated_loudness(sec(a, b)), 1) for a, b in blocks], "section_centroid_hz": [round(c) for c in cents],
  "centroid_span_oct": round(float(np.log2(max(cents) / min(cents))), 2), "info": counts}
json.dump(res, open(OUT + ".stats.json", "w"), indent=1, default=float)
print(json.dumps({"score": res["score"], "pass": res["pass"], "lufs": res["lufs"], "tp": res["extra"].get("true_peak_dbtp"), "gates": res["gates"],
                  "subs": {k: round(v, 3) for k, v in res["subs"].items()}, "vals": {k: (round(v, 3) if isinstance(v, float) else v) for k, v in res["values"].items()},
                  "gr": round(gr_max, 2), "len": res["lengthSec"], "drumsIn": res["drumsInSec"], "checks": res["checks"]}, default=float))
