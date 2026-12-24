#!/usr/bin/env python3
"""Morning inspiration 2026-12-24 — Sunlit Path (Eb major, 102 BPM)."""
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
rng = np.random.default_rng(20261224)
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

def fdn_verb(x, rt60, seed, damp=9800.0, hp=240.0):
    r = np.random.default_rng(seed)
    n_len = len(x)
    ir_len = min(int((rt60 * 1.45 + 0.2) * SR), SR * 5)
    tt = np.arange(ir_len) / SR
    env = np.exp(-6.907755 * tt / max(rt60, 0.05))
    onset = np.minimum(tt / 0.020, 1.0) ** 2
    ir = r.standard_normal((ir_len, 2)) * (env * onset)[:, None]
    ir = bw("low", damp, bw("high", hp, ir, 2), 2)
    ir /= (np.sqrt(np.mean(ir ** 2)) * np.sqrt(ir_len) + 1e-9)
    return np.stack([sg.fftconvolve(x[:, ch], ir[:, ch], mode="full")[:n_len] for ch in range(2)], 1)

def stereo_delay(x, dl_s, dr_s, fb=0.32, damp=5200.0):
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

# ---------------- TINY SMF MIDI WRITER + FLUIDSYNTH ----------------
def _vlq(val):
    out = [val & 0x7F]
    val >>= 7
    while val:
        out.append((val & 0x7F) | 0x80)
        val >>= 7
    return bytes(reversed(out))

def render_sf_stem(name, program, notes, reverb=0.45, chorus=0.25):
    tpq = 480
    us_per_beat = int(round(60_000_000 / BPM))
    sec_to_tick = lambda s: max(0, int(round(s / BEAT * tpq)))
    events = []
    events.append((0, 0, bytes([0xFF, 0x51, 0x03]) + us_per_beat.to_bytes(3, "big")))
    events.append((0, 1, bytes([0xC0, program & 0x7F])))
    events.append((0, 2, bytes([0xB0, 7, 115])))
    events.append((0, 3, bytes([0xB0, 91, int(reverb * 127)])))
    events.append((0, 4, bytes([0xB0, 93, int(chorus * 127)])))
    for s, d, m, v in notes:
        t0 = sec_to_tick(s)
        t1 = max(t0 + 10, sec_to_tick(s + d))
        events.append((t0, 10, bytes([0x90, int(m) & 0x7F, max(1, min(127, int(v)))])))
        events.append((t1, 5,  bytes([0x80, int(m) & 0x7F, 0])))
    events.sort(key=lambda e: (e[0], e[1]))
    trk = bytearray()
    last = 0
    for tk, _, data in events:
        trk += _vlq(tk - last) + data
        last = tk
    trk += _vlq(sec_to_tick(T) - last if sec_to_tick(T) > last else 0) + b"\xFF\x2F\x00"
    hdr = b"MThd" + struct.pack(">IHHH", 6, 0, 1, tpq)
    midi_path = os.path.join(SF_DIR, f"{name}.mid")
    wav_path = os.path.join(SF_DIR, f"{name}.wav")
    with open(midi_path, "wb") as f:
        f.write(hdr + b"MTrk" + struct.pack(">I", len(trk)) + bytes(trk))
    cmd = [
        "fluidsynth", "-ni", "-q", "-r", str(SR), "-g", "0.75",
        "-F", wav_path, SF2, midi_path
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    y, _ = sf.read(wav_path, always_2d=True)
    if y.shape[1] == 1:
        y = np.repeat(y, 2, axis=1)
    out = np.zeros((N, 2), dtype=np.float64)
    L = min(N, len(y))
    out[:L] = y[:L, :2]
    return out

# ---------------- CHORD PROGRESSION (40 bars, 2 bars per chord) ----------------
CHORD_SEQ = [
    0, 2,             # Intro (0-3): Ebmaj9 -> Abmaj9
    0, 1, 2, 3,       # Groove A (4-11)
    0, 1, 2, 3,       # Theme (12-19)
    4, 3,             # Breakdown (20-23): Fm9 -> Bb6/9
    0, 1, 2, 3,       # Chorus A (24-31)
    2, 3,             # Chorus Peak (32-35): Abmaj9 -> Bb6/9
    2, 0              # Outro (36-39): Abmaj9 -> Ebmaj9 home
]
chord_at = lambda b: R["chords"][CHORD_SEQ[min(b // 2, len(CHORD_SEQ) - 1)]]

# ---------------- 1. ENSEMBLE STRINGS + SILKY AIRY FORMANT CHOIR PAD ----------------
str_notes = []
for slot in range(len(CHORD_SEQ)):
    b = slot * 2
    ch = R["chords"][CHORD_SEQ[slot]]
    vel = 72 if b < 4 else (78 if b < 12 else (86 if b < 20 else (76 if b < 24 else (94 if b < 36 else 68))))
    dur_s = 2 * BAR + 0.25
    if b == 38:
        dur_s = 2 * BAR + 1.4
    for m in ch["notes"]:
        str_notes.append((tb(b), dur_s, m, vel))
    if (12 <= b < 20) or (24 <= b < 36):
        str_notes.append((tb(b), dur_s, ch["notes"][-1] + 12 if ch["notes"][-1] <= 63 else ch["notes"][-1], int(vel * 0.72)))

strings_sf = render_sf_stem("strings", 49, str_notes, reverb=0.55, chorus=0.35)
strings_sf = bw("low", 8500.0, bw("high", 170.0, strings_sf, 2), 2)

# Custom fixed-pitch vocal formant choir + airy sunlit harmonic silk (NO pitch wobble!)
def synth_choir_voice(midi, dur, pan_pos, fast_in=False):
    n = int((dur + 0.8) * SR)
    ts = np.arange(n) / SR
    f0 = hz(midi)
    ph = 2 * np.pi * f0 * ts
    # Fixed-pitch rich ensemble harmonics up to 11 kHz for bright open air
    y = np.zeros(n)
    for k in range(1, 20):
        if k * f0 < 10500.0:
            y += (1.0 / (k ** 1.05)) * np.sin(k * ph + 0.17 * k)
    # Vocal "ah/oo" formants + bright open air halo (4.5-9.5 kHz)
    f1 = bw("band", [360.0, 660.0], y, 2) * 0.85
    f2 = bw("band", [950.0, 1550.0], y, 2) * 0.72
    f3 = bw("band", [2400.0, 3800.0], y, 2) * 0.45
    air = bw("band", [4200.0, 9500.0], y, 2) * 0.42
    v = f1 + f2 + f3 + air + bw("low", 900.0, y, 2) * 0.25
    att_s = 0.22 if fast_in else 0.55
    att = 0.5 - 0.5 * np.cos(np.pi * np.clip(ts / att_s, 0, 1))
    rel = np.clip((dur + 0.8 - ts) / 0.80, 0, 1) ** 1.5
    return pan2(nm(v * att * rel), pan_pos)

choir = np.zeros((N, 2))
for slot in range(len(CHORD_SEQ)):
    b = slot * 2
    ch = R["chords"][CHORD_SEQ[slot]]
    g = 0.82 if b < 4 else (0.70 if b < 12 else (0.86 if b < 20 else (0.90 if b < 24 else (1.00 if b < 36 else 0.74))))
    pans = [-0.66, -0.30, 0.0, 0.34, 0.68]
    for idx, m in enumerate(ch["notes"]):
        v = synth_choir_voice(m, 2 * BAR, pans[idx % len(pans)], fast_in=(slot == 0))
        put(choir, v, tb(b), g * 0.32)

# Subtle continuous sunlit air silk (pure smooth stereo air 4.5-9.5 kHz, zero clicks, opens up the top end!)
silk_nz = np.stack([rng.standard_normal(N), rng.standard_normal(N)], 1)
silk_nz = bw("band", [4500.0, 9500.0], silk_nz, 2)
silk_env = (0.5 - 0.5 * np.cos(np.pi * np.clip(t / 0.35, 0, 1))) * np.clip((T - 0.4 - t) / 2.8, 0, 1)
# Slightly louder in chorus/theme, gentle in intro
sec_lift = np.where((t >= tb(24)) & (t < tb(36)), 1.35, np.where((t >= tb(12)) & (t < tb(20)), 1.15, 0.85))
sec_lift = sm(sec_lift, 250)
silk = nm(silk_nz) * (silk_env * sec_lift)[:, None] * 0.055

choir = choir + 0.38 * fdn_verb(choir, 3.2, 101, damp=10200.0, hp=260.0) + silk
pad = nm(strings_sf) * R["levels"]["pad"]
choir = nm(choir) * R["levels"]["choir"]

# ---------------- 2. SAMPLED RHODES ELECTRIC PIANO (WARM CHORD COMPING & ARPS) ----------------
SWING = 0.06
rh_notes = []
for b in range(4, 40):
    ch = chord_at(b)
    vo = ch["rhodes"]
    in_bd = (20 <= b < 24)
    in_outro = (b >= 36)
    if in_bd or in_outro:
        for i, m in enumerate(vo):
            vel = 62 if in_outro else 70
            rh_notes.append((tb(b) + i * 0.5 * BEAT, 1.8 * BEAT, m, vel))
        if b < 39:
            rh_notes.append((tb(b) + 2.5 * BEAT, 1.5 * BEAT, vo[2], 58))
            rh_notes.append((tb(b) + 3.0 * BEAT, 1.2 * BEAT, vo[4], 60))
    else:
        for idx, m in enumerate(vo):
            rh_notes.append((tb(b) + idx * 0.015, 1.35 * BEAT, m, 74 if b >= 24 else 66))
        for idx, m in enumerate(vo[1:]):
            rh_notes.append((tb(b) + (1.5 + SWING) * BEAT + idx * 0.012, 0.75 * BEAT, m, 62 if b >= 24 else 54))
        for idx, m in enumerate(vo):
            rh_notes.append((tb(b) + 2.5 * BEAT + idx * 0.014, 1.15 * BEAT, m, 68 if b >= 24 else 60))
        rh_notes.append((tb(b) + (3.5 + SWING) * BEAT, 0.7 * BEAT, vo[-1], 64))

rhodes = render_sf_stem("rhodes", 4, rh_notes, reverb=0.40, chorus=0.35)
# Smooth upper rolloff at 3.4 kHz keeps Rhodes warm and avoids >4 kHz hammer click spikes
rhodes = bw("low", 3400.0, bw("high", 180.0, rhodes, 2), 3)
rhodes = rhodes + 0.28 * stereo_delay(rhodes, 0.75 * BEAT, 0.50 * BEAT, fb=0.30, damp=3200.0)
rhodes = nm(rhodes) * R["levels"]["rhodes"]

# ---------------- 3. SINGABLE WARM MID-REGISTER MELODY (ACOUSTIC PIANO + WARM MARIMBA) ----------------
mel_events = [
    # Theme A (bars 12-19): Eb4-Eb5 call-and-response
    (12, 0.0, 67, 1.0, 88), (12, 1.0, 70, 0.5, 84), (12, 1.5, 72, 1.0, 90), (12, 2.5, 70, 1.0, 84),
    (13, 0.0, 67, 1.5, 86), (13, 1.5, 65, 0.5, 80), (13, 2.0, 63, 1.5, 82),
    (14, 0.0, 67, 1.0, 88), (14, 1.0, 70, 0.5, 84), (14, 1.5, 74, 1.0, 92), (14, 2.5, 72, 1.0, 86),
    (15, 0.0, 70, 2.0, 88), (15, 2.0, 67, 1.5, 82),
    # Bar 16-17 (Abmaj9 - Lydian #4 A natural color!)
    (16, 0.0, 72, 1.0, 92), (16, 1.0, 70, 0.5, 86), (16, 1.5, 69, 0.5, 84), (16, 2.0, 70, 1.5, 90),
    (17, 0.0, 72, 1.5, 90), (17, 1.5, 74, 0.5, 88), (17, 2.0, 75, 1.5, 94),
    (18, 0.0, 74, 1.5, 92), (18, 1.5, 72, 0.5, 86), (18, 2.0, 70, 1.5, 88),
    (19, 0.0, 67, 1.5, 84), (19, 2.0, 70, 1.5, 86),

    # Breakdown echo (bars 20-23)
    (20, 0.0, 72, 2.0, 76), (20, 2.0, 70, 1.5, 72),
    (21, 0.0, 67, 2.5, 74),
    (22, 0.0, 70, 1.5, 78), (22, 1.5, 72, 0.5, 76), (22, 2.0, 74, 1.5, 82),

    # Chorus A (bars 24-31): soaring yet warm (peaks at G5 = 79)
    (24, 0.0, 75, 1.0, 96), (24, 1.0, 74, 0.5, 88), (24, 1.5, 70, 1.0, 92), (24, 2.5, 72, 1.0, 88),
    (25, 0.0, 74, 1.5, 94), (25, 1.5, 70, 0.5, 86), (25, 2.0, 67, 1.5, 88),
    (26, 0.0, 75, 1.0, 96), (26, 1.0, 77, 0.5, 92), (26, 1.5, 74, 1.0, 92), (26, 2.5, 72, 1.0, 88),
    (27, 0.0, 70, 2.0, 90), (27, 2.0, 72, 1.5, 88),
    (28, 0.0, 75, 1.0, 96), (28, 1.0, 77, 0.5, 94), (28, 1.5, 79, 1.5, 98), (28, 3.0, 77, 0.5, 90),
    (29, 0.0, 75, 1.5, 94), (29, 1.5, 74, 0.5, 88), (29, 2.0, 72, 1.5, 90),
    (30, 0.0, 74, 1.5, 94), (30, 1.5, 72, 0.5, 88), (30, 2.0, 70, 1.5, 90),
    (31, 0.0, 72, 1.5, 90), (31, 2.0, 74, 1.5, 92),

    # Chorus Peak (bars 32-35)
    (32, 0.0, 75, 1.5, 98), (32, 1.5, 79, 1.0, 100), (32, 2.5, 77, 1.0, 94),
    (33, 0.0, 75, 2.0, 94), (33, 2.0, 72, 1.5, 88),
    (34, 0.0, 74, 1.5, 94), (34, 1.5, 75, 0.5, 90), (34, 2.0, 77, 1.5, 94),
    (35, 0.0, 74, 2.0, 90), (35, 2.0, 70, 1.5, 86),

    # Outro resolution (bars 36-39)
    (36, 0.0, 72, 2.0, 76), (36, 2.0, 70, 1.5, 72),
    (38, 0.0, 67, 3.0, 74), (38, 0.0, 63, 3.5, 68),
]

piano_notes = [(tb(b) + bt * BEAT, d_bt * BEAT, m, vel) for (b, bt, m, d_bt, vel) in mel_events]
piano_lead = render_sf_stem("piano_lead", 0, piano_notes, reverb=0.45, chorus=0.15)
marimba_notes = [(tb(b) + bt * BEAT, d_bt * BEAT * 0.85, m, int(vel * 0.55)) for (b, bt, m, d_bt, vel) in mel_events if 24 <= b < 36]
marimba_layer = render_sf_stem("marimba", 12, marimba_notes, reverb=0.35, chorus=0.10)

marimba_layer = bw("low", 2400.0, marimba_layer, 3)
piano_lead = piano_lead + 0.18 * marimba_layer
# Keep melody warm, clear and singing (roll off sharp >4 kHz hammer spikes)
piano_lead = bw("low", 3000.0, bw("high", 210.0, piano_lead, 2), 4)
piano_lead = piano_lead + 0.25 * stereo_delay(piano_lead, 0.75 * BEAT, 0.50 * BEAT, fb=0.28, damp=3400.0)
piano_lead = piano_lead + 0.28 * fdn_verb(piano_lead, 2.6, 202, damp=7500.0, hp=260.0)
piano_lead = nm(piano_lead) * R["levels"]["piano_lead"]

# ---------------- 4. WARM MONO SUB + MID BASS ----------------
def saw_band(ph, nh=10):
    out = np.zeros_like(ph)
    for k in range(1, nh + 1):
        out += ((-1) ** (k + 1)) * np.sin(k * ph) / k
    return out * (2.0 / np.pi)

def synth_bass(midi, dur):
    n = int(dur * SR)
    ts = np.arange(n) / SR
    f0 = hz(midi)
    sub = np.sin(2 * np.pi * f0 * ts)
    mid = bw("low", 680.0, saw_band(2 * np.pi * f0 * ts, 10), 2) * 0.42
    att = np.clip(ts / 0.012, 0, 1)
    dec = 0.58 + 0.42 * np.exp(-ts / 0.28)
    rel = np.clip((dur - ts) / 0.035, 0, 1)
    return (sub + mid) * att * dec * rel

bass = np.zeros(N)
for b in range(4, 39):
    ch = chord_at(b)
    m0 = ch["bass"]
    if m0 < 36:
        m0 += 12
    if 20 <= b < 24 or b >= 36:
        put(bass, synth_bass(m0, 3.7 * BEAT), tb(b), 0.72)
    else:
        pat = [
            (0.0, 0, 1.35, 1.0),
            (1.5 + SWING, 0, 0.45, 0.76),
            (2.0, 7, 0.85, 0.82) if b % 2 == 1 else (2.0, 0, 1.30, 0.94),
            (3.5 + SWING, 12 if b % 2 == 0 else 0, 0.45, 0.78),
        ]
        for bt, semi, d_bt, vel in pat:
            put(bass, synth_bass(m0 + semi, d_bt * BEAT), tb(b) + bt * BEAT, vel)

bass = bw("high", 32.0, bass, 2)
bass_st = nm(np.stack([bass, bass], 1)) * R["levels"]["bass"]

# ---------------- 5. SWINGING, CLICK-FREE DRUMS WITH GHOST NOTES ----------------
def synth_kick():
    n = int(0.42 * SR); ts = np.arange(n) / SR
    f = 46.0 + 70.0 * np.exp(-ts / 0.030)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-ts / 0.16)
    thump = bw("band", [550.0, 1600.0], np.sin(2 * np.pi * 150 * ts) * np.exp(-ts / 0.022), 2) * 0.18
    k = (body + thump) * np.clip(ts / 0.008, 0, 1)
    k = np.tanh(k * 1.08)
    k = bw("low", 2000.0, bw("high", 30.0, k, 2), 3)
    return np.stack([k, k], 1)

def synth_snare(bright=1.0):
    n = int(0.34 * SR); ts = np.arange(n) / SR
    f = 180.0 + 50.0 * np.exp(-ts / 0.026)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-ts / 0.082)
    nz = np.stack([rng.standard_normal(n), rng.standard_normal(n)], 1)
    nz = bw("low", 2400.0 * bright, bw("high", 520.0, nz, 2), 3) * np.exp(-ts / 0.105)[:, None]
    att = np.clip(ts / 0.028, 0, 1)[:, None]
    s = (np.stack([body, body], 1) * 0.64 + nz * 0.38) * att
    return bw("low", 2600.0, bw("high", 150.0, s, 2), 3)

def synth_brush(dur=0.18):
    n = int(dur * SR); ts = np.arange(n) / SR
    nz = np.stack([rng.standard_normal(n), rng.standard_normal(n)], 1)
    nz = bw("band", [1000.0, 2600.0], nz, 3)
    env = np.sin(np.pi * np.clip(ts / dur, 0, 1)) ** 1.6
    return nm(nz * env[:, None])

def synth_tom(f0, p):
    n = int(0.34 * SR); ts = np.arange(n) / SR
    f = f0 + 26.0 * np.exp(-ts / 0.032)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-ts / 0.115) * np.clip(ts / 0.010, 0, 1)
    return pan2(bw("low", 1400.0, y, 2), p)

KICK = nm(synth_kick())
SNARE = nm(synth_snare(1.0))
GHOST = nm(synth_snare(0.75))
BRUSH_L = pan2(synth_brush(0.18)[:, 0], -0.35)
BRUSH_R = pan2(synth_brush(0.16)[:, 1], 0.35)
TOM_H = nm(synth_tom(196.0, -0.25))
TOM_L = nm(synth_tom(138.6, 0.30))

kick = np.zeros((N, 2)); snare = np.zeros((N, 2)); perc = np.zeros((N, 2))
kick_times = []

for b in range(4, 36):
    in_bd = (20 <= b < 24)
    if in_bd:
        put(perc, TOM_L, tb(b) + 0.0 * BEAT, 0.42)
        put(perc, TOM_H, tb(b) + 2.0 * BEAT, 0.34)
        continue

    k_beats = [0.0, 1.5 + SWING, 2.0] if b % 2 == 0 else [0.0, 1.5 + SWING, 2.0, 3.5 + SWING]
    if b in (19, 35):
        k_beats = [0.0, 1.5 + SWING]
    for kb in k_beats:
        vel = 1.0 if kb in (0.0, 2.0) else 0.84
        put(kick, KICK, tb(b) + kb * BEAT, vel)
        kick_times.append(tb(b) + kb * BEAT)

    put(snare, SNARE, tb(b) + 1.0 * BEAT, 0.94)
    if b not in (19, 35):
        put(snare, SNARE, tb(b) + 3.0 * BEAT, 0.94)

    put(snare, GHOST, tb(b) + (0.75 + SWING) * BEAT, 0.28)
    put(snare, GHOST, tb(b) + (2.75 + SWING) * BEAT, 0.32)
    if b % 2 == 1 and b not in (19, 35):
        put(snare, GHOST, tb(b) + (3.75 + SWING) * BEAT, 0.26)

    for k8 in range(8):
        off = k8 * 0.5 + (SWING * 0.7 if k8 % 2 == 1 else 0.0)
        br = BRUSH_L if k8 % 2 == 0 else BRUSH_R
        vel = 0.50 if k8 % 2 == 0 else 0.32
        if b >= 24:
            vel *= 1.15
        put(perc, br, tb(b) + off * BEAT, vel)

    if b in (11, 19, 27, 31, 35):
        put(perc, TOM_H, tb(b) + (3.25 + SWING * 0.5) * BEAT, 0.58)
        put(perc, TOM_L, tb(b) + (3.75 + SWING * 0.5) * BEAT, 0.64)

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

snare = snare + 0.16 * fdn_verb(snare, 1.4, 303, damp=3200.0)
kick = nm(kick) * R["levels"]["kick"]
snare = nm(snare) * R["levels"]["snare"]
perc = nm(perc) * R["levels"]["perc"]

# ---------------- 6. SMOOTH BAND-LIMITED AIR SWELL (INTO CHORUS, NO PITCH WOBBLE) ----------------
sw = np.zeros((N, 2))
s0, s1 = tb(22), tb(24)
i0 = int(s0 * SR); n_sw = int(s1 * SR) - i0; ts_sw = np.arange(n_sw) / SR
nz = np.stack([rng.standard_normal(n_sw), rng.standard_normal(n_sw)], 1)
nz = bw("band", [750.0, 3800.0], nz, 2)
e_sw = (ts_sw / ts_sw[-1]) ** 2.2 * np.clip((ts_sw[-1] - ts_sw) / 0.06, 0, 1)
sw[i0:i0+n_sw] = nm(nz) * e_sw[:, None] * R["levels"]["swell"]

for name, arr in [("pad", pad), ("choir", choir), ("rhodes", rhodes), ("piano_lead", piano_lead),
                  ("bass_st", bass_st), ("kick", kick), ("snare", snare), ("perc", perc), ("sw", sw)]:
    if not np.isfinite(arr).all():
        print(f"NON-FINITE STEM: {name}", file=sys.stderr)
        sys.exit(1)

# ---------------- 7. MIX, STEREO WIDTH (MONO-SAFE LOWS) & MASTER ----------------
musical = (pad + choir + rhodes) * duck_mid[:, None] + bass_st * duck_bass[:, None]
mix = musical + piano_lead + kick + snare + perc + sw

Mm = R["master"]
mix = mix + Mm["verbMix"] * fdn_verb(mix, Mm["verbRt"], 907, damp=10800.0, hp=240.0)
mix = biquad(mix, Mm["airHz"], 0.707, Mm["airDb"], "highshelf")
mix = biquad(mix, Mm["lowHz"], 0.707, Mm["lowDb"], "lowshelf")
mix = biquad(mix, *Mm["presence"])
mix = np.tanh(Mm["drive"] * nm(mix)) / np.tanh(Mm["drive"])
mix = sg.sosfiltfilt(sg.butter(2, 22, "high", fs=SR, output="sos"), mix, axis=0)

Mn, Sd = ms(mix)
Sd = sg.sosfiltfilt(sg.butter(4, Mm["sideHp"], "high", fs=SR, output="sos"), Sd)
Sd = Sd * 1.12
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

def cent(x):
    f_, tt_, Z = sg.stft(x.mean(1), SR, nperseg=4800)
    P_ = np.abs(Z) ** 2
    return float(np.median((P_ * f_[:, None]).sum(0) / (P_.sum(0) + 1e-12)))

blocks = [s["b"] for s in R["sections"]]
sx = lambda b0, b1: mix[int(tb(b0) * SR):int(min(tb(b1), T) * SR)]
info["section_peaks_dbfs"] = [round(float(20 * np.log10(np.max(np.abs(sx(a, b))) + 1e-12)), 1) for a, b in blocks]
res["checks"] = {
    "click_scan_n": len(clicks),
    "click_scan_times_s": clicks[:20],
    "section_lufs": [round(meter.integrated_loudness(sx(a, b)), 1) for a, b in blocks],
    "section_centroid_hz": [round(cent(sx(a, b)), 1) for a, b in blocks],
    "info": info
}
open(OUT + ".stats.json", "w").write(json.dumps(res, indent=2) + "\n")
print(json.dumps(res))
