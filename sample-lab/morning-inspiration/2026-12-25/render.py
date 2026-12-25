#!/usr/bin/env python3
"""Morning inspiration 2026-12-25 — Amber Morning (A major, 98 BPM)."""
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
rng = np.random.default_rng(20261225)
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

def stereo_delay(x, dl_s, dr_s, fb=0.30, damp=4800.0):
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

def euclidean(k, n, rot=0):
    """Bjorklund / Euclidean rhythm E(k, n) with optional rotation."""
    pat = [1 if ((i * k) % n) < k else 0 for i in range(n)]
    if rot:
        r = rot % n
        pat = pat[-r:] + pat[:-r]
    return pat

# ---------------- TINY SMF MIDI WRITER + FLUIDSYNTH ----------------
def _vlq(val):
    out = [val & 0x7F]
    val >>= 7
    while val:
        out.append((val & 0x7F) | 0x80)
        val >>= 7
    return bytes(reversed(out))

def render_sf_stem(name, program, notes, reverb=0.42, chorus=0.20):
    tpq = 480
    us_per_beat = int(round(60_000_000 / BPM))
    sec_to_tick = lambda s: max(0, int(round(s / BEAT * tpq)))
    events = []
    events.append((0, 0, bytes([0xFF, 0x51, 0x03]) + us_per_beat.to_bytes(3, "big")))
    events.append((0, 1, bytes([0xC0, program & 0x7F])))
    events.append((0, 2, bytes([0xB0, 91, int(np.clip(reverb * 127, 0, 127))])))
    events.append((0, 3, bytes([0xB0, 93, int(np.clip(chorus * 127, 0, 127))])))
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

# ---------------- HARMONY IN A MAJOR (WARM OPEN VOICINGS) ----------------
# A major: A(57), B(59), C#(61), D(62), E(64), F#(66), G#(68), A(69)
CHORDS = {
    "Aadd9":  {"bass": 45, "pad": [57, 61, 64, 69, 71], "arp": [57, 61, 64, 69, 71, 73]},
    "E/G#":   {"bass": 44, "pad": [56, 59, 64, 68, 71], "arp": [56, 59, 64, 68, 71, 76]},
    "F#m7":   {"bass": 42, "pad": [54, 57, 61, 64, 69], "arp": [54, 57, 61, 64, 69, 73]},
    "Dmaj9":  {"bass": 38, "pad": [50, 57, 61, 64, 66], "arp": [50, 57, 61, 64, 66, 69]},
    "Bm9":    {"bass": 47, "pad": [59, 61, 62, 66, 69], "arp": [59, 62, 66, 69, 73, 74]},
    "C#m7":   {"bass": 49, "pad": [56, 61, 64, 68, 71], "arp": [56, 61, 64, 68, 71, 76]},
    "E6":     {"bass": 40, "pad": [52, 56, 59, 61, 64], "arp": [52, 56, 59, 61, 64, 68]},
    "Esus4":  {"bass": 40, "pad": [52, 57, 59, 64, 69], "arp": [52, 57, 59, 64, 69, 71]},
}

# 36-bar progression:
# 0-3: Intro (Aadd9, E/G#, F#m7, Dmaj9)
# 4-11: Verse 1 (Aadd9, E/G#, F#m7, Dmaj9 | Aadd9, Bm9, Dmaj9, E6)
# 12-19: Chorus 1 (Aadd9, E/G#, F#m7, Dmaj9 | Aadd9, C#m7, Dmaj9, E6)
# 20-23: Bridge (Dmaj9, C#m7, Bm9, Esus4)
# 24-31: Final Chorus (Aadd9, E/G#, F#m7, Dmaj9 | Aadd9, C#m7, Dmaj9, E6)
# 32-35: Outro (Dmaj9, E/G#, Aadd9, Aadd9)
PROG = [
    "Aadd9", "E/G#", "F#m7", "Dmaj9",
    "Aadd9", "E/G#", "F#m7", "Dmaj9",
    "Aadd9", "Bm9",  "Dmaj9", "E6",
    "Aadd9", "E/G#", "F#m7", "Dmaj9",
    "Aadd9", "C#m7", "Dmaj9", "E6",
    "Dmaj9", "C#m7", "Bm9",  "Esus4",
    "Aadd9", "E/G#", "F#m7", "Dmaj9",
    "Aadd9", "C#m7", "Dmaj9", "E6",
    "Dmaj9", "E/G#", "Aadd9", "Aadd9",
]

def chord_at(b):
    return CHORDS[PROG[min(b, len(PROG) - 1)]]

# ---------------- 1. VECTOR / XY MORPHING PAD (FIXED PITCH, SPECTRAL MOTION) ----------------
def synth_vector_voice(midi, dur, pan, bar_idx, fast_in=False):
    """4-source vector/XY morphing voice (pure fixed pitch, zero pitch wobble)."""
    n = int(round((dur + 0.35) * SR))
    ts = np.arange(n) / SR
    f0 = hz(midi)
    ph = 2 * np.pi * f0 * ts

    # Source A: warm fundamental + gentle 2nd harmonic (organ-like)
    sA = np.sin(ph) + 0.28 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph)
    # Source B: hollow woody odd harmonics (clarinet/flute-like)
    sB = np.sin(ph) + 0.32 * np.sin(3 * ph) + 0.14 * np.sin(5 * ph) + 0.06 * np.sin(7 * ph)
    # Source C: lush warm string harmonics (gentle roll-off)
    sC = sum((1.0 / (k ** 1.35)) * np.sin(k * ph) for k in range(1, 9))
    # Source D: bright airy crystalline fifth/octave shimmer (strictly fixed pitch)
    sD = 0.65 * np.sin(ph) + 0.42 * np.sin(2 * ph) + 0.28 * np.sin(3 * ph) + 0.18 * np.sin(4 * ph) + 0.10 * np.sin(6 * ph)

    # Two slow unrelated LFOs drive X and Y vector crossfade (never pitch!)
    t_glob = tb(bar_idx) + ts
    x = 0.5 + 0.48 * np.sin(2 * np.pi * t_glob / (BAR * 5.3) + pan * 0.8)
    y = 0.5 + 0.48 * np.cos(2 * np.pi * t_glob / (BAR * 7.1) - pan * 0.6)

    wA = (1 - x) * (1 - y)
    wB = x * (1 - y)
    wC = (1 - x) * y
    wD = x * y
    sig = wA * sA + wB * sB + wC * sC + wD * sD
    sig = bw("low", 6800.0, bw("high", 140.0, sig, 2), 2)

    att_s = 0.22 if fast_in else 0.55
    att = 0.5 - 0.5 * np.cos(np.pi * np.clip(ts / att_s, 0, 1))
    rel = 0.5 - 0.5 * np.cos(np.pi * np.clip((dur + 0.30 - ts) / 0.55, 0, 1))
    return pan2(sig * att * rel, pan)

vpad = np.zeros((N, 2))
pans = [-0.68, -0.32, 0.0, 0.34, 0.68]
for b in range(NB):
    ch = chord_at(b)
    g = 0.88 if b < 4 else (1.05 if (12 <= b < 20 or 24 <= b < 32) else (0.95 if 20 <= b < 24 else 0.80))
    if b >= 32:
        g = 0.82 * (1.0 - 0.14 * (b - 32))
    dur = BAR + (1.2 if b == NB - 1 else 0.25)
    for idx, m in enumerate(ch["pad"]):
        v = synth_vector_voice(m, dur, pans[idx % len(pans)], b, fast_in=(b == 0))
        put(vpad, v, tb(b), g * 0.25)

# Subtle smooth sunlit stereo air silk (4.5-9.5 kHz, zero clicks, keeps mix bright & open)
silk_nz = np.stack([rng.standard_normal(N), rng.standard_normal(N)], 1)
silk_nz = bw("band", [4500.0, 9500.0], silk_nz, 2)
silk_env = (0.5 - 0.5 * np.cos(np.pi * np.clip(t / 0.40, 0, 1))) * np.clip((T - 0.4 - t) / 2.8, 0, 1)
sec_lift = np.where((t >= tb(24)) & (t < tb(32)), 1.35, np.where((t >= tb(12)) & (t < tb(20)), 1.15, 0.85))
sec_lift = sm(sec_lift, 260)
silk = nm(silk_nz) * (silk_env * sec_lift)[:, None] * 0.105

vpad = vpad + 0.34 * fdn_verb(vpad, 3.0, 109, damp=9800.0, hp=250.0) + silk
vector_pad = nm(vpad) * R["levels"]["vector_pad"]

# Sampled warm slow strings layer (FluidR3_GM program 49 = Slow Strings)
str_notes = []
for b in range(NB):
    ch = chord_at(b)
    vel = 68 if b < 4 else (78 if (12 <= b < 20 or 24 <= b < 32) else (72 if 20 <= b < 24 else 62))
    if b >= 32:
        vel = max(46, 66 - (b - 32) * 6)
    dur = BAR + (1.4 if b == NB - 1 else 0.15)
    for m in ch["pad"][:4]:
        str_notes.append((tb(b), dur, m, vel))
strings_sf = render_sf_stem("strings", 49, str_notes, reverb=0.55, chorus=0.25)
strings_sf = bw("high", 170.0, strings_sf, 2)
strings = nm(strings_sf) * R["levels"]["strings"]

# ---------------- 2. EUCLIDEAN POLYRHYTHMIC MARIMBA & NYLON GUITAR WEAVE ----------------
# E(5, 16) warm marimba weave (program 12) + E(7, 16) nylon guitar counter-weave (program 24)
# Strictly fixed pitches in warm mid register (A3-E5)
euc_mar = euclidean(5, 16, rot=0)
euc_gtr = euclidean(7, 16, rot=2)

mar_notes = []
gtr_notes = []
step_s = BEAT / 4.0

for b in range(4, 35):
    ch = chord_at(b)
    arp = ch["arp"]
    in_bd = (20 <= b < 24)
    in_outro = (b >= 32)
    in_ch = (12 <= b < 20) or (24 <= b < 32)

    # Marimba E(5,16) weave (gentle in bridge/outro, lively in verse/chorus)
    if not in_bd:
        idx_m = 0
        for st in range(16):
            if euc_mar[st]:
                if in_outro and st >= 8 and b >= 34:
                    continue
                m = arp[(idx_m + b) % 5]
                vel = 72 if in_ch else (62 if not in_outro else max(42, 58 - (b - 32) * 6))
                if st in (0, 8):
                    vel += 8
                mar_notes.append((tb(b) + st * step_s, 0.55 * BEAT, m, vel))
                idx_m += 1

    # Nylon guitar E(7,16) interlocking weave in Chorus 1, Bridge (sparse), and Final Chorus
    if in_ch or in_bd:
        idx_g = 0
        for st in range(16):
            if euc_gtr[st]:
                if in_bd and st % 2 == 1:
                    continue
                m = arp[(idx_g * 2 + b) % len(arp)]
                # Keep warm mid register (below G5 = 79)
                while m > 76:
                    m -= 12
                vel = 66 if in_ch else 54
                gtr_notes.append((tb(b) + st * step_s, 0.72 * BEAT, m, vel))
                idx_g += 1

mar_sf = render_sf_stem("marimba", 12, mar_notes, reverb=0.32, chorus=0.10)
mar_sf = bw("low", 3400.0, bw("high", 220.0, mar_sf, 2), 2)
mar_sf = np.stack([mar_sf[:, 0] * 1.25, mar_sf[:, 1] * 0.72], 1)
mar_sf = mar_sf + 0.28 * stereo_delay(mar_sf, 0.75 * BEAT, 0.50 * BEAT, fb=0.28, damp=3400.0)
marimba = nm(mar_sf) * R["levels"]["marimba"]

gtr_sf = render_sf_stem("guitar_arp", 24, gtr_notes, reverb=0.36, chorus=0.14)
gtr_sf = bw("low", 3500.0, bw("high", 200.0, gtr_sf, 2), 2)
gtr_sf = np.stack([gtr_sf[:, 0] * 0.72, gtr_sf[:, 1] * 1.25], 1)
gtr_sf = gtr_sf + 0.28 * stereo_delay(gtr_sf, 0.50 * BEAT, 0.75 * BEAT, fb=0.24, damp=3500.0)
guitar_arp = nm(gtr_sf) * R["levels"]["guitar_arp"]

# ---------------- 3. WARM MID-REGISTER MELODY (SAMPLED ACOUSTIC PIANO, A3-F#5) ----------------
# Memorable, uplifting, fixed-pitch melody (program 0 = Acoustic Grand Piano)
# All pitches strictly between A3 (57) and F#5 (78) — zero shrill high synth!
lead_notes = []

def add_phrase(start_bar, motif, vel_base=82):
    for rel_beat, dur_beat, midi_n, vel_off in motif:
        lead_notes.append((tb(start_bar) + rel_beat * BEAT, dur_beat * BEAT, midi_n, vel_base + vel_off))

# Verse 1 motif (bars 4-7, 8-11) — warm singing mid-register (C#4-E5)
V1_A = [
    (0.0, 1.5, 69, 4), (1.5, 0.5, 71, 0), (2.0, 1.0, 73, 6), (3.0, 1.0, 71, 2),   # bar +0 (Aadd9): A4 B4 C#5 B4
    (4.0, 1.5, 68, 2), (5.5, 0.5, 69, 0), (6.0, 2.0, 71, 4),                      # bar +1 (E/G#):  G#4 A4 B4
    (8.0, 1.5, 73, 6), (9.5, 0.5, 71, 2), (10.0, 1.0, 69, 2), (11.0, 1.0, 64, 0), # bar +2 (F#m7):  C#5 B4 A4 E4
    (12.0, 2.0, 66, 4), (14.0, 1.5, 69, 2),                                        # bar +3 (Dmaj9): F#4 A4
]
V1_B = [
    (0.0, 1.0, 69, 4), (1.0, 1.0, 73, 6), (2.0, 1.5, 76, 8), (3.5, 0.5, 73, 2),   # bar +0 (Aadd9): A4 C#5 E5 C#5
    (4.0, 1.5, 74, 6), (5.5, 0.5, 73, 2), (6.0, 2.0, 71, 4),                      # bar +1 (Bm9):   D5 C#5 B4
    (8.0, 1.5, 69, 4), (9.5, 0.5, 71, 2), (10.0, 2.0, 73, 6),                     # bar +2 (Dmaj9): A4 B4 C#5
    (12.0, 2.5, 71, 4), (14.5, 1.0, 68, 0),                                        # bar +3 (E6):    B4 G#4
]
add_phrase(4, V1_A, 78)
add_phrase(8, V1_B, 80)

# Chorus motif (bars 12-19 and 24-31) — soaring yet warm mid-register (A4-F#5, max 78)
CH_A = [
    (0.0, 1.5, 73, 6), (1.5, 0.5, 74, 4), (2.0, 1.5, 76, 10), (3.5, 0.5, 73, 4),  # Aadd9: C#5 D5 E5 C#5
    (4.0, 1.5, 71, 6), (5.5, 0.5, 73, 4), (6.0, 2.0, 76, 8),                      # E/G#:  B4 C#5 E5
    (8.0, 1.5, 78, 10), (9.5, 0.5, 76, 6), (10.0, 1.0, 73, 6), (11.0, 1.0, 71, 4),# F#m7:  F#5 E5 C#5 B4
    (12.0, 2.0, 73, 6), (14.0, 1.5, 69, 4),                                        # Dmaj9: C#5 A4
]
CH_B = [
    (0.0, 1.5, 73, 6), (1.5, 0.5, 74, 4), (2.0, 1.5, 76, 10), (3.5, 0.5, 78, 8),  # Aadd9: C#5 D5 E5 F#5
    (4.0, 1.5, 76, 8), (5.5, 0.5, 73, 4), (6.0, 2.0, 71, 6),                      # C#m7:  E5 C#5 B4
    (8.0, 1.0, 69, 4), (9.0, 1.0, 71, 6), (10.0, 1.5, 73, 8), (11.5, 0.5, 74, 6), # Dmaj9: A4 B4 C#5 D5
    (12.0, 2.5, 76, 8), (14.5, 1.0, 73, 4),                                        # E6:    E5 C#5
]
add_phrase(12, CH_A, 84)
add_phrase(16, CH_B, 86)

# Bridge motif (bars 20-23) — tender, luminous, spacious
BR_A = [
    (0.0, 2.0, 73, 0), (2.0, 2.0, 69, -2),                                         # Dmaj9: C#5 A4
    (4.0, 2.0, 71, 0), (6.0, 2.0, 68, -2),                                         # C#m7:  B4 G#4
    (8.0, 1.5, 69, 0), (9.5, 0.5, 71, 0), (10.0, 2.0, 73, 2),                      # Bm9:   A4 B4 C#5
    (12.0, 3.0, 74, 4), (15.0, 1.0, 76, 4),                                        # Esus4: D5 E5 -> lift into final chorus
]
add_phrase(20, BR_A, 74)

# Final Chorus (bars 24-31) — full warmth + subtle octave-below warm piano harmony on key accents
add_phrase(24, CH_A, 88)
add_phrase(28, CH_B, 90)
for b_h in range(24, 32):
    ch = chord_at(b_h)
    lead_notes.append((tb(b_h), 1.8 * BEAT, ch["pad"][1], 68))
    lead_notes.append((tb(b_h) + 2.0 * BEAT, 1.8 * BEAT, ch["pad"][2], 66))

# Outro resolution (bars 32-35)
OUTRO_M = [
    (0.0, 2.0, 73, 0), (2.0, 2.0, 69, -4),
    (4.0, 2.0, 71, -4), (6.0, 2.0, 68, -6),
    (8.0, 3.5, 69, -4),
    (12.0, 4.5, 69, -10),
]
add_phrase(32, OUTRO_M, 72)
# Final warm Aadd9 resolving chord
for idx_f, m_f in enumerate([57, 61, 64, 69, 71]):
    lead_notes.append((tb(35) + idx_f * 0.03, 5.0 * BEAT, m_f, 60))

piano_sf = render_sf_stem("piano_lead", 0, lead_notes, reverb=0.40, chorus=0.10)
piano_sf = bw("low", 4400.0, bw("high", 180.0, piano_sf, 2), 2)
piano_sf = piano_sf + 0.22 * fdn_verb(piano_sf, 2.2, 211, damp=7800.0, hp=260.0)
piano_lead = nm(piano_sf) * R["levels"]["piano_lead"]

# ---------------- 4. SPLIT-BAND BASS (MONO SUB <110 Hz + WARM SATURATED MID LAYER) ----------------
def saw_band(ph, max_h=8):
    y = np.zeros_like(ph)
    for k in range(1, max_h + 1):
        y += ((-1) ** (k + 1)) * np.sin(k * ph) / k
    return y * (2.0 / np.pi)

def synth_sub_note(midi, dur):
    n = int(round((dur + 0.05) * SR))
    ts = np.arange(n) / SR
    f0 = hz(midi)
    # Pure mono sine sub (zero distortion!)
    y = np.sin(2 * np.pi * f0 * ts)
    att = np.clip(ts / 0.015, 0, 1)
    rel = np.clip((dur + 0.03 - ts) / 0.040, 0, 1)
    return y * att * rel

def synth_mid_bass_note(midi, dur):
    n = int(round((dur + 0.05) * SR))
    ts = np.arange(n) / SR
    f0 = hz(midi)
    # Warm saturated harmonic mid layer (slightly detuned pair, fixed pitch, high-passed >115 Hz)
    ph1 = 2 * np.pi * f0 * ts
    ph2 = 2 * np.pi * (f0 * 1.003) * ts
    raw = 0.55 * saw_band(ph1, 8) + 0.45 * saw_band(ph2, 8)
    raw = np.tanh(raw * 1.45)
    raw = bw("band", [115.0, 720.0], raw, 2)
    att = np.clip(ts / 0.016, 0, 1)
    dec = 0.55 + 0.45 * np.exp(-ts / 0.28)
    rel = np.clip((dur + 0.03 - ts) / 0.040, 0, 1)
    return raw * att * dec * rel

bass_sub_m = np.zeros(N)
bass_mid_l = np.zeros(N)
bass_mid_r = np.zeros(N)

for b in range(4, 34):
    ch = chord_at(b)
    m0 = ch["bass"]
    # Keep A1=33..E2=40 comfortable for sub (38..49 Hz..110 Hz)
    if m0 < 36:
        m0 += 12
    in_bd = (20 <= b < 24)
    in_outro = (b >= 32)
    if in_bd or in_outro:
        g = 0.72 if in_bd else 0.62
        put(bass_sub_m, synth_sub_note(m0, 3.6 * BEAT), tb(b), g)
        mb = synth_mid_bass_note(m0, 3.6 * BEAT)
        put(bass_mid_l, mb, tb(b), g * 0.9)
        put(bass_mid_r, mb, tb(b), g * 0.9)
    else:
        pat = [
            (0.0, 0, 1.40, 1.0),
            (1.5, 0, 0.45, 0.78),
            (2.0, 7 if b % 2 == 1 else 0, 1.25, 0.88),
            (3.5, 12 if b % 2 == 0 else 0, 0.45, 0.80),
        ]
        for bt, semi, d_bt, vel in pat:
            put(bass_sub_m, synth_sub_note(m0 + semi, d_bt * BEAT), tb(b) + bt * BEAT, vel)
            mb = synth_mid_bass_note(m0 + semi, d_bt * BEAT)
            put(bass_mid_l, mb, tb(b) + bt * BEAT, vel)
            put(bass_mid_r, mb, tb(b) + bt * BEAT + 0.004, vel)

bass_sub_m = bw("low", 115.0, bw("high", 32.0, bass_sub_m, 2), 2)
bass_sub = nm(np.stack([bass_sub_m, bass_sub_m], 1)) * R["levels"]["bass_sub"]
bass_mid = nm(np.stack([bass_mid_l, bass_mid_r], 1)) * R["levels"]["bass_mid"]

# ---------------- 5. CLICK-FREE DRUMS + EUCLIDEAN POLYRHYTHM ACCENTS ----------------
def synth_kick():
    n = int(0.42 * SR); ts = np.arange(n) / SR
    # Tuned to A1 (55 Hz)
    f = 55.0 + 68.0 * np.exp(-ts / 0.028)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-ts / 0.16)
    thump = bw("band", [500.0, 1450.0], np.sin(2 * np.pi * 165 * ts) * np.exp(-ts / 0.020), 2) * 0.16
    k = (body + thump) * np.clip(ts / 0.008, 0, 1)
    k = np.tanh(k * 1.06)
    k = bw("low", 1900.0, bw("high", 30.0, k, 2), 3)
    return np.stack([k, k], 1)

def synth_snare(bright=1.0):
    n = int(0.34 * SR); ts = np.arange(n) / SR
    f = 185.0 + 48.0 * np.exp(-ts / 0.026)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-ts / 0.082)
    nz = np.stack([rng.standard_normal(n), rng.standard_normal(n)], 1)
    nz = bw("low", 2300.0 * bright, bw("high", 520.0, nz, 2), 3) * np.exp(-ts / 0.105)[:, None]
    att = np.clip(ts / 0.026, 0, 1)[:, None]
    s = (np.stack([body, body], 1) * 0.64 + nz * 0.36) * att
    return bw("low", 2500.0, bw("high", 150.0, s, 2), 3)

def synth_brush(dur=0.18):
    n = int(dur * SR); ts = np.arange(n) / SR
    nz = np.stack([rng.standard_normal(n), rng.standard_normal(n)], 1)
    nz = bw("band", [1000.0, 2500.0], nz, 3)
    env = np.sin(np.pi * np.clip(ts / dur, 0, 1)) ** 1.6
    return nm(nz * env[:, None])

def synth_tom(f0, p):
    n = int(0.34 * SR); ts = np.arange(n) / SR
    f = f0 + 24.0 * np.exp(-ts / 0.030)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-ts / 0.12) * np.clip(ts / 0.010, 0, 1)
    return pan2(bw("low", 1350.0, y, 2), p)

KICK = nm(synth_kick())
SNARE = nm(synth_snare(1.0))
GHOST = nm(synth_snare(0.75))
BRUSH_L = pan2(synth_brush(0.18)[:, 0], -0.34)
BRUSH_R = pan2(synth_brush(0.16)[:, 1], 0.34)
TOM_H = nm(synth_tom(220.0, -0.26))   # A3
TOM_L = nm(synth_tom(146.8, 0.28))    # D3

kick = np.zeros((N, 2)); snare = np.zeros((N, 2)); perc = np.zeros((N, 2))
kick_times = []
euc_tom = euclidean(3, 8, rot=0)  # Tresillo low-tom warmth

for b in range(4, 32):
    in_bd = (20 <= b < 24)
    if in_bd:
        put(perc, TOM_L, tb(b) + 0.0 * BEAT, 0.40)
        put(perc, TOM_H, tb(b) + 2.0 * BEAT, 0.32)
        continue

    # Grounded kick pattern (bars 4..19, 24..31)
    k_beats = [0.0, 1.5, 2.0] if b % 2 == 0 else [0.0, 1.5, 2.0, 3.5]
    if b in (19, 31):
        k_beats = [0.0, 1.5]
    for kb in k_beats:
        vel = 1.0 if kb in (0.0, 2.0) else 0.84
        put(kick, KICK, tb(b) + kb * BEAT, vel)
        kick_times.append(tb(b) + kb * BEAT)

    # Warm snare on 2 and 4 + soft ghosts
    put(snare, SNARE, tb(b) + 1.0 * BEAT, 0.94)
    if b not in (19, 31):
        put(snare, SNARE, tb(b) + 3.0 * BEAT, 0.94)
    put(snare, GHOST, tb(b) + 0.75 * BEAT, 0.24)
    put(snare, GHOST, tb(b) + 2.75 * BEAT, 0.28)

    # Smooth brushed 8th-note pulse (zero clicks!)
    for k8 in range(8):
        br = BRUSH_L if k8 % 2 == 0 else BRUSH_R
        vel = 0.46 if k8 % 2 == 0 else 0.30
        if b >= 24 or (12 <= b < 20):
            vel *= 1.15
        put(perc, br, tb(b) + k8 * 0.5 * BEAT, vel)

    # Euclidean E(3,8) subtle warm tom accents in choruses
    if (12 <= b < 20) or (24 <= b < 32):
        for k8 in range(8):
            if euc_tom[k8] and k8 != 0:
                put(perc, TOM_H if k8 == 3 else TOM_L, tb(b) + k8 * 0.5 * BEAT, 0.26)

    # Phrase-end fills
    if b in (11, 19, 27, 31):
        put(perc, TOM_H, tb(b) + 3.25 * BEAT, 0.56)
        put(perc, TOM_L, tb(b) + 3.75 * BEAT, 0.62)

# Sidechain ducking (kick owns the transient)
SC = R["sidechain"]
duck_bass = np.ones(N)
duck_mid = np.ones(N)
for kt in kick_times:
    i = int(kt * SR)
    nb_sc = int(0.45 * SR); ts_b = np.arange(nb_sc) / SR
    gb = 1.0 - SC["bassDepth"] * np.exp(-ts_b / SC["bassRelSec"]) * np.clip(ts_b / 0.005, 0, 1)
    jb = min(N, i + nb_sc); duck_bass[i:jb] = np.minimum(duck_bass[i:jb], gb[:jb - i])
    nm_sc = int(0.24 * SR); ts_m = np.arange(nm_sc) / SR
    gm = 1.0 - SC["midDepth"] * np.exp(-ts_m / SC["midRelSec"]) * np.clip(ts_m / 0.005, 0, 1)
    jm = min(N, i + nm_sc); duck_mid[i:jm] = np.minimum(duck_mid[i:jm], gm[:jm - i])

snare = snare + 0.16 * fdn_verb(snare, 1.35, 307, damp=3200.0)
kick = nm(kick) * R["levels"]["kick"]
snare = nm(snare) * R["levels"]["snare"]
perc = nm(perc) * R["levels"]["perc"]

# ---------------- 6. SMOOTH BAND-LIMITED AIR SWELL (INTO FINAL CHORUS, ZERO PITCH WOBBLE) ----------------
sw = np.zeros((N, 2))
s0, s1 = tb(22), tb(24)
i0 = int(s0 * SR); n_sw = int(s1 * SR) - i0; ts_sw = np.arange(n_sw) / SR
nz = np.stack([rng.standard_normal(n_sw), rng.standard_normal(n_sw)], 1)
nz = bw("band", [700.0, 3600.0], nz, 2)
e_sw = (ts_sw / ts_sw[-1]) ** 2.2 * np.clip((ts_sw[-1] - ts_sw) / 0.06, 0, 1)
sw[i0:i0+n_sw] = nm(nz) * e_sw[:, None] * R["levels"]["swell"]

for name, arr in [("vector_pad", vector_pad), ("strings", strings), ("marimba", marimba),
                  ("guitar_arp", guitar_arp), ("piano_lead", piano_lead),
                  ("bass_sub", bass_sub), ("bass_mid", bass_mid),
                  ("kick", kick), ("snare", snare), ("perc", perc), ("sw", sw)]:
    if not np.isfinite(arr).all():
        print(f"NON-FINITE STEM: {name}", file=sys.stderr)
        sys.exit(1)

# ---------------- 7. MIX, MONO-SAFE STEREO WIDTH & MASTER ----------------
musical = (vector_pad + strings + marimba + guitar_arp) * duck_mid[:, None] + (bass_sub + bass_mid) * duck_bass[:, None]
mix = musical + piano_lead + kick + snare + perc + sw

Mm = R["master"]
mix = mix + Mm["verbMix"] * fdn_verb(mix, Mm["verbRt"], 911, damp=10600.0, hp=240.0)
mix = biquad(mix, Mm["airHz"], 0.707, Mm["airDb"], "highshelf")
mix = biquad(mix, Mm["lowHz"], 0.707, Mm["lowDb"], "lowshelf")
mix = biquad(mix, *Mm["presence"])
mix = np.tanh(Mm["drive"] * nm(mix)) / np.tanh(Mm["drive"])
mix = sg.sosfiltfilt(sg.butter(2, 22, "high", fs=SR, output="sos"), mix, axis=0)

Mn, Sd = ms(mix)
Sd = sg.sosfiltfilt(sg.butter(4, Mm["sideHp"], "high", fs=SR, output="sos"), Sd)
Sd = Sd * 1.45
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
    "score": res.get("score"),
    "pass": res.get("pass"),
    "gates": res.get("gates"),
    "lufs": res["lufs"],
    "true_peak_dbtp": round(res.get("extra", {}).get("true_peak_dbtp", 0.0), 2),
    "lengthSec": res["lengthSec"],
    "drumsInSec": res["drumsInSec"],
    "side_lt120_db": info["side_lt120_db"],
    "click_count": info["click_count"],
    "clicks": clicks[:10]
}, indent=2))
