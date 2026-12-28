#!/usr/bin/env python3
"""Morning inspiration 2026-12-28 — Meadow Light (E major, 94 BPM)."""
import json, os, struct, subprocess, sys
import numpy as np
import scipy.signal as sg
from scipy.signal import lfilter
import soundfile as sf
import pyloudnorm as pyln

LAB = os.environ.get("LAB", "/workspace/skill-library/sample-lab")
sys.path.insert(0, LAB + "/engine")
import metrics, dsp

SR = 48000
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
R = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
SF_DIR = os.path.join(os.path.dirname(os.path.abspath(OUT)), "sf")
os.makedirs(SF_DIR, exist_ok=True)

BPM = R["bpm"]
NB = R["bars"]
BEAT = 60.0 / BPM
BAR = BEAT * 4
T = NB * BAR + R["tailSec"]
N = int(round(T * SR))
t = np.arange(N) / SR
tb = lambda b: b * BAR
hz = lambda m: 440.0 * (2.0 ** ((m - 69.0) / 12.0))
rng = np.random.default_rng(20261227)
info = {}

# ---------------- HELPERS ----------------
def bw(k, f, x, o=2):
    f = np.clip(f, 10.0, SR * 0.45)
    return sg.sosfilt(sg.butter(o, f, k, fs=SR, output="sos"), x, axis=0)

def pan2(x, p):
    return np.stack([x * np.cos((p + 1) * np.pi / 4), x * np.sin((p + 1) * np.pi / 4)], 1) * np.sqrt(2)

def put(buf, y, s, g=1.0):
    i = int(round(s * SR)); j = 0
    if i < 0:
        j = -i; i = 0
    L = min(len(y) - j, len(buf) - i)
    if L > 0:
        buf[i:i+L] += y[j:j+L] * g

nm = lambda x: x / (np.max(np.abs(x)) + 1e-9)
db = lambda x: float(20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12))

def sm(x, ms):
    a = np.exp(-1.0 / (ms / 1000.0 * SR))
    return lfilter([1 - a], [1, -a], x, axis=0)

def ms(x):
    return 0.5 * (x[:, 0] + x[:, 1]), 0.5 * (x[:, 0] - x[:, 1])

def from_ms(m, s):
    return np.stack([m + s, m - s], 1)

def biquad(x, f0, q, gdb, kind="peak"):
    A = 10.0 ** (gdb / 40.0)
    w0 = 2 * np.pi * f0 / SR
    cw = np.cos(w0); al = np.sin(w0) / (2 * q); sq = 2 * np.sqrt(A) * al
    if kind == "peak":
        b = [1 + al * A, -2 * cw, 1 - al * A]
        a = [1 + al / A, -2 * cw, 1 - al / A]
    elif kind == "highshelf":
        b = [A * ((A + 1) + (A - 1) * cw + sq), -2 * A * ((A - 1) + (A + 1) * cw), A * ((A + 1) + (A - 1) * cw - sq)]
        a = [(A + 1) - (A - 1) * cw + sq, 2 * ((A - 1) - (A + 1) * cw), (A + 1) - (A - 1) * cw - sq]
    else:
        b = [A * ((A + 1) - (A - 1) * cw + sq), 2 * A * ((A - 1) - (A + 1) * cw), A * ((A + 1) - (A - 1) * cw - sq)]
        a = [(A + 1) + (A - 1) * cw + sq, -2 * ((A - 1) + (A + 1) * cw), (A + 1) + (A - 1) * cw - sq]
    b = np.array(b); a = np.array(a)
    return lfilter(b / a[0], a / a[0], x, axis=0)

def fdn_verb(x, rt60, seed, damp=9600.0, hp=240.0):
    r = np.random.default_rng(seed)
    n_len = len(x)
    ir_len = min(int((rt60 * 1.45 + 0.2) * SR), SR * 5)
    tt = np.arange(ir_len) / SR
    env = np.exp(-6.907755 * tt / max(rt60, 0.05))
    onset = np.minimum(tt / 0.022, 1.0) ** 2
    ir = r.standard_normal((ir_len, 2)) * (env * onset)[:, None]
    ir = bw("low", damp, bw("high", hp, ir, 2), 2)
    ir /= (np.sqrt(np.mean(ir ** 2)) * np.sqrt(ir_len) + 1e-9)
    return np.stack([sg.fftconvolve(x[:, ch], ir[:, ch], mode="full")[:n_len] for ch in range(2)], 1)

def stereo_delay(x, dl_s, dr_s, fb=0.28, damp=4600.0):
    out = np.zeros_like(x)
    for tap in range(1, 6):
        g = fb ** tap
        if g < 0.015:
            break
        ol = int(round(tap * dl_s * SR))
        orr = int(round(tap * dr_s * SR))
        sh = np.zeros_like(x)
        if ol < len(x):
            sh[ol:, 0] = x[:-ol, 0] * g
        if orr < len(x):
            sh[orr:, 1] = x[:-orr, 1] * g
        out += bw("low", damp, sh, 1)
    return out

def block_phaser_notch(x_stereo, rate_hz=0.14, f_lo=380.0, f_hi=2800.0, mix=0.48):
    """Smooth stereo swept notch/phaser using overlap-add biquad blocks (pure spectral motion, zero pitch wobble)."""
    hop = 2048
    win_len = 4096
    win = np.hanning(win_len)
    n_len = len(x_stereo)
    out = np.zeros_like(x_stereo)
    wsum = np.zeros(n_len)
    for pos in range(0, n_len, hop):
        end = min(pos + win_len, n_len)
        L = end - pos
        w = win[:L]
        t_mid = (pos + L * 0.5) / SR
        for ch in range(2):
            phase_off = 0.0 if ch == 0 else np.pi * 0.55
            lfo1 = 0.5 + 0.5 * np.sin(2 * np.pi * rate_hz * t_mid + phase_off)
            lfo2 = 0.5 + 0.5 * np.cos(2 * np.pi * (rate_hz * 1.37) * t_mid - phase_off)
            f1 = f_lo * ((f_hi / f_lo) ** lfo1)
            f2 = (f_lo * 1.65) * (((f_hi * 1.45) / (f_lo * 1.65)) ** lfo2)
            seg = x_stereo[pos:end, ch]
            # Two gentle notch/peak stages emulate a smooth 6-stage phaser comb sweep
            y = biquad(seg, f1, 2.2, -9.5, "peak")
            y = biquad(y, min(f2, 6200.0), 2.4, -7.5, "peak")
            y = biquad(y, min(f1 * 1.48, 5600.0), 1.8, 3.2, "peak")
            out[pos:end, ch] += y * w
        wsum[pos:end] += w
    wsum = np.maximum(wsum, 1e-6)
    out /= wsum[:, None]
    return (1.0 - mix) * x_stereo + mix * out

# ---------------- TINY SMF MIDI WRITER + FLUIDSYNTH ----------------
def _vlq(val):
    out = [val & 0x7F]
    val >>= 7
    while val:
        out.append((val & 0x7F) | 0x80)
        val >>= 7
    return bytes(reversed(out))

def render_sf_stem(name, program, notes, reverb=0.40, chorus=0.18):
    tpq = 480
    us_per_beat = int(round(60_000_000 / BPM))
    sec_to_tick = lambda s: max(0, int(round(s / BEAT * tpq)))
    events = [
        (0, 0, bytes([0xFF, 0x51, 0x03]) + us_per_beat.to_bytes(3, "big")),
        (0, 1, bytes([0xC0, program & 0x7F])),
        (0, 2, bytes([0xB0, 91, int(np.clip(reverb * 127, 0, 127))])),
        (0, 3, bytes([0xB0, 93, int(np.clip(chorus * 127, 0, 127))])),
    ]
    for s_start, dur, midi_n, vel in notes:
        t0 = sec_to_tick(s_start)
        t1 = max(t0 + 10, sec_to_tick(s_start + dur))
        events.append((t0, 5, bytes([0x90, int(midi_n) & 0x7F, int(np.clip(vel, 1, 127))])))
        events.append((t1, 4, bytes([0x80, int(midi_n) & 0x7F, 0])))
    events.sort(key=lambda e: (e[0], e[1]))
    trk = bytearray()
    last_t = 0
    for tk, _, msg in events:
        trk.extend(_vlq(tk - last_t))
        trk.extend(msg)
        last_t = tk
    trk.extend(b"\x00\xFF\x2F\x00")
    mid_path = os.path.join(SF_DIR, f"{name}.mid")
    wav_path = os.path.join(SF_DIR, f"{name}.wav")
    with open(mid_path, "wb") as f:
        f.write(b"MThd" + struct.pack(">IHHI", 6, 0, 1, tpq))
        f.write(b"MTrk" + struct.pack(">I", len(trk)) + trk)
    subprocess.run(
        ["fluidsynth", "-ni", "-g", "0.85", "-r", str(SR), "-F", wav_path, SF2, mid_path],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    )
    y, _ = sf.read(wav_path, always_2d=True)
    out = np.zeros((N, 2), dtype=np.float64)
    L = min(N, len(y))
    out[:L] = y[:L, :2]
    return out

# ---------------- HARMONY IN G MAJOR (BRIGHT, OPEN VOICINGS) ----------------
# G major: G(55), A(57), B(59), C(60), D(62), E(64), F#(66), G(67), A(69), B(71), C(72), D(74)
CHORDS = {
    "Gmaj9":  {"bass": 43, "pad": [55, 59, 62, 66, 69], "ep": [55, 59, 62, 66, 69], "arp": [55, 59, 62, 67, 69, 71]},
    "D/F#":   {"bass": 42, "pad": [54, 57, 62, 66, 69], "ep": [54, 57, 62, 66, 69], "arp": [54, 57, 62, 66, 69, 74]},
    "Em9":    {"bass": 40, "pad": [52, 55, 59, 62, 66], "ep": [52, 55, 59, 62, 66], "arp": [52, 55, 59, 64, 66, 71]},
    "Cadd9":  {"bass": 36, "pad": [48, 55, 60, 62, 64], "ep": [55, 60, 62, 64, 67], "arp": [55, 60, 62, 64, 67, 72]},
    "G/B":    {"bass": 47, "pad": [55, 59, 62, 67, 71], "ep": [55, 59, 62, 67, 71], "arp": [55, 59, 62, 67, 71, 74]},
    "Am9":    {"bass": 45, "pad": [57, 60, 64, 67, 71], "ep": [57, 60, 64, 67, 71], "arp": [57, 60, 64, 67, 71, 72]},
    "Bm7":    {"bass": 47, "pad": [54, 59, 62, 66, 69], "ep": [54, 59, 62, 66, 69], "arp": [54, 59, 62, 66, 69, 71]},
    "D6":     {"bass": 38, "pad": [50, 54, 57, 59, 62], "ep": [54, 57, 59, 62, 66], "arp": [54, 57, 59, 62, 66, 69]},
    "Dadd9":  {"bass": 38, "pad": [50, 54, 57, 62, 64], "ep": [54, 57, 62, 64, 66], "arp": [54, 57, 62, 64, 66, 69]},
    "Dsus4":  {"bass": 38, "pad": [50, 55, 57, 62, 67], "ep": [55, 57, 62, 67, 69], "arp": [55, 57, 62, 67, 69, 71]},
}

# 40-bar progression:
# 0-3:   Intro (pad + strings only)
# 4-11:  Verse 1 (groove enters at bar 4 = 9.06 s)
# 12-19: Chorus 1 (uplifting lift)
# 20-23: Verse 2 (energetic rhythmic variation)
# 24-27: Bridge (spacious glow + air riser into final chorus)
# 28-35: Final Chorus (full radiant peak)
# 36-39: Outro (gentle peaceful resolution)
PROG = [
    "Gmaj9", "D/F#",  "Em9",   "Cadd9",
    "Gmaj9", "D/F#",  "Em9",   "Cadd9",
    "Gmaj9", "Am9",   "Cadd9", "D6",
    "Cadd9", "G/B",   "Am9",   "D6",
    "Cadd9", "Bm7",   "Am9",   "Dadd9",
    "Em9",   "D/F#",  "Gmaj9", "Cadd9",
    "Cadd9", "Bm7",   "Am9",   "Dsus4",
    "Cadd9", "G/B",   "Am9",   "D6",
    "Cadd9", "Bm7",   "Am9",   "Dadd9",
    "Cadd9", "D/F#",  "Gmaj9", "Gmaj9",
]

TR = -3
for _c in CHORDS.values():
    _c["bass"] += TR
    for _k in ("pad", "ep", "arp"):
        _c[_k] = [m + TR for m in _c[_k]]

def chord_at(b):
    return CHORDS[PROG[min(b, len(PROG) - 1)]]

# ---------------- 1. PHASER / NOTCH-SWEPT PAD (FIXED PITCH, LUSH SPECTRAL MOTION) ----------------
def synth_rich_pad_voice(midi, dur, pan, fast_in=False):
    """Band-limited rich harmonic pad voice (strictly fixed pitch, rich upper harmonics for phaser)."""
    n = int(round((dur + 0.45) * SR))
    ts = np.arange(n) / SR
    f0 = hz(midi)
    ph = 2 * np.pi * f0 * ts
    # Warm harmonic blend (fundamental + gentle saw-like upper harmonics, strictly fixed pitch)
    sig = np.zeros(n)
    ss = np.zeros((n, 2))
    det = [-6.0, -3.0, 0.0, 3.0, 6.0]   # static cents, no LFO -> no pitch wobble
    spr = [-0.8, -0.4, 0.0, 0.4, 0.8]
    for vi, dc in enumerate(det):
        fv = f0 * 2 ** (dc / 1200.0)
        phv = 2 * np.pi * fv * ts + 1.7 * vi
        v = np.zeros(n)
        kmax = int(min(9, 7000.0 // fv))
        for k in range(1, max(kmax, 1) + 1):
            v += np.sin(k * phv) / k
        ss += pan2(v, spr[vi] * 0.7) * (0.85 if dc else 1.0)
    sig = 0.5 * (ss[:, 0] + ss[:, 1]) * 0.45
    side_w = 0.5 * (ss[:, 0] - ss[:, 1]) * 0.45
    sig = bw("low", 7200.0, bw("high", 140.0, sig, 2), 2)
    att_s = 0.22 if fast_in else 0.50
    att = 0.5 - 0.5 * np.cos(np.pi * np.clip(ts / att_s, 0, 1))
    rel = 0.5 - 0.5 * np.cos(np.pi * np.clip((dur + 0.35 - ts) / 0.55, 0, 1))
    env = att * rel
    side_w = bw("high", 220.0, side_w, 2)
    return pan2(sig * env, pan) + np.stack([side_w * env, -side_w * env], 1)

raw_pad = np.zeros((N, 2))
pans = [-0.66, -0.32, 0.0, 0.34, 0.66]
for b in range(NB):
    ch = chord_at(b)
    in_ch = (12 <= b < 20) or (28 <= b < 36)
    g = 0.88 if b < 4 else (1.08 if in_ch else (0.94 if 24 <= b < 28 else 0.82))
    if b >= 36:
        g = 0.84 * (1.0 - 0.14 * (b - 36))
    dur = BAR + (1.4 if b == NB - 1 else 0.28)
    for idx, m in enumerate(ch["pad"]):
        v = synth_rich_pad_voice(m, dur, pans[idx % len(pans)], fast_in=(b == 0))
        put(raw_pad, v, tb(b), g * 0.25)

# Apply stereo phaser/notch sweep (pure spectral motion, zero pitch wobble)
ppad = block_phaser_notch(raw_pad, rate_hz=0.07, f_lo=420.0, f_hi=2600.0, mix=0.18)

# Smooth sunlit stereo air silk (4.5-9.5 kHz, zero clicks, keeps mix bright & open)
silk_nz = np.stack([rng.standard_normal(N), rng.standard_normal(N)], 1)
silk_nz = bw("band", [4500.0, 9500.0], silk_nz, 2)
silk_env = (0.5 - 0.5 * np.cos(np.pi * np.clip(t / 0.40, 0, 1))) * np.clip((T - 0.4 - t) / 2.8, 0, 1)
sec_lift = np.where((t >= tb(28)) & (t < tb(36)), 1.38, np.where((t >= tb(12)) & (t < tb(20)), 1.18, 0.86))
sec_lift = sm(sec_lift, 260)
silk = nm(silk_nz) * (silk_env * sec_lift)[:, None] * 0.11

ppad = ppad + 0.34 * fdn_verb(ppad, 2.8, 109, damp=9800.0, hp=250.0) + silk
phaser_pad = nm(ppad) * R["levels"]["phaser_pad"]

# Sampled warm slow strings layer (FluidR3_GM program 49 = Slow Strings)
str_notes = []
for b in range(NB):
    ch = chord_at(b)
    in_ch = (12 <= b < 20) or (28 <= b < 36)
    vel = 66 if b < 4 else (78 if in_ch else (70 if 24 <= b < 28 else 60))
    if b >= 36:
        vel = max(44, 64 - (b - 36) * 6)
    dur = BAR + (1.4 if b == NB - 1 else 0.15)
    for m in ch["pad"][:4]:
        str_notes.append((tb(b), dur, m, vel))
strings_sf = render_sf_stem("strings", 49, str_notes, reverb=0.52, chorus=0.22)
strings_sf = bw("high", 175.0, strings_sf, 2)
strings = nm(strings_sf) * R["levels"]["strings"]

# ---------------- 2. FM ELECTRIC PIANO & WARM GLASSY CHIMES (FIXED PITCH, WARM MID) ----------------
def synth_fm_ep(midi, dur, vel=0.85, pan=0.0):
    """2-op FM Electric Piano (1:1 warm tine + 1:2 gentle bell bloom, strictly fixed pitch)."""
    n = int(round((dur + 0.45) * SR))
    ts = np.arange(n) / SR
    f0 = hz(midi)
    # Modulator index decays smoothly so attack has warm chime and body is pure Rhodes sine
    idx1 = 1.15 * vel * np.exp(-ts / 0.18) + 0.14 * np.exp(-ts / 1.4)
    idx2 = 0.45 * vel * np.exp(-ts / 0.085)
    mod = idx1 * np.sin(2 * np.pi * f0 * ts) + idx2 * np.sin(2 * np.pi * (2.0 * f0) * ts)
    car = np.sin(2 * np.pi * f0 * ts + mod)
    # Smooth click-free 12ms attack + warm Rhodes decay
    att = 0.5 - 0.5 * np.cos(np.pi * np.clip(ts / 0.012, 0, 1))
    dec = 0.42 + 0.58 * np.exp(-ts / 0.95)
    rel = 0.5 - 0.5 * np.cos(np.pi * np.clip((dur + 0.35 - ts) / 0.32, 0, 1))
    y = car * att * dec * rel * vel
    y = bw("low", 4600.0, bw("high", 150.0, y, 2), 2)
    return pan2(y, pan)

def synth_fm_chime(midi, dur, vel=0.75, pan=0.0):
    """Warm glassy FM harmonic chime (ratio 1:2 + 1:3, soft attack, mid register G4-D5)."""
    n = int(round((dur + 0.6) * SR))
    ts = np.arange(n) / SR
    f0 = hz(midi)
    idx = 0.85 * vel * np.exp(-ts / 0.24)
    mod = idx * np.sin(2 * np.pi * (2.0 * f0) * ts) + 0.22 * idx * np.sin(2 * np.pi * (3.0 * f0) * ts)
    car = np.sin(2 * np.pi * f0 * ts + mod)
    att = 0.5 - 0.5 * np.cos(np.pi * np.clip(ts / 0.020, 0, 1))
    env = np.exp(-ts / 0.85) * np.clip((dur + 0.5 - ts) / 0.35, 0, 1)
    y = car * att * env * vel
    y = bw("low", 4800.0, bw("high", 260.0, y, 2), 2)
    return pan2(y, pan)

fm_ep_buf = np.zeros((N, 2))
fm_ch_buf = np.zeros((N, 2))

for b in range(4, NB):
    ch = chord_at(b)
    ep_notes = ch["ep"]
    in_ch = (12 <= b < 20) or (28 <= b < 36)
    in_br = (24 <= b < 28)
    in_out = (b >= 36)

    if in_br or in_out:
        # Warm rolling whole-bar chord arpeggio
        g = 0.72 if in_br else max(0.35, 0.72 - (b - 36) * 0.10)
        for idx, m in enumerate(ep_notes[:4]):
            put(fm_ep_buf, synth_fm_ep(m, 3.6 * BEAT, g, -0.35 + idx * 0.22), tb(b) + idx * 0.045, 0.32)
    else:
        # Syncopated uplifting Rhodes comping pattern
        hits = [(0.0, 1.35, 0.90), (1.5, 0.95, 0.76), (2.5, 1.25, 0.84)]
        if in_ch:
            hits.append((3.5, 0.55, 0.72))
        for bt, d_bt, vel in hits:
            for idx, m in enumerate(ep_notes[:4]):
                put(fm_ep_buf, synth_fm_ep(m, d_bt * BEAT, vel, -0.40 + idx * 0.26), tb(b) + bt * BEAT + idx * 0.012, 0.24)

    # Glassy FM chime accents answering phrases in choruses & bridge (kept strictly <= D5 = MIDI 74!)
    if in_ch or in_br:
        arp = ch["arp"]
        chime_pos = [(1.0, arp[3], -0.45), (3.0, arp[4], 0.45)] if in_ch else [(2.0, arp[3], -0.35), (3.5, arp[4], 0.35)]
        for bt, m, p in chime_pos:
            put(fm_ch_buf, synth_fm_chime(m, 1.6 * BEAT, 0.72 if in_ch else 0.58, p), tb(b) + bt * BEAT, 0.45)

fm_ep_buf = fm_ep_buf + 0.22 * stereo_delay(fm_ep_buf, 0.75 * BEAT, 1.0 * BEAT, fb=0.25, damp=4000.0)
fm_ep = nm(fm_ep_buf) * R["levels"]["fm_ep"]

fm_ch_buf = fm_ch_buf + 0.36 * fdn_verb(fm_ch_buf, 2.5, 223, damp=6800.0, hp=300.0)
fm_chimes = nm(fm_ch_buf) * R["levels"]["fm_chimes"]

# Warm sampled nylon acoustic guitar arpeggio (FluidR3_GM program 24)
gtr_notes = []
arp_pat = [0, 2, 1, 3, 2, 4, 3, 1]
for b in range(4, 38):
    ch = chord_at(b)
    arp = ch["arp"]
    in_ch = (12 <= b < 20) or (28 <= b < 36)
    in_br = (24 <= b < 28)
    in_out = (b >= 36)
    if in_br:
        continue
    for k8 in range(8):
        if in_out and k8 >= 4 and b == 37:
            continue
        m = arp[arp_pat[k8] % len(arp)]
        vel = 68 if in_ch else (58 if not in_out else 48)
        gtr_notes.append((tb(b) + k8 * 0.5 * BEAT, 0.75 * BEAT, m, vel))
def ks_pluck(midi, dur, vel, seed):
    """Karplus-Strong plucked string, fixed pitch (fractional period corrected by static resample)."""
    f0 = 440.0 * 2 ** ((midi - 69) / 12.0)
    pf = SR / f0; P = int(np.floor(pf))
    L = int((min(dur, 2.4) + 0.6) * SR)
    rng = np.random.default_rng(seed)
    exc = bw("low", 2600.0, rng.standard_normal(P), 2)
    exc -= exc.mean(); exc /= (np.max(np.abs(exc)) + 1e-9)
    nper = int(np.ceil(L * (P / pf) / P)) + 2
    y = np.zeros(nper * P); cur = exc.copy(); g = 0.996
    for k in range(nper):
        y[k * P:(k + 1) * P] = cur
        cur = g * 0.5 * (cur + np.roll(cur, 1))
    src_t = np.arange(L) * (P / pf)
    out = np.interp(src_t, np.arange(len(y)), y)
    env = np.clip(np.arange(L) / (0.004 * SR), 0, 1)
    rel = int(0.08 * SR); env[-rel:] *= np.linspace(1, 0, rel)
    out = bw("low", 3800.0, bw("high", 140.0, out * env, 2), 2)
    return out * (vel / 127.0)

gtr_sf = np.zeros((N, 2))
for _i, (_s, _d, _m, _v) in enumerate(gtr_notes):
    _y = ks_pluck(_m, _d, _v, 900 + _i)
    _p = -0.35 if _i % 2 == 0 else 0.35
    put(gtr_sf, pan2(_y, _p), _s)
gtr_sf = gtr_sf + 0.25 * fdn_verb(gtr_sf, 2.0, 431, damp=7000.0, hp=260.0)
gtr_sf = bw("low", 4400.0, bw("high", 190.0, gtr_sf, 2), 2)
guitar_arp = nm(gtr_sf) * R["levels"]["guitar_arp"]

# ---------------- 3. STEADY WARM MID-REGISTER MELODY (SAMPLED ACOUSTIC PIANO, G3-D5) ----------------
# Strictly fixed pitches, warm mid register (G3=55 .. D5=74), memorable uplifting contour
lead_notes = []

def add_phrase(start_bar, events, base_vel=82):
    for bt, dur, m, dv in events:
        lead_notes.append((tb(start_bar) + bt * BEAT, dur * BEAT, m + TR, base_vel + dv))

# Verse 1 motif (bars 4-11) — warm, singing, hopeful
V1_A = [
    (0.0, 1.0, 62, 0), (1.0, 1.0, 67, 2), (2.0, 2.0, 71, 2),                        # Gmaj9: D4 G4 B4
    (4.0, 1.0, 69, 0), (5.0, 1.0, 66, -2), (6.0, 2.0, 62, 0),                       # D/F#:  A4 F#4 D4
    (8.0, 1.0, 64, 0), (9.0, 1.0, 66, 0), (10.0, 1.0, 67, 2), (11.0, 1.0, 71, 2),   # Em9:   E4 F#4 G4 B4
    (12.0, 3.0, 69, 2), (15.0, 1.0, 67, 0),                                         # Cadd9: A4 G4
]
V1_B = [
    (0.0, 1.0, 62, 0), (1.0, 1.0, 67, 2), (2.0, 2.0, 71, 2),                        # Gmaj9: D4 G4 B4
    (4.0, 1.0, 72, 2), (5.0, 1.0, 71, 0), (6.0, 2.0, 69, 0),                        # Am9:   C5 B4 A4
    (8.0, 1.0, 67, 0), (9.0, 1.0, 69, 0), (10.0, 2.0, 72, 2),                       # Cadd9: G4 A4 C5
    (12.0, 3.0, 71, 2), (15.0, 1.0, 69, 2),                                         # D6:    B4 A4 -> lift
]
add_phrase(4, V1_A, 78)
add_phrase(8, V1_B, 80)

# Chorus 1 motif (bars 12-19) — open, radiant, joyful (peaks at D5 = 74, warm & never shrill)
CH_A = [
    (0.0, 1.5, 72, 4), (1.5, 0.5, 71, 2), (2.0, 1.5, 74, 6), (3.5, 0.5, 71, 2),     # Cadd9: C5 B4 D5 B4
    (4.0, 1.5, 71, 4), (5.5, 0.5, 69, 0), (6.0, 2.0, 67, 2),                        # G/B:   B4 A4 G4
    (8.0, 1.5, 69, 2), (9.5, 0.5, 71, 2), (10.0, 1.5, 72, 4), (11.5, 0.5, 71, 2),   # Am9:   A4 B4 C5 B4
    (12.0, 2.5, 69, 4), (14.5, 1.5, 71, 2),                                         # D6:    A4 B4
]
CH_B = [
    (0.0, 1.5, 72, 4), (1.5, 0.5, 71, 2), (2.0, 1.5, 74, 6), (3.5, 0.5, 72, 4),     # Cadd9: C5 B4 D5 C5
    (4.0, 1.5, 71, 4), (5.5, 0.5, 69, 2), (6.0, 2.0, 66, 0),                        # Bm7:   B4 A4 F#4
    (8.0, 1.0, 67, 2), (9.0, 1.0, 69, 2), (10.0, 1.0, 71, 4), (11.0, 1.0, 72, 4),   # Am9:   G4 A4 B4 C5
    (12.0, 2.5, 74, 6), (14.5, 1.0, 71, 2),                                         # Dadd9: D5 B4
]
add_phrase(12, CH_A, 84)
add_phrase(16, CH_B, 86)

# Verse 2 (bars 20-23) — buoyant call-and-response variation
V2_A = [
    (0.0, 1.0, 71, 2), (1.0, 1.0, 69, 0), (2.0, 1.5, 67, 0), (3.5, 0.5, 64, -2),    # Em9:   B4 A4 G4 E4
    (4.0, 1.5, 66, 0), (5.5, 0.5, 67, 0), (6.0, 2.0, 69, 2),                        # D/F#:  F#4 G4 A4
    (8.0, 1.5, 71, 2), (9.5, 0.5, 74, 4), (10.0, 2.0, 71, 2),                       # Gmaj9: B4 D5 B4
    (12.0, 3.0, 72, 2), (15.0, 1.0, 71, 0),                                         # Cadd9: C5 B4
]
add_phrase(20, V2_A, 80)

# Bridge (bars 24-27) — tender, spacious, building smoothly into final chorus
BR_A = [
    (0.0, 3.0, 67, 0), (3.0, 1.0, 69, 0),                                           # Cadd9: G4 A4
    (4.0, 3.0, 66, -2), (7.0, 1.0, 67, 0),                                          # Bm7:   F#4 G4
    (8.0, 2.0, 69, 0), (10.0, 2.0, 72, 2),                                          # Am9:   A4 C5
    (12.0, 2.0, 71, 4), (14.0, 2.0, 74, 4),                                         # Dsus4: B4 D5 -> lift
]
add_phrase(24, BR_A, 74)

# Final Chorus (bars 28-35) — full warmth + octave-below warm piano support
add_phrase(28, CH_A, 88)
add_phrase(32, CH_B, 90)
for b_h in range(28, 36):
    ch = chord_at(b_h)
    lead_notes.append((tb(b_h), 1.8 * BEAT, ch["pad"][1], 66))
    lead_notes.append((tb(b_h) + 2.0 * BEAT, 1.8 * BEAT, ch["pad"][2], 64))

# Outro resolution (bars 36-39)
OUTRO_M = [
    (0.0, 2.0, 72, 0), (2.0, 2.0, 67, -4),
    (4.0, 2.0, 69, -4), (6.0, 2.0, 66, -6),
    (8.0, 3.5, 67, -4),
    (12.0, 4.5, 67, -10),
]
add_phrase(36, OUTRO_M, 72)
for idx_f, m_f in enumerate([52, 56, 59, 63, 68]):
    lead_notes.append((tb(39) + idx_f * 0.032, 5.0 * BEAT, m_f, 58))

piano_sf = render_sf_stem("flute_lead", 73, lead_notes, reverb=0.42, chorus=0.12)
piano_sf = bw("low", 4400.0, bw("high", 180.0, piano_sf, 2), 2)
piano_sf = piano_sf + 0.22 * fdn_verb(piano_sf, 2.2, 211, damp=7800.0, hp=260.0)
piano_lead = nm(piano_sf) * R["levels"]["piano_lead"]

# ---------------- 4. CLEAN SPLIT-BAND BASS (MONO SUB <115 Hz + WARM MID LAYER) ----------------
def saw_band(ph, max_h=7):
    y = np.zeros_like(ph)
    for k in range(1, max_h + 1):
        y += ((-1) ** (k + 1)) * np.sin(k * ph) / k
    return y * (2.0 / np.pi)

def synth_sub_note(midi, dur):
    n = int(round((dur + 0.05) * SR))
    ts = np.arange(n) / SR
    f0 = hz(midi)
    y = np.sin(2 * np.pi * f0 * ts)
    att = np.clip(ts / 0.014, 0, 1)
    rel = np.clip((dur + 0.03 - ts) / 0.040, 0, 1)
    return y * att * rel

def synth_mid_bass_note(midi, dur):
    n = int(round((dur + 0.05) * SR))
    ts = np.arange(n) / SR
    f0 = hz(midi)
    ph1 = 2 * np.pi * f0 * ts
    ph2 = 2 * np.pi * (f0 * 1.0025) * ts
    raw = 0.55 * saw_band(ph1, 7) + 0.45 * saw_band(ph2, 7)
    raw = np.tanh(raw * 1.38)
    raw = bw("band", [115.0, 700.0], raw, 2)
    att = np.clip(ts / 0.016, 0, 1)
    dec = 0.55 + 0.45 * np.exp(-ts / 0.26)
    rel = np.clip((dur + 0.03 - ts) / 0.040, 0, 1)
    return raw * att * dec * rel

bass_sub_m = np.zeros(N)
bass_mid_l = np.zeros(N)
bass_mid_r = np.zeros(N)

for b in range(4, 38):
    ch = chord_at(b)
    m0 = ch["bass"]
    if m0 < 36:
        m0 += 12
    in_br = (24 <= b < 28)
    in_out = (b >= 36)
    if in_br or in_out:
        g = 0.70 if in_br else 0.58
        put(bass_sub_m, synth_sub_note(m0, 3.6 * BEAT), tb(b), g)
        mb = synth_mid_bass_note(m0, 3.6 * BEAT)
        put(bass_mid_l, mb, tb(b), g * 0.88)
        put(bass_mid_r, mb, tb(b), g * 0.88)
    else:
        pat = [
            (0.0, 0, 1.35, 1.0),
            (1.5, 0, 0.45, 0.80),
            (2.0, 7 if b % 2 == 1 else 0, 1.25, 0.88),
            (3.5, 12 if b % 2 == 0 else 0, 0.45, 0.78),
        ]
        for bt, semi, d_bt, vel in pat:
            put(bass_sub_m, synth_sub_note(m0 + semi, d_bt * BEAT), tb(b) + bt * BEAT, vel)
            mb = synth_mid_bass_note(m0 + semi, d_bt * BEAT)
            put(bass_mid_l, mb, tb(b) + bt * BEAT, vel)
            put(bass_mid_r, mb, tb(b) + bt * BEAT + 0.003, vel)

bass_sub_m = bw("low", 115.0, bw("high", 32.0, bass_sub_m, 2), 2)
bass_sub = nm(np.stack([bass_sub_m, bass_sub_m], 1)) * R["levels"]["bass_sub"]
bass_mid = nm(np.stack([bass_mid_l, bass_mid_r], 1)) * R["levels"]["bass_mid"]

# ---------------- 5. SYNTHESIZED HYBRID DRUM KIT & PERCUSSION (ZERO CLICKS) ----------------
def synth_kick():
    """Synthesized warm kick tuned to G1 (49 Hz) with smooth rounded transient."""
    n = int(0.42 * SR); ts = np.arange(n) / SR
    f = 61.74 + 72.0 * np.exp(-ts / 0.028)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-ts / 0.165)
    thump = bw("band", [450.0, 1350.0], np.sin(2 * np.pi * 155 * ts) * np.exp(-ts / 0.022), 2) * 0.15
    k = (body + thump) * np.clip(ts / 0.009, 0, 1)
    k = np.tanh(k * 1.06)
    k = bw("low", 1800.0, bw("high", 30.0, k, 2), 3)
    return np.stack([k, k], 1)

def synth_hybrid_snare(bright=1.0):
    """Dual-sine resonant body (196 Hz G3 + 312 Hz) + velvety band-passed brush snare."""
    n = int(0.34 * SR); ts = np.arange(n) / SR
    f1 = 196.0 + 44.0 * np.exp(-ts / 0.026)
    b1 = np.sin(2 * np.pi * np.cumsum(f1) / SR) * np.exp(-ts / 0.085)
    b2 = np.sin(2 * np.pi * 312.0 * ts) * np.exp(-ts / 0.055) * 0.32
    nz = np.stack([rng.standard_normal(n), rng.standard_normal(n)], 1)
    nz = bw("low", 2300.0 * bright, bw("high", 540.0, nz, 2), 3) * np.exp(-ts / 0.105)[:, None]
    att = np.clip(ts / 0.026, 0, 1)[:, None]
    s = (np.stack([b1 + b2, b1 + b2], 1) * 0.62 + nz * 0.38) * att
    return bw("low", 2450.0, bw("high", 150.0, s, 2), 3)

def synth_velvet_shaker(dur=0.17):
    """Soft sinusoidal-envelope shaker/brush (strictly band-limited <2.4 kHz, zero clicks)."""
    n = int(dur * SR); ts = np.arange(n) / SR
    nz = np.stack([rng.standard_normal(n), rng.standard_normal(n)], 1)
    nz = bw("band", [950.0, 2350.0], nz, 3)
    env = np.sin(np.pi * np.clip(ts / dur, 0, 1)) ** 1.7
    return nm(nz * env[:, None])

def synth_conga(f0, p):
    """Warm resonant hand-drum / conga tuned to G major chord tones."""
    n = int(0.32 * SR); ts = np.arange(n) / SR
    f = f0 + 26.0 * np.exp(-ts / 0.028)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-ts / 0.115) * np.clip(ts / 0.011, 0, 1)
    return pan2(bw("low", 1300.0, y, 2), p)

KICK = nm(synth_kick())
SNARE = nm(synth_hybrid_snare(1.0))
GHOST = nm(synth_hybrid_snare(0.75))
SHAK_L = pan2(synth_velvet_shaker(0.17)[:, 0], -0.36)
SHAK_R = pan2(synth_velvet_shaker(0.15)[:, 1], 0.36)
CONGA_H = nm(synth_conga(246.9, -0.30))   # B3
CONGA_M = nm(synth_conga(207.7, 0.28))    # G#3
CONGA_L = nm(synth_conga(164.8, 0.08))    # E3

kick = np.zeros((N, 2)); snare = np.zeros((N, 2)); perc = np.zeros((N, 2))
kick_times = []

for b in range(4, 36):
    in_br = (24 <= b < 28)
    in_ch = (12 <= b < 20) or (28 <= b < 36)
    if in_br:
        # Spacious half-time warm conga/tom pulse in bridge
        put(perc, CONGA_L, tb(b) + 0.0 * BEAT, 0.44)
        put(perc, CONGA_M, tb(b) + 2.0 * BEAT, 0.34)
        if b == 27:
            put(perc, CONGA_H, tb(b) + 3.0 * BEAT, 0.46)
            put(perc, CONGA_M, tb(b) + 3.5 * BEAT, 0.52)
        continue

    # Buoyant, grounded kick groove
    k_beats = [0.0, 1.5, 2.0] if b % 2 == 0 else [0.0, 1.5, 2.0, 3.5]
    if b in (11, 19, 35):
        k_beats = [0.0, 1.5]
    for kb in k_beats:
        vel = 1.0 if kb in (0.0, 2.0) else 0.84
        put(kick, KICK, tb(b) + kb * BEAT, vel)
        kick_times.append(tb(b) + kb * BEAT)

    # Warm hybrid snare on 2 and 4 + subtle ghosts
    put(snare, SNARE, tb(b) + 1.0 * BEAT, 0.94)
    if b not in (19, 35):
        put(snare, SNARE, tb(b) + 3.0 * BEAT, 0.94)
    put(snare, GHOST, tb(b) + 0.75 * BEAT, 0.24)
    put(snare, GHOST, tb(b) + 2.75 * BEAT, 0.28)

    # Velvety stereo 8th-note shaker pulse (zero clicks!)
    for k8 in range(8):
        sh = SHAK_L if k8 % 2 == 0 else SHAK_R
        vel = 0.46 if k8 % 2 == 0 else 0.30
        if in_ch:
            vel *= 1.15
        put(perc, sh, tb(b) + (k8 * 0.5 + (0.08 if k8 % 2 else 0.0)) * BEAT, vel)

    # Warm conga groove in choruses & verse 2
    if in_ch or (20 <= b < 24):
        put(perc, CONGA_H, tb(b) + 1.5 * BEAT, 0.28)
        put(perc, CONGA_M, tb(b) + 2.75 * BEAT, 0.26)

    # Phrase-end fills
    if b in (11, 19, 23, 31, 35):
        put(perc, CONGA_H, tb(b) + 3.25 * BEAT, 0.54)
        put(perc, CONGA_M, tb(b) + 3.75 * BEAT, 0.60)

# Sidechain ducking (kick owns the low-end transient)
SC = R["sidechain"]
duck_bass = np.ones(N)
duck_mid = np.ones(N)
for kt in kick_times:
    i = int(kt * SR)
    nb_sc = int(0.42 * SR); ts_b = np.arange(nb_sc) / SR
    gb = 1.0 - SC["bassDepth"] * np.exp(-ts_b / SC["bassRelSec"]) * np.clip(ts_b / 0.005, 0, 1)
    jb = min(N, i + nb_sc); duck_bass[i:jb] = np.minimum(duck_bass[i:jb], gb[:jb - i])
    nm_sc = int(0.22 * SR); ts_m = np.arange(nm_sc) / SR
    gm = 1.0 - SC["midDepth"] * np.exp(-ts_m / SC["midRelSec"]) * np.clip(ts_m / 0.005, 0, 1)
    jm = min(N, i + nm_sc); duck_mid[i:jm] = np.minimum(duck_mid[i:jm], gm[:jm - i])

snare = snare + 0.16 * fdn_verb(snare, 1.30, 307, damp=3100.0)
kick = nm(kick) * R["levels"]["kick"]
snare = nm(snare) * R["levels"]["snare"]
perc = nm(perc) * R["levels"]["perc"]

# ---------------- 6. TRANSITION FX: FILTER-SWEPT AIR RISERS & WARM IMPACTS (ZERO PITCH WOBBLE) ----------------
def make_air_riser(dur_s, seed):
    """Smooth exponential band-limited noise riser (zero pitch wobble, zero clicks)."""
    r = np.random.default_rng(seed)
    n_sw = int(round(dur_s * SR))
    ts_sw = np.arange(n_sw) / SR
    nz = r.standard_normal((n_sw, 2))
    # Blend lower-mid warmth into airy upper-mid band smoothly over time
    lo_band = bw("band", [450.0, 1600.0], nz, 2)
    hi_band = bw("band", [1200.0, 3800.0], nz, 2)
    prog = ts_sw / max(ts_sw[-1], 1e-6)
    blend = (1.0 - prog)[:, None] * lo_band + (prog ** 1.4)[:, None] * hi_band
    env = (prog ** 2.1) * np.clip((ts_sw[-1] - ts_sw) / 0.065, 0, 1)
    return nm(blend * env[:, None])

def make_warm_impact(seed):
    """Soft cinematic downbeat impact: deep G1 boom + warm diffused air bloom (no sharp click)."""
    r = np.random.default_rng(seed)
    n_im = int(round(2.4 * SR))
    ts_im = np.arange(n_im) / SR
    sub = np.sin(2 * np.pi * 58.27 * ts_im) * np.exp(-ts_im / 0.55) * np.clip(ts_im / 0.025, 0, 1)
    bloom = bw("band", [320.0, 2200.0], r.standard_normal((n_im, 2)), 2) * (np.exp(-ts_im / 0.72) * np.clip(ts_im / 0.045, 0, 1))[:, None]
    y = np.stack([sub, sub], 1) * 0.55 + nm(bloom) * 0.45
    return nm(y)

fx_buf = np.zeros((N, 2))
# Riser into Chorus 1 (bars 10-12) + warm impact on bar 12
put(fx_buf, make_air_riser(2.0 * BAR, 401), tb(10), 0.75)
put(fx_buf, make_warm_impact(402), tb(12), 0.62)
# Riser into Final Chorus (bars 26-28) + warm impact on bar 28
put(fx_buf, make_air_riser(2.0 * BAR, 403), tb(26), 1.00)
put(fx_buf, make_warm_impact(404), tb(28), 0.78)
fx = nm(fx_buf) * R["levels"]["fx"]

for name, arr in [("phaser_pad", phaser_pad), ("strings", strings), ("fm_ep", fm_ep),
                  ("fm_chimes", fm_chimes), ("guitar_arp", guitar_arp), ("piano_lead", piano_lead),
                  ("bass_sub", bass_sub), ("bass_mid", bass_mid),
                  ("kick", kick), ("snare", snare), ("perc", perc), ("fx", fx)]:
    if not np.isfinite(arr).all():
        print(f"NON-FINITE STEM: {name}", file=sys.stderr)
        sys.exit(1)

# ---------------- 7. MIX, MONO-SAFE STEREO WIDTH & MASTER ----------------
musical = (phaser_pad + strings + fm_ep + fm_chimes + guitar_arp) * duck_mid[:, None] + (bass_sub + bass_mid) * duck_bass[:, None]
mix = musical + piano_lead + kick + snare + perc + fx

Mm = R["master"]
mix = mix + Mm["verbMix"] * fdn_verb(mix, Mm["verbRt"], 911, damp=10400.0, hp=240.0)
mix = biquad(mix, Mm["airHz"], 0.707, Mm["airDb"], "highshelf")
mix = biquad(mix, Mm["lowHz"], 0.707, Mm["lowDb"], "lowshelf")
mix = biquad(mix, *Mm["presence"])
mix = np.tanh(Mm["drive"] * nm(mix)) / np.tanh(Mm["drive"])
mix = sg.sosfiltfilt(sg.butter(2, 22, "high", fs=SR, output="sos"), mix, axis=0)

Mn, Sd = ms(mix)
Sd = sg.sosfiltfilt(sg.butter(4, Mm["sideHp"], "high", fs=SR, output="sos"), Sd)
Sd = Sd * 1.42
mix = from_ms(Mn, Sd)

mix *= (np.clip(t / Mm["fadeInSec"], 0, 1) ** 2)[:, None]
mix *= (np.clip((T - 0.3 - t) / Mm["fadeOutSec"], 0, 1) ** 2)[:, None]
mix -= mix.mean(0)

meter = pyln.Meter(SR); gr_max = 0.0
for _ in range(6):
    cur_lufs = meter.integrated_loudness(mix)
    mix *= 10 ** ((Mm["targetLufs"] - cur_lufs) / 20)
    tp = np.maximum(dsp.true_peak_env(mix[:, 0]), dsp.true_peak_env(mix[:, 1]))
    ceil = 10 ** (Mm["tpCeil"] / 20); la = int(0.005 * SR)
    g0_ = np.minimum(1, ceil / np.maximum(tp, 1e-9))
    gg = np.minimum.reduce([np.roll(g0_, k) for k in range(-la, la + 1, 24)])
    gg = np.minimum(sg.filtfilt(np.ones(la) / la, [1], gg), 1)
    gr_max = max(gr_max, -20 * np.log10(max(float(gg.min()), 1e-9)))
    mix *= gg[:, None]
    if abs(meter.integrated_loudness(mix) - Mm["targetLufs"]) < 0.25:
        break

mix -= mix.mean(0)
mix[-int(0.05 * SR):] = 0
mix[:int(0.002 * SR)] = 0
sf.write(OUT, mix.astype(np.float32), SR, subtype="PCM_24")

# ---------------- 8. METRICS & CLICK SCAN ----------------
res = metrics.compute(mix, {"limiter_gr_db": gr_max}, R.get("category", "pad"), False, tb(NB), start_body_s=0.0, f_low=hz(36), bar_s=BAR)
res["lengthSec"] = round(T, 2)
res["lufs"] = round(meter.integrated_loudness(mix), 2)
res["drumsInSec"] = round(tb(R["drumsIn"]), 2)
Mn_f, Sd_f = ms(mix)
info["side_lt120_db"] = round(db(bw("low", 120.0, Sd_f, 4)) - db(bw("low", 120.0, Mn_f, 4)), 2)
e3 = sm(np.abs(bw("high", 4000, Mn_f, 4)), 3)
e200 = sm(np.abs(bw("high", 4000, Mn_f, 4)), 200)
clk = np.where(e3[int(0.5 * SR):] > 2.5 * (e200[int(0.5 * SR):] + 1e-6))[0]
clicks = sorted(set(round((i + int(0.5 * SR)) / SR, 1) for i in clk))
info["clicks"] = clicks
info["click_count"] = len(clicks)
res["checks"] = info

stats_path = OUT + ".stats.json"
with open(stats_path, "w") as f:
    json.dump(res, f, indent=2)

print(json.dumps({
    "title": R["title"],
    "score": round(res["score"], 2),
    "pass": res["pass"],
    "lufs": res["lufs"],
    "true_peak_dbtp": round(res.get("extra", {}).get("true_peak_dbtp", 0.0), 2),
    "side_lt120_db": info["side_lt120_db"],
    "clicks": info["click_count"],
    "drums_in_s": res["drumsInSec"],
    "duration_s": res["lengthSec"],
    "failed_gates": [k for k, v in res.get("gates", {}).items() if not v],
}, indent=2))
